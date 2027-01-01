# A LOVE NOTE — RUNPOD RENDER BUNDLE

Built 2026-12-31. Machine-readable twin: `bundle-manifest.json`
(every asset with sha256, the gate results, the gaps). Paths below
are relative to `~/workspace/rooster-island/`.

## TIMING — THE MUSIC IS THE ONLY TIMING (Ryan's ruling, 2026-12-31)

**"The music is the only timing — this is the mouth sync and moving
in a singing way."** There is NO dialogue timing in this piece. The
master track — `bible/music/a-love-note-MASTER.mp3`, "A Love Note"
**Cover Take 1** (chosen by Ryan 2026-12-27; verified 124.000s,
matching the picture to the frame) — is the sole timing authority
for the render:

- **Mouth sync** = the master's vocal line: flap is driven per
  frame by `work/vocal-envelope.json` (level computed from the
  master), with mouths forced closed inside the seven confirmed
  dead-air windows W1–W7 (already zeroed in the envelope).
- **Singing movement** = performance keyed to the phrasing in
  `vocal-beat-map.json` — 37 phrases measured off the master itself
  (breath dips in the vocal band inside the spectrogram-verified
  vocal regions of `FLOW-DEADAIR-SPEC.md`), with held notes and
  who-is-on-camera per phrase. Every shot in `shots.json` carries
  its phrases, its dead-air windows, and its singing-movement spec
  (sway on the phrasing, mic gestures at phrase onsets, held-note
  postures, closed-mouth listening beats in the windows).
- Shot boundaries are cuts in the picture, never in the music. The
  master muxes at assembly and is never touched by the render.
- S01 (intro) and S14 (outro) contain NO vocal and no phrases —
  nobody sings into them.

## What the render consumes

| Bundle slot | Source of record |
|---|---|
| Code (entry) | `love-note-rebuild/render_lovenote.py` — corrected 2026-12-31 (see below) |
| Code (rig engine) | `animator-program/rigs/render_rig_v2.py` + `layer_manifest.py` (canonical studio copies) |
| Shot data | `love-note-rebuild/shots.json` — all 14 shots: layer stacks in order, placement, camera, mouth sync, singing movement |
| Vocal beat map | `love-note-rebuild/vocal-beat-map.json` |
| Flap driver | `love-note-rebuild/work/vocal-envelope.json` |
| Plate (every shot) | `side-projects/yni-lounge-video/stills/approved/LN-00-stage-plate.webp` (1920×1088) |
| Foreground clone | `love-note-rebuild/foreground/LN-00-stage-plate__fg-mic-stands.png` — S02, S05, S07, S08, S10, S11 |
| Handheld mic prop | `love-note-rebuild/props/microphone-handheld.png` — S04, S06, S09, S12, S13, S14 |
| Silhouette source (S08) | `…/stills/approved/LN-10-silhouette-over-band.webp` |
| Negron overlay (S02, edit) | `…/stills/approved/LN-12-front-face-blue.webp` |
| Title font (S01 overlay) | `bible/music/title-font/LuckiestGuy.ttf` |
| Rigs | the four FULL-RES packages, `animator-program/studio/rigs/{yni, yni-green, yni-red, yni-yellow}/fullres-v1/` |
| Audio master | `bible/music/a-love-note-MASTER.mp3` (assembly only) |
| LoRAs | see table below |

## Staging map (how the bundle lands on the pod)

```
<staging>/
  render_lovenote.py        <- love-note-rebuild/render_lovenote.py
  vocal-envelope.json       <- love-note-rebuild/work/vocal-envelope.json
  assets/
    LN-00-stage-plate.webp                  <- approved stills
    LN-10-silhouette-over-band.webp         <- approved stills
    LN-12-front-face-blue.webp              <- approved stills
    LuckiestGuy.ttf                         <- bible/music/title-font/
    LN-00-stage-plate__fg-mic-stands.png    <- love-note-rebuild/foreground/
  rigs/
    render_rig_v2.py, layer_manifest.py     <- animator-program/rigs/
    <char>.rig.v2.json        ADAPTER manifest (recipe below)
    <char>-parts/*.png        byte-identical copies of the package parts
```

**Adapter recipe (manifest-only, per NO DOWNSCALE DERIVATIVES):**
copy each full-res package's manifest; rewrite each part's `file`
from `parts/<name>.png` to `<char>-parts/<name>.png`; copy the part
PNGs byte-identical (sha256-verified at staging time — the
2026-12-31 staging run verified 114/114). Nothing is resampled,
resized, or re-encoded. The old `work/pod-bundle/` staging (720
packages) is superseded and must not be used.

## Corrections baked into this package (2026-12-31)

1. **Stand positions** — REBUILD-MAP, `render_lovenote.py` STANDS,
   and `shots.json` now use the occlusion audit's measured POLE
   positions (x = 0.286 / 0.414 / 0.547 / 0.679 → canvas
   732 / 1060 / 1400 / 1738). The old base-center numbers sat
   ~0.015–0.023 of frame width right of the painted poles.
2. **Foreground layer wired in** — S02, S05, S07, S08, S10, S11
   carry the mic-stands clone over the performers, in `shots.json`
   and in the code (`foreground: True` on the coded wides; the
   clone is cover-transformed identically to the plate so it lands
   on its own pixels).
3. **Handheld mic cut** (REBUILD-MAP Gap 1, Ryan's go) — see
   REBUILD-MAP; assigned on hand_R in all six solo shots.
4. **Full-res only + per-rig canvas** — the renderer now sets the
   loader canvas from each rig's own `master_canvas`. Proven
   necessary: at the old fixed 720 square, every part below y=720
   was silently dropped (the Guyz rendered legless in the test).
5. **Mouth-variant fallback** — if a package lacks the selected
   mouth state (yni-yellow has no `mouth_half`), the code falls
   back to the nearest available state or the rest pair; it never
   invents a part and never crashes.
6. **Grounding/shadows/__dy specced per shot** in `shots.json`:
   floor-locked contact shadows at the soles; __dy = 0 throughout
   (nobody seated, raised, or airborne in this piece).

## LoRAs (cast)

| Color | Character | Trigger | Status |
|---|---|---|---|
| BLUE | Keone | `rooster_keone` | **PRESENT** — `rooster-island-lora/lora-output/rooster_keone_lora.safetensors` (sha256 in manifest) |
| GREEN | Ku | `rooster_ku` | PENDING — in the training queue at the 2026-12-31 audit |
| RED | Kimo | `rooster_kimo` | PENDING — training (~75% at the audit); a 0-byte placeholder in lora-output is not a LoRA |
| YELLOW | Kainoa | `rooster_kai` | PENDING — in the training queue at the audit |

Per the LoRA production rule, the LoRAs generate artwork and the
rigs control movement — they ride along in the bundle; the render
does not depend on the pending three.

## Preflight gate (payload gate, run 2026-12-31)

All 12 checks PASS (full text in `bundle-manifest.json`):

- ☑ every listed file exists, sha256 recorded
- ☑ shots.json valid — 14 shots, 124.0s total
- ☑ foreground clone wired into exactly S02/S05/S07/S08/S10/S11
- ☑ handheld mic assigned in exactly S04/S06/S09/S12/S13/S14
- ☑ vocal beat map: 37 phrases, 7 dead-air windows, no phrases in
  S01/S14 or inside W1–W7
- ☑ foreground clone is plate-sized (zero-offset drop-over)
- ☑ song master verified: 124.000s, the Cover Take 1 master of record
- ☑ rig packages complete: all 114 part files present, every PNG
  matches its manifest bbox
- ☑ no bundle path points at a 720/downscaled source
- ☑ rig manifests load in the staged layout; per-part pixel test:
  zero clipped parts in all four packages
- ☑ adapter part copies byte-identical (114/114 sha256)
- ☑ probe render through the corrected code (S11 + S02) — frames
  in `bundle-qc/`

## Verdict

**BUNDLE READY for the wide shots (S01, S02, S08, S11)** — the code
path is proven end to end by probe render from the full-res rigs.
**The full 14-shot render is held on the named gaps below** — the
first two are Ryan's calls / supervised-cut work, not bundle
defects.

## Named gaps (nothing silently resolved)

1. **CAMERA RULING OPEN (REBUILD-MAP Gap 2).** The Master's
   full-in-frame rule vs v4's close-up grammar. Full staging is
   authored for every shot; `shots.json` carries the v4 camera
   windows as the storyboard of record and flags the tension on
   each held shot (S03–S07, S09, S10, S12–S14). The build does not
   choose between Ryan's two rules.
2. **MOUTH-VARIANT REGISTRATION FAILS on the full-res packages.**
   mouth_half/open/singing do not register against the heads' mouth
   cutouts at assembly — smears and cutout gaps in the probe frames
   (`bundle-qc/face-yni-mouth_singing.png`,
   `face-yni-green-mouth_singing.png`; the old 720 variant,
   `face-OLD-yni-mouth_singing.png`, registers correctly). The
   rest-pair mouths are correct, so a no-flap pass is clean, but
   flap as specced needs a supervised variant re-cut — same queue
   as the eye states. This is the one defect the probe exposed
   that Ryan has not seen yet.
3. **eye_closed parts absent in all four packages** — no blink;
   S03/S14's eyes-closed performances can't be performed as
   boarded. Supervised cut, Ryan's queue.
4. **yni-yellow mouth_half missing** — code fallback in place
   (item 5 above).
5. **LoRAs pending** for Ku, Kimo, Kainoa (table above).
6. **Hold-zoom variance** — REBUILD-MAP says z=1.05 for the wides;
   the code's hold uses z=1.0 (the full plate). `shots.json`
   carries the map's 1.05. Reconcile at render time; flagged, not
   silently resolved.

## RULING — camera (Ryan, 2026-12-31 18:48 HST): Gap 2 CLEARED for Love Note only. The held shots render on the v4 close-up windows as boarded — an exception to the Master's full-in-frame rule for this piece only (it lives on mouth sync; full-body framing makes the mouths too small, especially on phones). Full staging stays authored for every shot, so the exception is reversible without a rebuild. Condition: the mouth-variant re-cut must pass registration at CLOSE-UP size, and the close-up crops must be checked for softness at the punch-in.

---
**QUARANTINE NOTICE (2026-12-31):** the renderer named in this bundle (`render_lovenote.py`) and the Godot port's generator/assembler (`godot/gen_lovenote_godot.py`, `godot/assemble.py`) were QUARANTINED under Ryan's code-audit protocol. Do not run them. See `animator-program/quarantine-code/QUARANTINE-LOG.md`.
