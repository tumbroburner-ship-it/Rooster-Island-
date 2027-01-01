# DRAFT-1 RUN LOG — "Mango's Bar – The Half-Conch Hustle" (SYNC DRAFT)

- **Deliverable:** `DRAFT-1-SYNC.mp4` — 1280×720, 24 fps, **68.900 s exactly**, H.264 + AAC.
  sha256 `ffa25896ec7995008d292caeec821e357206f8db4ec298943245b66fdaca270a` (pod copy and
  downloaded local copy verified byte-identical).
- **Where it ran:** RunPod pod `ohemxi7ijecq1v` (RTX 3090), CPU only, every process
  `nice -n 15`, alongside the LoRA training queue. No GPU use, no ComfyUI interaction.
- **Run window:** 2027-01-01 02:04–02:40 UTC. Pod cost attributable to this window ≈
  **$0.30** (36 min × $0.50/hr; the pod was already paid for by the training session —
  the draft added no GPU time and no second pod).
- **This is the SYNC DRAFT** per the Animation Master MAIN RULE: posed rigs/stills are
  legal at this stage only. Everything after this draft must be keyframe-sequenced.

## Engine

- **Godot 4.5.1 stable** (Ryan's chosen version) — downloaded and verified on the pod
  (`4.5.1.stable.official.f62fdbde1`, `--version` exit 0). **No fallback was needed**;
  the segfault seen on the local VM does not occur on the pod.
- Engine: the repo's `animator-program/godot-rigs` (git pull to latest main first),
  rendered via its own `render.sh` (xvfb + OpenGL3/llvmpipe). xvfb was installed on the
  pod via apt for this run.
- **Engine test suite (`run_tests.sh`, headless): 577 passed, 6 failed.** All 6 failures
  share one root cause: the repo's bundled *old* Zero manifest carries mouth-variant
  parts (`beak_half`, `beak_open`) in `parts` but not in `rest_z_order_back_to_front`,
  which the engine (correctly, by its own rules) refuses. Pre-existing repo condition,
  not caused by this run — and the same defect class the adapter below is built to avoid.
- **Adapter rigs check (`--check-rigs`): 6 rigs, 0 failed** (zero 19 parts, paka 20,
  keone/kimo/ku/kainoa 22 each).

## Rig adapter (read before reusing)

The full-res manifests cannot load in the engine as-is: their `parts` include state
variants (mouth flap / blink patches, z=0) that their own `rest_z_order_back_to_front`
does not list, and the engine requires the order to cover every part exactly once.
The adapter manifests in `draft1-payload/rigs/` therefore contain **exactly the parts
named in each source manifest's own rest z-order** (the rebuild's rest state), with
part files rewritten to per-character `<name>-parts/` folders, `pose_overrides` dropped
(prose; the engine hard-fails if a key ever references one), and `master_canvas`
rounded up to even pixels (engine requires even anim size; +1 px on odd axes — canvas
is metadata only, no art or pivot moved). Consequences, logged as gaps below: no mouth
flap and no blink in this draft (not required at sync-draft stage).

## Staging & camera guard (per beat)

Camera guard method: posed alpha bounds of every staged character (engine transform
replicated exactly, per-part alpha bboxes) checked at 9 samples per beat against the
beat's camera window path. **All 16 engine beats PASS.** The guard adjusted the WINDOW
only — never a puppet, never a timing. Adjustments are marked †.

| Beat | Staging | Camera (as authored → as rendered) |
|---|---|---|
| 1 (0.0–2.5) | Exterior pier plate only; no rigs (per beat sheet) | hold (plate segment, no engine render) |
| 2 (2.5–5.0) | Booth: Keone, Ku, Kimo, Kainoa seated (formations.yaml slots) | hold |
| 3 (5.0–11.0) | Booth seated; Keone's line | push-in 0.80 → **0.84†**, recentered to booth union (541,336) |
| 4 (11.0–13.4) | Booth seated; Kainoa's line | hold |
| 5 (13.4–15.9) | Paka enters frame-left, walks to the bar (820,400), slide via `__dx` | pan-right, window 0.85† (authored 0.80), x 0→192 over her walk, containment verified |
| 6 (15.9–21.5) | Paka at the bar | hold |
| 7 (21.5–24.0) | paka-vs-yni formation; Guyz seated (the freeze — held pose), Paka stand-turn | hold |
| 8 (24.0–26.5) | Zero enters from the bar-side door, package under arm, stops at (430,400) | pan-left **reduced to hold†** — no pan window ≤0.95 could keep his full bounds + package in frame for the whole entrance |
| 9 (26.5–30.1) | Zero + package | push-in 0.78 → **0.82†**, recentered (419,283) |
| 10 (30.1–33.3) | Paka at the bar | hold |
| 11 (33.3–35.8) | Zero + package (the clink) | push-in 0.62 → **0.70†**, recentered (419,283) — full body + package must stay framed |
| 12 (35.8–37.4) | Booth: Keone standing, others seated | hold |
| 13 (37.4–39.9) | Booth: Keone/Ku/Kimo standing, Kainoa seated-watch | hold |
| 14 (39.9–49.9) | Alton O.S. (invisible, per stage-os formation); beat-13 staging held on screen | hold |
| 15 (49.9–52.4) | Standoff formation, all six; **Paka's reach** (below); Zero mirrored to face her, package on his Paka-side hand | hold |
| 16 (52.4–58.4) | Paka + Zero staged (Guyz held out of frame — beat rigs list is Paka only); reach held through her line | push-in 0.80 → **0.84†**, recentered (485,309) |
| 17 (58.4–60.9) | Paka + Zero; map upside-down (192°); fade-out 0.5 s (1 beat at 120 BPM) | hold + fade |
| 18 (60.9–68.9) | Voice-only break: interior plate tail, dimmed ×0.45, no characters, no card; fade-in 0.5 s, fade to black over final 1.0 s (2 beats) | hold (plate segment, no engine render) |

**Beat 15 reach (the Master's IK section, applied in authoring):** the repo engine is
FK-only, so the two-link analytic solve was done in the authoring script and baked as
FK keys, then verified with an exact replica of the engine's transform: torso lean
−22°, upperarm_L −19.84°, forearm_L +20.80°, hand_L +21.04°, plus a −10 px step —
**Paka's hand lands on the package with 0.0 px error** against the target point
(package centre on stage (483,416); target = its near edge). Elbow hangs below the
shoulder line (pole direction respected). No length was invented.

**Palette:** no character colors are hardcoded anywhere in the shot files. No sprite
tint/modulate was applied: each full-res rig already carries its measured colors in
its own art (the palette in `beats/color-variants.yaml` was sampled from these rigs),
and a Godot modulate multiplies the whole sprite — face, eyes, beak — which would
corrupt the designs. The engine README says the same of its `tint`: a stand-in, not a
design. Palette compliance for this draft = the art itself, verified at sampling time.

**Props:** package parented to Zero's `hand_L` via an engine layer state (drawn after
the hand, follows its chain), bbox [350,602,540,868] in Zero master space, from
`props/wrapped-package-v1.webp` white-keyed. Map + bottle are composited into the
interior backgrounds at their `prop-offsets.yaml` stage positions (640,490) / (520,480),
map rotated 12° CW (192° on beat 17). Paka's flower and lei are parts of her rig
itself (flower over the correct eye, unmirrored in every beat). Plates: the 1792×1200
(3:2) plates were scaled to 1280 wide and cropped to the 1280×720 stage (crop y 55–775
of 857) — logged here because the crop choice is a framing decision.

**Music:** Mango's Tension (142 s master, trimmed to the scene, −2 s fade at the tail,
0.85 volume) rides the whole scene including the exterior beat, per Ryan's sound
ruling (fade the vocal, ride the instrumental through the whole scene).

## Gaps & flags (honest list)

1. **Alton's sung vocal absent** — Suno download quota until 2027-01-25. Beat 14 rides
   the instrumental, per Ryan's ruling. Vocal fades in at the final mix.
2. **Medium Rare's beat-18 line is silent** — no rendered clone of this scene's line
   exists locally (Ryan's raw takes are on file; the line was never cloned). Timing is
   held exactly (8.0 s) as a scratch gap. Voices never block the draft.
3. **No dialogue voices** for beats 3–16 — sync draft is timed to the beat sheet only;
   mouth/voice sync is explicitly post-draft work.
4. **No mouth flap, no blink** — state variants are excluded by the engine adapter
   (above). Zero's blink patch and all flap states wait on variant support in the
   engine or a layer-state mechanism.
5. **No IK in the engine** — FK only (rigid parts, no mesh deformation), per the repo
   README's own limitations. Beat 15's reach was solved in authoring (above); live IK
   is the Deformation Engine's job, not yet built.
6. **Camera moves live in compositing** — the engine has no moving camera; push-in/pan
   were applied at the assemble stage (the stage the README assigns them to, its
   `pipeline/ri.py` role) using the guard-verified windows. Push-ins are rendered with
   ffmpeg zoompan, which can shimmer slightly at pixel level.
7. **Package art note:** `wrapped-package-v1.webp` depicts a twine-tied conch, not a
   paper-wrapped parcel. It is the art filed under that name in the production package
   and was used as-is; flagging in case the props pass named it loosely.
8. **Map placement note:** at prop-offsets' (640,490) the map lands on the floor plane
   in the plate's perspective rather than on the booth tabletop; Paka's entrance path
   crosses its spot (visible in beat 5 — her feet pass the map's corner). The offsets
   are Ryan's record and were not moved; flagged for the next pass.
9. **Beat 17's smiles are not expressed** — mouth variants are out of the engine (gap
   4); the beat plays on staging and the upside-down map.
10. **Zero is mirrored in beats 15–17 only** (to face Paka in the standoff); unmirrored
    in 8–11 (facing her at the bar). One mirror change at the standoff, reads as a
    turn. Paka is never mirrored (flower-side lock). Kimo and Kainoa are mirrored in
    booth/standoff beats per formations.yaml `facing: left`.
11. **Guyz' arms stay at rest** in all poses — Kimo/Ku/Kainoa's arm chains in the
    rebuilt rigs have degenerate geometry (pivots outside the canvas, sliver hands
    from the candidate sheets), so rotating them was judged unsafe. Legs, torsos and
    heads pose normally. Seated poses are FK leg folds (thigh +72°, shin −68°).
12. **Entrances are slides**, not walk cycles (`__dx` translation, linear ease) —
    sync-draft staging; walk cycles are keyframe-stage work under the MAIN RULE.
13. Beat 1's Gold Stars are not staged (beat sheet rigs = [] and Alton is O.S. by
    design); the exterior is a plate hold with the underscore.

## Training undisturbed — confirmation

Checked before, during, and after the run: `train.py` alive throughout. During the
run window the training queue advanced on its own schedule — Zero's LoRA finished
(`rooster_zero_run` output present) and Alton's started (train.py on
`alton-sdxl-lora.json`, GPU 92% at last check). All draft processes were CPU-only and
niced to 15; the render never touched the GPU or ComfyUI.

## Files

- `DRAFT-1-SYNC.mp4` — this folder (also on the pod at `/workspace/draft1/out/`).
- `draft1-payload/` — adapter rigs, shot JSONs, background composites, `camera.json`
  (guard-final windows), `guard-report.json` (per-beat verdicts), `reach.json`
  (beat-15 solve record). Pod copies under `/workspace/draft1/` (`rigs/`, `shots/`,
  `out/beat*.mp4` per-beat engine renders, `out/seg*.mp4` camera-applied segments,
  `render.log`).
