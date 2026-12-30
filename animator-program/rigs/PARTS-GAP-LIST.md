# PARTS-GAP LIST — the cutting order for Ryan's approval

Built 2026-12-30 from production evidence only: the Ep1 pose-coverage
inexpressible list (31 items, `keyframe-engine/POSE-COVERAGE-REPORT.md`),
the character-chain marking audit (F3/F4/F11), and the CARTOON-V1
report. **Update 2026-12-30 (mouth-parts cutting run): §4's cut is
done — 8 rigs cut and proof-verified, the rest logged blocked with
reasons in §4; §2's Brine hinge paint is done.** Each item names the
source art it would be cut from and whether the cut stays inside the
paper-doll rule (Ryan's pixels only; paint only what is hidden behind
other parts). Items with no approved source art are marked BLOCKED —
they cannot be cut, only drawn, and drawing is Ryan's call.

Companion work already done (not gaps): prop parenting now exists in
`render_rig_v2.py` (`prop_anchors` on Zero/Dig/Paka/Brine/Ron Rico/
Mona/Ika/YNI/Cat + `prop_extra`/`render_with_props`), proven in
`prop-parenting-proofs/`. The prop-in-hand beats (coverage items
1–3, 6–9, 14–16, 19, 21, 23–26, 28–30) are unblocked by it.

---

## 1. Legs — two rigs end at the waist

### Brine — leg set (thigh/shin/foot, L+R) — **BLOCKED, no source art**
- Evidence: coverage item 12. `sit`, `crouch`, `step-forward` leg
  channels cannot play; his inherited tracks at blocks 5 and 21
  already performed on root/torso/arm channels only.
- Source art: **none.** His approved card
  (`art/brine-pelican.jpg`) is CROPPED at the shorts — no approved
  art shows Brine's legs. Plainly: there is nothing to cut from.
  This item needs Ryan to supply or approve art that shows his legs
  before any cutting can happen.

### Jackson — leg set (thigh/shin/foot, L+R) — **BLOCKED, no source art**
- Evidence: marking audit (partial rig, source-cropped).
- Source art: **none.** His card
  (`art/jackson-chameleon-unnamed.jpg`) is CROPPED at the wrap.
  Same situation as Brine.

(Gold Stars Drums is also legless, but his card is a CANDIDATE card,
not approved art — he waits on the candidate ruling, not this list.)

## 2. Brine — beak hinge completion (1 small paint item) — DONE 2026-12-30
- Evidence: tonight's flap verification
  (`prop-parenting-proofs/brine-flap-sweep.png`). `beak_lower`
  rotates open (PIL −6° half, −12° open), but the area behind it was
  never painted: past ~−12° a background-coloured wedge opens at the
  jaw hinge.
- Cut/paint: paint the hinge wedge on the head layer, in the card's
  own colours. The wedge is hidden behind `beak_lower` at rest, so
  this is exactly the hidden-area completion the paper-doll rule
  allows. Source: `art/brine-pelican.jpg`. Paper-doll compliant.
- **Done (mouth-parts run, 2026-12-30):** the wedge the −18° swing
  vacates was painted on the head part in his pouch yellow
  (224,176,64, sampled from `beak_lower`) with an ink edge; the head
  canvas was widened (bbox 208,17,554,319) to hold it. Verified at
  0/−6/−12/−18° (`mouth-proofs/brine-flap.png`): no background hole
  at any angle — the flap range now runs clean past −12° to −18°.
  One honest note: at −12°/−18° the moving beak's own top edge draws
  a line across the pouch (that edge is part of the beak art itself)
  and the flat fill meets his shaded beak with a faint seam. Range:
  extended; hole: gone.

## 3. Feet — separate foot parts

Only Zero has `foot_L/foot_R` parts. Every other rig with legs bakes
its feet into the `shin_*` PNGs (audit F11). No current pose uses
foot channels, so nothing in Ep1 is lost yet (coverage item 13);
these are cut so future poses (foot plants, taps, the hubcap
business) can address the foot.

For every rig below the method is the same and paper-doll compliant:
re-cut the foot region from the approved card as its own part (the
pixels are already there, at the bottom of the shin part), plus
paint the small area hidden behind the shin/foot joint. Source is
the rig's own card; the turnaround board gives the side/back views.

**Named by the coverage evidence (item 13) — cut first:**
| Rig | Source art |
|---|---|
| Paka | `art/paka-female-mynah.jpg` (+ `art/boards-2026-12-29/paka-turnaround-v1.jpg`) |
| Dig | `art/dig-concept-v2.webp` (+ `art/boards-gemini-batch1/dig-turnaround-v1.jpg`) |
| Mona | `art/mona-ika-concept-v3.webp` (+ `art/boards-gemini-batch1/mona-turnaround-v1.jpg`) |
| Ika | `art/mona-ika-concept-v3.webp` (+ `art/boards-gemini-batch1/ika-turnaround-v1.jpg`) |

**Same condition, not yet evidence-named (21 rigs):** Alton, Block,
Cat (Country), Chey, Chico, Erv, Gold Stars ×5 (candidate cards),
Harmony, Honu, Iau, Johnny, Lulu, Manx, Ron Rico, Tackle, Town,
Unka Rhamen, YNI. (Quicksilver and O.P., built 2026-12-30, carry
the same condition — feet baked into their shins — and are counted
in §7 below, not here.) Cut from each rig's own card (recorded in
its rig JSON `source_art`) when a pose first needs their feet — no
Ep1 beat does.

## 4. Mouth sets — the talking parts

The mouth-flap needs, per rig: mouth/beak shapes (closed / half /
open) as separate parts registered on the head. Only two rigs have
anything today: **Brine** (`beak_upper`/`beak_lower` — DONE, flap
verified tonight) and **Zero** (a single `beak` part — no variants).
Every other rig's face is baked into its `head` part (audit F4), so
a mouth set also needs the mouth region of the head completed behind
the new parts (hidden-area paint, rule-compliant) — the same
registration problem F4 names for the vector library.

Source for the shapes is each character's dedicated face-parts
sheet, where one exists. Status by rig:

**CUT — mouth-parts run 2026-12-30** (proof strips in
`rigs/mouth-proofs/<rig>.png`, frame-checked; studio copies synced;
`check_studio.py` capability table reflects the new classes):
| Rig | Result | Source sheet |
|---|---|---|
| Zero | `beak_half` + `beak_open` variants for the existing `beak` (class **single**, unchanged) | dedicated v1 face-parts sheet, `art/boards-2026-12-29/` |
| Dig | `beak_upper`/`beak_lower` pair + `beak_open` (class **pair**) + `eye_L`/`eye_R` (blink-capable) | `art/boards-gemini-batch1/dig-face-parts-v1.jpg` |
| Chey | beak pair + `beak_open` (class **pair**). Eyes NOT cut: the sheet's eyes would have replaced her angry half-lidded resting expression and the paint-out clipped her brow strokes — reverted by choice | `art/boards-gemini-batch3/chey-face-parts-v1.webp` |
| Harmony | `mouth`/`mouth_half`/`mouth_open` (class **single**) + `eye_L`/`eye_R` + `eye_closed_L/R` variants (blink-capable) | `art/boards-gemini-batch2/harmony-face-parts-v1.jpg` |
| Block | muzzle set (class **single**). Eyes attempted and REVERTED: flat fill rectangles showed against his shaded black fur | `art/boards-gemini-batch5/block-face-parts-v1.webp` |
| Tackle | muzzle set (class **single**) — front muzzle patches register cleanly on his ¾ head | `art/boards-gemini-batch5/tackle-face-parts-v1.webp` |
| Lulu | muzzle set (class **single**) | `art/boards-gemini-batch5/lulu-face-parts-v1.webp` |
| Town | mouth group set — frown / open-smile / big-open line groups incl. whiskers (class **single**) + `eye_L`/`eye_R` (blink-capable) | `art/boards-gemini-batch7/town-face-parts-v1.webp` |

**Sheet on file but STILL BLOCKED after the run:**
| Rig | Why |
|---|---|
| Mona | Sheet base head is a SIDE PROFILE and its beaks are strict profile; her rig head is ¾. Not cut — needs a front/¾ sheet. |
| Ika | Sheet base head is drawn from the BACK; its beaks are strict profile against her ¾ rig head. Not cut. (Supersedes the earlier "shapes usable" note — the run's rule is front-on sheets only.) |
| Chico | Sheet base head is from the BACK. Not cut. |
| Johnny | Sheet base head is from the BACK (and he is `wing_R`-only by design). Not cut. |
| Honu | Sheet base head is ¾ and the parts ride on skin-tone patches. Not cut. |
| Iau | Sheet base head is front-on, but his RIG head is a profile — front snout patches cannot register on a profile snout. Blocked from the rig side. |
| Manx | Cut ATTEMPTED and REVERTED on the frame-check: the sheet's muzzle patches are paler than his card muzzle and their oval overhangs his chin silhouette — the patch read as a ghost sticker. Needs a sheet matched to the card's muzzle palette/shape. |
| Unka Rhamen | Cut ATTEMPTED and REVERTED on the frame-check: the sheet's front skin-oval mouth patches float on his ¾ shaded head (hard oval edge, tone mismatch, wrong seat). Needs ¾ mouth art or a different approach. |
| Banzai, Tragedy, Cee, Lala, Luis | Sheets on file (`boards-gemini-batch3/4`), but **no rig package exists** for these characters — nothing to cut into. Blocked on rig builds, not on sheets. |

**No usable sheet — BLOCKED on the face-parts redos:**
| Rig | State |
|---|---|
| Paka | Only the shared combo sheet (`face-parts-boar-paka-ronrico-v1.jpg`); audit F3: unverified, not cleared. Needs a dedicated sheet before her mouth set can be cut. She is a principal — this is the highest-value block on this list. |
| Ron Rico | Same combo sheet, same status. |
| YNI (Keone) | **CLOSED 2026-12-30** — the dedicated redo sheet landed in batch 8 (`keone-face-parts-v2.webp`) and the full set was cut: mouth pair + half/open/singing variants, eye + half/closed variants, brow + raised/angled variants. Mouth class: pair; blink registers. See §7 closing note. |
| Cat (Country) | Same F3 class as Keone; redo specced, not yet generated. |
| Quicksilver | No face-parts sheet exists at all (he has no board — only the group anchor). Mouth set BLOCKED until a sheet is generated from his own art. |
| O.P. | Same as Quicksilver: no face-parts sheet exists; mouth set BLOCKED. |
| Erv | Same F3 class (spot-checked); redo specced, not yet generated. |
| Jackson | Same F3 class; redo specced, not yet generated. (His legs are the bigger block, §1.) |
| Alton + Gold Stars ×5 | Candidate cards only — no face-parts sheets exist; waits on the candidate ruling. |

## 5. Charley — no new segments needed for Episode 1

His rig is fins and body sections only (`fin_pec_L/R`, `fin_dorsal`,
`body_upper`, `body_lower`, `tail_fin`, `head`, `hat`) — coverage
item 31. Verdict from his Ep1 beats: **nothing needs cutting.**
The plant (4.29) is his back, carried by the drawn still — his rig
is built from front art and a performed back view does not exist in
approved art; the hoods' beat (4.27) belongs to unrigged extras;
the toll (4.30) was posed by the basis. A tuna has no arm/leg
analogues to cut: any future Charley performance articulates the
pectoral fins he already has as parts. If a performed Charley is
ever wanted from behind, his batch-6 turnaround
(`art/boards-gemini-batch6/charley-turnaround-v1.webp`, base head
logged ¾-profile) is the only back art — Gemini-generated from his
card, so cutting from it needs Ryan's approval as a source.

## 6. Related — not rig parts, exposed by this run

- **Cooler prop (asset #41)** still has no prop file (ASSET-LIST:
  MOCKUP NEEDED), and the two Ep1 stills that show it disagree on
  its design — red in `G-3.18-washboard-hill-cab`, blue-lid/white
  in `B06-the-clobber`. The parenting proof uses the B06 cutout.
  The mockup, when approved, settles the design of record.
- **Newspaper scrap** is a batch-2 mockup (approval pending), not
  yet vectored; the proof uses the mockup cutout.
- **Johnny's `wing_R`-only arm set** is by design (audit F11) —
  no gap; noted so nobody "fixes" it.

## 7. YNI Guyz individual rigs — built 2026-12-30, gaps logged

Ryan's order (2026-12-29, executed 2026-12-30): the four Guyz are
four individual characters with distinct bodies — never one body
recolored. Keone's rig (`yni`, blue) already existed. The other three
are now built as their own packages — `yni-green`, `yni-red`,
`yni-yellow` — each cut paper-doll from his own per-Guy A-pose sheet
(`repo-pull/animator-program/studio/rig-sources/yni-guyz/build/
yni-<color>-norm.png`, the sheets prepped from Ryan's group art
`art/yni-mongooses.jpg`). No part was borrowed from Keone or from
each other; nothing was palette-swapped. **NAMES-UNRULED:** the
packages are keyed by color/body only — which of Ku/Kimo/Kainoa maps
to which color is still Ryan's open call, and no name is guessed in
any manifest. All three carry the same 14-part vocabulary as Keone,
prop anchors on both hands (geometry-derived, same validated method),
and pass the F1 part-path test (453/453 across 33 packages).

Per-rig state and gaps:

| Rig | Body lock (as built) | Instrument hands | Gaps |
|---|---|---|---|
| yni-green | TALLEST, lanky, long neck, light line face; plain green shirt | keys/Rhodes + trumpet | mouth set CLOSED 2026-12-30 (below); feet (§3 condition); hat baked into head |
| yni-red | SHORTEST, roundest/fattest; open red-orange hibiscus shirt, chest fur stays with torso | drums + tambourine | mouth set CLOSED 2026-12-30 (below); feet (§3 condition); hat baked into head |
| yni-yellow | medium, stockier than green, dark tuft + long back hair cut with the head; yellow hibiscus shirt | guitar / ukulele | mouth set CLOSED 2026-12-30 (below); feet (§3 condition); hat baked into head |

- **Mouth sets — CLOSED 2026-12-30 (all four Guyz, Keone included).**
  The dedicated batch-8 face-parts sheets landed
  (`art/boards-gemini-batch8-yni-faces/`, one per Guy, front-on blank
  base heads, bare separate parts) and the sets were cut from each
  Guy's own sheet only: `mouth_upper`/`mouth_lower` structural pair
  (the lower is a chin patch cut from his sheet's blank base head)
  plus `mouth_half`/`mouth_open`/`mouth_singing` variants,
  `eye_R`/`eye_L` plus half/closed variants, `brow_R`/`brow_L` plus
  raised/angled variants — 17 new parts per rig, registered in the
  manifest (variants at z=0 outside the rest stack, Dig `beak_open`
  precedent). Heads were blanked over their baked features in their
  own fur, with the mouth cavity painted where the jaw's rotation
  exposes it. Capability check now reads, for all four rigs:
  eyes:yes, mouth:pair, anchors:yes (feet remain the §3 condition).
  The engine's rig_support detects mouth pair (mouth_upper,
  mouth_lower) and blink via the eye parts on all four. Proof strips:
  `rigs/mouth-proofs/{keone,yni-green,yni-red,yni-yellow}.png`
  (closed/half/open/singing/blink/pair-flap, frame-checked).
  Two sheet notes from the cutting: (1) Keone's sheet base-head fur
  runs more orange than his rig head's fur, so his chin patch reads
  as a soft jaw shadow in the closed frame; (2) Yellow's sheet mouth
  rims are lighter than his rig face fur — a faint lip rim shows on
  his half/open frames. Yellow's brow+eye combo piece was left
  unused, per the batch-8 README note; his separate brow sets were
  cut instead. Nothing was drawn: the repo rig-sources builder's
  painted "singing mouth" variant was deliberately NOT used — it is
  drawn art, not Ryan's pixels.
- **Feet** — no separate foot parts; feet ride the shins, the §3
  condition shared with Keone and 20 other rigs. The sheets DO show
  full legs and feet (no leg gap — all three are full-body, unlike
  Brine/Jackson in §1).
- **Hat** — each Guy wears the straw hat in his sheet art, so the
  hat is cut as part of the head. Keone's solo card is hatless (his
  hat is a separate variant file); the difference is in the source
  art, not the method. A separate hat part for the three is a
  re-cut from the same sheets if Ryan wants hats removable.
- **Pose band** — the fold/crouch/raise test poses show the same
  rigid-FK stress class as Keone's own QC sheet (fold shards at the
  belly, wedges at extreme raises, hip gaps in deep crouch). Rest
  composites are exact (G1: 100% silhouette coverage, 0 missed px on
  all three). No per-rig defect beyond the shared band.

## 7. The three individual Meouii Cat rigs — BUILT 2026-12-30

The shared `cat` package declared itself "SHARED x4" and stood in
for Country, Town, Quicksilver and O.P. — the same concealment the
yni package had. On Ryan's standing order (individual characters,
distinct bodies, never one body recolored) the three missing cats
now have packages of their own, each cut ONLY from that character's
own art (builder: `rigbuild.py` specs town/quicksilver/op; norm
sprites by `build_cat_norms.py`). The shared package stays in place
as Country's rig of record, marked SUPERSEDED-SHARED in its JSON
and in STUDIO-MANIFEST, with pointers to the four individuals.

**Whose body the shared package actually was:** Country's — cut
from `art/country-black-cat.jpg`, his solo card. Every "Town" or
"Quicksilver" or "O.P." performance the shared rig ever gave was
Country's body wearing a colorway.

**Ep1 beats that referenced the shared package** (the group beats;
Country's own dialogue beats were always his): **4.22** (Cats hop
boat to boat; a net meant for Zero wraps Town), **4.29** (all four
Cats look up at Charley, scared), **4.32** (Cats count winnings),
**7.5** (post-credits: the Cats turn the souvenir over and find the
price sticker). Any future performance of these beats has four
individual rigs to cast now.

### Town — `town` (14 parts) — cut from his own art, full size
- Source: `art/boards-gemini-batch7/town-turnaround-v1.webp`, FRONT
  view. White fur, black shorts, yellow eyes; standard 690 fit.
- Gaps: ~~mouth baked~~ — **mouth set CUT 2026-12-30** (mouth-parts
  run, §4): frown / open-smile / big-open groups + `eye_L`/`eye_R`,
  class **single**, blink-capable, proof in
  `rigs/mouth-proofs/town.png`. Feet baked into shins (§3 class).
  Prop anchors: both hands, geometry-derived. No resolution gap.

### Quicksilver — `quicksilver` (14 parts) — gaps the art gave him
- Source: his own figure in `art/meouii-cats-limu-cove.jpg` (his
  bible reference art), polygon-isolated from the fused shack
  component. Fluffy Siamese: cream body, dark face/ears/paws/tail,
  pink shorts — a different body from Country's, not a recolor.
- **Resolution gap:** native group-anchor scale only (~301 px tall
  on the master canvas). No upscaling was done (paper-doll rule).
  Upgrade path: a solo card/board of his own at full size — none
  exists yet.
- Mouth baked (class **none**); no face-parts sheet exists (§4
  blocked table). Feet baked into shins. Prop anchors: both hands.
- Band limit: arms hang inside the fluff silhouette — large arm
  rotations tear the chest fluff; small arm moves only.
- A faint cliff-color fringe (~200 edge px) rides his right cheek
  where his outline met the hillside in the anchor.

### O.P. — `op` (13 parts) — gaps the art gave him
- Source: his own figure in the same group anchor. Grey tabby
  (striped head, arms, legs, tail) in an ORANGE TANK TOP. Fur
  colorway exactly as drawn — it was unpinned in the record and
  nothing was invented. **No shorts part exists** — the tank is
  his torso garment; his part list is the cat vocabulary minus
  shorts, by design, not by omission.
- **Resolution gap:** same as Quicksilver — native scale only,
  solo card/board is the upgrade path.
- Mouth baked (class **none**); no face-parts sheet exists (§4
  blocked table). Feet baked into shins. Prop anchors: both hands.
- Band limit: background wedges between his hanging arms and his
  hips (background in the anchor pose) open when an arm lifts past
  ~40°; a drawn hip-cap part is the fix — a drawing job.
- His tail lies on the ground right of his right foot in the
  anchor and is cut as drawn.
