# Audit 4 — PORTAL STATE (2026-12-30)

Scope: `portal/jobs/*.yaml` + `portal/ledger.yaml` vs
`portal/PROTOCOLS.md` and the tick logic in
`portal/scripts/portal_tick.py`. Read-only; nothing changed.
(Portal lives at repo root: `~/workspace/rooster-island/portal/`.)

## Verdict: PASS — no violations on the board; the board has also never run

Every check the protocols define passes, but vacuously on the audit
gate: **no job has ever been started.** All 13 jobs are QUEUED with
`starts: 0`, no verdicts, no audit entries, an empty DROPS.md and an
empty TICK-LOG. The scale is built and calibrated; nothing has been
weighed on it yet.

## The board (13 jobs, all QUEUED)

| Lane file | Jobs |
|---|---|
| flow.yaml | FLOW-TT-01 (pool-a), FLOW-TT-02 (pool-b), FLOW-TT-03 (pool-c) — credit_cost 50 each |
| post-maker.yaml | PM-TT-01 → depends FLOW-TT-01; PM-TT-02 → FLOW-TT-02; PM-TT-03 → FLOW-TT-03 |
| animator.yaml | ANIMATOR-CHECKS-01 |
| gemini.yaml | GEMINI-SEED-01 |
| grok.yaml | GROK-SEED-01 |
| music-regen.yaml | MUSIC-REGEN-CHECKS-01 |
| screenplay-prog.yaml | SCREENPLAY-CHECKS-01 |
| still-maker.yaml | STILL-MAKER-CHECKS-01 |
| voice-cloner.yaml | VOICE-CLONER-CHECKS-01 |
| repair.yaml | (empty — no dispatches, consistent with nothing ever BLOCKED) |

## Checks

1. **DONE without an audit verdict: NONE.** No job is DONE, AUDIT or
   STARTED; every job's `audit` and `verdict` fields are null. The
   PROTOCOLS rule ("DONE is not weighed until the dump audit passes
   it") is untested by live data, not violated.
2. **Dependent unlocked early: NONE.** PM-TT-01/02/03 remain QUEUED
   behind their FLOW deps. The tick enforces this in code:
   `portal_tick.py` promotes QUEUED → READY only when every
   `depends_on` job is weighed in (DONE + audit PASS) — lines 415–423;
   dump-audit transitions (DONE → AUDIT → PASS/DROP) at lines 271–304;
   repair auto-dispatch at lines ~340–380. All dependency references
   resolve to real job IDs (no dangling deps).
3. **Ledger math: EXACT.** Rule (ledger.yaml notes): spent per pool =
   Σ credit_cost × starts over the pool's jobs. All starts are 0, so
   spent = 0 in pool-a/b/c; recorded `spent: 0`, `remaining: 50`,
   `daily_budget: 50` in all three pools — recomputation matches the
   ledger to the credit. `flagged: []`.
4. **Packets: ALL RESOLVE.** Every job's `packet` field points at a
   file that exists (the six portal packets for FLOW/PM jobs; the
   program-lane CHECKS jobs point at their protocol docs —
   ANIMATION-MASTER.md, STILL-MAKER-DESIGN.md, CLONER-PROTOCOL.md,
   MUSIC-REGEN-SURVEY.md, SCREENPLAY-PROGRAM-DESIGN.md; GEMINI-SEED-01
   at GEMINI-PROMPTS.md; GROK-SEED-01 at GROK-PROMPTS-QUEUE.md).
5. **Stress-test gate:** untestable on live data — no DONE reports
   exist to check for the `STRESS-TEST: PASS` line. The gate logic and
   the drop rule are written in PROTOCOLS.md; the integration harness
   (`scripts/run_integration.py`, `stress_fixture.py`) is present.

## Fix queue implied

1. No protocol fixes. The open item is operational, not structural:
   the first live tick with real STARTs is what turns this audit from
   vacuous to meaningful — run one FLOW job through START → DONE →
   AUDIT → PASS and re-audit the trail it leaves (ledger spend,
   dependent unlock, TICK-LOG line).
2. Until then, treat any "portal is working" claim as *built and
   fixture-tested*, not *run*.
