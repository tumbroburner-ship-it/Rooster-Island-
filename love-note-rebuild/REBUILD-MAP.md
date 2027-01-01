# A LOVE NOTE — REBUILD MAP (protocol build, from the v4 storyboard)

Every shot in `STORYBOARD-FROM-V4.md` mapped to the studio protocol
build: rigs performing on an **empty plate**, props parented, camera
per the Master's framing rule, mouth-flap from the master track's own
vocal envelope. Nothing is baked into a base; Ryan's art is never
redrawn — rigs are the paper-doll packages already built and approved.

## Shared assets (all verified on disk 2026-12-30)

- **Plate (every shot):** `side-projects/yni-lounge-video/stills/approved/LN-00-stage-plate.webp`
  — the approved EMPTY stage plate (1920×1080): blue/green geometric
  backdrop, drum kit left, keyboard right, **four mic stands standing
  in the plate**. There is no other stage in this video; close-ups and
  two-shots are camera windows into the plate+rig composite, exactly
  as the EP01 renderer treats a plate.
- **Rigs — the FULL-RES packages (2026-12-31 correction):**
  `animator-program/studio/rigs/<char>/fullres-v1/` — BLUE/Keone =
  `yni` · GREEN/Ku = `yni-green` · RED/Kimo = `yni-red` ·
  YELLOW/Kainoa = `yni-yellow`. (Name↔color was ruled by Ryan
  2026-12-30: blue = Keone, red = Kimo, green = Ku, yellow = Kai aka
  Kainoa.) The old 720-canvas packages in `work/pod-bundle/rigs/`
  are RETIRED as a render source (Master R1 + NO DOWNSCALE
  DERIVATIVES): the bundle stages the full-res packages by
  manifest-only adaptation — part PNGs byte-identical, only file
  paths rewritten. Each rig renders on its OWN master canvas
  (601×961 / 495×1073 / 504×941 / 548×1004); the renderer's old
  fixed 720 square silently clipped every part below y=720 — the
  full-res Guyz lost their feet in it — and `render_lovenote.py`
  now sets the canvas from each manifest. Feet ✓, prop anchors ✓
  (hand_L/hand_R grip points in every manifest), parenting ✓
  (foot → shin → thigh → root, all four). **Variant caveats, named
  plainly:** the mouth state variants (half/open/singing) exist as
  files but FAIL registration against the heads' mouth cutouts at
  assembly — probe evidence in `bundle-qc/` (the old 720 variants
  register correctly; the full-res ones smear). `eye_closed` parts
  do not exist in any of the four packages (blink unavailable;
  S14's eyes-closed hold cannot be performed as boarded), and
  `yni-yellow` has no `mouth_half`. All three are supervised-cut
  work, in the same queue as the main cast's eye states — see
  BUNDLE.md.
- **Stand positions on the plate — CORRECTED 2026-12-31**
  (2560×1440 plate canvas, one Guy per stand, left→right BLUE,
  GREEN, RED, YELLOW): stand x = **732 / 1060 / 1400 / 1738** — the
  stands' POLE positions measured on LN-00 by the occlusion audit
  (x = 0.286 / 0.414 / 0.547 / 0.679 of frame width). These supersede
  the base-center numbers (771 / 1112 / 1460 / 1797) this map
  carried before, which sit ~0.015–0.023 of frame width RIGHT of
  the painted poles: a singer placed by the old numbers stands
  right of his stand, and the foreground mic-stands clone (cut from
  the plate) would not line up with him. Feet line y = **1288** and
  per-Guy body heights (blue 816, green 936, red 768, yellow 800
  plate px) measured off the approved LN-09 wide — unchanged.
  Placement anchors on each rig's root pivot and foot bottoms.
- **Foreground layer (2026-12-31):** the mic stands are ALSO a
  foreground clone — `foreground/LN-00-stage-plate__fg-mic-stands.png`,
  cut from LN-00 itself, plate-sized, zero offset — composited OVER
  the performers on S02, S05, S07, S08, S10, S11 so the Guyz stand
  BEHIND their stands. Every shot's full layer stack is data in
  `shots.json`.
- **Grounding, shadows, __dy (2026-12-31):** every performer stands
  on the stage floor at his stand — contact shadow floor-locked at
  the soles (tight dark core + soft AO ellipse, multiply, tinted to
  the plate's floor tone, never pure black; spec in `shots.json`).
  __dy = 0 for every performer in every shot: nobody is seated or
  raised in this piece (S14's lowered mic is the arm + prop, not a
  body offset), and nobody jumps, so the shadow never leaves the
  floor.
- **Performance system — TIMING (Ryan's ruling, 2026-12-31): "The
  music is the only timing — this is the mouth sync and moving in a
  singing way."** There is NO dialogue timing in this piece. The
  master track is the sole timing authority: mouth-flap reads its
  vocal envelope per frame, and performance motion is singing
  motion keyed to its phrasing. The phrasing layer is
  `vocal-beat-map.json` (built 2026-12-31 from the master itself:
  37 phrases with onsets/ends, held notes, and who is on camera
  singing vs off, over the spectrogram-verified vocal regions of
  `FLOW-DEADAIR-SPEC.md`); every shot in `shots.json` carries its
  phrase list, its dead-air windows, and its singing-movement spec.
  Pose vocabulary from the keyframe format — `sing`/`sing-alt`
  oscillation (0.8s period) for singers, `neutral` + automatic idle
  (breathing bob, head-tilt sway, blink on each rig's own eye parts)
  underneath everything; eased interpolation only (no linear),
  anticipation/follow-through on pose entrances per the production
  system. Mouth-flap is driven by a vocal envelope computed from the
  master of record (`bible/music/a-love-note-MASTER.mp3`,
  analysis only — the audio itself is never touched), with mouths
  **forced closed inside the seven confirmed dead-air windows**
  (W1–W7, `FLOW-DEADAIR-SPEC.md`) — the dead-air law is built into the
  flap track, not left to the edit. Held notes (P20's span, P30's
  documented 96.90–98.60, P34's span) are held-note postures: the
  sing pose holds and the oscillation damps until the phrase
  releases.
- **Camera:** closed vocabulary (`hold`, `push_in`, `push_in_deep`,
  `pan_left`, `pan_right`) + the camera-guard step: every tracked
  subject's real bounds are checked against the window for the whole
  block; the window adjusts, never the puppet, never the timing, and
  every adjustment is logged in the build log.
- **Output:** 1280×720 @ 30 fps (studio standard, as the EP01 cartoon
  pass), video-only MP4 per shot; the master muxes at assembly.

## Per-shot map

Full per-shot data (layer stacks in order, placement, camera,
mouth-sync phrases, singing movement) is in `shots.json` — this
table is the summary.

| Shot | Time | Rig(s) | Plate | Foreground | Props | Camera (guard) | Flap | Status |
|---|---|---|---|---|---|---|---|---|
| S01 | 0.00–13.50 | — none — | LN-00 | — (nobody on stage) | — (stands are plate dressing) | pan: slow left, then return (custom pan path on the pan vocabulary, z≈1.15); guard n/a (no subjects) | — (intro, no vocal) | **BUILD NOW** |
| S02 | 13.50–22.00 | all four at stands | LN-00 | **mic-stands clone** | — | `hold` z=1.05; guard: all four full bodies + headroom ✓ as authored | all four sing (P01); **closed 18.29–21.67 (W2)** | **BUILD NOW** (+ Negron overlay, below) |
| S03 | 22.00–25.00 | BLUE | LN-00 | — | none in frame | tight front-face window — **framing ruling** (Gap 2) | BLUE sings (P02) | BLOCKED — Gap 2 only (+ eye_closed gap) |
| S04 | 25.00–36.25 | BLUE | LN-00 | — | **handheld mic — CUT ✓** (`props/microphone-handheld.png`, hand_R) | close-up window — Gap 2 | BLUE (P03–P07); closed 32.08–33.71 (W6) | BLOCKED — Gap 2 only |
| S05 | 36.25–45.25 | BLUE + GREEN at one stand | LN-00 | **mic-stands clone** | plate stand mic | two-shot window — Gap 2 | both (P08, P09); **closed 37.29–41.00 (W1)** | BLOCKED — Gap 2 only |
| S06 | 45.25–61.25 | GREEN | LN-00 | — | **handheld mic — CUT ✓** (hand_R) | close-up window — Gap 2 | GREEN (P10–P17); closed W4 51.71–53.42 + W5 54.42–56.58 | BLOCKED — Gap 2 only |
| S07 | 61.25–70.25 | RED + YELLOW at one stand | LN-00 | **mic-stands clone** | plate stand mic | two-shot window — Gap 2 | both sing throughout (P18–P21; held span in P20) | BLOCKED — Gap 2 only |
| S08 | 70.25–80.25 | all four at stands | LN-00 + silhouette layer (Gap 3) | **mic-stands clone** | — | `hold` z=1.05; guard ✓ as authored | all four sing throughout (P22) | **BUILD NOW** (silhouette per Gap 3 method) |
| S09 | 80.25–88.25 | RED | LN-00 | — | **handheld mic — CUT ✓** (hand_R) | close-up window — Gap 2 | RED (P23–P26); closed 82.79–84.08 (W7) | BLOCKED — Gap 2 only |
| S10 | 88.25–96.25 | all four, tight cluster at one stand | LN-00 | **mic-stands clone** | plate stand mic | tight group window — Gap 2 (strongest case) | all four (P27–P29); **closed 90.08–93.21 (W3)** | BLOCKED — Gap 2 only |
| S11 | 96.25–103.25 | all four at stands | LN-00 | **mic-stands clone** | — | `hold` z=1.05; guard ✓ as authored | all four; **held note 96.90–98.60 (P30)**, decay rides the envelope, vocal re-entry 100.1 (P31) | **BUILD NOW** |
| S12 | 103.25–111.25 | YELLOW | LN-00 | — | **handheld mic — CUT ✓** (hand_R) | close-up window — Gap 2 | YELLOW sings (P32–P34; held span in P34) | BLOCKED — Gap 2 only |
| S13 | 111.25–119.25 | YELLOW | LN-00 | — | **handheld mic — CUT ✓** (hand_R) | close-up window — Gap 2 | YELLOW sings (P35–P37) | BLOCKED — Gap 2 only |
| S14 | 119.25–124.00 | YELLOW | LN-00 | — | **handheld mic — CUT ✓** (hand_R, lowered) | static close window — Gap 2; **fade to black** over the tail (post fade on finished frames) | closed — NO vocal in this shot (instrumental outro) | BLOCKED — Gaps 2 + eye_closed |

**Negron overlay (S02):** an edit effect, not a render base — the
approved LN-12 front-face still
(`stills/approved/LN-12-front-face-blue.webp`) composited over the
performed wide at ~50% opacity, fading in over the first ~1s and out
over the last ~1s, exactly as every draft did it in the edit. The
overlay face's mouth is part of a still and does not flap; in v4 it
sang into W2's silence — noted as a known storyboard-vs-dead-air
tension Ryan may rule on; the performed band underneath obeys W2.

## The gaps (named, nothing improvised)

### Gap 1 — Handheld vintage microphone prop: RESOLVED 2026-12-31
Shots S04, S06, S09, S12, S13, S14 show the lead holding a handheld
vintage mic; no approved prop file existed. **Ryan's "correct it so
we can bundle and render" (2026-12-31) was the go**, and the prop is
cut: `props/microphone-handheld.png` (75×108) — a paper-doll cut of
the stand-1 mic from Ryan's own approved LN-00 plate (the plate's
pixels only; plate bbox x525–600, y441–549). Parts list, as proposed:
the mic head + handle as ONE prop, cut where the handle meets the
stand clip — no pole, no clip, no cable. 16 enclosed grille pinholes
in the source clone's alpha were filled with the plate's own pixels
at those coordinates. QC over magenta + black: PASS (sheets in
`props/qc/`). Grip point (prop-local): (10, 91), the handle's lower
third; it parents to each rig's hand_R prop anchor
(grip_point_master in the package manifests). Assigned in the solo
shots' data in `shots.json`.

### Gap 2 — Camera-framing rule vs the storyboard's close-ups: RYAN'S RULING NEEDED
The Master's camera rule (2026-12-30): every tracked character stays
**fully** in frame — head, feet, held props — for the whole block; the
window adjusts, never the puppet. Draft v4's grammar (from the Three
Dog Night reference Ryan locked) is the opposite: tight lead close-ups
and two-shots framed chest-up. Both are Ryan's; the build cannot obey
both at once, so the close-framed shots (S03–S07, S09, S10, S12–S14)
are **held, not reframed and not cropped in violation**.
- The two honest options for Ryan: **(a)** rule that an authored
  close-up is its own framing intent — the guard then holds head +
  held prop in frame with headroom and the shot builds as boarded; or
  **(b)** the rule stands as written and the rebuild reframes those
  shots to full-body windows (a different, wider video than v4).
- The wides (S01, S02, S08, S11) comply with the rule as written and
  are built in this run either way.

### Gap 3 — S08's silhouette: effect layer, extraction only
In v4 the giant silhouette is baked into the LN-10 still. The rebuild
may not bake characters into a base — and the silhouette is a backdrop
lighting effect, not a character. Method used in this run: the arch
region of the **approved LN-10 still itself** (Ryan's art, unaltered)
is laid over the plate as a mid-layer and the four rigs perform in
front of it, covering the still's baked band. If the frame-check shows
the baked band peeking past the rigs, S08 falls back to a named gap:
a clean silhouette extraction is a stills-program job, and the
occluded part of the shape may not be invented here.

## Build order in this run
1. S01 (plate + camera only) — proves the plate/camera path.
2. S11 (four rigs, wide, no overlay) — proves placement, idle, flap.
3. S02 (same wide + Negron overlay + the W2 dead-air close).
4. S08 (same wide + silhouette layer) — only if 1–3 pass frame-check.
Placement is calibrated once on a probe frame against the v4 S11 grab
and reused by all three wides.

**2026-12-31 update:** the corrected package was probe-rendered
(S11 + S02) from the full-res rigs at the corrected pole positions
with the foreground clone live — frames in `bundle-qc/`. The code
path runs end to end; the faces in those frames also expose the
mouth-variant registration defect named in the rigs paragraph
above. Bundle state, staging map and the preflight gate are in
`BUNDLE.md` + `bundle-manifest.json`.
