# Rooster Island — Vector Library Manifest

Built 2026-12-29 with the proven VTracer palette-locked pipeline (see `../VECTOR-FLA-PLAN.md`). Every SVG uses ONLY its character's palette colors (script-verified: zero non-palette fills in all 156 SVGs). Nothing was flipped — parts keep the boards' orientation exactly.

Pipeline notes (deltas from the proof, all learned on Zero and applied throughout):
- **Palette = union of the turnaround + face sheet.** The two art generations have shifted colors (e.g. Zero's cream differs between board and sheet); a board-only palette visibly mis-colors face parts. Merge radius 12, cap 18 colors.
- **Alpha by silhouette, not flood fill.** Ink mask (min-channel < 238) dilated 2px, holes filled, eroded 2px. The flood method left a 2-3px white JPEG fringe around parts on these sheets; the silhouette follows the ink outline's outer edge and is fringe-free.
- **Views split by connected components**: the 4 largest ink components are the figures; smaller components are assigned to the figure whose expanded bbox contains them.
- **VTracer stacked-mode bug guard**: if a trace's alpha coverage vs the source mask scores IoU < 0.92, the part is re-traced in cutout mode and the better result kept (mode + IoU in stats.json).
- Builder: `_tools/build_library.py` (rerunnable per character); registration tuner: `_tools/tune_restack.py`.

Per character: `turnaround.svg` (whole board) · `views/` (per-view body SVGs, transparent) · `face/` (part SVGs, transparent) · `palette.json` · `stats.json` (full trace record) · `registration.json` (restack placement, where applicable) · `previews/` (turnaround side-by-side + face restack) · `src/` (the exact bitmap crops traced from).

## zero

- Palette: 13 colors — #ffffff, #fbf3e0, #1e1915, #cb5234, #7b5d50, #d8703c, #7c6e62, #e9c995, #6c392a, #080504, #e9a358, #fcf1cd, #55504b
- Turnaround: 234 paths, 11 colors, 373.7 KB
- Views (4): view-front 92p, view-three-quarter 97p, view-profile 83p, view-back 57p
- Face parts (22, 245 paths total): base-head 6p, eyes-weary 15p, eyes-wide 14p, eyes-angry 19p, eyes-squint 13p, eyes-closed 7p, eyes-happy 9p, eyes-winking 11p, eyes-brows-raised 20p, brows-flat 10p, brows-furrowed 14p, brows-wavy 16p, brows-determined 22p, brows-worried 25p, beak-smirk 5p, beak-grumble 4p, beak-gasp 5p, beak-whistle 5p, beak-grin 6p, beak-snarl 6p, beak-flat 4p, beak-open-shout 9p
- Note: Face sheet and board come from two art generations with shifted colors — palette is their union (13 colors).
- Note: Thin eye-outline segments can lose 1-2px anti-aliased pixels (visible only at 3x zoom); same accepted-loss class as Brine's proof.
- Note: Two tiny cheek-hatch marks on the board trace render as small color smudges under the front figure's eyes.
- Note: Registration (registration.json) reuses the proof's Brine-style placement; the labeled sheet's reference faces confirm it.

## paka

- Palette: 18 colors — #ffffff, #333333, #f6b43b, #f3e5cb, #151413, #e9b54b, #5d5240, #f8e6b0, #f0a738, #2a2318, #7c502d, #0f0c0a, #514333, #a56f4a, #f1ebda, #755e47, #dcc99d, #c4a36c
- Turnaround: 129 paths, 13 colors, 264.9 KB
- Views (4): view-front 61p, view-three-quarter 81p, view-profile 68p, view-back 45p
- Face parts (9, 101 paths total): base-head 6p, eye-half-lid 11p, eye-round 14p, eye-squint 13p, eye-closed 6p, beak-closed 12p, beak-open 14p, beak-wide-open 15p, beak-frown 10p
- Note: Flower sits over her LEFT eye in front view, as drawn on the board — nothing flipped.
- Note: Palette hit the 18-color cap: board + sheet span two art generations (black body reads as several near-blacks).

## ron-rico

- Palette: 18 colors — #ffffff, #2c2b30, #c85c23, #100f0e, #ed9d32, #e07e30, #a76b46, #553d33, #e6b267, #37221d, #343338, #f8e6b0, #f0a738, #2a2318, #7c502d, #f1ebda, #755e47, #dcc99d
- Turnaround: 251 paths, 15 colors, 444.2 KB
- Views (4): view-front 91p, view-three-quarter 104p, view-profile 73p, view-back 67p
- Face parts (9, 120 paths total): base-head 6p, eye-angry 12p, eye-round 15p, eye-squint 17p, eye-glance 11p, beak-teeth 15p, beak-open 20p, beak-closed 9p, beak-half-open 15p
- Note: Eyepatch and ankle monitor keep the board's orientation exactly (patch over his left eye as drawn).
- Note: Palette hit the 18-color cap (two art generations).

## keone

- Palette: 18 colors — #ffffff, #3b8cb2, #74bcdd, #2c2c1f, #cf9741, #564223, #30220d, #f2eadb, #686653, #2e4446, #8b8f74, #9db5ae, #3d3a34, #eac280, #242116, #809e4d, #a87645, #e5b761
- Turnaround: 227 paths, 12 colors, 383.7 KB
- Views (4): view-front 111p, view-three-quarter 106p, view-profile 93p, view-back 99p
- Face parts (8, 85 paths total): base-head 6p, eye-half-lid 8p, eye-round 9p, eye-squint 11p, brows 24p, muzzle-smile 8p, muzzle-open 12p, muzzle-frown 7p
- Note: Face-part registration is a first-pass eyeballed fit (registration.json) — the combo sheet draws its catalog parts larger than they sit on the reference head, so parts are scaled ~0.72-0.75 in the restack.

## erv

- Palette: 18 colors — #ffffff, #d39b4d, #f0ddb3, #546d58, #36240f, #a16e35, #da9038, #855e30, #494a36, #80744e, #e5cea2, #c68031, #3d3a34, #eac280, #242116, #809e4d, #a87645, #e5b761
- Turnaround: 154 paths, 14 colors, 217.6 KB
- Views (4): view-front 82p, view-three-quarter 75p, view-profile 61p, view-back 67p
- Face parts (8, 176 paths total): base-head 34p, eye-half-lid 15p, eye-round 8p, eye-squint 14p, brows 60p, mouth-flat 8p, mouth-open 17p, mouth-teeth 20p
- Note: Soft-shaded source: base head re-traced at speckle 8 (from 32) to keep the cheek spots; the source's own outline is a soft brown line, so the vector edge is correspondingly soft.
- Note: Mouths re-traced at speckle 10. Registration first-pass eyeballed (scale ~0.8).

## jackson

- Palette: 18 colors — #ffffff, #7b9943, #1e2315, #f6f1de, #5d6d3c, #89a258, #f0e9cb, #3d3a34, #eac280, #809e4d, #a87645, #e5b761, #c89e65, #cfaf7a, #728153, #745a41, #2d3022, #dac59c
- Turnaround: 212 paths, 12 colors, 323.0 KB
- Views (4): view-front 86p, view-three-quarter 79p, view-profile 77p, view-back 83p
- Face parts (8, 128 paths total): base-head 3p, eye-half-lid 15p, eye-round 10p, eye-squint 10p, brows 58p, mouth-closed 8p, mouth-open 9p, mouth-teeth 15p
- Note: Base head is a 3/4 head; restack registration is approximate by construction (first-pass eyeballed, scale ~0.62-0.7).

## country

- Palette: 18 colors — #ffffff, #33342f, #f5f1e5, #161614, #e2dbc7, #3d3a34, #eac280, #242116, #809e4d, #a87645, #e5b761, #c89e65, #cfaf7a, #728153, #745a41, #2d3022, #dac59c, #432f20
- Turnaround: 46 paths, 7 colors, 159.5 KB
- Views (4): view-front 37p, view-three-quarter 38p, view-profile 25p, view-back 30p
- Face parts (8, 72 paths total): base-head 1p, eye-half-lid 6p, eye-round 11p, eye-squint 5p, brows 32p, mouth-nose 5p, mouth-open 7p, mouth-teeth 5p
- Note: Board is the black Meouii cat (Country per Ryan's mapping). Registration first-pass eyeballed (scale ~0.7); the mouth-open part is small and dense — reads muddy at thumbnail size, correct at full size.

## boar

- Palette: 18 colors — #ffffff, #7d4f2c, #1f160e, #4b3626, #f8eec9, #30271d, #967458, #62442c, #343338, #f8e6b0, #f0a738, #0f0c0a, #514333, #a56f4a, #f1ebda, #755e47, #dcc99d, #c4a36c
- Turnaround: 159 paths, 12 colors, 282.4 KB
- Views (4): view-front 89p, view-three-quarter 86p, view-profile 54p, view-back 63p
- Face parts (11, 262 paths total): base-head 11p, eyes-brows-angry 16p, eyes-brows-snarl 22p, eyes-wide 28p, snout-plain 19p, snout-side 54p, snout-tusks 66p, tusks 14p, mouth-closed 8p, mouth-teeth 16p, mouth-open 8p
- Note: Character name unconfirmed — folder labeled 'boar' as instructed.
- Note: Snout crops were taken generously and include a few brow/whisker strokes along their top edge (noted rather than guess-cut, per instructions). Snouts re-traced at speckle 6.

## dog

- Palette: 18 colors — #f5e8d5, #48a9a8, #e98590, #151813, #ceba95, #2e211e, #85877a, #f1d6c0, #ffffff, #d89977, #7a9893, #fdf4e9, #020303, #e8b7a1, #9f7768, #574a43, #bfbeb5, #2e2f2d
- Turnaround: 247 paths, 15 colors, 324.4 KB
- Views: none (see notes)
- Face parts (15, 811 paths total): base-head 54p, head-mouth-grit-teeth 66p, head-mouth-smirk 55p, head-mouth-sneer 62p, head-mouth-ah 68p, head-mouth-ee 64p, head-mouth-oh 58p, head-mouth-pout 66p, head-mouth-tongue-out 61p, eyes-annoyed 42p, eyes-sleepy 66p, eyes-wide-eyed 39p, eyes-squinting 38p, eyes-wink 30p, eyes-raised-brow 42p
- FLAG: no separable views (single-pose character sheet) — turnaround.svg only; the auto-split view-full was a whole-board duplicate and was removed
- Note: Character name unconfirmed (Block or Tackle?) — folder labeled 'dog' as instructed.
- Note: Single-pose character sheet: no separable views exist; turnaround.svg is the board deliverable.
- Note: The face sheet's mouth set is drawn as FULL HEADS (viseme heads), filed as head-mouth-* parts; eyes are a separate strip.
- Note: Soft-shaded source: all head parts re-traced at speckle 12 (from 32). The base head's collar renders desaturated gray-green where the source is teal — a palette-cluster choice, logged as the dog's main known loss.
- Note: Registration first-pass eyeballed (eyes-raised-brow across the forehead line).

## brine

- Palette: 9 colors — #ffffff, #456e5b, #faf6ea, #222419, #f0ba45, #2d3d30, #e4d8b3, #4e614d, #d8af54
- Turnaround: 166 paths, 8 colors, 309.7 KB
- Views (4): view-front 36p, view-three-quarter 35p, view-profile 30p, view-back 12p
- Face parts (12, 188 paths total): base-head 3p, beak-closed 13p, beak-open-talking 21p, beak-stern-flat 16p, beak-wide-open 20p, brows-furrowed 23p, brows-raised 16p, brows-relaxed 16p, eyes-annoyed 19p, eyes-happy 12p, eyes-sleepy 13p, eyes-wide-open 16p
- Note: Converted in the original proof (vector-proof/) — the quality template; imported unchanged and wrapped in library format (turnaround, views, palette, previews added).
- Note: Proof log: two tiny beak-nostril dots eaten by the speckle filter; eye outlines gain a hair of weight; ~1px edge halo on parts.

## Totals

- 10 characters · 156 SVGs · 6486 paths
- QC gate results: palette exactness PASS (all SVGs), path ceilings PASS (no part > 400 paths, no turnaround > 600; max is Ron Rico's board at 251), restack previews eyeballed per character, sidedness preserved (no flips anywhere).
- Known acceptable-loss class (all characters): sub-2px dots and hairline AA pixels eaten by the speckle filter, and 1-2px edge softening on thin linework — the same class documented in Brine's proof. Per-character specifics are in the notes above and in each stats.json.
- Cutout-mode fallbacks (VTracer stacked bug) were automatic recoveries, not losses; every fallback's silhouette IoU is recorded in stats.json (worst: boar mouth-closed 0.839, paka eye-closed 0.893 — both visually verified as the correct silhouette).

## dig

- Palette: 13 colors — #ffffff, #145dc8, #fef3d7, #5b5655, #090a0a, #e32980, #313a47, #4c77b5, #63626a, #f7e7ba, #fa2689, #141010, #815c72
- Turnaround: 135 paths, 11 colors, 262.2 KB
- Views (4): view-front 58p, view-three-quarter 62p, view-profile 52p, view-back 25p
- Face parts (16, 80 paths total): base-head 3p, eyes-open 5p, eyes-up 4p, eyes-angry 6p, eyes-wide 9p, eyes-sleepy 7p, brows-flat 7p, brows-raised 5p, brows-furrowed 5p, brows-calm 3p, brows-wavy 8p, beak-closed 3p, beak-grin 3p, beak-open 5p, beak-wide 4p, beak-shout 3p
- Note: Built 2026-12-30 by _tools/build_dig.py from the approved Gemini batch-1 boards (art/boards-gemini-batch1/) — Dig was the one Ep1 character missing from the library. Palette-exactness verified: zero non-palette fills, zero builder flags.
- Note: Registration (registration.json) is a first-pass eyeball; the sheet's base head is a profile head.
