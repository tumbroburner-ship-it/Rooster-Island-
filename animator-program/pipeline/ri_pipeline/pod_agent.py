#!/usr/bin/env python3
"""Pod-side HTTPS agent. Binds 0.0.0.0 and requires a per-run bearer token.

The Runpod HTTP proxy times out at 100 seconds, so long jobs start in the
background and the client polls /status. Every request except a missing
token check needs Authorization: Bearer <RI_RUN_TOKEN>.
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(os.environ.get("RI_ROOT", "/workspace/ri"))
TOKEN = os.environ.get("RI_RUN_TOKEN", "")
PORT = int(os.environ.get("RI_AGENT_PORT", "8080"))
HEARTBEAT = ROOT / "heartbeat"
JOBS: dict[str, dict] = {}
LOCK = threading.Lock()


def _touch() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "heartbeat").write_text(str(time.time()), encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _auth(self) -> bool:
        got = self.headers.get("Authorization", "")
        if not TOKEN or got != f"Bearer {TOKEN}":
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b"unauthorized")
            return False
        _touch()
        return True

    def _json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._auth():
            return
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._json(200, {"ok": True})
            return
        if parsed.path.startswith("/status/"):
            job_id = parsed.path.split("/", 2)[-1]
            with LOCK:
                job = dict(JOBS.get(job_id) or {})
            if not job:
                self._json(404, {"ok": False, "error": "unknown job"})
                return
            self._json(200, job)
            return
        if parsed.path == "/download":
            rel = (parse_qs(parsed.query).get("path") or [""])[0]
            target = (ROOT / rel).resolve()
            if not str(target).startswith(str(ROOT.resolve())) or not target.exists():
                self._json(404, {"ok": False, "error": "missing"})
                return
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self._json(404, {"ok": False})

    def do_PUT(self):
        if not self._auth():
            return
        parsed = urlparse(self.path)
        if parsed.path != "/upload":
            self._json(404, {"ok": False})
            return
        rel = (parse_qs(parsed.query).get("path") or [""])[0]
        target = (ROOT / rel).resolve()
        if not str(target).startswith(str(ROOT.resolve())):
            self._json(400, {"ok": False, "error": "bad path"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(self.rfile.read(length))
        self._json(200, {"ok": True, "bytes": length})

    def do_POST(self):
        if not self._auth():
            return
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            body = {}
        if parsed.path == "/heartbeat":
            self._json(200, {"ok": True})
            return
        if parsed.path != "/run":
            self._json(404, {"ok": False})
            return
        command = body.get("command")
        if not isinstance(command, list) or not command:
            self._json(400, {"ok": False, "error": "command must be a list"})
            return
        requested = body.get("id")
        if isinstance(requested, str) and requested.strip():
            job_id = requested.strip()[:80]
        else:
            job_id = uuid.uuid4().hex
        with LOCK:
            existing = JOBS.get(job_id)
            if existing:
                # Same client id: do not start the command again.
                self._json(200, dict(existing))
                return
            JOBS[job_id] = {"ok": False, "state": "running", "id": job_id}

        def worker():
            proc = subprocess.run(command, cwd=body.get("cwd") or str(ROOT), capture_output=True, text=True)
            with LOCK:
                JOBS[job_id] = {
                    "ok": proc.returncode == 0,
                    "state": "done",
                    "id": job_id,
                    "returncode": proc.returncode,
                    "stdout": proc.stdout[-8000:],
                    "stderr": proc.stderr[-8000:],
                }

        threading.Thread(target=worker, daemon=True).start()
        self._json(202, {"ok": True, "id": job_id, "state": "running"})


def main() -> None:
    if not TOKEN:
        raise SystemExit("RI_RUN_TOKEN is required")
    ROOT.mkdir(parents=True, exist_ok=True)
    _touch()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
