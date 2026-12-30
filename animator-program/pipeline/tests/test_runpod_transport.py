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

    def test_falls_back_when_gpu_has_no_instances(self):
        calls = []

        def api(method, path, body=None):
            calls.append((method, path, body))
            if method == "GET" and str(path).startswith("/catalog/gpus"):
                cloud = "secure" if "SECURE" in str(path) else "community"
                return {
                    "gpus": [
                        {
                            "id": "NVIDIA RTX A4000",
                            "secure": True,
                            "community": True,
                            "availability": "HIGH",
                            "price": {cloud: 0.20},
                        },
                        {
                            "id": "NVIDIA GeForce RTX 4090",
                            "secure": True,
                            "community": True,
                            "availability": "HIGH",
                            "price": {cloud: 0.40},
                        },
                    ]
                }
            if method == "POST" and path == "/pods":
                gpu = ((body or {}).get("gpu") or {}).get("id")
                if gpu == "NVIDIA RTX A4000":
                    raise RunpodError(
                        "Runpod HTTP 400: There are no longer any instances available"
                    )
                return {"id": "pod-fallback"}
            if method == "GET":
                return {"status": "RUNNING"}
            return {}

        class Ready:
            def wait_ready(self, timeout=60):
                return None

        old_gpu = os.environ.pop("RUNPOD_GPU", None)
        old_cloud = os.environ.pop("RUNPOD_CLOUD", None)
        try:
            backend = RunpodBackend(transport=Ready(), api_request=api)
            pod = backend.start({"max_minutes": 30, "max_usd": 1.0, "watchdog_seconds": 300})
        finally:
            if old_gpu is not None:
                os.environ["RUNPOD_GPU"] = old_gpu
            if old_cloud is not None:
                os.environ["RUNPOD_CLOUD"] = old_cloud
        self.assertEqual(pod, "pod-fallback")
        self.assertEqual(backend.chosen_gpu, "NVIDIA GeForce RTX 4090")
        created = [body for method, path, body in calls if method == "POST" and path == "/pods"]
        self.assertGreaterEqual(len(created), 2)
        self.assertEqual(created[0]["gpu"]["id"], "NVIDIA RTX A4000")

    def test_fallback_skips_gpus_over_the_spend_cap(self):
        def api(method, path, body=None):
            if method == "GET" and str(path).startswith("/catalog/gpus"):
                cloud = "secure" if "SECURE" in str(path) else "community"
                return {
                    "gpus": [
                        {
                            "id": "NVIDIA RTX A4000",
                            "secure": True,
                            "community": True,
                            "availability": "NONE",
                            "price": {cloud: 0.20},
                        },
                        {
                            "id": "NVIDIA GeForce RTX 4090",
                            "secure": True,
                            "community": True,
                            "availability": "HIGH",
                            "price": {cloud: 4.00},
                        },
                    ]
                }
            if method == "POST" and path == "/pods":
                raise AssertionError("should not create a pod over the spend cap")
            return {"status": "RUNNING"}

        class Ready:
            def wait_ready(self, timeout=60):
                return None

        backend = RunpodBackend(transport=Ready(), api_request=api)
        with self.assertRaises(RunpodError) as ctx:
            backend.start({"max_minutes": 30, "max_usd": 1.0})
        self.assertIn("spend cap", str(ctx.exception))

    def test_plain_animate_does_not_need_the_audit_gate(self):
        from ri_pipeline.runpod import GPU_INTEGRATION_JOBS

        self.assertNotIn("animate", GPU_INTEGRATION_JOBS)
        self.assertNotIn("pipeline", GPU_INTEGRATION_JOBS)
        self.assertIn("gpu-layout", GPU_INTEGRATION_JOBS)
        self.assertIn("diffusion-layout", GPU_INTEGRATION_JOBS)

    def test_refuses_to_terminate_a_pod_it_did_not_create(self):
        backend = RunpodBackend(api_request=lambda *a, **k: {})
        backend.created_pod_id = "ours"
        with self.assertRaises(RunpodError) as ctx:
            backend.stop("someone-elses-pod")
        self.assertIn("did not create", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
