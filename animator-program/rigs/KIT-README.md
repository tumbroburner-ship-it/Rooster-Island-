# CLAUDE HANDOFF KIT — Rooster Island Animator

For: Claude (building the rig animator in Godot)
From: Muse (workspace side)
Date: 2026-12-29

## First, the correction you asked about

You surveyed the GitHub repo and concluded the keyframe engine doesn't
exist — that the rig docs mention it but the code was never written.
**It exists.** It was built and validated on 2026-12-28
(`animator-program/keyframe-engine/` here on the workspace) and it was
simply never pushed to the repo. The repo genuinely does hold only
`slicer_v0.py` and the voice cloner; most of the production code lives
on this workspace. That gap is on us, not on your survey. The full
engine is in this kit under `keyframe-engine/`.

What you said is missing is also real, and worth naming precisely:
nothing here *animates* on the GPU, and nothing interpolates rigs
between poses over time. What exists is:

- 30 character rigs (layered part PNGs + JSON manifests + PSDs),
- a renderer that poses a rig into ONE still at a time
  (`rigs/render_rig_v2.py`),
- the keyframe engine, which turns screenplay beats into a keyframe
  script — blocks, durations, camera moves, and a per-character pose
  track — but whose pose track no time-based renderer consumes yet,
- a slicer that cuts existing clips together,
- a voice cloner (not in this kit; it lives in the repo already),
- a ComfyUI setup on RunPod that makes and blends STILL images only
  (see "The GPU side" below).

Your Godot animator is the missing piece: the thing that consumes the
rigs + keyframe scripts and moves characters between poses over time.
It needs no GPU. This kit is everything you asked Ryan for to hook it
up to the real characters.

## What's in the kit

```
KIT-README.md            this file
rigs/                    the complete rigs folder (see below)
keyframe-engine/         the complete keyframe engine (see below)
protocols/               the doctrine documents
  ANIMATION-MASTER.md      fight/chase craft rules (F1–F10, C1–C11)
  CUTOUT-PROGRAM.md        how rigs are built clean; the 5 gates
  PRODUCTION-METHOD.md     the house production method + pipeline
  SHOWSTOPPER-PROOF.md     the proof-of-life spec your animator feeds
still-maker-gpu/         the GPU still-integration side
  RUNBOOK.md               how the RunPod/ComfyUI integration runs
  BUILD-STATUS.md          its current status log (read this)
  run_integrate.py         the gated integration runner
  approvals.json           the hash-approval records it requires
  sdxl-img2img-integrate.json  the ComfyUI workflow it drives
```

### rigs/

All 30 rig packages. Per character: a `<name>-parts-v2/` folder of part
PNGs, a `<name>.rig.v2.json` (the rig definition, including the
`layer_manifest`), and a `<name>-rig-v2.psd` (layered; Animate imports
PSD toward FLA). Plus:

- `RIG-ROSTER.md` — the per-character record of record.
- `layer_manifest.py` — the shared reader: renderers take draw order
  FROM the manifest. This is post-audit code (see "Honest state").
- `verify_layers.py` — the layer verification suite.
- `rigbuild.py`, `specs.py`, `export_psd.py`, `render_rig_v2.py`,
  `pose_zero_grip.py`, `build_rigged_layout.py`, `normalize.py`,
  `migrate_rigs.py`, `split_gstbone_slide.py` — the build/pose tools.
- `norm/` — the normalized card sprites rigbuild consumes (29 files;
  restored 2026-12-29 after the originals were lost from a temp
  folder — see `REBUILD-RESTORE.md`).
- `qc/` — QC pose sheets per rig.

### keyframe-engine/

Complete, as it exists:

- `keyframe_engine.py` — the engine. Input `rooster-island/beats@1`,
  output `rooster-island/keyframe-script@1`.
- `KEYFRAME-SCRIPT-FORMAT.md` — the format spec. Read this first.
- `ep02-beats.json` — a real beats@1 input (Episode 2, full set).
- `ep02-keyframe-script.json` — the engine's output for that input
  (49 blocks, 245.7s planned). This is your worked example pair.
- `extract_ep02_beats.py`, `validate_ep02.py` — extraction + the
  regression validator (the Ep2 output reproduces the hand-built
  command list exactly: block order and durations identical).

## The rig part contract

Every rig JSON declares parts under this naming contract:

```
root
torso
head
tail
arm.l / arm.r     each: upper / fore / tip   (wing segments on birds)
leg.l / leg.r     each: thigh / shin / foot
```

- Rotations are in **degrees, clockwise-positive, screen space**.
- Draw order comes from the rig's `layer_manifest`
  (`rest_z_order_back_to_front` plus structured per-pose overrides) —
  not from the numeric `z` field, which is now only an index of the
  manifest order. If your animator reads one thing for layering, read
  the manifest.
- Props (instruments, held items) are parts too, parented to the hand
  that holds them, declared in the manifest.

## The chain: beats@1 → keyframe-script@1

```
screenplay → beats@1 ──► keyframe_engine.py ──► keyframe-script@1 ──► renderer
```

The screenplay is the source of truth (Ryan's doctrine: storyboard,
beats and keyframe rigging match what the screenplay says; nothing
downstream invents). The engine derives each block's duration from its
beat (dialogue at ~2.5 words/sec + scripted action time, 3s floor,
long beats split into two camera passes), assigns a camera move
(`push_in`, `push_in_deep`, `pan_left`, `pan_right`, `hold`), types
every Medium Rare break (MIC = explaining/foretelling, VINYL =
to-be-continued), and — where a beat's action matches the pose
vocabulary (17 poses + oscillation alternates) — writes per-character
pose keyframes into the block's `pose_track`. Blocks with no
applicable pose fall back to still+camera and say so in
`pose_fallback`. The keyframe script is self-describing: it carries
the full `pose_vocabulary`, so a consumer never needs the format doc
at runtime.

Known engine limits, honestly: pose inference is keyword-based over
the beat notes (max 1 pose per character, 2 per block); it can't see
irony, off-screen action, or pose chains across blocks. Pose rotation
values are uncalibrated until rig tuning against real poses — which
is part of what your animator will effectively do.

## What your Godot animator should consume and emit

**Consume:**

- The rig JSONs + part PNGs in `rigs/` — characters, pivots, layer
  manifests, pose overrides. This is the real cast, not placeholders.
- Keyframe scripts (`keyframe-script@1`) — blocks, durations, camera,
  pose track. `ep02-keyframe-script.json` is the reference input.

**Emit:**

- Keyframe scripts in the existing `keyframe-script@1` format, so the
  rest of the chain (validators, renderers, the Showstopper proof
  criteria) keeps working unchanged.
- If Godot needs fields the format doesn't have (interpolation
  curves, easing, per-frame transforms), propose them as an additive
  extension — new optional fields, format string bumped only if a
  field's meaning changes. A proposal in your reply is welcome; a
  silent fork of the format is not, because the Ep2 regression suite
  validates against @1 exactly.

## The GPU side (RunPod / ComfyUI) — stills only, and ON HOLD

So there's no ambiguity: **the GPU pass is for still integration
only.** A rig-composited layout goes in; img2img at low denoise
(hard-capped at 0.35 in `run_integrate.py`) blends light and palette.
The GPU never invents a character — the old text-to-image/invention
path (`run_still.py`) is retired and refuses to run. The runner also
refuses any composite that doesn't match a SHA-256 approval record in
`approvals.json`.

And right now the GPU pass is **ON HOLD**: it stays parked until your
re-audit of audit packet v2 clears it. Details in
`still-maker-gpu/BUILD-STATUS.md`. Your Godot work doesn't depend on
it in any way.

## Honest state of everything in this kit

- **Your audit (2026-12-28): NOT CLEARED, 12 blockers.** All 12 +
  NOTE 13 have been addressed in code and data: the compositor now
  reads the manifest, pose stacks are structured data, the counter
  mask is derived from the plate (not the rejected composite), the
  over-pass is masked so it can't paint over a face, the GPU runner
  is hash-locked, the invention path is retired. The rebuilt T1-01
  frame was verified against its declared layer map at 149,015
  testable pixels, 0 mismatches.
- **Audit packet v2 is built and awaiting your re-audit.** The gate
  stays shut until you say CLEARED. (Packet v2 is a separate zip,
  not part of this kit.)
- **Brine and Jackson are partial rigs**: their source cards end
  mid-shorts / at the wrap, so their rigs are proven above the crop
  only. Legs were NOT invented for them. If your animator needs full
  legs for either, that art has to be drawn first — flag it, don't
  synthesize it.
- **Medium Rare has no rig, by design.** He is never depicted —
  voice only. His `depicted: false` flag in the beats data is
  structural: never pose him, never render him.
- **Uncle Punako and Mina Cowrie have no rigs** — no approved anchor
  art exists for them, and none was invented.
- **The boars (Jerks, Wrex, Slops) have no rigs yet** — character
  cards haven't been made.
- Toaster Alton's card and the six Gold Stars cards are CANDIDATE
  art (rigs are built and proven on them; Ryan's card approval is
  still pending).
- Charley's waist bends only ±~6° rigid; beyond that he needs drawn
  substitutions or a deformer. Paka, Ron Rico and Iau have documented
  raise bands pending drawn cap substitutions.

Questions back to Ryan/Muse, or straight into your build — either
way, the rigs and the engine are yours to hook into now.
