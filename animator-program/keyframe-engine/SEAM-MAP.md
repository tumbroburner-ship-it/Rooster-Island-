# EP1 SEAM MAP — the transition engine's chart

Doctrine (Ryan, locked 2026-12-29; EP01-SCREENPLAY-V3.md + music notes):
**every scene seam is a BLEND** — the outgoing scene's sound ducks while the
incoming scene's cue enters low — **except one**: the episode's single
**HARD CUT**, reserved for the mid-episode backstab/double-cross at the
Plant. Seams are transitions at the edges of the Medium Rare break blocks;
the breaks themselves are content and stand.

Built 2026-12-30. Machine-readable twin: `seam-map-ep01.json`.
Implementation: `seam_pass.py` (standalone post-pass — see "What this pass
does" and "The limit" below).

## Basis

- Times are block-boundary sums from `ep01-keyframe-script-POSED2.json`
  (176 blocks). The body is **856.000 s at 30 fps = 25,680 frames**.
- The body excludes the locked 60 s master opener and the post-credits
  sting (beat 7.5), which V3 defines as outside runtime (render correction
  of record in POSED2). Those are assembly boundaries B0/B9 below.
- Every seam time lands on an exact frame (time × 30 is an integer at all
  eight seams).

## The seams

| # | Boundary | Blocks / beats | Time | Frame | Type |
|---|----------|---------------|------|-------|------|
| B0 | Master opener → Cold Open (body head) | — / 0.1 | 0.000 | 0 | assembly boundary — no in-body transition |
| S1 | Scene 0 (Cold Open) → Scene 1 (The Pier) | 3 \| 4 / 0.2 \| 1.1 | 30.000 | 900 | **BLEND** |
| S2 | Scene 1 → Scene 2 (Hut X Change) | 35 \| 36 / 1.22 \| 2.1 | 181.600 | 5448 | **BLEND** |
| S3 | Scene 2 → Scene 3 (The Chase) | 73 \| 74 / 2.36 \| 3.1 | 356.700 | 10701 | **BLEND** |
| S4 | Scene 3 → Scene 4 (Limu Cove) | 104 \| 105 / 3.27 \| 4.1 | 506.400 | 15192 | **BLEND** |
| S5 | **Scene 4 interior — the turn into THE PLANT** | 114 \| 115 / 4.10 \| 4.11 | 541.700 | 16251 | **HARD CUT** |
| S6 | Scene 4 → Scene 5 (Ron Rico's Conch) | 139 \| 140 / 4.34 \| 5.1 | 641.400 | 19242 | **BLEND** |
| S7 | Scene 5 → Scene 6 (The Dawn Reveal) | 157 \| 158 / 5.17 \| 6.1 | 716.400 | 21492 | **BLEND** |
| S8 | Scene 6 → Scene 7 (The Hut Tag) | 169 \| 170 / 6.9 \| 7.1 | 821.400 | 24642 | **BLEND** |
| B9 | Scene 7 → post-credits sting (body tail) | 176 / 7.4 → 7.5 | 856.000 | 25680 | assembly boundary — no in-body transition |

**Count: 8 transition seams — 7 BLEND + 1 HARD CUT** — plus 2 assembly
boundaries where no in-body transition applies.

## The hard cut — S5, and its evidence

The Plant is *inside* Scene 4, not at a scene boundary. Three independent
sources agree on the exact boundary — block 114 | 115 (beats 4.10 | 4.11),
t = 541.700 s, frame 16251:

1. **V3, Scene 4, §THE PLANT (P4-1…P4-3):** "— HARD CUT — *The episode's
   one hard cut falls here, on the turn into the handoff: the mid-episode
   backstab, played on her own brother.*" The handoff is P4-1: in shadow
   away from the ambush, Paka slips Ron Rico the plated conch ("Be there
   first, **little brother**. Be holding this. Be loud.").
2. **POSED2 block 115 (beat 4.11), its own note:** "THE ONE HARD CUT.
   Plant P4-1: in shadow away from the ambush, Paka slips Ron Rico the
   PLATED hero conch. Mango's Tension…" — the beats file places the Plant
   coverage ahead of the ambush spring (per V3's placement note), so in
   block order the cut lands between the ambush briefing (beat 4.10,
   Country: "'Cause you're the anchor, brah.") and P4-1.
3. **POSED2 music cue note for Scene 4:** "Cat Snitch into Flotilla
   Nights. **THE ONE HARD CUT at the plant**; Mango's Tension low."

Not ambiguous: no flag needed. At S5 the pass schedules **zero transition
frames**; Mango's Tension enters *with* the cut, per the P4-1 music note.

## Per-seam specification

For each BLEND: what this pass does now (picture + bed), and the
voice-duck layer specified for the dub (see "The limit").

- **S1 — 0→1.** Picture dissolve + bed crossfade. *Dub layer:* Medium
  Rare's cold-open sign-on (block 3, beat 0.2, 9.0–30.0 s — it ends
  exactly at the seam) ducks over its last ~6 s (24.0–30.0); the pier's
  lazy ska groove enters low. (V3 cold-open seam note, verbatim doctrine.)
- **S2 — 1→2.** Picture dissolve + bed crossfade. *Dub layer:* Medium
  Rare's bridge break (block 34, beat 1.22 — "Brine did what Brine
  does…", 173.0–177.3 s, with its silent continuation block 35 running
  to the seam) ducks over its last ~6 s (≈175.6–181.6); Mango's Tension
  enters low from the door bell as evening settles over the Hut. (V3
  bridge seam note.)
- **S3 — 2→3.** Picture dissolve + bed crossfade. *Dub layer:* none to
  duck — the script seats no Medium Rare break at this seam (block 73,
  beat 2.36, is a 15 s silent hold into the seam; the nearest break,
  beat 2.34, ends at 331.7 s). Bed-only blend; Con Men Swagger runs into
  Chase The Diamond across it.
- **S4 — 3→4.** Picture dissolve + bed crossfade. *Dub layer:* Medium
  Rare's race-call break (block 102, beat 3.26, 492.7–498.7 s) ducks
  over its last ~6 s while Flotilla Nights enters low over the cove (V3
  Scene 3 seam note). Note: in the current block layout the break ends
  7.7 s before the seam (blocks 103–104 are silent chase tail) — the dub
  seats and ducks the break per the note; the window is the break's own
  last ~6 s, not the seam frame.
- **S5 — HARD CUT.** No transition of any kind. Mango's Tension, low,
  enters with the Plant coverage.
- **S6 — 4→5.** Picture dissolve + bed crossfade. *Dub layer:* none to
  duck — no Medium Rare break sits at this seam (the nearest is beat
  4.2, deep inside Scene 4). Bed-only blend into Scene 5's Tension, low.
- **S7 — 5→6.** Picture dissolve + bed crossfade. *Dub layer:* none
  outgoing — V3's Scene 5 seam note rules this blend explicitly: "the
  record-stop silence gives way to the dawn, no cut." The bed blend
  rides out of the post-scratch silence into the dawn; Medium Rare's
  dawn line (block 159, beat 6.2) enters at 746.4 s, after the seam,
  and is not a duck source.
- **S8 — 6→7.** Picture dissolve + bed crossfade. *Dub layer:* none to
  duck — no break sits at the seam (Scene 7's breaks, beats 7.3/7.4,
  are interior). Bed-only blend into the theme instrumental under the
  tag.

## What this pass does (seam_pass.py)

Standalone post-pass on a finished MP4; it never touches the renderers.

- **BLEND:** picture dissolve of 0.4 s (12 frames @30 fps) in place over
  the seam's edge frames — `out[C−L+k] = (1−a)·src[C−L+k] + a·src[C+k]`,
  smoothstep a: 0→1 — plus an equal-power crossfade of the bed over the
  same window in samples. Dissolves **replace** frames at the seam; they
  add no time. Frame count and duration are asserted identical on every
  run, and a JSON run log is written.
- **HARD CUT:** zero transition frames scheduled; logged as
  verified-untouched.
- Boundaries B0/B9 are assembly joins (master opener / post-credits
  sting), outside the body file; the pass does not touch them.

## THE LIMIT — read before calling any seam "done"

The doctrine's full blend is a **voice** event: Medium Rare's voice
blends lower in the mix over his last ~6 seconds while the incoming
scene's antagonist cue enters real low underneath — two stems moving
against each other. **The current renders carry a single theme-bed
track: there are no voice stems and no per-scene cue stems in the file
to duck or enter.** This pass therefore implements the picture side
(dissolves) and the bed side (bed crossfade at every blend seam) only.
The voice-duck layer is **specified, not performed**: the per-seam list
above names whose break ducks, the ~6 s duck window, and the incoming
cue for every seam. It lands with the dub, when Medium Rare's voice
track and the cue stems exist. Do not describe a bed-only blend as the
doctrine's blend; it is the picture + bed half of it, honestly labeled.

## Proof — HUT-CALIBRATION-v1 (Scene 1→2 seam, S2)

Run 2026-12-30 on a copy: `seam-proofs/HUT-CALIBRATION-seamed.mp4`
(local map `seam-proofs/seam-map-hut-calibration.json`; the calibration
is POSED2 blocks 33–73, so episode seam S2 at 181.600 s sits at local
29.600 s = frame 888). **All verdicts PASS:**

- **Frame count / duration identical:** 6,141 frames in → 6,141 out;
  204.700 s → 204.700 s. The dissolve replaced frames [876, 888); it
  added none.
- **The seam was really there:** in the original, the inter-frame step
  at frame 888 is 87.61 (a single hard-cut jump) — the Scene 1→2 cut
  sits exactly where the block sums put it.
- **The dissolve is really there:** same-index difference between the
  two files is re-encode noise (~2) everywhere except a smoothstep ramp
  across the window — 12.1 → 21.1 → 31.3 → 42.3 → 52.9 → 63.3 → 72.2 →
  79.3 over frames 878–885 — realigning to 2.36 at frame 888. In the
  seamed file the step at 888 is 0.02: the cut is gone, spread across
  the window. Strips: `seam-proofs/strip-before.png` (dusk exterior held
  to 887, instant cut at 888) vs `seam-proofs/strip-after.png` (blend
  ghosting at 879/882, incoming Hut interior dominant by 885–887, clean
  from 888).
- **Audio continuous:** RMS in 0.5 s bins across 26.0–33.5 s shows no
  dropout or silence at the seam; every bin matches the original within
  ~0.2% except the bin inside the crossfade window (29.5 s: 3433.7 →
  3708.0), the expected equal-power rise of the bed crossfading with
  its own continuation.
- **No other seam touched:** inter-frame steps sampled every 600 frames
  and across the whole 840–960 range match before vs after (e.g. frame
  1200: 17.92 vs 17.82); the run log lists exactly one seam applied.
  (`seam-proofs/proof-results.json`, `seam-proofs/seam-pass-hut-log.json`.)

Method note, for the record: an early proof extraction using ffmpeg's
`select='eq(n)'` returned misaligned frames and produced nonsense
numbers; it was discarded and every figure above comes from sequential
raw-stream decode (`seam-proofs/diag_align.py`,
`seam-proofs/make_strips.py`).
