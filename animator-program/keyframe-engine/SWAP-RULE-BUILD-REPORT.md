# SWAP RULE BUILD — Report

**Build:** `render_ep01_cartoon.py` (keyframe-engine), swap mode is the
default path; the v1 behaviour is preserved behind `--legacy` (RENDER
basis, pose-track blocks only, eye-matched PLACEMENTS). Basis for the
new path: `ep01-keyframe-script-POSED2.json`. No RunPod, no relay —
built and rendered in the workspace.

## 1. The swap rule (as built)

Per block, `decide_block()` returns one path:

- **swap** — an empty background plate exists for the block's location
  AND every visible character has a loadable rig → composite plate +
  rig puppets. A character with a pose track performs it (via
  `eval_track2`); a character without one stands in **neutral + idle**.
- **fallback-still** — the block's stocked still via the v1 path.
- **fallback-slate** — a gap block's MISSING SHOT slate (calibration
  mode only; in the full run, QC-passed gap fills replace slates —
  see the full-run section).

Visible characters are resolved from evidence, in order: the pose
track itself; the block's speaker (unless off-screen, voice-only, or
the beat is an insert with no figure depicted); continuation carry
from the beat's first pass; cast names in the block's note/fallback
text. Medium Rare / the DJ are voice-only and are **never** returned
as visible. The v1 BAKED-STILL CONFLICT (block 73) and FORCED_FALLBACK
(block 150) tables still force fallback with their reasons logged.
Every block's decision and reason land in the run log
(`hut-swap-log.json` / `swap-log.json`).

Plate resolution: v1's eye-verified BLOCK_BASE / GAP_PLATES swaps
first, then the Hut scene rule (Scene 2 → `hut-x-change-interior-
night-v1`; beat 1.21 → the morning Hut plate). Locations with no
plate on file fall back — named in the log, never papered over.

**Staging:** blocks with a v1 PLACEMENTS entry keep it. Other swap
blocks use the STAGE table (centre-x / height fractions, feet at
0.98 of frame): zero (0.60, 0.70), paka (0.30, 0.72), dig (0.84,
0.74 — staged slightly taller than Zero, per his card), brine
(0.22, 0.64), mona (0.30, 0.66), ika (0.55, 0.62), ronrico (0.70,
0.72), yni (0.50, 0.66). These are calibration staging values, not
eye-matched placements — logged here as an approximation.

## 2. Automatic idle (as built)

Per character, phases derived from a name hash (no two characters
share a cycle):

- **Breathing bob** — root dy sine, amplitude 1.6–2.4 canvas px,
  period 3.0–3.9 s.
- **Head tilt** — ±1.4–2.0° sine sway on the head channel, period
  5.0–7.0 s, added UNDER the authored keys.
- **Blink** — randomised 2.4–5.0 s cadence, 0.12 s squash of the
  eye/eyelid part layer to 25% about its pivot — **implemented but
  dormant: no current rig has an eye or eyelid part** (eyes are
  baked into `head`; Ron Rico's `eyepatch` is explicitly excluded
  from eye detection). Every rig logs blink = none. This is a parts
  gap, not a code gap: the moment a rig ships eye parts, blink
  activates with no renderer change.

Idle time is quantised to 0.1 s steps and the continuous channels
are quantised on entry to the puppet cache (tilt 0.25°, bob 0.5 px,
accessory 0.5°, squash 0.01) — held poses reuse cached puppets
instead of re-rendering every frame.

## 3. Mouth-flap (as built, scoped honestly)

Support is detected from each rig's actual parts:

| Rig | Mouth support | Mechanism |
|---|---|---|
| brine | **pair** (beak_upper / beak_lower) | true flap: lower beak rotated open, sign measured on the rig's own geometry via `global_point` (never guessed) |
| zero | **single** (beak) | subtle beak rotation pulse, ±3.5° × envelope |
| paka, dig, mona, ika, ronrico, yni, charley | **none** | mouth is baked into the head part — logged mouth-unsupported, no fake applied |

Flap envelope: ~8 Hz square-ish flap (open fraction 1.0 / 0.12)
while the character is the block's speaker, closing for 0.16 s at
each punctuation mark (mapped proportionally over the block's
dialogue duration). It is fake talking, not lip sync — as specced.

## 4. Easing / anticipation / follow-through / squash (director's additions)

Landed in `eval_track2`, used by every swap-mode performance:

- **Easing law** — no linear interpolation anywhere: `linear` (and
  any unknown easing) remaps to **ease-in-out** (smoothstep
  t·t·(3−2t)); segments arriving at a big pose (carry / step-forward
  / lean-in) remap to **ease-out**; settles onto neutral from a
  non-neutral pose remap to **ease-in**. `hold`/`cut` keys are
  intentional steps, not motion, and are preserved. (The current
  script data contains no linear keys — hold 30 / ease-out 13 /
  ease-in-out 13 / cut 2 in the Hut tracks — so the law is a
  guarantee over the data, verified by unit check.)
- **Anticipation** — a counter-move dip at the head of every big
  segment (~3 frames, sin bump out-and-back), fraction 0.12 of the
  segment's channel delta, scaled by amplitude (gate: named big
  poses, or segment swing ≥ 30°; scale = clamp(amp/60, 0.4, 1.0)).
  Legs and root are excluded — feet stay planted.
- **Follow-through** — overshoot bump over ~4 frames after a big
  key lands, fraction 0.10 of the delta, same gating/exclusions,
  plus a landing squash (below).
- **Squash & stretch** — on step-forward / carry / lean-in / sit
  segments: vertical stretch peaking at +5% mid-segment; landing
  squash −3% inside the follow-through window. Applied to the
  puppet as a volume-preserving scale (sx = 1/sy, so |d| ≤ 6%
  differential) about the rig's ground point (bbox bottom-centre),
  so feet stay planted. **Approximation, named:** the scale is
  whole-puppet, not torso-only — the rig renderer has no per-part
  scale channel; legs compress with the body, anchored at the feet.
- **Accessory follow-through** — loose parts the rig actually has
  as separate layers (lei, flower, necklace, scrunchie, hat, towel)
  get a sway rotation driven by the root's vertical/horizontal
  velocity, sampled **1 frame behind** the body (the lag), gains
  −0.10 °/(px/s) vertical, −0.04 °/(px/s) horizontal, clamped to
  ±6°. Breathing velocity (analytic derivative of the bob) feeds it
  too, so accessories tremble subtly at idle. Measured on Paka at
  idle: ±0.3°; on authored root motion it rises toward the clamp.

## 5. Per-rig support table

| Rig | Parts | Idle root | Idle head | Blink | Mouth |
|---|---|---|---|---|---|
| zero | 19 | yes | yes | none — no eye part | single (beak) |
| paka | 15 | yes | yes | none — no eye part | none |
| dig | 13 | yes | yes | none — no eye part | none |
| brine | 10 | yes | yes | none — no eye part | pair (beak_upper/beak_lower) |
| mona | 16 | yes | yes | none — no eye part | none |
| ika | 16 | yes | yes | none — no eye part | none |
| ronrico | 16 | yes | yes | none — no eye part | none |
| yni | 14 | yes | yes | none — no eye part | none |
| charley | 8 | yes | yes | none — no eye part | none (body sections are not a mouth — detector restricts pairs to beak/mouth/jaw stems) |

Accessory parts present: paka — lei (parent torso), flower (parent
head); zero — necklace (parent torso); mona — flower (parent head);
ika — scrunchie. Dig's crest is hair, not a loose accessory, and is
not swayed. Brine has no accessory parts.

## 6. Calibration render — HUT-CALIBRATION-v1.mp4

**Scope:** blocks 32–72 (Scene 1–2 Hut X Change material), 204.700 s
exact, 1280×720 @ 30 fps, theme bed muxed, no VO. **29 of 41 blocks
swapped**; 10 fallback-still; 2 fallback-slate (blocks 46/47, the
2.12/2.13 book inserts — their QC-passed fills exist and replace the
slates in the full run; the calibration predates that wiring and
kept slates by design).

Per-block paths (from `hut-swap-log.json`): swap — 32 (brine+zero,
morning plate), 37, 38, 39, 40, 41, 42, 43, 44, 45, 48, 49, 50, 52
(paka+zero), 54, 55, 56, 57, 58, 59, 60, 61, 62 (dig+zero), 63, 64,
67, 70, 71, 72. Fallback-still — 33, 34, 35, 36, 51, 53, 65, 66, 68,
69 (inserts, plates, Medium Rare voice-overs). Fallback-slate — 46,
47 (book inserts).

### Frame-check (every block, 2 frames — 82 frames, `hut-check/`)

- **Visual (contact sheets, mid + late, all 41 blocks):** puppets
  grounded on the plate in every swap block; no flips (Paka's
  flower on her left and the smooth cream lei read correctly in
  every appearance; Dig stands wider and slightly taller than Zero
  in block 62); no doubled characters; Medium Rare never depicted
  (his blocks are plates/stills with caption text only). Captions
  match the script's dialogue.
- **Idle (programmatic):** block 39 (neutral Paka), frames 1.0 s
  apart: 1.25% of pixels changed, mean abs diff 0.52 — motion
  present, subtle. **PASS.**
- **Idle check artifact, named:** the same test on block 41 flagged
  CHECK (78% changed) — block 41's authored track steps Paka
  forward between the two sampled frames (keys: step lands 0.6 s,
  root travel 44 px, plus the camera push). The diff is the authored
  performance, not idle misbehaving; the valid idle proof is block
  39's. The check script's block-41 window was badly chosen, not
  the render.
- **Mouth-flap in scene:** block 42 (Zero, "My shop."): beak zone
  varies across the flap cycle (33% of the zone's pixels vary,
  max range 255). **PASS.** Brine's beak pair at unit level
  (open vs closed puppet): 0.59% of canvas pixels change in the
  beak area. **PASS.** Paka/Dig dialogue blocks flap nothing —
  their rigs have no mouth parts (section 3); their dialogue plays
  on idle + authored keys only.
- **Anticipation / follow-through (numeric, in the evaluated
  track):** block 48 (Zero's offer — the palm-seal approximation):
  anticipation dip **+6.27°** counter-move on arm.r.upper at the
  segment head, follow-through **−5.23°** overshoot after the key —
  both clearly present. Block 37 (Paka's step-forward): dip −0.19°
  / overshoot +0.16° on the torso channel with **+5.0% stretch
  mid-segment and −2.5% landing squash** — small on the torso
  because the step's amplitude lives in the legs and root, which
  stay planted by design. The A/F strip (`hut-check/contact-af.png`)
  shows both sequences frame by frame.
- **Duration:** 204.700 s — matches the script's block sum exactly.

**Calibration verdict: PASS**, with the gaps in section 7 named.

## 7. Gaps and approximations (named, not faked)

1. **Blink is unsupported on every current rig** — no eye/eyelid
   parts exist. Code is built and dormant; this is a rig-parts gap
   (the face-parts sheets now being generated are the fix path).
2. **Mouth-flap reaches only Brine (pair) and Zero (single).**
   Paka, Dig, Mona, Ika, Ron Rico and the YNI have their mouths
   baked into the head part; their dialogue blocks cannot flap
   without new mouth parts.
3. **Prop-in-hand actions remain inexpressible** (the coverage
   report's list): Paka's shell pickup (2.10), the newspaper scrap
   (2.15), the shell set-down (2.25) composite the character in
   neutral/idle — the prop action itself is not performed. The
   palm-seal (2.14) performs as the authored `offer` approximation,
   as the coverage pass already had it.
4. **Squash is whole-puppet**, ground-anchored — not a torso-only
   deformation (no per-part scale in the rig renderer).
5. **Staging for non-v1 blocks is the STAGE table**, not
   eye-matched placement; Hut puppets composite in front of the
   counter (no occlusion pass exists in the rig pipeline — same
   limit as v1).
6. **Visibility resolution is textual** (track / speaker /
   continuation / note-scan). Where the text names no second
   character, a dialogue block composites the speaker alone even
   if the original still framed a listener (e.g. block 63 stages
   Zero alone; Dig is named in neither its note nor its fallback).
7. **Render speed:** a posed puppet render is ~0.13–0.5 s; the
   full episode renders in detached chunks with per-segment resume
   markers (`swap-tmp/<run>/segNNN.done`) rather than one process.

<!-- FULL-RUN SECTION APPENDED BELOW ON COMPLETION -->
