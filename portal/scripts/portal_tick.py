#!/usr/bin/env python3
"""Rooster Island portal tick — the 15-minute mechanism.

Run by .github/workflows/portal.yml every 15 minutes (and by hand any
time: `python3 portal/scripts/portal_tick.py`). Standard library only.

Data files (subs.yaml, jobs/*.yaml, ledger.yaml) are written in the
JSON subset of YAML, so this script parses them with `json` — no
dependencies, nothing to install.

What a tick does:
  1. Runs the dump-audit transitions (the weigh station's second
     scale). A job its lane reported DONE moves to AUDIT — a DONE is
     not weighed until the dump agent passes it. The dump agent (lane
     DUMP-AUDIT) writes its verdict into the job's `audit` field:
       - PASS: the job returns to DONE with audit == "PASS" — weighed
         in. Only DONE + audit PASS jobs unlock their dependents. If
         the job is a repair job, its original job is released back
         to READY at the same moment.
       - DROP (with `drop_reason`): the job bounces back to READY
         with `redo` set — a REDO jumps the queue and takes its
         lane's slot ahead of ordinary READY jobs. The drop is
         logged here; the dropped files themselves are moved to the
         producing lane's quarantine/ by the dump agent and recorded
         in DROPS.md.
     One mechanical audit rule runs in this pass: a DONE from a
     program lane (or the REPAIR lane) whose report lacks a passing
     production-stress line ("STRESS-TEST: PASS ...", PROTOCOLS.md)
     is dropped immediately with that reason. A dump-agent PASS
     already written on the job outranks the rule and is never
     overridden by it.
  2. Dispatches the repair agent. Any job that enters BLOCKED — or a
     program-lane job whose report names a failed check
     ("FAILED CHECK: <name>") — gets a repair job on the REPAIR lane
     with a generated brief at portal/packets/REPAIR-<job-id>.md.
     One dispatch per block event: while a repair for that event is
     still open, no duplicate is created; a job that blocks again
     after its repair closed gets a fresh dispatch (round suffix).
     The REPAIR lane itself never dispatches (the repair agent is
     the end of the line; its blocks surface on the board).
  3. Recomputes the credit ledger: a pool's `spent` is the summed
     credit_cost x starts over the pool's jobs (every START the tick
     issues increments the job's `starts`). A DROP therefore refunds
     nothing — the generation spend stays on the books — and a REDO
     spends again when it STARTs. ARCHIVED jobs count 0; the desk
     archives yesterday's DONE jobs and resets `starts` on a new
     credit day so pools open fresh.
  4. Promotes QUEUED -> READY when every depends_on job is DONE with
     audit == "PASS" (weighed in — a bare DONE still at the dump
     unlocks nothing).
  5. Promotes READY -> START when the job's slot is free — one active
     job per lane, or per pool for pooled lanes (FLOW's pool-a/b/c are
     separate daily quotas) — REDO jobs first, and, for pooled jobs,
     only when the pool's remaining budget covers the credit_cost.
  6. Rewrites REMINDERS.md (the board every sub reads).
  7. Appends to TICK-LOG.md ONLY when a state change happened
     (audit transition, repair dispatch/release, promotion, unlock,
     budget flag, newly BLOCKED job).

Idempotent: a tick with nothing to change writes nothing.
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PORTAL = Path(__file__).resolve().parent.parent

# The system docs a repair brief points the repair agent at — its
# training set is our own code and protocol docs (REPAIR-AGENT.md).
SYSTEM_DOCS = [
    "portal/REPAIR-AGENT.md",
    "portal/PROTOCOLS.md",
    "GROK-PROTOCOL.md",
    "QC-PROTOCOL.md",
    "animator-program/ANIMATION-MASTER.md",
    "animator-program/PRODUCTION-SYSTEM.md",
    "animator-program/keyframe-engine/FINISH-MAP.md",
    "animator-program/keyframe-engine/SEAM-MAP.md",
    "animator-program/PAPER-DOLL-RULE.md",
    "still-maker/STILL-MAKER-DESIGN.md",
    "voice-cloner/CLONER-PROTOCOL.md",
    "music-regen/MUSIC-REGEN-SURVEY.md",
    "screenplay-program/SCREENPLAY-PROGRAM-DESIGN.md",
]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def write_if_changed(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


# The stress-test line every update ships in its job report
# (PROTOCOLS.md): "STRESS-TEST: PASS <what was loaded> <key numbers>".
STRESS_RE = re.compile(r"STRESS-TEST:\s+PASS\s+\S")
STRESS_DROP_REASON = "no passing stress integration test in report"


def slugify(name):
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").upper()


def failed_check_name(report):
    """A program lane names a failed check in its report as
    'FAILED CHECK: <name> — <detail>'. Return <name>, or None."""
    if not report or "FAILED CHECK:" not in report:
        return None
    tail = report.split("FAILED CHECK:", 1)[1]
    for sep in ("—", " - ", ".", "\n"):
        tail = tail.split(sep)[0]
    return tail.strip() or None


def build_reminders(subs, jobs_by_lane, ledger):
    lines = [
        "# REMINDERS — the portal board",
        "",
        "Generated by portal/scripts/portal_tick.py — do not edit by hand.",
        "Full digest: PROTOCOLS.md. In brief: report STARTED / DONE /",
        "BLOCKED in your lane's jobs file, no idle points; REDO jumps the",
        "queue; DONE is not weighed until the dump audit passes it — a",
        "DROP is a REDO, not a discussion; a BLOCKED report dispatches",
        "the repair agent; anchor every image on approved art;",
        "EMPTY-PLATE rule; no stills past the sync draft; text is",
        "Luckiest Guy overlay only.",
        "",
    ]
    for lane in subs["lanes"]:
        lid = lane["id"]
        lines.append(f"## {lid}")
        if lane.get("file") is None:
            if lane["kind"] == "closed":
                lines.append("- CLOSED (Ryan, 2026-12-30). Do not assign.")
            else:
                lines.append(f"- {lane.get('note', '')}")
            lines.append("")
            continue
        jobs = jobs_by_lane[lid]["jobs"]
        active = [j for j in jobs if j["status"] in ("START", "STARTED")]
        if active:
            for j in active:
                line = (f"- ▶ {j['status']}: {j['id']} — {j['title']} "
                        f"— packet: {j['packet']}")
                if j.get("report"):
                    line += f" — report: {j['report']}"
                lines.append(line)
        else:
            lines.append("- START now: none")
        for pool in lane.get("pools", []):
            p = ledger["pools"][pool]
            lines.append(f"- Allotment {pool}: {p['remaining']} remaining "
                         f"of {p['daily_budget']} today")
        for j in jobs:
            if j["status"] == "BLOCKED":
                lines.append(f"- ⛔ BLOCKED: {j['id']} — {j.get('report', '')}")
            elif j["status"] == "AUDIT":
                lines.append(f"- ⚖ At the dump (audit): {j['id']} "
                             f"— {j['title']}")
            elif j["status"] == "READY" and j.get("redo"):
                line = (f"- ↩ REDO (jumps the queue): {j['id']} "
                        f"— {j['title']}")
                if j.get("report"):
                    line += f" — {j['report']}"
                lines.append(line)
            elif j["status"] == "READY":
                lines.append(f"- Ready (slot/budget opens next): {j['id']} "
                             f"— {j['title']}")
            elif j["status"] == "QUEUED":
                deps = j.get("depends_on", [])
                if deps:
                    lines.append(f"- Waiting: {j['id']} — depends on "
                                 f"{', '.join(deps)}")
                else:
                    lines.append(f"- Queued: {j['id']} — {j['title']}")
        done = [j["id"] for j in jobs
                if j["status"] == "DONE" and j.get("audit") == "PASS"]
        if done:
            lines.append(f"- Done (audit PASS): {', '.join(done)}")
        for j in jobs:
            if j.get("verdict"):
                line = f"- Closing verdict: {j['id']} — {j['verdict']}"
                if j["verdict"] == "FAIL" and j.get("report"):
                    line += f" — {j['report']}"
                lines.append(line)
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def main():
    subs = load_json(PORTAL / "subs.yaml")
    ledger = load_json(PORTAL / "ledger.yaml")
    flagged = set(ledger.get("flagged", []))
    changes = []
    lane_by_id = {lane["id"]: lane for lane in subs["lanes"]}
    program_lanes = {lane["id"] for lane in subs["lanes"]
                     if lane.get("kind") == "program"}
    # Lanes whose work is code/protocol updates: their DONE reports
    # must carry a passing production-stress integration test line,
    # or the dump audit drops the load mechanically (see PROTOCOLS.md;
    # the dump agent's own PASS, written first, outranks this rule).
    stress_lanes = program_lanes | {"REPAIR"}

    # Load every lane queue; index all jobs by id.
    jobs_by_lane = {}
    all_jobs = {}
    for lane in subs["lanes"]:
        if lane.get("file") is None:
            continue
        path = PORTAL / "jobs" / f"{lane['file']}.yaml"
        data = load_json(path)
        jobs_by_lane[lane["id"]] = {"path": path, "data": data,
                                    "jobs": data["jobs"], "dirty": False}
        for job in data["jobs"]:
            job["_lane"] = lane["id"]
            all_jobs[job["id"]] = job

    def spent(pool):
        # Every START ever issued for a job (REDO restarts included)
        # burned its credit_cost; the spend stays on the books until
        # the desk archives the job on a new credit day. A DROP
        # therefore refunds nothing, and a REDO spends again at START.
        return sum(j.get("credit_cost", 0) * j.get("starts", 0)
                   for j in all_jobs.values()
                   if j.get("pool") == pool and j["status"] != "ARCHIVED")

    def mark_dirty(job):
        jobs_by_lane[job["_lane"]]["dirty"] = True

    def process_drop(job):
        reason = job.get("drop_reason") or "(no reason given)"
        job["status"] = "READY"
        job["redo"] = True
        job["report"] = f"REDO — audit DROP: {reason}"
        # The verdict is consumed: clear it so the job's next DONE
        # gets a fresh audit round. The record lives in TICK-LOG.md
        # and in the dump agent's DROPS.md entry.
        job["audit"] = None
        job["drop_reason"] = None
        mark_dirty(job)
        changes.append(f"DROP {job['id']}: {reason} — files "
                       f"quarantined, REDO queued")

    def release_repair(job):
        """A weighed-in repair sends its original job back over the
        scale: if that job is still BLOCKED, return it to READY.
        Runs exactly once per repair — the linkage is consumed."""
        target_id = job.get("repairs")
        if not target_id:
            return
        job["repairs"] = None
        mark_dirty(job)
        target = all_jobs.get(target_id)
        if target is not None and target["status"] == "BLOCKED":
            target["status"] = "READY"
            mark_dirty(target)
            changes.append(f"REPAIRED {target_id}: returned to READY "
                           f"by {job['id']}")

    # Dump-audit transitions. A lane-reported DONE enters AUDIT; the
    # dump agent's verdict (written into `audit` between ticks, or
    # already present on a fresh DONE) is applied here.
    for job in all_jobs.values():
        status, verdict = job["status"], job.get("audit")
        if status == "DONE":
            if verdict == "DROP":
                process_drop(job)
            elif verdict is None:
                if (job["_lane"] in stress_lanes
                        and not STRESS_RE.search(job.get("report") or "")):
                    # The one mechanical audit rule: an update from a
                    # program lane (or the repair lane) with no passing
                    # stress-test line in its report is dropped on the
                    # spot. A dump-agent PASS already on the job never
                    # reaches this branch — the agent's judgment
                    # outranks the string match.
                    job["audit"] = "DROP"
                    job["drop_reason"] = STRESS_DROP_REASON
                    process_drop(job)
                else:
                    job["status"] = "AUDIT"
                    mark_dirty(job)
                    changes.append(f"TO AUDIT {job['id']}")
            else:  # verdict == "PASS": already weighed in.
                release_repair(job)
        elif status == "AUDIT":
            if verdict == "PASS":
                job["status"] = "DONE"
                mark_dirty(job)
                changes.append(f"PASS {job['id']}: weighed in — "
                               f"DONE stands")
                release_repair(job)
            elif verdict == "DROP":
                process_drop(job)

    # Newly BLOCKED jobs get logged once.
    for job in all_jobs.values():
        key = f"blocked:{job['id']}"
        if job["status"] == "BLOCKED" and key not in flagged:
            flagged.add(key)
            changes.append(f"BLOCKED {job['id']} ({job['_lane']}): "
                           f"{job.get('report', '')}")

    # Repair dispatch. A block event = a job in BLOCKED, or a
    # program-lane job whose report names a failed check. One open
    # repair per event; a re-block after the repair closed earns a
    # fresh dispatch with a round suffix.
    if "REPAIR" in jobs_by_lane:
        repair_entry = jobs_by_lane["REPAIR"]
        repair_jobs = repair_entry["jobs"]

        def dispatch(target, block_key, base_id, trigger):
            prior = [rj for rj in repair_jobs
                     if rj.get("block_key") == block_key]
            if any(rj["status"] not in ("DONE", "ARCHIVED")
                   for rj in prior):
                return  # an open repair already covers this event
            round_no = len(prior) + 1
            rid = base_id if round_no == 1 else f"{base_id}-R{round_no}"
            packet_rel = f"portal/packets/{rid}.md"
            docs = list(SYSTEM_DOCS)
            lane_doc = lane_by_id[target["_lane"]].get("protocol_doc")
            if lane_doc and lane_doc not in docs:
                docs.append(lane_doc)
            reason = (target.get("drop_reason")
                      or target.get("report") or "(none given)")
            packet = "\n".join([
                f"# Repair brief — {target['id']}",
                "",
                "Dispatched by the portal tick. The repair agent's",
                "charter is `portal/REPAIR-AGENT.md` — read it first.",
                "",
                f"- **Blocked job:** {target['id']} — {target['title']}",
                f"- **Lane:** {target['_lane']}",
                f"- **Trigger:** {trigger}",
                f"- **Its report:** {target.get('report') or '(none)'}",
                f"- **Drop/block reason:** {reason}",
                "",
                "## System docs to work from",
                "",
                *[f"- `{doc}`" for doc in docs],
                "",
                "## The job",
                "",
                "Remedy the block at its root in the program or the",
                "protocol — a fix in the program, not a workaround.",
                f"When the fix is in, report DONE on repair job {rid};",
                "once the dump audit passes it, the tick returns",
                f"{target['id']} to READY. Report what was wrong and",
                "what changed.",
                "",
            ])
            (PORTAL / "packets" / f"{rid}.md").write_text(
                packet, encoding="utf-8")
            job = {
                "id": rid,
                "title": (f"Repair: {target['title']} "
                          f"({target['_lane']})"),
                "status": "READY",
                "depends_on": [],
                "credit_cost": 0,
                "pool": None,
                "packet": packet_rel,
                "report": "",
                "audit": None,
                "drop_reason": None,
                "redo": False,
                "starts": 0,
                "verdict": None,
                "repairs": target["id"],
                "block_key": block_key,
                "_lane": "REPAIR",
            }
            repair_jobs.append(job)
            all_jobs[rid] = job
            repair_entry["dirty"] = True
            changes.append(f"REPAIR DISPATCHED for {target['id']}")

        events = []
        for job in list(all_jobs.values()):
            if job["_lane"] == "REPAIR" or job.get("repairs"):
                continue  # the repair lane never dispatches for itself
            if job["status"] == "BLOCKED":
                events.append((job, job["id"], f"REPAIR-{job['id']}",
                               "job reported BLOCKED"))
            elif job["_lane"] in program_lanes:
                name = failed_check_name(job.get("report", ""))
                if name:
                    events.append((job, f"{job['id']}:{slugify(name)}",
                                   f"REPAIR-{job['id']}-{slugify(name)}",
                                   f"report names a failed check: {name}"))
        for target, block_key, base_id, trigger in events:
            dispatch(target, block_key, base_id, trigger)

    def weighed_in(job_id):
        dep = all_jobs[job_id]
        return dep["status"] == "DONE" and dep.get("audit") == "PASS"

    # Promotion passes — repeat so unlocks cascade within one tick.
    for _ in range(4):
        moved = False
        for job in all_jobs.values():
            if job["status"] == "QUEUED" and all(
                    weighed_in(d) for d in job.get("depends_on", [])):
                job["status"] = "READY"
                mark_dirty(job)
                moved = True
                deps = job.get("depends_on", [])
                why = (f"dependencies weighed in (DONE + audit PASS): "
                       f"{', '.join(deps)}" if deps
                       else "no dependencies")
                changes.append(f"UNLOCK {job['id']}: QUEUED → READY ({why})")
        active_slots = set()
        for job in all_jobs.values():
            if job["status"] in ("START", "STARTED"):
                active_slots.add(job.get("pool") or job["_lane"])
        for lane in subs["lanes"]:
            if lane.get("file") is None:
                continue
            lane_jobs = jobs_by_lane[lane["id"]]["jobs"]
            # REDO jumps the queue: redo jobs are considered for the
            # slot ahead of ordinary READY jobs (file order otherwise).
            order = sorted(range(len(lane_jobs)),
                           key=lambda i: (not lane_jobs[i].get("redo"), i))
            for idx in order:
                job = lane_jobs[idx]
                if job["status"] != "READY":
                    continue
                slot = job.get("pool") or lane["id"]
                if slot in active_slots:
                    continue
                pool = job.get("pool")
                cost = job.get("credit_cost", 0)
                if pool:
                    remaining = (ledger["pools"][pool]["daily_budget"]
                                 - spent(pool))
                    if remaining < cost:
                        key = f"budget:{job['id']}"
                        if key not in flagged:
                            flagged.add(key)
                            changes.append(
                                f"BUDGET FLAG {job['id']}: needs {cost}, "
                                f"{pool} has {remaining} remaining — "
                                f"held at READY")
                        continue
                was_redo = bool(job.get("redo"))
                job["status"] = "START"
                job["redo"] = False
                job["starts"] = job.get("starts", 0) + 1
                mark_dirty(job)
                active_slots.add(slot)
                moved = True
                tag = " (REDO)" if was_redo else ""
                if pool:
                    left = ledger["pools"][pool]["daily_budget"] - spent(pool)
                    changes.append(
                        f"START {job['id']}{tag}: READY → START (lane "
                        f"{lane['id']}, {pool}, {cost} credits deducted; "
                        f"{left} left in {pool})")
                else:
                    changes.append(
                        f"START {job['id']}{tag}: READY → START "
                        f"(lane {lane['id']})")
        if not moved:
            break

    # Recompute the ledger from final job states.
    new_ledger = json.loads(json.dumps(ledger))
    for name, pool in new_ledger["pools"].items():
        pool["spent"] = spent(name)
        pool["remaining"] = pool["daily_budget"] - pool["spent"]
    new_ledger["flagged"] = sorted(flagged)

    # Write only what changed.
    wrote = []
    for lane_id, entry in jobs_by_lane.items():
        if entry["dirty"]:
            for job in entry["jobs"]:
                job.pop("_lane", None)
            if write_if_changed(entry["path"], dump_json(entry["data"])):
                wrote.append(str(entry["path"].relative_to(PORTAL)))
    if new_ledger != ledger:
        if write_if_changed(PORTAL / "ledger.yaml", dump_json(new_ledger)):
            wrote.append("ledger.yaml")
    reminders = build_reminders(subs, jobs_by_lane, new_ledger)
    if write_if_changed(PORTAL / "REMINDERS.md", reminders):
        wrote.append("REMINDERS.md")
    if changes:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        log_path = PORTAL / "TICK-LOG.md"
        with log_path.open("a", encoding="utf-8") as fh:
            for change in changes:
                fh.write(f"- {stamp} — {change}\n")
        wrote.append("TICK-LOG.md (appended)")

    if changes:
        for change in changes:
            print(f"tick: {change}")
        print(f"tick: wrote {', '.join(wrote) if wrote else 'nothing'}")
    else:
        print("tick: no changes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
