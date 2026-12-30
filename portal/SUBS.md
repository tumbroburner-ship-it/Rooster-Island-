# Sub Registry

The lanes the portal can assign work to. Machine-readable version:
`subs.yaml` — the tick reads that one; this page is the human copy.

| Lane | Who / what | How work reaches them | Allotment |
|---|---|---|---|
| **FLOW** | Flow (Google) image-to-video generation | Relay — no external API; the portal names the job and packet, a person presses start in Flow | **Three credit pools (pool-a, pool-b, pool-c), 50 free credits per pool per day each.** Every job declares its `credit_cost` and `pool`; the ledger deducts at START. |
| **GROK** | Grok generation / animation runs | Relay — Ryan relays Grok tie-in work himself; other Grok packets go through the desk | No credit pool. Usage-class norms apply: each job class has a normal runtime/usage band, and **a job running far past its class norm is flagged for a usage-anomaly audit** (which job, how long, what the burn produced, continue/park/split/fix-in-edit verdict). |
| **GEMINI** | Farmed generation lane (Ryan, 2026-12-30: "If you farm use Gemini") | Farmed by the desk with the packet attached | No fixed pool; generation only — building and integration stay at the Muse desk. |
| **CLAUDE-CLOSED** | Claude | **CLOSED — Ryan, 2026-12-30: "He's not fucking coming back."** | Do not assign. No queue file exists for this lane on purpose. His delivered work (beats, audits, keyframe builder) stays valid. |
| **POST-MAKER** | Post / social publishing step | Desk-operated | No pool. Its jobs unlock from upstream loads that **passed the dump audit** (DONE + audit PASS) — e.g. a Flow short that passes audit readies the matching post job. |
| **DUMP-AUDIT** | The agent stationed at the dump | Works the lane job files directly — see "The dump audit" below | No pool, no queue of its own. It assigns nothing; it only passes or drops what the other lanes dump. |
| **ANIMATOR** | The animator program (rigs, keyframe engine, seam/finish passes) | Runs on the board; protocol in `animator-program/ANIMATION-MASTER.md` + `PRODUCTION-SYSTEM.md` | No pool. Its standing protocol checks are jobs like every other lane's. |
| **STILL-MAKER** | The solid still maker (Style Anchor Rule as software) | Runs on the board; protocol in `still-maker/STILL-MAKER-DESIGN.md` + `QC-PROTOCOL.md` | No pool. |
| **VOICE-CLONER** | The in-house voice cloner (Chatterbox) | Runs on the board; protocol in `voice-cloner/CLONER-PROTOCOL.md` | No pool. |
| **MUSIC-REGEN** | The music regeneration program | Runs on the board; protocol in `music-regen/MUSIC-REGEN-SURVEY.md` | No pool. |
| **SCREENPLAY-PROG** | The screenplay program (format, skeleton, canon checks) | Runs on the board; protocol in `screenplay-program/SCREENPLAY-PROGRAM-DESIGN.md` | No pool. |
| **REPAIR** | The repair agent — system expert | **Auto-dispatched by the tick** when a job blocks — see "The repair lane" below; charter: `REPAIR-AGENT.md` | No pool, no standing queue. Jobs are created by dispatch, one per block event. |
| **MUSE-DESK** | Muse, in-house building & integration | Direct | Not a queue lane — the desk builds, integrates, QC's, and pushes. Listed so the board shows the whole studio. |

## The dump audit (DUMP-AUDIT)

The dump agent has exactly one job: **audit the dumped files.**

Every load a lane reports DONE goes to the dump (the tick moves it
to status `AUDIT`). The dump agent inspects the actual deliverable
files against the job's packet and the standing protocols, then
writes its verdict into that job's entry in the producing lane's
file in `jobs/`:

- **`audit: "PASS"`** — the load is weighed in. The tick returns the
  job to DONE, and only then do its dependents unlock.
- **`audit: "DROP"`** plus **`drop_reason`** — the load is bad. The
  dump agent moves the dropped files into the producing lane's
  `quarantine/` folder (never deleted, never flowing downstream)
  and appends the drop — files, job id, reason, date — to
  `DROPS.md`. The tick bounces the job back to its lane as a REDO
  at the head of the queue.

That's the whole job: pass it or drop it, write the verdict, move
the bad files, log the drop. No other edits, no re-assigning work.

One verdict is mechanical, and the tick applies it on the dump
agent's behalf: a DONE from a **program lane** (or the REPAIR lane)
whose report lacks a passing production-stress line —
`STRESS-TEST: PASS <what was loaded> <key numbers>`, format in
`PROTOCOLS.md` — is dropped automatically with the reason "no
passing stress integration test in report". **The human override
stands:** if the dump agent has already written `PASS` on a job,
the tick never overrides it — the agent's judgment outranks the
string match. The mechanical rule only fires on loads no verdict
has touched yet.

## The program lanes

ANIMATOR, STILL-MAKER, VOICE-CLONER, MUSIC-REGEN, and
SCREENPLAY-PROG are the studio-stack programs, run as lanes on
this same board. Each one's protocol lives in its own docs (named
in the registry table); each lane's standing job is to run its
program's protocol checks and report like any other lane —
STARTED / DONE / BLOCKED, DONE to the dump audit, updates carrying
their stress-test line. A program job whose report names a failed
check — written as `FAILED CHECK: <name>` in the report — is a
block event, same as a BLOCKED report.

## The repair lane (auto-dispatch)

When any job enters BLOCKED — or a program job's report names a
failed check — the tick creates a job on the REPAIR lane and
generates its brief at `portal/packets/REPAIR-<blocked-job-id>.md`:
the blocked job's id, title, lane, report text, and the system docs
the repair agent works from. One dispatch per block event; a job
that blocks again after its repair closed gets a fresh dispatch.
The repair agent (charter: `REPAIR-AGENT.md`) fixes the block at
its root in the program or protocol; when its repair job passes
the dump audit, the tick returns the original job to READY. The
REPAIR lane never dispatches for itself — if the repair agent
blocks, the block surfaces on the board for the desk.

## Rules that ride with the registry

- One active job per lane at a time — except pooled lanes, where the
  slot is per pool (pool-a, pool-b, and pool-c are separate daily
  quotas, so FLOW can run one START per pool in parallel).
- A job only reaches START when the ledger says its pool can pay for
  it. No pool, no start — the job waits and the flag is logged.
- A DONE is not weighed until the dump audit passes it; dependents
  unlock only from DONE + audit PASS jobs.
- REDO jumps the queue in every lane (see `PROTOCOLS.md`) — and a
  DROP is how a job becomes a REDO.
