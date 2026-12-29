"""Runpod runner: package a job, start, run, pull, always stop.

Safety:
  - default is dry-run (no network, no spend)
  - real or mock execution requires --approve
  - max runtime and spend caps
  - credentials only from environment variables
  - GPU layout jobs also need the audit gate
  - the pod is stopped in a finally block, including on failure
  - this module never writes pod IDs into committed files

Do not start a real pod from tests. Use --backend mock or --dry-run.
"""

from __future__ import annotations

import json
import os
import shutil
import tarfile
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

from .audit import audit_cleared, load_audit, require_audit_for_gpu_layout
from .paths import ANIMATOR_DIR

RUNPOD_REST = "https://rest.runpod.io/v1"
SECRET_ENV = ("RUNPOD_API_KEY",)

# Jobs that composite rigged layouts on a GPU need the audit gate.
LAYOUT_JOBS = {"animate", "layout", "gpu-layout"}
# Optional video-generation hook; interface only.
VIDEO_HOOK_JOBS = {"wan", "wan-i2v", "comfyui-video"}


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


def package_job(production: Path, job: str, command: list[str] | None = None) -> Path:
    """Write a job package under the production folder. No secrets."""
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
    # Copy the production inputs the job needs, skipping render caches and prior runpod state.
    dest_prod = root / "production"
    dest_prod.mkdir()
    for name in ("screenplay.fountain", "cast.yaml", "locations.yaml", "NOTES.md"):
        src = production / name
        if src.exists():
            shutil.copy2(src, dest_prod / name)
    for folder in ("beats", "score", "audio"):
        src = production / folder
        if src.exists():
            shutil.copytree(src, dest_prod / folder, dirs_exist_ok=True)
    archive = job_dir(production) / "job.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(root, arcname="job")
    return archive


def default_command(job: str, production_name: str) -> list[str]:
    mapping = {
        "score": ["python3", "pipeline/ri.py", "score", production_name],
        "animate": ["python3", "pipeline/ri.py", "animate", production_name, "--placeholder"],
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


class MockBackend:
    """Local stand-in. Never talks to Runpod."""

    name = "mock"

    def __init__(self):
        self.started = False
        self.stopped = False
        self.pod_token = "mock-pod"

    def start(self, spec: dict) -> str:
        self.started = True
        self.stopped = False
        return self.pod_token

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        # Mock does not re-enter the pipeline; it records the command.
        return {"ok": True, "command": command, "cwd": str(cwd), "timeout": timeout}

    def pull(self, pod: str, dest: Path) -> None:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "mock-result.json").write_text(
            json.dumps({"backend": "mock", "pulled": True}, indent=2) + "\n",
            encoding="utf-8",
        )

    def stop(self, pod: str) -> None:
        self.stopped = True


class LocalBackend(MockBackend):
    name = "local"

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        import subprocess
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

    def __init__(self):
        self.key = os.environ.get("RUNPOD_API_KEY") or ""
        if not self.key:
            raise RunpodError("RUNPOD_API_KEY is not set. Credentials come only from the environment.")

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            RUNPOD_REST + path,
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

    def start(self, spec: dict) -> str:
        payload = {
            "name": spec.get("name") or "rooster-island-job",
            "imageName": spec.get("image") or "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04",
            "gpuTypeIds": [spec.get("gpu") or "NVIDIA RTX A4000"],
            "cloudType": spec.get("cloud") or "COMMUNITY",
        }
        result = self._request("POST", "/pods", payload)
        pod_id = result.get("id") or result.get("podId")
        if not pod_id:
            raise RunpodError("Runpod start returned no pod id")
        return str(pod_id)

    def run(self, pod: str, command: list[str], cwd: Path, timeout: float) -> dict:
        # A full remote exec channel is environment-specific. Record the intent
        # and fail closed rather than inventing a successful GPU run.
        return {
            "ok": False,
            "reason": (
                "Remote command execution is wired as a hook. This build does "
                "not open a live pod session. Use --backend mock or local."
            ),
            "command": command,
            "timeout": timeout,
        }

    def pull(self, pod: str, dest: Path) -> None:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "runpod-pull.json").write_text(
            json.dumps({"pulled": False, "reason": "no live session"}, indent=2) + "\n",
            encoding="utf-8",
        )

    def stop(self, pod: str) -> None:
        try:
            self._request("POST", f"/pods/{pod}/stop")
        except Exception:
            # Last resort: terminate. Still never write the id into git.
            try:
                self._request("DELETE", f"/pods/{pod}")
            except Exception:
                pass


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
    max_usd: float = 2.0,
    usd_per_hour: float = 0.4,
    fail_after_start: bool = False,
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
        "credentials": "environment only (RUNPOD_API_KEY); value never logged",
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

    if job in LAYOUT_JOBS and backend_name == "runpod":
        require_audit_for_gpu_layout()

    if job in VIDEO_HOOK_JOBS and backend_name == "runpod":
        plan["status"] = "refused"
        plan["reason"] = "Wan/ComfyUI hook is interface only; no model deployment"
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        raise RunpodError(plan["reason"])

    backend = get_backend(backend_name)
    pod = None
    result = {"ok": False}
    try:
        spec = {
            "name": f"ri-{production.name}-{job}",
            "max_minutes": max_minutes,
        }
        pod = backend.start(spec)
        # Keep the live id only in this process and the gitignored log.
        plan["started"] = True
        if fail_after_start:
            raise RuntimeError("forced failure for stop-on-error test")
        timeout = max(1.0, float(max_minutes) * 60.0)
        result = backend.run(pod, command, ANIMATOR_DIR, timeout)
        pull_dir = log_dir / "results"
        backend.pull(pod, pull_dir)
        plan["result_ok"] = bool(result.get("ok"))
        plan["status"] = "done" if result.get("ok") else "failed"
        if not result.get("ok"):
            plan["reason"] = result.get("reason") or result.get("stderr") or "job failed"
    except Exception as exc:
        plan["status"] = "failed"
        plan["reason"] = _redact(str(exc))
        plan["traceback"] = _redact(traceback.format_exc())
        raise
    finally:
        if pod is not None:
            try:
                backend.stop(pod)
                plan["stopped"] = True
            except Exception as stop_exc:
                plan["stopped"] = False
                plan["stop_error"] = _redact(str(stop_exc))
        # Never persist a real pod id.
        plan.pop("pod_id", None)
        log_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        # mock/local expose stop flag for tests via the backend object
        plan["_backend_stopped"] = bool(getattr(backend, "stopped", False))
    if plan.get("status") == "failed":
        raise RunpodError(plan.get("reason") or "run failed")
    return plan
