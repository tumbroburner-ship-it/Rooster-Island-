# YNI Guyz 2D Cutout Rigs (v2)

Newly built 2D cutout character rigs for the four YNI Guyz singers from *Rooster Island*, created from the existing group and closeup art for Godot rig animation and Showstopper musical performance tests.

## Characters

| Rig ID | Character | Distinguishing Features | Master Canvas |
|---|---|---|---|
| `yni-blue` | BLUE | Medium build, confident smile, dark bangs under straw fedora, blue hibiscus aloha shirt | 720×720 |
| `yni-green` | GREEN | Tall slender build, long neck & elongated snout, gentle smile, straw fedora, plain olive-green shirt | 720×720 |
| `yni-red` | RED | Round stocky build, heavy-lidded eyes, straw fedora, wide-open red-orange hibiscus shirt showing furry belly | 720×720 |
| `yni-yellow` | YELLOW | Medium compact build, grumpy scowl, dark bangs + long dark mullet hair, straw fedora, yellow hibiscus shirt | 720×720 |

All four rigs share a `720×720` master canvas with feet aligned to the same ground baseline (`y = 685`) and heights scaled to match their relative proportions in `yni-mongooses.jpg`, so placing all four at `scale = 1.0` on the same baseline aligns them automatically.

> Note: These rigs are named `yni-blue`, `yni-green`, `yni-red`, and `yni-yellow`. The legacy shared name `yni` is not reused.

## Source Art

Built from existing *Rooster Island* art:
- Primary group reference: `yni-mongooses.jpg` (from `assets/broadcast-gauntlet/`)
- Closeup & expression references: `LN-02-closeup-blue.webp`, `LN-03-closeup-tall-green.webp`, `LN-04-closeup-red.webp`, `LN-05-closeup-yellow.webp` (plus `LN-00`–`LN-09` from `assets/love-note-video/`)

Intermediate front-facing A-pose character sheets, normalized canvases, build scripts (`prep_grid.py`, `build_rigs.py`, `setup_anims.py`, `composite_preview.py`), and per-character animation JSON are preserved in `animator-program/studio/rig-sources/yni-guyz/build/`. Preview stills and the lineup video are in `animator-program/studio/rig-sources/yni-guyz/preview/`. Rebuild from the repo root of `animator-program/`:

```bash
python3 studio/rig-sources/yni-guyz/build/prep_grid.py
python3 studio/rig-sources/yni-guyz/build/build_rigs.py
python3 studio/rig-sources/yni-guyz/build/setup_anims.py
```

## Rig Structure & Format

Each rig follows the Godot `rig.gd` v2 manifest format (`<name>.rig.v2.json` + `<name>-parts-v2/*.png`):

- **11 animated parts** (back-to-front `rest_z_order_back_to_front`):
  `tail`, `thigh_R`, `thigh_L`, `shin_R`, `shin_L`, `torso`, `upperarm_R`, `upperarm_L`, `forearm_R`, `forearm_L`, `head`
- **Hierarchy**:
  - `root` → `tail`, `torso`, `thigh_R`, `thigh_L`
  - `thigh_R` → `shin_R` (includes foot), `thigh_L` → `shin_L` (includes foot)
  - `torso` → `head`, `upperarm_R`, `upperarm_L`
  - `upperarm_R` → `forearm_R` (includes hand), `upperarm_L` → `forearm_L` (includes hand)
- **Side naming**: Anatomical (`_R` = viewer's left, `_L` = viewer's right), matching `yni.rig.v2.json`.
- **Angle convention**: Degrees, **positive = counter-clockwise** on screen (matching `rig.gd` / PIL).
- **Joint overlaps**: Circular overlap caps are included at shoulders, elbows, knees, neck, hips, and tail base so normal performance rotations stay solid.

## Open-Mouth Singing Variant (`head_sing.png`)

Each `<name>-parts-v2/` folder includes `head_sing.png`, registered pixel-for-pixel to the exact `bbox_master` of `head.png`.

To trigger open-mouth singing in Godot (`anim.gd`), attach `head_sing.png` as a `layer_states` prop parented to `head` and listed directly after `head` in `order`, and include a `rest` layer state to close the mouth on subsequent keys:

```json
"layer_states": {
  "rest": {
    "order": ["tail","thigh_R","thigh_L","shin_R","shin_L","torso","upperarm_R","upperarm_L","forearm_R","forearm_L","head"]
  },
  "sing": {
    "order": ["tail","thigh_R","thigh_L","shin_R","shin_L","torso","upperarm_R","upperarm_L","forearm_R","forearm_L","head","head_sing"],
    "props": [{
      "name": "head_sing",
      "after": "head",
      "parent": "head",
      "file": "yni-blue-parts-v2/head_sing.png",
      "bbox_master": [256, 95, 458, 283]
    }]
  }
}
```

## Starter Poses

Starter poses live in `animator-program/studio/poses/yni-blue.yaml` (and the matching green, red, and yellow files). The source library is `animator-program/studio/rig-sources/yni-guyz/yni-starter-poses.json`: six starter poses per rig (`rest`, `arms_wide`, `sway_left`, `sway_right`, `sing`, `wave`) plus each rig's `sing_layer_state` definition.

## Validating & Rendering in Godot

```bash
cd animator-program/godot-rigs
export GODOT=/path/to/godot

# real part art; omit --placeholder
./render.sh \
  ../studio/rig-sources/yni-guyz/build/anim_yni-blue.json \
  out/yni-blue.mp4
```

Add `--validate` to verify manifests and part dimensions without rendering. The default `--rigs` folder is `../studio/rigs`.

## Known Limitations

- Forearms and hands are combined (`forearm_R`/`forearm_L`), as are shins and feet (`shin_R`/`shin_L`).
- Large upward arm raises (`>55°`) can expose a small wedge notch at the outer underarm hem of the short sleeve due to rigid sleeve rotation.
- `head_sing.png` provides a single open-mouth singing shape (not full multi-viseme lip sync).
