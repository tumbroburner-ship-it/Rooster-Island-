# REBUILD RESTORE — the normalized sprites, recovered (2026-12-29)

## What was lost

The roster rollout's normalization step wrote its sprites to
`/tmp/roster/norm`. /tmp died; the sprites died with it. The finished
rigs (parts, rig JSONs, PSDs in this folder) were never at risk —
only rigbuild's *inputs* were gone, so no spec rig could be rebuilt.

## The reconstruction (`normalize.py`, sprites in `rigs/norm/`)

The normalization was reverse-engineered from the shipped rigs
themselves — their gate1 silhouette counts and part-union bounding
boxes are the fingerprint record:

1. **Extraction** — the ink-barrier flood fill proven on Zero
   (`build_zero_rig.py`): ink = luminance < 110, dilated ×2; the
   silhouette is the interior the ink seals off from the border;
   alpha ramps with distance from the edge (dist × 90).
2. **Placement** — crop to the solid bbox, scale so bbox height =
   690 px, paste horizontally centered, bottom edge at y = 709
   (a full-height character spans y 20..709 — confirmed against
   every shipped rig's part-union bbox).
3. **Resampling** — BILINEAR (exact silhouette matches on 11 rigs
   rule out LANCZOS/BICUBIC).
4. **Shared cards** — charley/johnny separate by connected
   component and each fits 690 alone. Mona/Ika are one merged
   component (they hold the same map): split by nearest-seed
   assignment (anatomical seed bands in `normalize.py`), then ONE
   shared scale from Mona's fit, so the pair keeps its card scale
   lock — Ika lands 625 px tall in the shipped rig.

`rigbuild.py` now reads `rigs/norm/` (no /tmp path). Regenerate any
time with `python3 normalize.py [name ...]`.

## Verification — sprite silhouettes vs shipped gate1

(after each spec's exclusions; shipped = `gate1.silhouette_px`)

| result | rigs |
|---|---|
| exact (diff 0) | ronrico, yni, cat, harmony, charley, iau, tackle, alton, gstbone, honu, unka |
| within ±600 px (≤0.35%, edge noise) | dig +398, brine +128, paka +312, manx +488, erv +462, block +483, lulu +440, gsbass +358, gsguitar +297, gsdrums +329, gssax +469, gstpt +301, chico +314, chey +332, jackson +587, mona −426 |
| moderate | johnny +1084 (0.66%) |
| DIVERGENT | ika −7666 (6.8%) — see below |

## Verification — full rebuilds (into `rebuild-check/`, shipped rigs untouched)

All 29 spec rigs were rebuilt end-to-end with the restored sprites:

- **27 of 29 rebuild cleanly**: complete part sets, layer manifests
  validate (`layer_manifest.validate_rig`), rest orders and pose
  overrides identical to shipped. 11 rigs (ronrico, yni, cat,
  harmony, charley, iau, tackle, alton, honu, unka, gstbone) are
  part-for-part pixel-count identical to the shipped rigs.
- **Proof rigs** (per the repair order):
  - **dig** (plain): 13/13 parts, manifest valid, max part drift
    127 px (from the +398 sprite edge diff); gate1 gt8 310 vs
    shipped 304.
  - **block** (crossed-arm; uncross_* overrides): 13/13 parts,
    overrides identical to shipped, rest recomposite pixel-perfect
    against its sprite (gt8 = 0, max = 0 — same as shipped).
  - **gstbone** (post_build_parts): PERFECT — rigbuild +
    `split_gstbone_slide.py` + `migrate_rigs.py` reproduced all 15
    parts **pixel-identical** to the shipped PNGs, gate1 /
    completion / skirt numbers identical, `prop_slide` registered.
- **mona — DIVERGENT (named, not overwritten).** Rebuild drops the
  `flower` part (EMPTY PART) and her head part drifts 7390 px.
  Cause: her thin tail-feather tips leak out of the flood-fill
  extraction, narrowing her sprite's bbox; because placement centers
  on the bbox, the whole sprite sits ~40 px right of the shipped
  geometry and the fixed claim polygons miss the flower. Her shipped
  rig stands; her sprite is a close-but-shifted reconstruction.
- **ika — DIVERGENT (named, not overwritten).** Rebuild drops
  `scrunchie` (114 px shipped) and `tail` (14 px shipped); head
  drifts 6333 px. Cause: her crest feather tips are open strokes the
  ink barrier cannot seal — there are no extractable pixels above
  native y = 289 in her zone, but the shipped sprite's crest reaches
  ~30 native px higher (her shipped sprite is 625 px tall; the
  reconstruction is 606). The original session evidently patched
  the crest by a step not recoverable from the card alone. Her
  shipped rig stands.

## The rule, locked

CUTOUT-PROGRAM.md §(e) now carries the save-everything rule: all
intermediates live under the project tree; /tmp is for scratch that
may die, never for inputs. The other /tmp storage paths found in
animator-program/ and still-maker/ were moved into the project
(rigbuild debug renders → `rigs/qc/`, grip-pose outputs →
`rigs/grip-work/`, bend-test frames → `rigs/frames-bend-test/`,
sequencer frames → `animator-program/frames/`, Blazer preview →
`animator-program/assets/`; stale `/tmp/rigv2/venv` docstring paths
now point at `animator-program/.venv`; the still-maker RUNBOOK
dry-run example writes into `still-maker/candidates/`). Left as-is,
named here: the frozen audit packets (`claude-audit-packet/`,
`claude-audit-packet-v2/`) still contain the old code copies — they
are audit evidence, not working files; and historical mentions in
BUILD-STATUS.md / AUDIT-2026-12-28.md (e.g. `/tmp/comfy_forward2.py`,
the relay script that was never committed — still lost, still
noted in the audit; and the `/tmp/layout/` pose/composite scripts,
whose work survives in committed form as `rigs/pose_zero_grip.py`
and `rigs/build_rigged_layout.py`) are records of what happened,
not live paths.
