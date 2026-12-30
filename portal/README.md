# Rooster Island — Task Portal

## The Scale (Ryan, 2026-12-30)

The portal is a weigh station on a dump run. A sub runs their
tunnel — one job, their lane, the locked protocol. They step on
the scale: their report is weighed (status checked, credits
counted against the allotment). They dump: the deliverable lands
where the job said it lands. They hit the scale again and get
their next job. Nobody asks permission mid-run and nobody gets
micromanaged — once the protocol is locked, the subs just run
the tunnel. The scale is the only checkpoint, and it never
sleeps: the tick runs every 15 minutes.

The portal is the studio's clock, board, ledger, and trigger. It exists so
work farmed out to tools and people Muse can't speak to directly still
moves on a rhythm, under the protocols, against a tracked allotment —
instead of waiting on somebody's memory.

## How it works

- A GitHub Actions workflow (`.github/workflows/portal.yml`) runs
  `portal/scripts/portal_tick.py` **every 15 minutes**.
- Each tick reads the sub registry (`subs.yaml`), the per-lane job queues
  (`jobs/*.yaml`), and the credit ledger (`ledger.yaml`), then:
  1. Recomputes the ledger from job reports (what's spent, what remains).
  2. Promotes jobs whose dependencies are all DONE: `QUEUED → READY`.
  3. Flips one job per lane (per credit pool, for pooled lanes) to
     `START` when its pool's remaining budget covers its credit cost,
     and deducts the cost at START.
  4. Rewrites `REMINDERS.md` — the one page every sub reads.
  5. Appends to `TICK-LOG.md` **only** when something actually changed
     (a promotion, an unlock, a budget flag, a BLOCKED report).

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
4. **The tick does the rest.** A DONE report unlocks whatever depended
   on it — e.g. a Flow short reporting DONE flips the matching
   post-maker job to READY, and the post maker gets its START on a
   following tick. A START deducts from the pool ledger immediately,
   so a pool can never be overspent by queued work.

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
| `packets/` | Full prompt packets; a job's `packet` field points here. |
| `scripts/portal_tick.py` | The 15-minute mechanism (stdlib-only Python). |
| `TICK-LOG.md` | Append-only change log; silent when nothing changed. |

Data files are written in the JSON subset of YAML, so the tick parses
them with the Python standard library alone — no dependencies, nothing
to install, nothing to break.
