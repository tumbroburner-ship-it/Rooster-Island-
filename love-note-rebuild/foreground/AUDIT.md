# "A Love Note" — Occlusion Audit & Foreground Clones

Built 2026-12-31 (Ryan's order). All 14 shots of the rebuild storyboard
(`STORYBOARD-FROM-V4.md`, 124s) audited against `REBUILD-MAP.md` and the one
approved plate, LN-00 (`side-projects/yni-lounge-video/stills/approved/LN-00-stage-plate.webp`,
1920×1088 — the approved stage plate per REBUILD-MAP).

**Result: 14 shots audited · 6 occlusion shots · 1 clone delivered · 1 gap (cross-referenced).**

## The clone

**`LN-00-stage-plate__fg-mic-stands.png`** — all four mic stands cut from the
LN-00 plate itself (heads, poles, cables, base discs), plate-sized
(1920×1088), transparent, zero offset. One clone serves every shot below:
the close and two-shot framings are camera windows into the same
plate + rig composite.

The drum kit (stage-left) and keyboard (stage-right) in the plate are
backdrop dressing BEHIND the singers — the Guyz never go behind them in this
staging — and the stage apron is below the feet line. Neither needs a clone.

## Occlusion shots

| Shot | Characters | Occluder | Clone | Status |
|---|---|---|---|---|
| S02 | all four Guyz at their stands (wide) | mic stands | LN-00-stage-plate__fg-mic-stands.png | PASS |
| S08 | all four at their stands (wide) | mic stands | LN-00-stage-plate__fg-mic-stands.png | PASS |
| S11 | all four at their stands (wide) | mic stands | LN-00-stage-plate__fg-mic-stands.png | PASS |
| S05 | two-shot pair sharing one stand mic | mic stand | LN-00-stage-plate__fg-mic-stands.png | PASS |
| S07 | two-shot pair sharing one stand mic | mic stand | LN-00-stage-plate__fg-mic-stands.png | PASS |
| S10 | all four clustered at ONE stand mic | mic stand (+ mutual overlap — draw order) | LN-00-stage-plate__fg-mic-stands.png | PASS |

## Per-shot accounting (all 14)

- **S01** — empty stage, nobody on it. No occlusion.
- **S02** — occlusion (above). The Negron overlay is an edit effect, not occlusion.
- **S03** — Blue front face; no mic in frame. No occlusion.
- **S04, S06, S09, S12, S13, S14 (solos)** — the singer holds a handheld
  vintage mic in front of himself. That mic is a PROP, not plate art — see Gap.
- **S05, S07** — occlusion (above).
- **S08** — occlusion (above). The giant silhouette is a backdrop layer
  BEHIND the performers — the opposite of occlusion (REBUILD-MAP Gap 3 method).
- **S10** — occlusion (above) + draw order for the mutual head overlap.
- **S11** — occlusion (above).

## Gap

**Handheld mic (S04, S06, S09, S12, S13, S14).** The solos' handheld vintage
mic is not in the plate and no approved prop file exists. This is
REBUILD-MAP Gap 1: a paper-doll cut of one stand mic from LN-00 has been
proposed and awaits Ryan's OK. NOT cut in this job — cross-referenced, not
invented.

## Measurement note (for the rebuild)

The stands' true pole positions measured on the plate itself are at
x = 0.286 / 0.414 / 0.547 / 0.679 (fractions of frame width) — about
0.015–0.023 LEFT of the stand positions in REBUILD-MAP's 2560-wide placement
canvas (0.301 / 0.434 / 0.570 / 0.702). The clone is cut from the plate, so it
aligns with the plate; if the Guyz rigs are placed by the map's numbers, the
singers will stand slightly right of their painted stands. Flagging for the
rebuild's placement pass.

## QC notes

QC'd over magenta and composited over the plate with a darkened test figure
beneath (`qc/`). Known minor artifacts, all the plate's own line work at the
plate's own seams: short segments of the backdrop/floor boundary line remain
attached where each cable crosses it (they sit exactly on the plate's line),
and the stands' outlines carry their painted ink. No backdrop panel, floor,
or instrument pixels are in the clone.
