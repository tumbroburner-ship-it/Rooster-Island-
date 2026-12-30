# Protocols — the reminder digest

Every sub gets this digest with the portal. Briefs below; the master
docs govern. If a brief and a master doc ever disagree, the master doc
wins and the desk wants to hear about it.

## Reporting (all lanes)

- **STARTED / DONE / BLOCKED, no idle points.** Report by editing your
  lane's file in `portal/jobs/`. A lane that goes quiet is visible.
- **DONE is not weighed until the dump audit passes it; a DROP is a
  REDO, not a discussion.** Every DONE load goes to AUDIT — the dump
  agent's PASS is what unlocks downstream work, and a DROP sends the
  bad files to quarantine and bounces the job straight back to you.
- **A BLOCKED report is a dispatch, not a dead end — the repair
  agent comes to the block.** The tick dispatches a system-expert
  repair agent (charter: `portal/REPAIR-AGENT.md`) who fixes the
  block at its root in the program or protocol; when the repair
  passes audit, your job returns to READY. Program lanes: a report
  naming a failed check — `FAILED CHECK: <name>` — dispatches the
  same way.
- **REDO jumps the queue.** A redo outranks every queued job in the lane.
- **After a fix, the closing message is exactly PASS or FAIL.**
  When a fix completes — a repair dispatch, an audit REDO, a gap
  closure — the closing word on the board is `PASS`, or `FAIL` with
  a one-line reason. No essay reports. On the job, that's the
  `verdict` field (`PASS` / `FAIL`); a FAIL's one-line reason rides
  in the job's `report` line.

## Stress tests (every update, production levels)

- **An update is not weighed until its integration test at
  production stress levels passes.** Every update — portal code,
  program code, protocol changes — ships with an integration test
  run against real production-scale data: a full board of jobs,
  full-length media timings, the full rig roster. Not toy fixtures.
- **The result goes in the job's report**, in this exact format, so
  every lane writes it the same way:
  `STRESS-TEST: PASS <what was loaded> <key numbers>`
- The dump audit drops any program-lane (or repair-lane) DONE whose
  report lacks that line, reason: "no passing stress integration
  test in report". The dump agent can still PASS such a job
  manually with a note — the agent's judgment outranks the string
  match.
- Master doc: `GROK-PROTOCOL.md` (repo root) — written for Grok,
  binding on every lane's reporting.

## The work rules

- **Style Anchor Rule (Lock 19).** Every image is generated from Ryan's
  approved art files as literal inputs — the literal character cards
  for characters, an approved plate for palette and background. Text
  descriptions of the style are banned as an anchor; if no approved art
  exists to anchor a shot, stop and say so. Wrong art style is an
  automatic reject. Master doc: `QC-PROTOCOL.md`.
- **EMPTY-PLATE RULE.** Backgrounds are empty plates; characters are
  never baked into a render base — they enter as rigs/cutouts over the
  plate. Character-baked stills are staging reference only. A still
  earns its way into a cut by being looked at, not by an "approved"
  label. Master doc: `animator-program/ANIMATION-MASTER.md`.
- **MAIN RULE — NO STILLS PAST THE SYNC DRAFT (Ryan, 2026-12-30).**
  No stills are to be used past the first beat and sync draft. After
  that, all stills are to be keyframe sequenced, even if just slight
  adjustments to object. A held still past the sync draft fails QC.
  Master doc: `animator-program/ANIMATION-MASTER.md`.
- **INSTRUMENTS ARE RIGGED.** Stills are never an easy way out of
  animating whole scenes — characters and their instruments are each
  individually rigged and sequenced, with instrument performance beats
  planned alongside the vocal beats.
- **PAPER-DOLL RULE.** Ryan's artwork is final — no redrawing,
  restyling, upscaling, recoloring, "improving," or experimenting on
  it. Cut a paper doll from the original file only, paint only what is
  hidden behind other parts, work on a copy, one named layer per part.
  The parts list goes to Ryan first and waits for his OK.
  Master doc: `animator-program/PAPER-DOLL-RULE.md`.
- **FINISH-ON-FINAL-ONLY.** The finish pass (grade, hit stops, glow,
  vignette/grain) runs only on the Final, never on roughs.
  Master doc: `animator-program/keyframe-engine/FINISH-MAP.md` §6.
- **Text is always an overlay** in the universal Luckiest Guy font
  (sunset-gold, deep-navy outline), never part of a render — so wording
  fixes never waste renders.

## Lane-specific

- **Grok briefs are positive-only** (Grok ignores negative prompts
  completely), motion-only for image-to-video, with audio named and
  first-and-last-frame/reference images used.
- **Farming rule (Ryan, 2026-12-30): "If you farm use Gemini."**
  Farmed generation goes to the GEMINI lane; building and integration
  is Muse's in-house desk work.
- **Claude is closed** (Ryan, 2026-12-30). Do not assign work to the
  CLAUDE-CLOSED lane. His delivered work stays valid; the lane exists
  in the registry only so nobody routes to it by habit.

## Housekeeping

- **Save everything** under `~/workspace` — never `/tmp`.
- **A finished file meant for the repo is delivered only with its
  GitHub link, verified live on main.** Staged is not delivered; a
  workspace path is not proof.
- **Full picture first.** Present what the work needs, what it costs,
  and the options; Ryan decides where, if anywhere, to economize.
  Never pre-cut the show to protect a budget number.
