# Drops — the dump audit log

Append-only. The **dump agent** (lane DUMP-AUDIT — see `SUBS.md`)
appends one entry here for every load it drops: the file(s) dropped,
the job id, the reason, and the date.

**The rule:** dropped files are never deleted, and they never flow
downstream. The dump agent moves them into the producing lane's
`quarantine/` folder — bad files sit in quarantine where they can be
inspected, not in the deliverable pile where they can ship.

A DROP bounces the job back to its lane as a REDO at the head of the
queue. The tick logs the same drop in `TICK-LOG.md` when it processes
the verdict, and the ledger keeps the generation's spend on the
books — a drop refunds nothing, and the redo spends again when it
STARTs.

## Entries

<!-- Dump agent: append below, newest last.
     Format: - YYYY-MM-DD — <job id> — files: <file, file> — reason: <reason> -->
