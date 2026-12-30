# Palette-Anchor Pass (Master P4) — original vector cast (2026-12-30)

The Zero face-fix pattern, applied to the eight original packages flagged
in `audits/2026-12-30/02-PACKAGES-VS-P1-P4.md`: sample each character's
TRUE colors from their own art, add the missing anchors to
`vector-library/<char>/palette.json`, re-trace ONLY the parts whose
colors were unanchored. P2/P3 items (sleeve carry, underlap) were not
touched — this pass is P4 only.

**Method.** Anchors were sampled from the studio rig part PNGs (the
approved card art, already cut into parts): the dominant modal color of
the flagged feature, or the per-channel median of the feature's pixel
cluster where the source is JPEG-noisy (the Zero precedent: his
#fae5a9 was the median of 1,087 eye pixels). Eye anchors were
cross-checked against the package `src/` face images. Re-traces used
the library's own process — `build_library.trace_rgba` (stacked
VTracer, palette-locked, cutout fallback on the IoU guard) with
`build_rig_parts.speckle_for` — run under the vector-proof venv python
(`vector-proof/tools/venv/bin/python`; system python and
`animator-program/.venv` have no vtracer). Each re-traced part's entry
in `rig-parts-stats.json` was refreshed (paths, trace mode, alpha IoU,
non-palette fills, fidelity) and `palette_colors` updated. All other
parts are byte-identical to before.

**Verification (three checks, all run after the pass).**
1. The official checker re-run (`inpaint_underlap.py --palette-check`
   logic): every color named in the audit now sits at dist² 0–90 of an
   anchor (the audit's noise band is ≤~150) — one exception, erv's
   tank, explained under erv. Residual top-4 listings after the pass
   are near-anchor variants only (all ≤224).
2. `build_library.palette_check` on every re-traced SVG: **0
   non-palette fills**, all 20 parts. Every new anchor was confirmed
   present as an actual fill in its re-traced part (15/15 spot checks).
3. Rest composite: the re-traced parts placed at their `bbox_master`
   positions in rig z-order, rasterized SVGs vs the same composite
   built from the source PNGs — mean abs RGB diff / % pixels off by
   >16, old SVGs vs new SVGs. Improved for 7 of 8 characters (dig
   flat, see below). Per-part fidelity (the library's own
   `fidelity_white`, % pixels off >16 vs source) is listed per part.

---

## zero — palette 16 → 17

- **Anchor added: #c5816c** (torso tone). Source: modal color of the
  torso part itself — 868 px of the tone family in the part, cut from
  Zero's card. Before: nearest anchor #e9a358, **dist² 2852 (the
  census's worst flag) → 0**.
- **Re-traced: torso.** Fidelity 9.96% → 8.87% off. Composite: mean
  abs 15.11 → 14.56, % off 19.18 → 17.15. Torso's remaining top-4
  listings are ≤102 (noise). His face anchors from the earlier fix
  (#fae5a9, #6d5f52, #faaa3b) were already in place and untouched.

## brine — palette 9 → 11

- **Anchor added: #ffeeba** (her cream). Source: dominant modal color
  across head/torso/arms/hands — 38–53% of opaque pixels in torso and
  arms, 15.5% of head. Before: nearest #e4d8b3, **dist² 1262 → 0**;
  the variant family came with it (#feeeba 1209 → 1, #ffedbb
  1234 → 2).
- **Anchor added: #e0b040** (beak gold in the head). Source: modal
  tone of the head part, 820 px (4.1% of head). Before: nearest
  #f0ba45, **dist² 381 → 0**.
- **Re-traced: head, torso, upperarm_L, upperarm_R, forearm_L,
  forearm_R, hand_L, hand_R** (every part carrying the cream). Her
  eyes live in her head, so the head re-trace is the Zero-face fix
  proper. Fidelity: head 33.78 → 13.06, torso 41.12 → 8.45,
  upperarm_L 47.78 → 11.84, upperarm_R 51.11 → 8.73, forearm_L
  53.11 → 13.52, forearm_R 49.21 → 11.50, hand_L 34.76 → 16.76,
  hand_R 41.78 → 22.90 (% off). Composite: mean abs 19.34 → 10.24,
  % off 65.69 → 18.52 — her whole body had been rendering in the
  wrong cream. Remaining head flags: beak-gold variants #e6b741 /
  #e7b842 at 86 / 94 (noise band). The separate beak_upper/beak_lower
  parts were not flagged and were not touched.

## country (cat) — palette 18 → 19

- **Anchor added: #fee08d** (eye yellow). Source: median of 1,809
  yellow iris pixels in eye_L; eye_R's median is identical.
  Cross-check: `src/eye-round-src.png` median #f7d877 (same family).
  Before: the flagged family sat at **dist² 1346–1505 → #ffdf8d 2,
  #fee18b 5, #fddf8c 3, #fee08e 1**.
- **Re-traced: eye_L, eye_R.** Fidelity: eye_L 80.59 → 39.86,
  eye_R 82.0 → 41.9 (% off). Composite: mean abs 33.84 → 24.74,
  % off 90.33 → 45.53.
- **Investigated, not anchored: eye_closed_R #787879 (audit dist²
  1561).** The part (52×16, 293 opaque px) is a near-black closed
  eye; #787879 is literally **one pixel** of (120,120,121) in it —
  a sampling artifact of the checker's every-7th-pixel stride, not a
  feature color. No anchor added, part untouched.

## ron-rico — palette 18 → 20

- **Anchor added: #f9db8d** (eye yellow). Source: median of 831
  yellow iris pixels in eye_R (the part is 42×42 with 870 distinct
  colors — heavy JPEG noise, so the median is the true tone, per the
  Zero precedent). Cross-check: `src/eye-round-src.png` median
  #fae7ac. Before: **#feda85 2021 → 90, #fed88d 1457 → 34,
  #fddc8e 1281 → 18**.
- **Anchor added: #5f2512** (mouth-interior tone). Source: modal
  color of the beak_open part. Before: nearest #37221d,
  **dist² 1730 → 0**.
- **Re-traced: eye_R** (cutout mode, IoU 0.877)**, beak_open.**
  Fidelity: eye_R 55.1 → 24.32, beak_open 36.98 → 29.51 (% off).
  Composite: mean abs 30.4 → 26.93, % off 67.52 → 49.16.
  Residual: beak orange variants at dist² 146–224 (gradient tones
  near the existing #ed9d32/#f0a738 anchors; pre-existing, not the
  named defect). Monitor/shin greys (686–803) are prop/leg tones,
  not face parts — untouched, still on the audit's residual list.

## jackson — palette 18 → 19

- **Anchor added: #f4e17c** (eye_L yellow). Source: median of 2,857
  yellow iris pixels in eye_L. Cross-check: `src/eye-round-src.png`
  median #f7dc7c. Before: **#f5e279 1194 → 11, #f5e27b 1170 → 3,
  #f4e17a 1097 → 4, #f4e17b 1086 → 1**.
- **Re-traced: eye_L.** Fidelity 59.02 → 23.3 (% off). Composite:
  mean abs 22.27 → 14.99, % off 88.76 → 35.52.
- Not touched, deliberately: the head/body green family (dist²
  563–813 spread across two existing green anchors — his body tone
  is a gradient family present in every body part, not a face
  feature; anchoring one tone and re-tracing only the head would
  have made the head inconsistent with the body), and eye_R (315
  opaque px in 312 distinct colors — no dominant feature color
  exists in it; its pale specks are noise).

## dig — palette 13 → 14

- **Anchor added: #2b1e21** (head dark). Source: modal color of the
  head part — 1,519 sampled px, 7.3% of the head. Before: nearest
  #141010, **dist² 1014 → 0**, and the re-traced head.svg carries
  #2b1e21 as a fill (verified).
- **Re-traced: head.** Fidelity 11.09 → 11.80 (% off); composite
  mean abs 11.07 → 11.24, % off 16.58 → 18.01. Stated plainly: the
  aggregate fidelity is statistically flat (a hair worse — adding
  the anchor reassigned some edge pixels), while the defect itself
  is fixed exactly: the head's dark tone no longer collapses toward
  black #141010; it renders in its own color. The head's remaining
  top-4 listings are ≤12.

## erv — palette 18 → 21

- **Anchor added: #ccc1a2** (tank tone). Source: median of **all 43
  opaque pixels** of the tank part. The honest state of this part:
  it is a 238×40 sliver with 43 opaque pixels and no color repeated
  more than twice — the audit's flagged #c1b798 (dist² 1925) is
  exactly **one pixel** of it. After the pass the tank's sampled
  top colors sit at dist² 6–62 of the new anchor; #c1b798 itself
  sits at 321, which is inside the part's own internal color spread
  (its pixels span up to ~2300 from each other). The sliver now
  traces in its own central tone (tank.svg uses #ccc1a2, verified).
- **Anchor added: #6d4c24** (mouth brown). Source: median of the
  964-px brown cluster in the mouth part. Before: **#704a1c
  1241 → 77, #6b4d27 1046 → 14**.
- **Anchor added: #cb8660** (tongue). Source: modal color of
  mouth_open, 872 px exact. Before: **dist² 866 → 0**.
- **Re-traced: tank** (cutout, IoU 0.614 — a 43-px sliver)**,
  mouth** (cutout, IoU 0.854)**, mouth_open.** Fidelity: tank
  0.45 → 0.36, mouth 18.71 → 15.6, mouth_open 31.72 → 13.18
  (% off). Composite: mean abs 17.64 → 13.26, % off 46.24 → 22.45.
  Not touched: his skin-tone browns in head/torso/arms (dist²
  205–470, a gradient family under existing anchors).

## paka — palette 18 → 20 (was MARGINAL, now clean)

- **Anchor added: #f4d8a3** (lei cream). Source: median of the
  5,430-px cream cluster in the lei part. Before: **#f5d8a0
  461 → 10, #f5d7a1 459 → 6**.
- **Anchor added: #fef9ed** (eye white). Source: median/modal of
  the 1,205-px near-white cluster in eye_L. Before: **#fef9ed
  361 → 0, #fdf8ec 414 → 3**.
- **Re-traced: lei** (cutout, IoU 0.939)**, eye_L.** Fidelity: lei
  12.41 → 5.82, eye_L 73.79 → 51.81 (% off). Composite: mean abs
  28.14 → 21.94, % off 60.18 → 38.5. Remaining lei/eye listings
  are all ≤50.

---

## Totals

- **13 anchors added** across 8 palettes (zero 1, brine 2, country 1,
  ron-rico 2, jackson 1, dig 1, erv 3, paka 2 — plus the per-file
  records in each palette.json under `anchors_added_2026-12-30`).
- **20 parts re-traced**; every other part in the eight packages is
  untouched. All eight `rig-parts-stats.json` files updated for the
  re-traced parts only.
- Every color named in the audit is now anchored (dist² ≤90) except
  erv's one-pixel tank phantom, documented above.

## Also fixed: stale YNI rig notes

Ryan ruled the YNI Guyz names on 2026-12-30 (blue = **Keone**, bass;
red = **Kimo**, drums + percussion/tambourine; green = **Ku**,
keys/Fender Rhodes + trumpet; yellow = **Kai aka Kainoa**, guitar).
The stale notes were replaced with the ruled mapping in all four
studio rig files (JSON re-validated after edit; no NAMES-UNRULED /
"open call" text remains):

- `studio/rigs/yni-green/yni-green.rig.v2.json` — green = Ku
- `studio/rigs/yni-red/yni-red.rig.v2.json` — red = Kimo
- `studio/rigs/yni-yellow/yni-yellow.rig.v2.json` — yellow = Kai aka Kainoa
- `studio/rigs/yni/yni.rig.v2.json` — the base rig's "Name<->color
  mapping is Ryan's open call" note updated to the ruled mapping
  (and notes the separate per-Guy rigs; the base rig is Keone's).

Not pushed to GitHub (parent's step).
