"""Local stand-ins for the Runpod transports. Does not start a real pod."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PIPELINE))

from ri_pipeline.paths import PRODUCTIONS_DIR  # noqa: E402
from ri_pipeline.pod_agent import Handler  # noqa: E402
from ri_pipeline.runpod import HttpTransport, RunpodBackend, RunpodError  # noqa: E402
import ri_pipeline.pod_agent as agent  # noqa: E402


def _work(name: str) -> Path:
    path = PRODUCTIONS_DIR / name
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


class HttpStandinTests(unittest.TestCase):
    def test_https_agent_upload_run_download_requires_token(self):
        work = _work("_test_http_standin")
        agent.ROOT = work / "remote"
        agent.TOKEN = "per-run-token"
        agent.ROOT.mkdir(parents=True)
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        try:
            bad = HttpTransport(f"http://127.0.0.1:{port}", "wrong-token")
            with self.assertRaises(RunpodError):
                bad.wait_ready(timeout=2)
            transport = HttpTransport(f"http://127.0.0.1:{port}", "per-run-token")
            transport.wait_ready(timeout=5)
            payload = work / "hello.txt"
            payload.write_text("rooster-island-standin\n", encoding="utf-8")
            transport.upload(payload, "/workspace/ri/hello.txt")
            result = transport.run("cat hello.txt", timeout=10)
            self.assertTrue(result["ok"], result)
            self.assertIn("rooster-island-standin", result["stdout"])
            pulled = work / "pulled.txt"
            transport.download("/workspace/ri/hello.txt", pulled)
            self.assertEqual(pulled.read_text(encoding="utf-8"), "rooster-island-standin\n")
        finally:
            server.shutdown()
            shutil.rmtree(work, ignore_errors=True)

    def test_preflight_requires_api_key_and_does_not_create(self):
        backend = RunpodBackend(api_request=lambda *a, **k: {}, key_dir=_work("_test_preflight_key"))
        backend.key = ""
        # Injected api_request skips live calls, but a missing key still fails
        # when there is no test double. Here the double is present, so keygen runs.
        backend.preflight({"max_usd": 1.0})
        self.assertTrue(backend.ssh_key and backend.ssh_key.exists())
        self.assertTrue(backend.run_token)
        self.assertIsNone(backend.created_pod_id)
        shutil.rmtree(PRODUCTIONS_DIR / "_test_preflight_key", ignore_errors=True)

    def test_live_preflight_without_key_fails_before_create(self):
        backend = RunpodBackend(key_dir=_work("_test_preflight_nokey"))
        backend.key = ""
        with self.assertRaises(RunpodError):
            backend.preflight({"max_usd": 1.0})
        self.assertIsNone(backend.created_pod_id)
        shutil.rmtree(PRODUCTIONS_DIR / "_test_preflight_nokey", ignore_errors=True)

    def test_teardown_failure_is_loud(self):
        def boom(method, path, body=None):
            if method == "DELETE" or (method == "POST" and str(path).endswith("/action")):
                raise RunpodError("simulated terminate failure")
            if method == "GET":
                return {"status": "RUNNING"}
            return {}

        backend = RunpodBackend(api_request=boom)
        backend.created_pod_id = "pod-created-by-this-run"
        with self.assertRaises(RunpodError) as ctx:
            backend.stop("pod-created-by-this-run")
        self.assertIn("TEARDOWN FAILED", str(ctx.exception))

    def test_refuses_to_terminate_a_pod_it_did_not_create(self):
        backend = RunpodBackend(api_request=lambda *a, **k: {})
        backend.created_pod_id = "ours"
        with self.assertRaises(RunpodError) as ctx:
            backend.stop("someone-elses-pod")
        self.assertIn("did not create", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
