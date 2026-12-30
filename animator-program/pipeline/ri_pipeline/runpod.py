"""Runpod runner: preflight, create, SSH, run, download, terminate.

Safety:
  - default is dry-run (no network, no spend)
  - real execution requires --approve
  - preflight runs before any pod is created
  - max runtime and spend caps
  - credentials only from environment variables
  - GPU integration jobs (diffusion over rigged layouts) also need the audit gate
  - a plain Godot render on a pod still needs --approve, and does not need the audit gate
  - the pod is TERMINATED afterward (a stopped pod still bills storage)
  - a failed teardown is never swallowed
  - this module never writes pod IDs into committed files

REST API v1 (`https://rest.runpod.io/v1`) was retired on 2026-11-15 and
is not used. This runner talks to REST API v2 only.

Preferred transport is HTTPS through Runpod's proxy
(`https://<pod-id>-8080.proxy.runpod.net`), protected by a per-run
bearer token. Direct SSH is a fallback when outbound SSH works. The
SSH keypair is generated ephemerally for the run and the public key is
passed at pod creation as PUBLIC_KEY. Existing pods on the account are
never listed for mutation, stopped, or deleted.

Docs of record (checked 2026-12-29):
  POST   https://api.runpod.io/v2/pods
  GET    https://api.runpod.io/v2/pods/{id}
  POST   https://api.runpod.io/v2/pods/{id}/exec
  DELETE https://api.runpod.io/v2/pods/{id}
  GET    https://api.runpod.io/v2/billing/balance
  Proxy  https://docs.runpod.io/pods/configuration/expose-ports
"""

from __future__ import annotations

import base64
import json
import os
import secrets
import shutil
import subprocess
import tarfile
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

from .audit import load_audit, require_audit_for_gpu_layout
from .paths import ANIMATOR_DIR

RUNPOD_API = "https://api.runpod.io/v2"
SECRET_ENV = ("RUNPOD_API_KEY",)

# Audit gate applies only to generative GPU integration, not a Godot render.
GPU_INTEGRATION_JOBS = {"layout", "gpu-layout", "diffusion-layout", "wan", "wan-i2v", "comfyui-video"}
VIDEO_HOOK_JOBS = {"wan", "wan-i2v", "comfyui-video"}

DEFAULT_IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
DEFAULT_GPU = "NVIDIA RTX A4000"
# Tried in order after the preferred GPU when Runpod has no instances.
FALLBACK_GPUS = (
    "NVIDIA GeForce RTX 4090",
    "NVIDIA GeForce RTX 5090",
    "NVIDIA RTX A4000",
    "NVIDIA RTX A5000",
    "NVIDIA RTX A4500",
    "NVIDIA RTX 4000 Ada Generation",
    "NVIDIA L4",
    "NVIDIA GeForce RTX 3090",
    "NVIDIA GeForce RTX 4080",
    "NVIDIA GeForce RTX 3080",
)
AGENT_PORT = 8080
PROXY_HOST = "proxy.runpod.net"


class RunpodError(SystemExit):
    pass


def _redact(text: str) -> str:
    key = os.environ.get("RUNPOD_API_KEY") or ""
    if key:
        text = text.replace(key, "[redacted]")
    return text


def job_dir(production: Path) -> Path:
    path = production / "runpod"
    path.mkdir(parents=True, exist_ok=True)
    return path


def default_command(job: str, production_name: str) -> list[str]:
    mapping = {
        "score": ["python3", "pipeline/ri.py", "score", production_name],
        "animate": ["python3", "pipeline/ri.py", "animate", production_name],
        # Real-art productions should omit --placeholder. Pass it only for stand-in shapes.
        "voice": ["python3", "pipeline/ri.py", "voice", production_name],
        "assemble": ["python3", "pipeline/ri.py", "assemble", production_name],
        "pipeline": ["python3", "pipeline/ri.py", "pipeline", production_name],
        "wan": ["echo", "Wan 2.2 / ComfyUI hook is interface only"],
        "wan-i2v": ["echo", "Wan 2.2 / ComfyUI hook is interface only"],
        "comfyui-video": ["echo", "Wan 2.2 / ComfyUI hook is interface only"],
    }
    return mapping.get(job, ["python3", "pipeline/ri.py", "status", production_name])


def estimate_spend(max_minutes: float, usd_per_hour: float) -> float:
    return (float(max_minutes) / 60.0) * float(usd_per_hour)


def _no_instances(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "no longer any instances available" in msg or "no instances available" in msg


def write_wan_hook(production: Path) -> Path:
    dest = job_dir(production) / "wan-hook.json"
    spec = {
        "engine": "Wan 2.2 via ComfyUI",
        "license": "Apache-2.0",
        "status": "interface_only",
        "note": (
            "Optional GPU video lane. Not deployed here. Generated motion can "
            "drift off model. Needs Ryan's approval, the audit gate, and QC "
            "against approved art. This file does not start a pod."
        ),
    }
    dest.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    return dest


def ssh_key_path() -> Path:
    env = os.environ.get("RUNPOD_SSH_KEY")
    if env:
        return Path(env).expanduser()
    for cand in (Path.home() / ".ssh" / "id_ed25519", Path.home() / ".ssh" / "id_rsa"):
        if cand.exists():
            return cand
    return Path.home() / ".ssh" / "id_ed25519"


def generate_ephemeral_keypair(dest_dir: Path) -> Path:
    """Create a one-run SSH key. The private key stays in the gitignored run folder."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    key = dest_dir / "id_ed25519_ephemeral"
    if key.exists():
        key.unlink()
    pub = Path(str(key) + ".pub")
    if pub.exists():
        pub.unlink()
    proc = subprocess.run(
        ["ssh-keygen", "-t", "ed25519", "-N", "", "-f", str(key), "-q", "-C", "ri-ephemeral"],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise RunpodError(f"could not generate ephemeral SSH key: {proc.stderr}")
    return key


def public_key_text(private_key: Path) -> str:
    pub = Path(str(private_key) + ".pub")
    if pub.exists():
        return pub.read_text(encoding="utf-8").strip()
    proc = subprocess.run(
        ["ssh-keygen", "-y", "-f", str(private_key)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise RunpodError(f"could not read public key for {private_key}: {proc.stderr}")
    return proc.stdout.strip()


def package_job(production: Path, job: str, command: list[str] | None = None) -> Path:
    """Package animator-program plus this production. No secrets."""
    root = job_dir(production) / "package"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    manifest = {
        "production": production.name,
        "job": job,
        "command": command or default_command(job, production.name),
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "note": "Package contains no credentials. Pod IDs stay out of git.",
    }
    (root / "job.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    dest = root / "animator-program"
    ignore = shutil.ignore_patterns(
            "render", "runpod", ".godot", "_work", "__pycache__", "*.pyc",
            "*-frames", ".*.-frames", "rig-sources",
        )
    shutil.copytree(ANIMATOR_DIR, dest, ignore=ignore, dirs_exist_ok=True)
    # Drop other productions' heavy trees; keep studio libraries and this production.
    prod_root = dest / "studio" / "productions"
    if prod_root.exists():
        for child in list(prod_root.iterdir()):
            if child.is_dir() and child.name not in {production.name, "README.md"}:
                if child.name.startswith("_"):
                    shutil.rmtree(child, ignore_errors=True)
    watchdog = Path(__file__).resolve().parent / "pod_watchdog.sh"
    shutil.copy2(watchdog, root / "pod_watchdog.sh")
    agent = Path(__file__).resolve().parent / "pod_agent.py"
    shutil.copy2(agent, root / "pod_agent.py")

    archive = job_dir(production) / "job.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(root, arcname="job")
    return archive


class SshTransport:
    """Direct SSH/SCP. Used for a real pod and for the local stand-in."""

    def __init__(self, host: str, port: int, username: str, key: Path):
        self.host = host
        self.port = int(port)
        self.username = username
        self.key = Path(key)

    def _ssh_base(self) -> list[str]:
        return [
            "ssh",
            "-i", str(self.key),
            "-p", str(self.port),
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "UserKnownHostsFile=" + str(self.key.parent / "known_hosts_runpod"),
            "-o", "ConnectTimeout=10",
            "-o", "ServerAliveInterval=15",
            "-o", "ServerAliveCountMax=4",
            "-o", "IdentitiesOnly=yes",
            f"{self.username}@{self.host}",
        ]

    def wait_ready(self, timeout: float = 180.0) -> None:
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline:
            proc = subprocess.run(self._ssh_base() + ["true"], capture_output=True, text=True)
            if proc.returncode == 0:
                return
            last = proc.stderr
            time.sleep(3)
        raise RunpodError(f"SSH never became ready: {_redact(last)}")

    def run(self, command: str, timeout: float) -> dict:
        proc = subprocess.run(
            self._ssh_base() + [command],
            capture_output=True, text=True, timeout=timeout,
        )
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": proc.stdout[-8000:],
            "stderr": proc.stderr[-8000:],
        }

    def upload(self, local: Path, remote: str) -> None:
        cmd = [
            "scp", "-i", str(self.key), "-P", str(self.port),
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "UserKnownHostsFile=" + str(self.key.parent / "known_hosts_runpod"),
            "-o", "IdentitiesOnly=yes",
            str(local), f"{self.username}@{self.host}:{remote}",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RunpodError(f"upload failed: {_redact(proc.stderr)}")

    def download(self, remote: str, local: Path) -> None:
        local.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "scp", "-i", str(self.key), "-P", str(self.port), "-r",
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "UserKnownHostsFile=" + str(self.key.parent / "known_hosts_runpod"),
            "-o", "IdentitiesOnly=yes",
            f"{self.username}@{self.host}:{remote}", str(local),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RunpodError(f"download failed: {_redact(proc.stderr)}")


class HttpTransport:
    """HTTPS transport through a token-protected pod agent.

    Works when outbound SSH is blocked. Each request must finish inside
    the proxy's 100-second limit; long jobs are started and then polled.
    """

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _request(self, method: str, path: str, data: bytes | None = None, timeout: float = 60.0, retry_404: bool = True):
        last = None
        attempts = 8
        for attempt in range(attempts):
            try:
                return self._request_once(method, path, data, timeout)
            except RunpodError as exc:
                last = exc
                msg = str(exc).lower()
                http_retry = False
                if "agent http " in msg:
                    try:
                        code = int(msg.split("agent http ", 1)[1].split(":", 1)[0])
                    except ValueError:
                        code = 0
                    if code >= 500 or code in {408, 429} or (retry_404 and code in {404, 502}):
                        http_retry = True
                    if "1010" in msg or code in {404, 502, 503, 504}:
                        http_retry = True
                transient = http_retry or any(
                    s in msg
                    for s in (
                        "unexpected_eof",
                        "eof occurred",
                        "connection reset",
                        "timed out",
                        "temporarily",
                        "connection aborted",
                        "broken pipe",
                        "remote end closed",
                        "tls",
                        "ssl",
                    )
                )
                if not transient or attempt == attempts - 1:
                    raise
                time.sleep(min(20, 2 ** attempt))
        raise last

    def _request_once(self, method: str, path: str, data: bytes | None = None, timeout: float = 60.0):
        req = urllib.request.Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self.token}",
                # Runpod's HTTPS proxy returns Cloudflare 1010 for the default urllib UA.
                "User-Agent": "rooster-island-pipeline/1.0",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RunpodError(f"agent HTTP {exc.code}: {body}") from exc
        except Exception as exc:
            raise RunpodError(f"agent request failed: {exc}") from exc

    def wait_ready(self, timeout: float = 180.0) -> None:
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline:
            try:
                status, body = self._request("GET", "/health", timeout=15)
                if status == 200:
                    return
            except RunpodError as exc:
                last = str(exc)
            time.sleep(3)
        raise RunpodError(f"HTTPS agent never became ready: {last}")

    def run(self, command: str, timeout: float) -> dict:
        import uuid
        job_id = uuid.uuid4().hex
        payload = json.dumps({"id": job_id, "command": ["bash", "-lc", command]}).encode("utf-8")
        started = None
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline and started is None:
            try:
                _status, raw = self._request("POST", "/run", data=payload, timeout=30)
                started = json.loads(raw.decode("utf-8"))
            except RunpodError as exc:
                last = str(exc)
                time.sleep(3)
        if not started or not started.get("id"):
            raise RunpodError(f"agent did not accept the job: {last}")
        job_id = str(started.get("id") or job_id)
        misses = 0
        while time.time() < deadline:
            try:
                self._request("POST", "/heartbeat", data=b"{}", timeout=15)
            except RunpodError:
                pass
            try:
                _st, body = self._request("GET", f"/status/{job_id}", timeout=20, retry_404=False)
                info = json.loads(body.decode("utf-8"))
            except RunpodError as exc:
                last = str(exc)
                if "agent HTTP 404" in str(exc):
                    misses += 1
                    if misses >= 2:
                        # Start may have been lost, or the agent restarted. Same id is idempotent.
                        try:
                            self._request("POST", "/run", data=payload, timeout=30)
                        except RunpodError:
                            pass
                        misses = 0
                time.sleep(3)
                continue
            if info.get("state") == "done":
                return {
                    "ok": bool(info.get("ok")),
                    "returncode": info.get("returncode"),
                    "stdout": info.get("stdout") or "",
                    "stderr": info.get("stderr") or "",
                }
            time.sleep(3)
        raise RunpodError(f"timed out waiting for remote job: {last}")

    def upload(self, local: Path, remote: str) -> None:
        # remote is an absolute pod path; the agent stores paths under RI_ROOT.
        rel = remote
        if rel.startswith("/workspace/ri/"):
            rel = rel[len("/workspace/ri/"):]
        data = Path(local).read_bytes()
        self._request("PUT", f"/upload?path={rel}", data=data, timeout=90)

    def download(self, remote: str, local: Path) -> None:
        rel = remote
        if rel.startswith("/workspace/ri/"):
            rel = rel[len("/workspace/ri/"):]
        _st, data = self._request("GET", f"/download?path={rel}", timeout=90)
        local = Path(local)
        if local.suffix:
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(data)
        else:
            local.mkdir(parents=True, exist_ok=True)
            (local / Path(rel).name).write_bytes(data)


REMOTE_SETUP = r"""
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
if command -v apt-get >/dev/null; then
  apt-get update -qq
  apt-get install -y -qq ffmpeg xvfb python3 python3-pip python3-yaml curl unzip >/workspace/ri/apt.log
fi
python3 -m pip install -q --break-system-packages -r /workspace/ri/job/animator-program/pipeline/requirements.txt || python3 -m pip install -q -r /workspace/ri/job/animator-program/pipeline/requirements.txt
if [ ! -x /workspace/ri/godot ]; then
  curl -fsSL -o /workspace/ri/godot.zip \
    https://github.com/godotengine/godot/releases/download/4.3-stable/Godot_v4.3-stable_linux.x86_64.zip
  python3 - <<'PY'
import zipfile
zipfile.ZipFile("/workspace/ri/godot.zip").extractall("/workspace/ri")
PY
  mv /workspace/ri/Godot_v4.3-stable_linux.x86_64 /workspace/ri/godot
  chmod +x /workspace/ri/godot
fi
"""


class MockBackend:
    name = "mock"

    def __init__(self):
        self.started = False
        self.stopped = False
        self.terminated = False
        self.pod_token = "mock-pod"

    def preflight(self, spec: dict) -> None:
        return None

    def start(self, spec: dict) -> str:
        self.started = True
        self.stopped = False
        self.terminated = False
        return self.pod_token

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        return {"ok": True, "command": command, "cwd": str(cwd), "timeout": timeout}

    def pull(self, pod: str, dest: Path) -> None:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "mock-result.json").write_text(
            json.dumps({"backend": "mock", "pulled": True}, indent=2) + "\n",
            encoding="utf-8",
        )

    def stop(self, pod: str) -> None:
        # Terminate, do not merely stop. Stopped pods keep billing storage.
        self.terminated = True
        self.stopped = True


class LocalBackend(MockBackend):
    name = "local"

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        proc = subprocess.run(
            command, cwd=cwd, capture_output=True, text=True, timeout=timeout
        )
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": proc.stdout[-4000:],
            "stderr": proc.stderr[-4000:],
        }


class RunpodBackend:
    name = "runpod"

    def __init__(self, transport=None, api_request=None, key_dir: Path | None = None):
        self.key = os.environ.get("RUNPOD_API_KEY") or ""
        self.key_dir = key_dir
        self.ssh_key = None
        self.public_key = ""
        self.run_token = ""
        self.transport = transport
        self._api_request = api_request
        self.pod_info = {}
        self.created_pod_id = None
        self.terminated = False
        self.stopped = False

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        if self._api_request is not None:
            return self._api_request(method, path, body)
        if not self.key:
            raise RunpodError("RUNPOD_API_KEY is not set. Credentials come only from the environment.")
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            RUNPOD_API + path,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self.key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            detail = _redact(exc.read().decode("utf-8", errors="replace"))
            raise RunpodError(f"Runpod HTTP {exc.code}: {detail}") from exc

    def preflight(self, spec: dict) -> None:
        if self._api_request is None and not self.key:
            raise RunpodError("RUNPOD_API_KEY is not set. Credentials come only from the environment.")
        if not shutil.which("ssh-keygen"):
            raise RunpodError("ssh-keygen is required to make the ephemeral run key")
        key_dir = self.key_dir or Path(os.environ.get("RI_RUNPOD_KEY_DIR") or ".")
        self.ssh_key = generate_ephemeral_keypair(Path(key_dir))
        self.public_key = public_key_text(self.ssh_key)
        self.run_token = secrets.token_urlsafe(32)
        # Live preflight talks to v2 only. It never lists or mutates existing pods.
        if self._api_request is None:
            self._request("GET", "/account")
            balance = self._request("GET", "/billing/balance")
            amount = balance.get("balanceAmount")
            cap = float(spec.get("max_usd") or 1.0)
            if amount is not None and float(amount) < cap:
                raise RunpodError(
                    f"account balance ${float(amount):.2f} is below the run cap ${cap:.2f}"
                )

    def start(self, spec: dict) -> str:
        watchdog_s = int(spec.get("watchdog_seconds") or 90)
        max_minutes = float(spec.get("max_minutes") or 30)
        max_usd = float(spec.get("max_usd") or 1.0)
        tried = []
        last_error = None
        result = None
        for gpu_id, cloud, price in self._placement_candidates(max_minutes, max_usd):
            tried.append(f"{gpu_id} / {cloud}")
            payload = {
                "name": spec.get("name") or "rooster-island-job",
                "image": os.environ.get("RUNPOD_IMAGE") or DEFAULT_IMAGE,
                "gpu": {"id": gpu_id, "count": 1},
                "cloud": cloud,
                "disk": int(os.environ.get("RUNPOD_DISK_GB") or 40),
                "ports": [f"{AGENT_PORT}/http", "22/tcp"],
                "startSsh": True,
                # If the container exits (watchdog), terminate instead of leaving a stopped pod billing disk.
                "restarts": {"policy": "NEVER", "terminateOnExit": True},
                "env": {
                    "RI_WATCHDOG_SECONDS": str(watchdog_s),
                    "RI_RUN_TOKEN": self.run_token,
                    "RI_AGENT_PORT": str(AGENT_PORT),
                    "PUBLIC_KEY": self.public_key,
                },
            }
            try:
                result = self._request("POST", "/pods", payload)
            except RunpodError as exc:
                last_error = exc
                if _no_instances(exc):
                    continue
                raise
            pod_id = (result or {}).get("id")
            if not pod_id:
                raise RunpodError("Runpod start returned no pod id")
            self.created_pod_id = str(pod_id)
            self.pod_info = result
            self.chosen_gpu = gpu_id
            self.chosen_cloud = cloud
            self.chosen_price = price
            self._wait_until_ready(str(pod_id), timeout=min(900.0, max_minutes * 60.0))
            return str(pod_id)
        detail = _redact(str(last_error)) if last_error else "no GPU candidate stayed within the spend cap"
        raise RunpodError(
            "no GPU type or cloud had an available instance within the spend cap. "
            f"Tried: {', '.join(tried) or 'none'}. Last error: {detail}"
        )

    def _placement_candidates(self, max_minutes: float, max_usd: float) -> list[tuple[str, str, float | None]]:
        preferred_gpu = os.environ.get("RUNPOD_GPU") or DEFAULT_GPU
        preferred_cloud = (os.environ.get("RUNPOD_CLOUD") or "SECURE").upper()
        if preferred_cloud not in {"SECURE", "COMMUNITY"}:
            preferred_cloud = "SECURE"
        clouds = [preferred_cloud] + [c for c in ("SECURE", "COMMUNITY") if c != preferred_cloud]
        gpus = [preferred_gpu] + [g for g in FALLBACK_GPUS if g != preferred_gpu]
        catalog = self._gpu_catalog()
        if catalog:
            listed = [g for g in gpus if g in catalog]
            if preferred_gpu not in listed:
                listed.insert(0, preferred_gpu)
            gpus = listed
        out = []
        for gpu_id in gpus:
            info = catalog.get(gpu_id) or {}
            for cloud in clouds:
                if info:
                    offered = info.get("secure") if cloud == "SECURE" else info.get("community")
                    if offered is False:
                        continue
                    availability = str(info.get(f"availability_{cloud.lower()}") or info.get("availability") or "").upper()
                    if availability == "NONE":
                        continue
                price = None
                prices = info.get("price") or {}
                raw_price = prices.get(cloud.lower())
                if raw_price is not None:
                    price = float(raw_price)
                    if estimate_spend(max_minutes, price) > max_usd + 1e-9:
                        continue
                out.append((gpu_id, cloud, price))
        return out

    def _gpu_catalog(self) -> dict:
        catalog = {}
        for cloud in ("SECURE", "COMMUNITY"):
            try:
                data = self._request(
                    "GET",
                    f"/catalog/gpus?include=AVAILABILITY&product=POD&cloud={cloud}&count=1",
                )
            except (RunpodError, Exception):
                continue
            for gpu in data.get("gpus") or []:
                gpu_id = gpu.get("id")
                if not gpu_id:
                    continue
                entry = catalog.setdefault(gpu_id, {"price": {}, "availability": gpu.get("availability")})
                entry["secure"] = gpu.get("secure", entry.get("secure"))
                entry["community"] = gpu.get("community", entry.get("community"))
                price = (gpu.get("price") or {}).get(cloud.lower())
                if price is not None:
                    entry["price"][cloud.lower()] = price
                if gpu.get("availability"):
                    entry[f"availability_{cloud.lower()}"] = gpu.get("availability")
        return catalog

    def _wait_until_ready(self, pod_id: str, timeout: float) -> dict:
        deadline = time.time() + timeout
        last = {}
        while time.time() < deadline:
            last = self._request("GET", f"/pods/{pod_id}")
            status = str(last.get("status") or "")
            if status in {"ERROR", "EXITED", "TERMINATED"}:
                raise RunpodError(f"pod entered {status} before it was ready")
            if status == "RUNNING":
                self.pod_info = last
                if self.transport is None:
                    self._bootstrap_agent(pod_id)
                    proxy = f"https://{pod_id}-{AGENT_PORT}.{PROXY_HOST}"
                    http = HttpTransport(proxy, self.run_token)
                    try:
                        http.wait_ready(timeout=90)
                        self.transport = http
                    except RunpodError:
                        direct = ((last.get("ssh") or {}).get("direct") or {})
                        proxy_ssh = ((last.get("ssh") or {}).get("proxy") or {})
                        if direct.get("host") and direct.get("port") and self.ssh_key:
                            ssh = SshTransport(
                                direct["host"], int(direct["port"]),
                                direct.get("username") or "root",
                                self.ssh_key,
                            )
                        elif proxy_ssh.get("host") and proxy_ssh.get("username") and self.ssh_key:
                            ssh = SshTransport(
                                proxy_ssh["host"], int(proxy_ssh.get("port") or 22),
                                proxy_ssh["username"],
                                self.ssh_key,
                            )
                        else:
                            raise
                        ssh.wait_ready(timeout=60)
                        self.transport = ssh
                else:
                    self.transport.wait_ready(timeout=60)
                return last
            time.sleep(5)
        raise RunpodError("timed out waiting for the pod to become RUNNING")

    def _exec(self, pod_id: str, command: list[str], timeout_seconds: int = 20) -> dict:
        if pod_id != self.created_pod_id:
            raise RunpodError("refusing to exec on a pod this run did not create")
        # RUNNING can precede a ready container. Exec then answers 409
        # ("Pod container is starting") or 503 (exec not ready yet).
        deadline = time.time() + 180
        while True:
            try:
                return self._request(
                    "POST",
                    f"/pods/{pod_id}/exec",
                    {"command": command, "timeoutSeconds": timeout_seconds},
                )
            except RunpodError as exc:
                msg = str(exc)
                retryable = ("HTTP 409" in msg) or ("HTTP 503" in msg)
                if not retryable or time.time() >= deadline:
                    raise
                time.sleep(4)

    def _bootstrap_agent(self, pod_id: str) -> None:
        agent_src = Path(__file__).resolve().parent / "pod_agent.py"
        blob = base64.b64encode(agent_src.read_bytes()).decode("ascii")
        # exec arguments are capped; write the agent in one base64 chunk if it fits.
        if len(blob) > 3500:
            # fall back to smaller pieces
            self._exec(pod_id, ["sh", "-c", "mkdir -p /workspace/ri && rm -f /workspace/ri/agent.b64"])
            for i in range(0, len(blob), 3000):
                piece = blob[i:i + 3000]
                self._exec(pod_id, ["sh", "-c", f"printf %s '{piece}' >> /workspace/ri/agent.b64"])
            decode = "base64 -d /workspace/ri/agent.b64 > /workspace/ri/pod_agent.py"
        else:
            decode = f"mkdir -p /workspace/ri && printf %s '{blob}' | base64 -d > /workspace/ri/pod_agent.py"
        result = self._exec(pod_id, ["sh", "-c", decode + " && chmod +x /workspace/ri/pod_agent.py"], 20)
        if result.get("exitCode") not in (0, None) and not result.get("timedOut"):
            raise RunpodError(f"could not install pod agent: {result.get('stderr')}")
        start = (
            "nohup env RI_RUN_TOKEN=\"$RI_RUN_TOKEN\" RI_AGENT_PORT=\"${RI_AGENT_PORT:-8080}\" "
            "python3 /workspace/ri/pod_agent.py >/workspace/ri/agent.log 2>&1 &"
        )
        self._exec(pod_id, ["sh", "-c", start], 15)

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        if self.transport is None:
            raise RunpodError("no transport; pod was not ready")
        production = Path(cwd)  # unused; package path comes from spec via env
        archive = Path(os.environ.get("RI_JOB_ARCHIVE") or "")
        # The runner sets RI_JOB_ARCHIVE before run(). Fall back to cwd search.
        if not archive.exists():
            # look beside the animator dir's current production is handled by caller
            pass
        remote_root = "/workspace/ri"
        self.transport.run(f"mkdir -p {remote_root}", timeout=30)
        # Heartbeat + watchdog first so a later client death still shuts the pod down.
        self.transport.upload(Path(__file__).resolve().parent / "pod_watchdog.sh", f"{remote_root}/pod_watchdog.sh")
        stale = os.environ.get("RI_WATCHDOG_SECONDS") or "300"
        self.transport.run(
            f"chmod +x {remote_root}/pod_watchdog.sh; "
            f"nohup {remote_root}/pod_watchdog.sh {remote_root}/heartbeat {stale} "
            f">/workspace/ri/watchdog.log 2>&1 & echo $! > {remote_root}/watchdog.pid; "
            f"touch {remote_root}/heartbeat",
            timeout=30,
        )
        archive = Path(os.environ["RI_JOB_ARCHIVE"])
        self.transport.upload(archive, f"{remote_root}/job.tar.gz")
        unpack = self.transport.run(
            f"mkdir -p {remote_root} && tar -xzf {remote_root}/job.tar.gz -C {remote_root} && "
            f"touch {remote_root}/heartbeat",
            timeout=120,
        )
        if not unpack["ok"]:
            return unpack
        # json.dumps turns newlines into literal \n, which breaks the setup heredoc.
        # Upload the script and run the file so the pod sees real newlines.
        setup_local = job_dir_setup = Path(os.environ.get("RI_JOB_ARCHIVE") or ".").resolve().parent / "remote-setup.sh"
        setup_local.write_text(REMOTE_SETUP, encoding="utf-8")
        self.transport.upload(setup_local, f"{remote_root}/remote-setup.sh")
        setup = self.transport.run(
            f"touch {remote_root}/heartbeat; bash {remote_root}/remote-setup.sh",
            timeout=min(timeout, 900),
        )
        if not setup["ok"]:
            return setup
        quoted = " ".join(json.dumps(c) for c in command)
        job = self.transport.run(
            f"touch {remote_root}/heartbeat; "
            f"( while true; do touch {remote_root}/heartbeat; sleep 20; done ) & HP=$!; "
            f"cd {remote_root}/job/animator-program && "
            f"export GODOT={remote_root}/godot; "
            f"{quoted}; RC=$?; kill $HP 2>/dev/null || true; exit $RC",
            timeout=timeout,
        )
        self.transport.run(f"touch {remote_root}/heartbeat", timeout=15)
        return job

    def pull(self, pod: str, dest: Path) -> None:
        if self.transport is None:
            raise RunpodError("no transport for download")
        dest.mkdir(parents=True, exist_ok=True)
        # Tar results on the pod, then download one file. Works for HTTPS and SSH.
        packed = self.transport.run(
            "tar -czf /workspace/ri/results.tar.gz -C /workspace/ri/job/animator-program/studio productions",
            timeout=60,
        )
        if not packed.get("ok"):
            raise RunpodError(packed.get("stderr") or "could not pack results")
        self.transport.download("/workspace/ri/results.tar.gz", dest / "results.tar.gz")

    def stop(self, pod: str) -> None:
        """Terminate the pod this run created. Never touch any other pod."""
        if self.created_pod_id and pod != self.created_pod_id:
            raise RunpodError("TEARDOWN FAILED: refusing to terminate a pod this run did not create")
        errors = []
        try:
            self._request("DELETE", f"/pods/{pod}")
        except (Exception, SystemExit) as exc:
            errors.append(f"DELETE failed: {exc}")
            try:
                self._request("POST", f"/pods/{pod}/action", {"action": "terminate"})
            except (Exception, SystemExit) as exc2:
                errors.append(f"terminate action failed: {exc2}")
        # Confirm the pod is gone.
        gone = False
        for _ in range(12):
            try:
                info = self._request("GET", f"/pods/{pod}")
                status = str(info.get("status") or "")
                if status == "TERMINATED":
                    gone = True
                    break
            except RunpodError as exc:
                if "404" in str(exc):
                    gone = True
                    break
                errors.append(str(exc))
            time.sleep(0.1 if self._api_request is not None else 2)
        if not gone:
            raise RunpodError(
                "TEARDOWN FAILED: the pod may still be running or billing storage. "
                + "; ".join(errors)
                + f" Terminate it in the Runpod console. Local gitignored log has the run record."
            )
        self.terminated = True
        self.stopped = True


def get_backend(name: str):
    name = (name or "mock").lower()
    if name == "mock":
        return MockBackend()
    if name == "local":
        return LocalBackend()
    if name == "runpod":
        return RunpodBackend()
    raise RunpodError(f"unknown backend '{name}'. Use mock, local, or runpod.")


def run_job(
    production: Path,
    job: str,
    *,
    dry_run: bool = True,
    approve: bool = False,
    backend_name: str = "mock",
    max_minutes: float = 30.0,
    max_usd: float = 1.0,
    usd_per_hour: float = 0.4,
    fail_after_start: bool = False,
    backend=None,
) -> dict:
    log_dir = job_dir(production)
    log_path = log_dir / "last-run.json"
    package = package_job(production, job)
    command = default_command(job, production.name)
    estimate = estimate_spend(max_minutes, usd_per_hour)
    plan = {
        "production": production.name,
        "job": job,
        "package": str(package),
        "command": command,
        "backend": backend_name,
        "dry_run": dry_run,
        "approve": approve,
        "max_minutes": max_minutes,
        "max_usd": max_usd,
        "usd_per_hour": usd_per_hour,
        "estimated_usd": round(estimate, 4),
        "audit": load_audit().get("status"),
        "credentials": "environment only (RUNPOD_API_KEY, RUNPOD_SSH_KEY); values never logged",
        "api": RUNPOD_API,
    }

    if job in VIDEO_HOOK_JOBS:
        hook = write_wan_hook(production)
        plan["wan_hook"] = str(hook)
        plan["status"] = "interface_only"

    if estimate > max_usd + 1e-9:
        plan["status"] = "refused"
        plan["reason"] = f"estimated spend ${estimate:.2f} exceeds cap ${max_usd:.2f}"
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        raise RunpodError(plan["reason"])

    if dry_run:
        plan["status"] = "dry-run"
        plan["note"] = "No pod started. No money spent."
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        return plan

    if not approve:
        plan["status"] = "refused"
        plan["reason"] = "explicit approval required: pass --approve for this run"
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        raise RunpodError(plan["reason"])

    if job in GPU_INTEGRATION_JOBS and backend_name == "runpod":
        require_audit_for_gpu_layout()

    if job in VIDEO_HOOK_JOBS and backend_name == "runpod":
        plan["status"] = "refused"
        plan["reason"] = "Wan/ComfyUI hook is interface only; no model deployment"
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        raise RunpodError(plan["reason"])

    backend = backend or get_backend(backend_name)
    if hasattr(backend, "preflight"):
        if hasattr(backend, "key_dir"):
            backend.key_dir = log_dir
        backend.preflight({"job": job, "max_minutes": max_minutes, "max_usd": max_usd})

    pod = None
    teardown_error = None
    import signal

    def _on_signal(signum, _frame):
        raise KeyboardInterrupt(f"signal {signum}")

    previous = {}
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            previous[sig] = signal.signal(sig, _on_signal)
        except Exception:
            pass
    try:
        spec = {
            "name": f"ri-{production.name}-{job}",
            "max_minutes": max_minutes,
            "max_usd": max_usd,
            "watchdog_seconds": 300,
        }
        pod = backend.start(spec)
        plan["started"] = True
        if fail_after_start:
            raise RuntimeError("forced failure for stop-on-error test")
        timeout = max(1.0, float(max_minutes) * 60.0)
        os.environ["RI_JOB_ARCHIVE"] = str(package)
        result = backend.run(pod, command, ANIMATOR_DIR, timeout)
        pull_dir = log_dir / "results"
        backend.pull(pod, pull_dir)
        plan["result_ok"] = bool(result.get("ok"))
        plan["status"] = "done" if result.get("ok") else "failed"
        if not result.get("ok"):
            plan["reason"] = result.get("reason") or result.get("stderr") or "job failed"
        # Keep pod id only in the gitignored log so a failed teardown can be finished by hand.
        if backend_name == "runpod":
            plan["pod_id_local_only"] = pod
    except (Exception, SystemExit) as exc:
        plan["status"] = "failed"
        plan["reason"] = _redact(str(exc))
        plan["traceback"] = _redact(traceback.format_exc())
        if backend_name == "runpod" and pod:
            plan["pod_id_local_only"] = pod
        raise
    finally:
        # start() can create a pod and then fail before returning its id.
        if pod is None and backend is not None:
            pod = getattr(backend, "created_pod_id", None)
        if pod is not None:
            try:
                backend.stop(pod)
                plan["terminated"] = True
                plan["stopped"] = True
            except (Exception, SystemExit) as stop_exc:
                plan["terminated"] = False
                plan["stopped"] = False
                plan["teardown_error"] = _redact(str(stop_exc))
                teardown_error = stop_exc
                print(
                    "TEARDOWN FAILED: the pod may still be billing. "
                    + _redact(str(stop_exc)),
                    flush=True,
                )
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        plan["_backend_stopped"] = bool(getattr(backend, "stopped", False) or getattr(backend, "terminated", False))
        for sig, handler in previous.items():
            try:
                signal.signal(sig, handler)
            except Exception:
                pass
    if teardown_error is not None:
        raise RunpodError(
            "TEARDOWN FAILED: the pod may still be billing storage or compute. "
            + _redact(str(teardown_error))
        )
    if plan.get("status") == "failed":
        raise RunpodError(plan.get("reason") or "run failed")
    return plan
