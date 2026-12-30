#!/usr/bin/env python3
"""Production-stress fixture generator for the portal.

Builds a scratch portal tree loaded with a full production board —
every lane populated, 60+ jobs with mixed statuses, dependency
chains, and credit pools, plus the planted cases the integration
runner asserts on:

  - a BLOCKED program job and a BLOCKED content job (repair
    dispatch, exactly once each),
  - a DONE job awaiting audit with a dependent locked behind it,
  - a program DONE with no stress-test line (the audit rule must
    drop it) and one with the line (must reach AUDIT),
  - a fully controlled fourth Flow pool (pool-d) whose ledger
    numbers are known to the cent,
  - recorded-style GitHub API fixtures for the repair scout,
    computed relative to build time so the window is always live.

Usage: stress_fixture.py TARGET_DIR API_DIR MANIFEST_PATH
The manifest (JSON) records what was planted and what the runner
should expect. Deterministic: same tree in, same board out.
"""

import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent


def job(jid, title, status, **kw):
    base = {"id": jid, "title": title, "status": status,
            "depends_on": [], "credit_cost": 0, "pool": None,
            "packet": "portal/packets/FLOW-TT-01.md", "report": "",
            "audit": None, "drop_reason": None, "redo": False,
            "starts": 0, "verdict": None}
    base.update(kw)
    return base


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, data):
    Path(p).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def build(target: Path, api_dir: Path, manifest_path: Path):
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(SRC, target, ignore=shutil.ignore_patterns(
        "__pycache__", "run_integration.py", "stress_fixture.py"))
    api_dir.mkdir(parents=True, exist_ok=True)

    subs = load(target / "subs.yaml")
    ledger = load(target / "ledger.yaml")

    # A fourth, fully controlled Flow pool (fixture-only).
    for lane in subs["lanes"]:
        if lane["id"] == "FLOW":
            lane["pools"].append("pool-d")
    ledger["pools"]["pool-d"] = {
        "daily_budget": 100, "spent": 0, "remaining": 100,
        "reset": "Fixture pool — fully controlled by stress_fixture.py."}
    save(target / "subs.yaml", subs)
    save(target / "ledger.yaml", ledger)

    lanes = {}
    for lane in subs["lanes"]:
        if lane.get("file"):
            lanes[lane["id"]] = load(target / "jobs" / f"{lane['file']}.yaml")

    def plant(lane_id, j):
        lanes[lane_id]["jobs"].insert(0, j)

    def amend(lane_id, jid, **kw):
        for j in lanes[lane_id]["jobs"]:
            if j["id"] == jid:
                j.update(kw)

    # --- Controlled plants -------------------------------------------------
    plant("FLOW", job("FA-CTRL-STARTED", "pool-a control (active)", "STARTED",
                      pool="pool-a", credit_cost=50, starts=1))
    plant("FLOW", job("FA-CTRL-QUEUED", "pool-a control (budget-held)", "QUEUED",
                      pool="pool-a", credit_cost=50))
    plant("FLOW", job("FB-CTRL-QUEUED", "pool-b control (starts)", "QUEUED",
                      pool="pool-b", credit_cost=20))
    plant("FLOW", job("FD-CTRL-QUEUED", "pool-d control (slot-held)", "QUEUED",
                      pool="pool-d", credit_cost=40))
    plant("FLOW", job("FD-CTRL-DONE", "pool-d control (to audit)", "DONE",
                      pool="pool-d", credit_cost=10, starts=1,
                      report="rendered"))
    plant("FLOW", job("FD-CTRL-STARTED", "pool-d control (redone, active)",
                      "STARTED", pool="pool-d", credit_cost=30, starts=2))
    plant("POST-MAKER", job("PM-CTRL-DEP", "dependent locked behind audit",
                            "QUEUED", depends_on=["PM-CTRL-DONE"]))
    plant("POST-MAKER", job("PM-CTRL-DONE", "done, awaiting audit", "DONE",
                            report="short rendered, ready to post"))
    plant("GROK", job("GROK-CTRL-BLOCKED", "blocked content job", "BLOCKED",
                      report="clip render hung at 40 min, past class norm "
                             "— BLOCKED"))
    # Seed-job plants: the program board's three audit cases.
    amend("ANIMATOR", "ANIMATOR-CHECKS-01", status="BLOCKED",
          report="rig loader failed on 3 packages: viewBox missing — BLOCKED")
    amend("STILL-MAKER", "STILL-MAKER-CHECKS-01", status="DONE",
          report="checks ran; two anchors look soft")  # no stress line
    amend("VOICE-CLONER", "VOICE-CLONER-CHECKS-01", status="DONE",
          report="STRESS-TEST: PASS cloner protocol checks — consent, "
                 "transcription, clone smoke all green")

    # --- Fillers: a full board of mixed work -------------------------------
    filler_statuses = [
        ("QUEUED", {}),
        ("READY", {}),
        ("START", {"starts": 1}),
        ("STARTED", {"starts": 1}),
        ("DONE", {"audit": "PASS", "starts": 1,
                  "report": "STRESS-TEST: PASS filler load, checks green"}),
        ("AUDIT", {"starts": 1}),
        ("QUEUED", {}),
        ("READY", {}),
    ]
    filler_counts = {"GROK": 5, "GEMINI": 6, "POST-MAKER": 5,
                     "ANIMATOR": 5, "STILL-MAKER": 4, "VOICE-CLONER": 4,
                     "MUSIC-REGEN": 5, "SCREENPLAY-PROG": 5, "FLOW": 3}
    for lane_id, count in filler_counts.items():
        for i in range(count):
            status, kw = filler_statuses[i % len(filler_statuses)]
            if lane_id == "FLOW":
                # Flow fillers stay un-started so the pool arithmetic
                # on a/b/c stays readable; pool-d carries the exact
                # numbers.
                status, kw = ("QUEUED", "READY", "QUEUED")[i % 3], {}
            j = job(f"{lane_id}-FILL-{i + 1:02d}",
                    f"{lane_id} production filler {i + 1}", status, **kw)
            if lane_id == "FLOW":
                j["pool"] = ("pool-a", "pool-b", "pool-c")[i % 3]
                j["credit_cost"] = (50, 20, 10)[i % 3]
            lanes[lane_id]["jobs"].append(j)

    total = 0
    for lane_id, data in lanes.items():
        save(target / "jobs" / f"{dict((l['id'], l) for l in subs['lanes'])[lane_id]['file']}.yaml", data)
        total += len(data["jobs"])

    # --- Recorded-style GitHub API fixtures for the scout ------------------
    now = datetime.now(timezone.utc)

    def iso(days_ago):
        return (now - timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def rel(repo, tag, days_ago):
        return {"tag_name": tag, "name": tag, "published_at": iso(days_ago),
                "html_url": f"https://github.com/{repo}/releases/tag/{tag}",
                "prerelease": False, "draft": False}

    api = {
        "python-pillow__Pillow": {"releases": [
            rel("python-pillow/Pillow", "13.0.1", 1),
            rel("python-pillow/Pillow", "13.0.0", 40)], "tags": []},
        "comfyanonymous__ComfyUI": {"releases": [
            rel("comfyanonymous/ComfyUI", "v0.50.0", 2)], "tags": []},
        "godotengine__godot": {"releases": [
            rel("godotengine/godot", "4.6-stable", 1)], "tags": []},
        "resemble-ai__chatterbox": {"releases": [
            rel("resemble-ai/chatterbox", "v0.1.7", 30)], "tags": []},
        "FFmpeg__FFmpeg": {"releases": [], "tags": [
            {"name": "n7.1.1"}, {"name": "n7.1"}, {"name": "n6.1.1"}]},
        "openai__whisper": {"releases": [], "tags": [{"name": "v20240930"}]},
        "numpy__numpy": {"releases": [
            rel("numpy/numpy", "v2.4.0", 3)], "tags": []},
        "visioncortex__vtracer": {"releases": [
            rel("visioncortex/vtracer", "0.6.0", 5)], "tags": []},
        "python__cpython": {"releases": [
            rel("python/cpython", "v3.13.1", 20)], "tags": []},
        "runpod__containers": {"releases": [], "tags": []},
    }
    for name, payload in api.items():
        (api_dir / f"{name}.json").write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    manifest = {
        "total_jobs": total,
        "blocked_jobs": ["ANIMATOR-CHECKS-01", "GROK-CTRL-BLOCKED"],
        "awaiting_id": "PM-CTRL-DONE",
        "dependent_id": "PM-CTRL-DEP",
        "stress_drop_id": "STILL-MAKER-CHECKS-01",
        "stress_pass_id": "VOICE-CLONER-CHECKS-01",
        "pool_d": {"spent": 70, "remaining": 30},
        "expected_flag_tools": ["Pillow", "ComfyUI", "Godot", "NumPy",
                                "VTracer", "FFmpeg", "openai-whisper",
                                "Python"],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n",
                             encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = build(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    print(f"fixture built: {m['total_jobs']} jobs")
