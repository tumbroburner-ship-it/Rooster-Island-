# GROK SYNC PROTOCOL (set by Ryan, 2026-12-27)
Purpose: Muse always knows Grok's exact state — what he's on, what's done, what's next — with zero guessing. Works through Ryan's relay.

## Assignment IDs
Every Grok job has an ID (G-01, G-02, ... in GROK-PROMPTS-QUEUE.md order). One ID = one clip. Grok works ONE ID at a time, in queue order, unless Ryan re-orders.

## The three signals (Grok → Ryan → Muse)
- STARTED G-<id> — Grok confirms he has the brief + anchor stills and is rendering.
- DONE G-<id> — followed by: the Drive link, duration, resolution, and ONE line naming anything he changed or couldn't do. No DONE = not done, whatever the chat says.
- BLOCKED G-<id> — followed by one line: what he needs (a still, a ruling, a re-brief).

## The two signals back (Muse → Ryan → Grok)
- APPROVED G-<id> — passed QC; clip is filed and committed to the GitHub repo under its packet folder with the standard name. Grok moves to the next ID.
- REDO G-<id> — followed by the ONE fix that matters most (house rule: name the fix, not a list of complaints). Grok re-renders the same ID; it does not count as a new job.

## Rules
1. NO IDLE POINTS (Ryan, 2026-12-27): the moment Grok sends DONE on an ID, he rolls straight into the next ID and sends STARTED — he does NOT wait for APPROVED. QC runs in parallel with his next render, not in series with it. The only thing that changes his course is a REDO: a REDO on an earlier ID jumps the queue and becomes his next job the moment he finishes the render in hand. APPROVED changes nothing about his flow — it is a filing signal for Muse, not a gate for Grok.
2. Ryan relays signals verbatim — he does not have to interpret or summarize. If Grok sends a clip without a DONE line, Muse asks for the line before QC starts.
3. Muse maintains the board (GROK-PROMPTS-QUEUE.md status column) from the signals only. No signal, no status change.
4. Filing: Muse downloads DONE clips, runs the full QC gate (style, sidedness, scale, count, contact frames), files passes to scenes/approved/ and commits them to the GitHub repo (assets/<packet>/). Rejects go to quarantine with the reason; the REDO signal carries the fix.
5. If Grok goes quiet mid-ID, the board shows STALE and Ryan pokes him — Muse never assumes a silent job finished.
