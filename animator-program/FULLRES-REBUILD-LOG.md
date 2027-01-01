# FULL-RES REBUILD LOG — 2027-01-01

Ryan's standing order, executed under Animation Master rules R1–R4 and the
PAPER-DOLL RULE. Every boarded character was re-cut at full resolution
(~2000px-class approved boards) from the board art only; the retired 720px
canvas cuts served as boundary GUIDES only (old part masks warped by a fitted
scale+translation, snapped to the board's ink lines) — no art pixel came from
a 720 source. Readiness was measured by act-capability, not file loading.

**Packages:** `animator-program/studio/rigs/<char>/fullres-v1/` (parts PNGs,
`<char>.rig.v2.json`, `<char>-rig-fullres.psd`). Every old 720 package is
marked `"superseded"` in its own manifest (kept as the parts-list record,
never deleted). Build/QC tooling: `animator-program/fullres-rebuild/`.

**Method per character:** partition the board figure into ink-bounded
regions → per-pixel specificity claim from the warped 720 guides → region
snap to ink lines → feature/local rescues → chain re-cut with ball overlaps
at joints → grounded-joint overrides where the warped registration failed
(Brine, Jackson, Mona — joints re-measured on the board sprite by visual
grounding) → geometric rescues for starved feet/tails (fix_feet.py,
split_feet.py, fix_tail.py) → face variants matched from the full-res face
sheets (build_variants.py) → vector re-trace from the new parts
(build_rig_parts_fullres.py; old SVGs moved to `rig-parts-720/`).

**Gate G1 (rest recomposite vs board figure): all 29 builds MISSED=0,
flat_diff_gt8=0 — pixel-perfect.** Every rescue after the build only changed
pixel ownership between parts, never coverage.

**The one widespread miss — blink.** The established eye_closed states are
half-lid PATCHES from the 720 packages; the Gemini face sheets draw different
eye states, and automatic shape matching for eye variants FAILED visual QC
(verified wrong components on Chico and Keone). All matcher-built eye
variants were stripped and eye states remain `state_variants_pending` —
they need a supervised cut, character by character. The only working blink
is Zero's (new patch, below). Mouth/beak variants matched reliably and were
verified on spot checks (Chico beak_open, Keone mouth_open).

---

## PHASE 1 — the named eight

| Character | Verdict | Reason / capability |
|---|---|---|
| Dig | PASS | 20 parts complete, chains ×4, prop anchors ×2, flap FULL (beak_open), vector 20/20. Blink: NO — separate eye_L/R parts, but his established list has no closed-eye state. |
| Zero | PASS | 22 parts complete, flap FULL (beak_half, beak_open), anchors ×2, vector 22/22, limbs parent-linked. **Blink: NEW eye_closed_L patch** (eye-oval cover in his own head cream + the sheet's dome-closed lid arc, head-parented, visually verified) — he could not blink before; the far eye is a beak-edge sliver, no overlay. |
| Paka | PASS | 22 parts, flap FULL (beak_half, beak_open), chains, anchors, vector 22/22. Blink pending — eye_closed_L unmatched on the boar/paka/ronrico group sheet (best 0.47). |
| Brine | PASS (defect noted) | 16 parts; legs properly wired from his 2048 turnaround (they were unwired files in the 720 package); flap BASE (no variants in his established list); vector 16/16. Defect: torso hidden-area completion shows blocky artifacts at the waist in extreme raise poses; rest pose perfect. |
| Keone (yni) | PASS | 29 parts, flap FULL (mouth_half, mouth_open, mouth_singing), brow variants built, chains, anchors, vector 29/29. **Hat variant BLOCKED** — its only source is the 720×720 group photo; R1 bars a full-res cut. Blink pending. |
| Kimo (yni-red) | PASS | 29 parts, flap FULL, brow variants, chains, anchors, vector 29/29. Blink pending. Built from the batch-15 CANDIDATE sheet — design approval is Ryan's. |
| Ku (yni-green) | PASS | 29 parts, flap FULL, brow variants, chains, anchors, vector 29/29. Blink pending. Lowest registration fit (IoU 0.539) but G1-perfect recomposite. Batch-15 CANDIDATE sheet. |
| Kai (yni-yellow) | PASS | 28 parts, flap FULL except mouth_half (unmatched, best 0.38), brow variants, chains, anchors, vector 28/28. Blink pending. Batch-15 CANDIDATE sheet. |

## PHASE 2 — the rest of the boarded roster

| Character | Verdict | Reason / capability |
|---|---|---|
| Block | PASS | 18 parts, flap FULL, chains, anchors. Vector blocked — no library palette (pre-existing). |
| Country (cat) | PASS | 20 parts, flap FULL (mouth_open; mouth_half unmatched 0.36), chains, anchors, vector 20/20. Blink pending. |
| Charley | PASS (design-limited) | 10 parts complete for a tuna: body chain, fins, tail_fin, hat, mouth BASE; limbs/feet/prop anchors do not exist in his design. Vector 10/10. Blink pending (eye_closed_L unmatched 0.40). |
| Chey | PASS | 20 parts, flap FULL (beak_open, her only variant), chains, anchors. Vector blocked — no palette. |
| Chico | PASS | 25 parts, flap FULL (beak_open visually verified; beak_half ambiguous among his sheet's beak states, unmatched 0.38). Vector blocked — no palette. Blink pending — his sheet has no half-lid patch state (verified mismatch). |
| Erv | PASS | 19 parts, flap FULL, chains, anchors, vector 19/19. Feet are shin-terminal in his established design (no separate foot parts). Blink pending. |
| Harmony | PASS | 20 parts, flap FULL (mouth_half, mouth_open), chains, anchors. Vector blocked — no palette. Blink pending (matcher eyes stripped after QC failure). |
| Honu | PASS | 19 parts, flap FULL, chains, anchors, shin-terminal feet per established design. Vector blocked — no palette. Blink pending. |
| Iau | PASS (design-limited) | 14 parts complete; his established design has no mouth part (face in head) and shin-terminal legs. Vector blocked — no palette. |
| Ika | PASS (note) | 23 parts, flap FULL (beak_half, beak_open), chains, anchors, vector 23/23. His 720 "tail" was a 14-px debris speck with no counterpart in the board art — dropped as spurious. Blink pending. |
| Jackson | PASS | 19 parts; feet rescued geometrically and verified clean (0 garment pixels in either foot), flap BASE (no variants in established list), chains, anchors, vector 19/19. |
| Johnny | PASS (design-limited) | 14 parts incl. beak variants (flap FULL), leg chains; no foot parts, no prop anchors, one wing (wing_R) — all as established. Vector blocked — no palette. Blink pending. |
| Lulu | PASS | 19 parts (incl. tail), flap FULL, chains, anchors. Vector blocked — no palette. |
| Manx | PASS | 19 parts, flap FULL (mouth_open; mouth_half unmatched 0.43), chains, anchors. Vector blocked — no palette. |
| Mona | PASS (defect noted) | 23 parts after a grounded re-cut (her warped registration was the worst, IoU 0.562 — arms/legs re-measured on the board), feet split by component (15,097 / 14,813 px), tail claimed on the grounded corridor (fan + hip root), flap FULL (beak_half, beak_open), vector 23/23. Defect: hand_R carries a few tail-fan pixels at its edge. Blink pending. |
| O.P. (op) | PASS | 17 parts, flap FULL (mouth_open; mouth_half unmatched), chains, anchors, vector 17/17. Small-figure source (k≈3.23) — as full-res as his art allows. |
| Quicksilver | PASS | 19 parts, flap FULL (mouth_half, mouth_open), chains, anchors, vector 19/19. Blink pending — his sheet gives closed eyes only inside whole expression heads, not separable components. Small-figure source (k≈2.92). |
| Ron Rico | PASS | 24 parts, flap FULL (beak_half, beak_open), chains, anchors, vector 24/24. Blink pending (eye_closed_R borderline, best 0.55, unmatched). |
| Tackle | PASS | 19 parts incl. tail rescued on the grounded corridor (his 720 tail was stored off-figure), flap FULL, chains, anchors. Vector blocked — no palette. |
| Town | PASS | 21 parts, flap FULL, chains, anchors, vector 21/21. Blink: no eye variants in his established list. |
| Unka | PASS | 22 parts, flap FULL, chains, anchors, shin-terminal feet per established design. Vector blocked — no palette. Blink pending. |

## Counts

- **Phase 1: 8/8 built, 8 PASS** (1 with defect noted: Brine).
- **Phase 2: 21/21 built, 21 PASS** (2 design-limited by their established
  part sets: Charley, Iau — plus Johnny's established limits noted; 1 with
  defect noted: Mona).
- **Total: 29 fullres-v1 packages**, all G1-perfect, all old packages marked
  superseded.
- **Vector re-trace: 18/29** characters (every character whose own
  palette.json exists), palette check clean on every traced part; old
  720-derived SVGs preserved in `vector-library/<char>/rig-parts-720/`.
  Blocked (no palette exists): Block, Chey, Chico, Harmony, Honu, Iau,
  Johnny, Lulu, Manx, Tackle, Unka — their PNG rigs are complete; the
  vector renderer cannot consume them until palettes are built.

## BLOCKED — not cut (per orders)

- **Banzai, Tragedy, Cee, Lala, Luis** — boards exist, no ruled parts list
  (Ryan approves parts lists before a new character is cut).
- **Uncle Punako, Mina Cowrie** — no art.
- **Jerks, Wrex, Slops (the Boars)** — no art.
- **Noodle** — art on file 2026-12-31 (`art/noodle-card-v1.jpg`,
  `art/noodle-face-parts-v1.jpg`) but no established parts list; blocked
  pending Ryan's ruling.
- **Not in the rebuild system** (no config / no extracted turnaround):
  Alton (card still CANDIDATE v3), the six Gold Stars packages, Norm.

## Open items for Ryan / next pass

1. **Eye states (blink) — the rebuild's main open item.** Eye variants need
   a supervised cut per character; the sheets' eye states do not correspond
   1:1 to the established patches. Zero is the only verified blink.
2. **Keone's hat** — needs a full-res source; only the 720 group photo has it.
3. **Vector palettes** for the 11 unmapped characters above.
4. **Brine's waist** completion artifacts in extreme poses; **Mona's**
   hand_R/tail-fan boundary pixels — both are part-boundary polish items,
   rest poses are perfect.
5. **Kimo / Ku / Kai** were built from batch-15 CANDIDATE full-body sheets —
   design approval still Ryan's call.
6. Quicksilver and O.P. are built from small-figure sources; they are as
   full-res as their existing art allows.
