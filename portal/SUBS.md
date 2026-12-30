# Sub Registry

The lanes the portal can assign work to. Machine-readable version:
`subs.yaml` — the tick reads that one; this page is the human copy.

| Lane | Who / what | How work reaches them | Allotment |
|---|---|---|---|
| **FLOW** | Flow (Google) image-to-video generation | Relay — no external API; the portal names the job and packet, a person presses start in Flow | **Three credit pools (pool-a, pool-b, pool-c), 50 free credits per pool per day each.** Every job declares its `credit_cost` and `pool`; the ledger deducts at START. |
| **GROK** | Grok generation / animation runs | Relay — Ryan relays Grok tie-in work himself; other Grok packets go through the desk | No credit pool. Usage-class norms apply: each job class has a normal runtime/usage band, and **a job running far past its class norm is flagged for a usage-anomaly audit** (which job, how long, what the burn produced, continue/park/split/fix-in-edit verdict). |
| **GEMINI** | Farmed generation lane (Ryan, 2026-12-30: "If you farm use Gemini") | Farmed by the desk with the packet attached | No fixed pool; generation only — building and integration stay at the Muse desk. |
| **CLAUDE-CLOSED** | Claude | **CLOSED — Ryan, 2026-12-30: "He's not fucking coming back."** | Do not assign. No queue file exists for this lane on purpose. His delivered work (beats, audits, keyframe builder) stays valid. |
| **POST-MAKER** | Post / social publishing step | Desk-operated | No pool. Its jobs unlock from upstream DONE reports — e.g. a Flow short reporting DONE readies the matching post job. |
| **MUSE-DESK** | Muse, in-house building & integration | Direct | Not a queue lane — the desk builds, integrates, QC's, and pushes. Listed so the board shows the whole studio. |

## Rules that ride with the registry

- One active job per lane at a time — except pooled lanes, where the
  slot is per pool (pool-a, pool-b, and pool-c are separate daily
  quotas, so FLOW can run one START per pool in parallel).
- A job only reaches START when the ledger says its pool can pay for
  it. No pool, no start — the job waits and the flag is logged.
- REDO jumps the queue in every lane (see `PROTOCOLS.md`).
