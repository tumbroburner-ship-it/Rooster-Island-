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

---

## PHASE 3 — Banzai, Tragedy, Cee, Lala, Luis, Noodle (2027-01-01)

Ryan approved the standard parts list for all six on 2026-12-31 ("Cut
all six on the standard list"), which unblocks the six entries in the
BLOCKED section above (Banzai/Tragedy/Cee/Lala/Luis "no ruled parts
list", Noodle "no established parts list"). All six are now built as
`fullres-v1` packages by the same system as the 36 (partition of the
full-res board into ink-bounded regions, per-pixel claim, region snap,
chain re-cut with ball overlaps at the joints), with two adaptations:
these six had no retired 720 package, so their guide packages were
authored fresh — joints measured on each board's three-quarter sprite
by visual grounding (2027-01-01), guide masks drawn geometrically in
720 space (limb capsules along the grounded axes with hand-set radii,
colour masks for crest/wattle/beak/shirt, polygons for tail/towel/
ears) and used as GUIDES ONLY; every art pixel comes from the full-res
board. Hand guides are centred on grounded hand centres and snapped to
whole ink regions so a hand cannot claim slivers of chest or leg.
Tooling: `fullres-rebuild/phase3_extract.py`, `phase3_guides.py`,
`phase3_beaks.py`, `phase3_noodle_eyes.py`, `phase3_sheetpick.py`;
grounding and guide data in `fullres-rebuild/phase3/`.

Gates, all six: rest recomposite (G1) pixel-perfect — missed=0,
flat_diff=0, gt8=0, max=0 (build reports in
`fullres-rebuild/reports/<char>.json`); fringe decontaminated +
alpha-bled with the standing two-step fix (fringe_fix2; per-character
fixed 3,695–5,139 px, hard rims hand-fixed 442–1,544 px, stack-
protected 49–1,521 px); pinholes filled and strays removed per part
(pockets_speckle, pockets pass DISABLED — see the adjudication note);
MAGENTA GATE PASS for all six — rest assemblies composited over
magenta and viewed, per-part audit clean (evidence:
`fullres-rebuild/phase3/magenta/`). No pre-existing 720 packages
exist for these six (each `studio/rigs/<char>/` held no package), so
there was nothing to mark superseded. PSDs regenerated after all
fixes, as with the main cast. Vector re-trace: BLOCKED for all six —
no palette.json exists for them (same condition as the 11 main-cast
characters and the band); the PNG rigs are complete.

Pocket adjudication note (important for future passes on these
boards): the pockets detector's calibration ("genuine art whites are
cream, min-channel <= ~245") does NOT hold for the batch3/batch4
boards, whose leg whites are flat board white (255). A blanket
pockets pass cleared genuine leg art (caught on the rest-composite
check; all six were rebuilt and the pass re-run with pockets off).
Final disposition was per-component, by eye: KEPT as design — the
white leg surfaces of Tragedy/Cee/Lala (edge components of leg
parts), Banzai's white shirt regions and cheek stripes, Tragedy's
shorts hem/drawstring and the white underbody wedge between his
shorts (verified on the board), Luis's white spot pattern. CLEARED
as board background — Cee torso 458 (leg-gap sliver), Cee head 92
(jaw notch), tail feather-notch whites (Tragedy 38, Cee 56+31+50,
Lala 79), Lala torso 4,237 + upperarm_R 312 (the arm-bay background
strip). Separately, the extractor's silhouette bridged the narrow
gap between close-standing legs on Tragedy/Cee/Lala, sticking pure-
white background strips onto the inner edges of their leg parts
(invisible at rest, showed as a white slash across Cee's shin in the
crouch test): cleared as non-largest pure-white ink regions of the
leg parts — Tragedy 9,192 px, Cee 10,689 px, Lala 8,888 px across
thigh/shin/foot parts; rest composites and Cee's crouch re-verified
clean afterwards.

### Banzai — PASS
- Source: `art/boards-gemini-batch3/banzai-turnaround-v1.webp`
  (2048x1152, three-quarter sprite 533x1008), face sheet
  `banzai-face-parts-v1.webp`. Canvas 593x1068, fit IoU 0.991.
- Parts (23): tail, thigh_R/L, shin_R/L, foot_R/L, torso, shirt,
  upperarm_R/L, forearm_R/L, hand_R/L, head, beak_upper, beak_lower,
  eye_R, eye_L, crest, wattle + beak_open variant.
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS.
- Capability: blink=NO, flap=FULL (split beak + beak_open),
  limbs=CHAINS, feet=YES, anchors=2.
- Variants: beak_open cut from his face sheet's right-facing open
  beak (region 25), cover-scaled over the closed-beak notch with a
  head-colour backing (Zero precedent), visually verified on the
  head. eye_closed_L/R PENDING — the sheet's closed-eye components
  are front-view ovals that do not sit on his three-quarter head;
  no matcher art, per the main-cast ruling.
- Design limits / defects: torso completion band shows in the
  extreme raise test pose (Brine class; rest perfect). His far (L)
  arm is drawn thin in the three-quarter source (occluded by the
  torso) — it articulates, but reads narrow in wide swings; that is
  the source art, not a cut error.

### Tragedy — PASS
- Source: `art/boards-gemini-batch3/tragedy-turnaround-v1.webp`
  (2288x1088, sprite 569x978), face sheet
  `tragedy-face-parts-v1.webp`. Canvas 629x1038, IoU 0.993.
- Parts (22): tail, thigh_R/L, shin_R/L, foot_R/L, torso,
  upperarm_R/L, forearm_R/L, hand_R/L, head, beak_upper, beak_lower,
  eye_R, eye_L, crest, wattle + beak_open. No shirt part — bare
  maroon chest by design; the blue shorts ride with the torso/thigh
  split. His hand parts are the wrapped fists (the wraps are the
  hands, per the board).
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS.
- Capability: blink=NO, flap=FULL, limbs=CHAINS, feet=YES,
  anchors=2.
- Variants: beak_open from his sheet (region 32), verified on the
  head. eye_closed_L/R PENDING (sheet eyes are front-view ovals;
  the half-disc components are ambiguous and were not guessed at).

### Cee — PASS
- Source: `art/boards-gemini-batch4/cee-turnaround-v1.webp`
  (1600x1600, sprite 442x1093), face sheet `cee-face-parts-v1.webp`.
  Canvas 502x1153, IoU 0.986.
- Parts (22): as Tragedy (no shirt — bare chest; black shorts ride
  the torso/thigh split). Parts (22): tail, legs (6), torso, arms
  (6), head, beak_upper, beak_lower, eye_R, eye_L, crest, wattle +
  beak_open.
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS (incl.
  the crouch re-test after the leg bridge-strip clear).
- Capability: blink=NO, flap=FULL, limbs=CHAINS, feet=YES,
  anchors=2.
- Variants: beak_open from his sheet (region 26), cover-scaled,
  head-colour notch backing, placement nudged +10/-4 under visual
  QC; verified. eye_closed_L/R PENDING (front-view sheet ovals).
- Design limits: long thin legs show the family's standard test-
  pose behaviour at the hips in the extreme crouch; no holes
  through any part.

### Lala — PASS
- Source: `art/boards-gemini-batch4/lala-turnaround-v1.webp`
  (1600x1600, sprite 401x1221), face sheet `lala-face-parts-v1.webp`.
  Canvas 461x1281, IoU 0.989.
- Parts (23): tail, legs (6), torso, shirt (cream tank), arms (6),
  head, beak_upper, beak_lower, eye_R, eye_L, crest, wattle +
  beak_open.
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS.
- Capability: blink=NO, flap=FULL, limbs=CHAINS, feet=YES,
  anchors=2.
- Variants: beak_open from her sheet (region 26 — the right-facing
  open beak; regions 23/24/25 face left and were rejected, never
  flipped), verified. eye_closed_L/R PENDING (front-view sheet
  ovals; her lashed eye components do not fit the three-quarter
  head).
- Design limits / notes: torso completion zone beside the R arm is
  a flat fill, visible only in the extreme fold test (rest
  perfect). foot_R carries a shin-surface strip at its top edge
  (an ownership quirk of the ankle split, invisible at rest).

### Luis — PASS
- Source: `art/boards-gemini-batch4/luis-turnaround-v1.webp`
  (1600x1600, sprite 434x852), face sheet `luis-face-parts-v1.webp`.
  Canvas 494x912, IoU 0.987.
- Parts (24): tail, legs (6), torso, shirt, towel, arms (6), head,
  beak_upper, beak_lower, eye_R, eye_L, crest, wattle + beak_open.
- SIDEDNESS LOCK HELD: the towel is its own part, parented to the
  torso above the shirt, sitting on HIS LEFT shoulder (image-right
  in the three-quarter view, as drawn on the board); no sprite was
  flipped anywhere in this phase.
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS.
- Capability: blink=NO, flap=FULL, limbs=CHAINS, feet=YES,
  anchors=2.
- Variants: beak_open from his sheet (region 24), verified.
  eye_closed_L/R PENDING (front-view sheet ovals).

### Noodle — PASS (with the widest pending list of the six)
- Sources: `art/noodle-card-v1.jpg` (2048x2048; sprite 923x1914 —
  the card is a single three-quarter full-body drawing; silhouette
  extracted by background-colour distance because the card's beige
  ground defeats the ink-threshold read) and
  `art/noodle-face-parts-v1.jpg` (2048x1152). Canvas 983x1974,
  IoU 0.992.
- Parts (24): tail, thigh_R/L, shin_R/L, foot_R/L, torso, shirt
  (teal orchid shirt incl. collar; sleeves ride with the upperarm
  parts per P2), upperarm_R/L, forearm_R/L, hand_R/L, head,
  ear_R, ear_L, eye_R, eye_L, mouth + 3 eye-state patches below.
  No beak (dog muzzle; mouth is a single base part on the muzzle
  line). hand_R is the small visible paw at his shorts pocket, as
  drawn.
- Recomposite: G1 missed=0 / gt8=0 / max=0. Magenta: PASS (0
  enclosed transparent px in the rest composite).
- Capability: blink=NO, flap=BASE (mouth base part; no mouth_open
  — see variants), limbs=CHAINS, feet=YES, anchors=2.
- Variants — supervised, from his face sheet:
  * FILED: eye_annoyed_R, eye_squint_R, eye_wink_R — cut from the
    sheet's isolated eye/brow component row (the sheet's designed
    swap parts) by the Zero eye-patch method: a cover filled with
    his own head cream (sampled from his built head part) + the
    component's own ink at his near (R) eye, interior in his own
    eye cream. All three composite-verified on the head.
  * NOT FILED, left in state_variants_pending with reasons: the
    same three sets for the L eye, plus sleepy/wide/raised-brow
    for both eyes — the components are front-drawn and do not sit
    on the card head's far (L) eye or at those geometries (tried
    and rejected on composite QC: oversized round eyes, cover
    discs hanging off the muzzle edge). No eye_closed pair: the
    sheet has no both-eyes-closed set (wink is one eye, filed as
    the wink set).
  * Mouth poses (all 8: grit_teeth, smirk, sneer, open, ee, oh,
    pout, tongue_out) NOT FILED: the sheet's mouths exist only as
    whole-head drawings whose proportions differ from the card
    head (shorter muzzle, different eye spacing); similarity
    registration failed (ink IoU ~0.28) and the patches visibly
    misaligned, so they were reverted rather than shipped. They
    need either a supervised per-pose muzzle re-cut or Ryan's
    ruling to accept warped placement. flap therefore stays BASE
    until then — reported honestly, not gamed by renaming.

### Phase 3 summary
Six of six PASS at the cut/rig/magenta gates. The roster's open
items now read: blink for all six (supervised eye cuts or Ryan's
ruling — same queue as the main cast's 28), Noodle's mouth-pose
set (registration problem, above), and vector palettes for all six.
