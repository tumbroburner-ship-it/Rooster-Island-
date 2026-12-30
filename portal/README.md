# Rooster Island — Task Portal

## The Scale (Ryan, 2026-12-30)

The portal is a weigh station on a dump run. A sub runs their
tunnel — one job, their lane, the locked protocol. They step on
the scale: their report is weighed (status checked, credits
counted against the allotment). They dump: the deliverable lands
where the job said it lands. But the load doesn't clear on the
sub's say-so — at the dump, an agent audits the dumped files.
**Weigh → audit → dump or drop.** A PASS weighs the load in:
the DONE stands and downstream jobs unlock. A DROP sends the bad
files to quarantine with the reason logged, and the job bounces
straight back to its lane as a REDO at the head of the queue.
They hit the scale again and get their next job. Nobody asks
permission mid-run and nobody gets micromanaged — once the
protocol is locked, the subs just run the tunnel. The scale is
the only checkpoint, and it never sleeps: the tick runs every
15 minutes.

And after a fix — a repair, a REDO, a closed gap — the scale
speaks in PASS/FAIL: the closing message is exactly `PASS`, or
`FAIL` with a one-line reason. No essay reports.

One more scale rule, for updates specifically: **an update is not
weighed until its integration test at production stress levels
passes.** Every update — portal code, program code, protocol
changes — ships with an integration test run against real
production-scale data (a full board of jobs, full-length media
timings, the full rig roster — not toy fixtures), and the test
line and its numbers go in the job's report. No passing
stress-test line, no weigh-in: the dump audit drops the load.

## The programs run the same tunnel

The studio-stack programs — the animator, the still maker, the
voice cloner, the music regeneration program, the screenplay
program — are lanes on this board too (ANIMATOR, STILL-MAKER,
VOICE-CLONER, MUSIC-REGEN, SCREENPLAY-PROG). Same tunnel as the
subs: their protocol lives in the code and their protocol docs,
their standing checks run as jobs on the board, and the scale
weighs their reports the same way — DONE goes to the dump audit,
and a BLOCKED report (or a report naming a failed check)
dispatches the repair agent (charter: `REPAIR-AGENT.md`), a
system expert who fixes the block at its root in the program
instead of working around it.

The portal is the studio's clock, board, ledger, and trigger. It exists so
work farmed out to tools and people Muse can't speak to directly still
moves on a rhythm, under the protocols, against a tracked allotment —
instead of waiting on somebody's memory.

## How it works

- A GitHub Actions workflow (`.github/workflows/portal.yml`) runs
  `portal/scripts/portal_tick.py` **every 15 minutes**.
- Each tick reads the sub registry (`subs.yaml`), the per-lane job queues
  (`jobs/*.yaml`), and the credit ledger (`ledger.yaml`), then:
  1. Runs the dump-audit transitions: a lane-reported `DONE` moves to
     `AUDIT`; the dump agent's verdict is applied — `PASS` returns the
     job to DONE (weighed in), `DROP` bounces it back to `READY` as a
     REDO with the reason logged. One mechanical audit rule runs
     here: a DONE from a program lane (or the repair lane) with no
     passing stress-test line in its report is dropped on the spot.
  2. Dispatches the repair agent: any job that reports `BLOCKED` (or
     a program job whose report names a failed check) gets a repair
     job on the REPAIR lane with a generated brief in `packets/`.
  3. Recomputes the ledger from job reports (what's spent, what remains).
  4. Promotes jobs whose dependencies are all DONE **and audit PASS**:
     `QUEUED → READY`. A load still sitting at the dump unlocks nothing.
  5. Flips one job per lane (per credit pool, for pooled lanes) to
     `START` when its pool's remaining budget covers its credit cost,
     and deducts the cost at START. REDO jobs take the slot first.
  6. Rewrites `REMINDERS.md` — the one page every sub reads.
  7. Appends to `TICK-LOG.md` **only** when something actually changed
     (an audit transition, a repair dispatch, a promotion, an unlock,
     a budget flag, a BLOCKED report).

## How a sub (or the person relaying for them) uses it

1. **Read `REMINDERS.md`.** It names your lane's current START job, with
   the link to its full prompt packet, what's waiting behind it, and how
   much allotment your pool has left. `PROTOCOLS.md` is the digest of
   the standing rules that ride along with every job.
2. **Work the job marked START for your lane** — only that one. Its
   packet is the whole brief; nothing is assigned by chat or memory.
3. **Report by editing your lane's file in `jobs/`**, using the standing
   report protocol: set the job's `status` and `report` line —
   `STARTED` when you begin, `DONE` when the work is delivered,
   `BLOCKED` (with the reason in the report line) when you're stuck.
   No idle points: a lane either reports or its silence is visible.
4. **The tick and the dump agent do the rest.** A DONE report goes to
   the dump first: the tick moves it to `AUDIT`, and the dump agent
   audits the dumped files and writes its verdict into the job's
   `audit` field. Only a passed load unlocks whatever depended on it —
   e.g. a Flow short that passes audit flips the matching post-maker
   job to READY, and the post maker gets its START on a following
   tick. A dropped load goes to quarantine (logged in `DROPS.md`) and
   the job comes back to you as a REDO at the head of your queue. A
   START deducts from the pool ledger immediately, so a pool can
   never be overspent by queued work — and a redo's restart deducts
   again, because the new generation costs real credits too.

## The honest limit

The portal flips jobs to START with their full prompt packet attached
and tracks the allotment ledger. For tools with an external trigger it
can fire the start itself. **Flow and Grok have no external API** — for
those lanes a relay (Ryan, or Muse at the desk) still presses the
button inside their app, pasting the packet the portal named. The
portal is the clock, the board, the ledger, and the trigger — it is
not a hand inside somebody else's app, and it doesn't pretend to be.

## Files

| File | What it is |
|---|---|
| `REMINDERS.md` | Generated. The page every sub reads each cycle. |
| `PROTOCOLS.md` | The standing protocols, in brief, with master-doc pointers. |
| `SUBS.md` / `subs.yaml` | The sub registry: lanes, how each is reached, allotments. |
| `jobs/*.yaml` | One queue per lane. Jobs live and report here. |
| `ledger.yaml` | Per-pool daily budget / spent / remaining. Tick-maintained. |
| `DROPS.md` | The dump agent's drop log: files dropped, job, reason, date. |
| `REPAIR-AGENT.md` | The repair agent's standing charter. |
| `repair-bank/` | The repair agent's upstream knowledge bank: `UPSTREAM.yaml` (the registry + our pins), `BANK.md` (refreshed every 12h by the scout), `SCOUT-LOG.md`. |
| `packets/` | Full prompt packets; a job's `packet` field points here. |
| `scripts/` | The tick, the repair scout, the stress fixture + integration runner. Stdlib-only Python. |
| `TICK-LOG.md` | Append-only change log; silent when nothing changed. |

Data files are written in the JSON subset of YAML, so the tick parses
them with the Python standard library alone — no dependencies, nothing
to install, nothing to break.
