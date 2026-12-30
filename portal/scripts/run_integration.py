#!/usr/bin/env python3
"""Production-stress integration test for the portal.

Builds the stress fixture (portal/scripts/stress_fixture.py — a
full production board: every lane populated, 60+ jobs, mixed
statuses, dependency chains, four credit pools, blocked jobs,
loads awaiting audit), then runs the real tick and the real
repair scout (offline, recorded-style API fixtures) against it
and asserts the invariants end to end:

  - promotions and unlocks behave (dependents stay locked until
    their dependency is DONE **and** audit PASS),
  - ledger arithmetic is exact (pool-d to the credit; every pool
    cross-checked against an independent recomputation),
  - repair dispatch fires exactly once per block event — no
    duplicates across ticks,
  - the audit stress rule drops an un-tested program DONE and
    passes a tested one through to AUDIT,
  - the scout regenerates the bank and flags what the fixtures
    planted,
  - repeat runs are idempotent (a settled board does not move).

Prints a STRESS-TEST line in the agreed format (PROTOCOLS.md) and
exits 0 on PASS, 1 on FAIL. This is the test every portal/program
update ships in its job report.
"""

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("stress_fixture",
                                              HERE / "stress_fixture.py")
fixture_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture_mod)

FAILURES = []


def check(label, cond, detail=""):
    print(f"  [{'ok' if cond else 'FAIL'}] {label}"
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(label)


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, data):
    Path(p).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run(script, *extra):
    return subprocess.run([sys.executable, str(script), *extra],
                          capture_output=True, text=True)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="portal-stress-"))
    portal = tmp / "portal"
    api = tmp / "api"
    manifest = fixture_mod.build(portal, api, tmp / "manifest.json")
    tick_py = portal / "scripts" / "portal_tick.py"
    scout_py = portal / "scripts" / "scout_refresh.py"

    def jobs(lane_file):
        return load(portal / "jobs" / lane_file)["jobs"]

    def get(lane_file, jid):
        return next(j for j in jobs(lane_file) if j["id"] == jid)

    def set_job(lane_file, jid, **kw):
        data = load(portal / "jobs" / lane_file)
        for j in data["jobs"]:
            if j["id"] == jid:
                j.update(kw)
        save(portal / "jobs" / lane_file, data)

    def snapshot():
        return {str(p.relative_to(portal)):
                hashlib.md5(p.read_bytes()).hexdigest()
                for p in sorted(portal.rglob("*")) if p.is_file()}

    print(f"stress board: {manifest['total_jobs']} jobs planted")
    check("board is production-scale (60+ jobs)",
          manifest["total_jobs"] >= 60, str(manifest["total_jobs"]))

    out1 = run(tick_py).stdout
    repairs = jobs("repair.yaml")
    for blocked in manifest["blocked_jobs"]:
        mine = [j for j in repairs if j.get("repairs") == blocked]
        check(f"repair dispatched exactly once for {blocked}",
              len(mine) == 1, f"found {len(mine)}")
    check("no extra repair jobs", len(repairs) == 2, str(len(repairs)))

    log = (portal / "TICK-LOG.md").read_text(encoding="utf-8")
    drop_id = manifest["stress_drop_id"]
    check("audit stress rule dropped the un-tested program DONE",
          f"DROP {drop_id}: no passing stress integration test in "
          f"report" in log)
    check("tested program DONE reached AUDIT",
          get("voice-cloner.yaml", manifest["stress_pass_id"])["status"]
          == "AUDIT")
    check("dependent locked while dependency awaits audit",
          get("post-maker.yaml", manifest["dependent_id"])["status"]
          == "QUEUED")
    check("awaiting job sits at AUDIT",
          get("post-maker.yaml", manifest["awaiting_id"])["status"]
          == "AUDIT")

    ledger = load(portal / "ledger.yaml")
    pd = ledger["pools"]["pool-d"]
    check("pool-d ledger exact",
          pd["spent"] == manifest["pool_d"]["spent"]
          and pd["remaining"] == manifest["pool_d"]["remaining"],
          f"spent={pd['spent']} remaining={pd['remaining']}")
    subs = load(portal / "subs.yaml")
    all_jobs = []
    for lane in subs["lanes"]:
        if lane.get("file"):
            all_jobs += jobs(f"{lane['file']}.yaml")
    exact = True
    for name, pool in ledger["pools"].items():
        recomputed = sum(j.get("credit_cost", 0) * j.get("starts", 0)
                         for j in all_jobs
                         if j.get("pool") == name
                         and j["status"] != "ARCHIVED")
        if recomputed != pool["spent"]:
            exact = False
    check("ledger arithmetic exact across all pools", exact)

    out2 = run(tick_py).stdout.strip()
    check("second tick idempotent", out2 == "tick: no changes", out2)
    check("still no duplicate repairs",
          len(jobs("repair.yaml")) == 2)

    set_job("post-maker.yaml", manifest["awaiting_id"], audit="PASS")
    run(tick_py)
    dep = get("post-maker.yaml", manifest["dependent_id"])
    check("dependent unlocks after audit PASS",
          dep["status"] in ("READY", "START"), dep["status"])
    check("dependency weighed in (DONE + audit PASS)",
          get("post-maker.yaml", manifest["awaiting_id"])["status"]
          == "DONE")
    snap_before = snapshot()
    out4 = run(tick_py).stdout.strip()
    check("settled board: final tick changes nothing",
          out4 == "tick: no changes" and snapshot() == snap_before,
          out4)

    r = run(scout_py, "--fixtures", str(api))
    check("scout exits 0 offline", r.returncode == 0, r.stderr[:200])
    bank = (portal / "repair-bank" / "BANK.md").read_text(encoding="utf-8")
    flags_section = bank.split("<!-- FLAGS-START -->")[1] \
                        .split("<!-- FLAGS-END -->")[0]
    flagged = [t for t in manifest["expected_flag_tools"]
               if f"**{t}**" in flags_section]
    check("scout flags match the planted fixtures",
          flagged == manifest["expected_flag_tools"],
          f"flagged={flagged}")
    n_flags = flags_section.count("🚩")
    r2 = run(scout_py, "--fixtures", str(api))
    check("scout idempotent", r2.stdout.strip() == "scout: no changes",
          r2.stdout.strip())

    lanes = sum(1 for lane in subs["lanes"] if lane.get("file"))
    if FAILURES:
        print(f"STRESS-TEST: FAIL production board fixture "
              f"{manifest['total_jobs']} jobs — {len(FAILURES)} "
              f"invariant(s) broken: {', '.join(FAILURES)}")
        return 1
    print(f"STRESS-TEST: PASS production board fixture "
          f"{manifest['total_jobs']} jobs / {lanes} lanes / 4 pools — "
          f"ledger exact (pool-d {pd['spent']}/{pd['remaining']}), "
          f"repair dispatches 2/2 no duplicates, dependents locked "
          f"until audit PASS, stress-rule drop enforced, scout flags "
          f"{n_flags}, idempotent reruns clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
