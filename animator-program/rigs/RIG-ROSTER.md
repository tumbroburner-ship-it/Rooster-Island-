# RIG ROSTER - the pau list and the full record

Built 2026-12-28 by the cutout program (rigbuild.py + specs.py; method in
CUTOUT-PROGRAM.md). Every rig ships as PNG parts + JSON rig (with layer
manifest) + layered PSD. Gates: G1 partition/rest recomposite (measured in
the rig JSON), G2 bend test, G3 sidedness, G4 scale lock (all rigs on the
720 master at card scale), G5 articulation test (per-character signature
poses, rendered in rigs/qc/<name>.png). PASS here means ready for Ryan's
eye - his eye is the final gate.

## THE PAU LIST - who we HAVE, rigged clean and complete

**Zero, Dig, Paka, Ron Rico, Mona, Ika, the YNI mongoose rig (x4 Guyz),
the Great Manx, the Meouii cat rig (x4 Cats), Erv, Harmony, Toothpick
Charley, Johnny Conure, Iau, Block, Tackle, Lulu, Chico (rooster
skeleton), Chey (hen skeleton), Honu, Unka Rhamen.**

Built and passing on CANDIDATE cards (rigs ready; card approval is
Ryan's ruling): **Toaster Alton** and the **Gold Stars** (Bass, Guitar,
Drums, Sax, Trombone, Trumpet).

Partial - source card is cropped, legs do not exist in the art (built
and proven above the crop; legs NOT invented): **Brine** (card ends at
mid-shorts) and **Jackson** (card ends at the wrap). The Gold Stars
drummer is seated at his kit by design of the source (no legs in the
open; upper-body rig proven).

NO ANCHOR (no approved art on file - not invented): **Uncle Punako,**
**Mina Cowrie.**

NO RIG BY DESIGN: **Medium Rare** - never depicted (voice only,
Charlie-on-Charlie's-Angels rule).

Riding shared skeletons as color overlays (no separate rig needed):
Banzai, Tragedy, Luis on the Chico rooster skeleton; Cee, Lala on the
Chey hen skeleton; the four YNI Guyz on the mongoose rig; the four
Meouii Cats on the cat rig; Block & Tackle are two units of the dog
skeleton family.

## Per-character record

### Zero - PROVEN
- Parts: 19 | PSD: zero-rig-v2.psd | QC sheet: rigs/qc/zero.png
- G1 (from the proof build): {'flattened_pixels_any_diff': 166, 'flattened_pixels_diff_gt8': 1, 'flattened_max_diff': 31, 'alpha_pixels_diff_gt8_inside': 706, 'alpha_max_diff_inside': 75, 'silhouette_px': 164155}
- Completion: 1704 px torso completion (flagged in rig JSON)
- Layer manifest (back -> front): tail, thigh_L, shin_L, foot_L, torso, upperarm_L, forearm_L, hand_L, thigh_R, shin_R, foot_R, upperarm_R, forearm_R, hand_R, shirt, necklace, crest, head, beak
- Layer override [T1-01 grip]: page (prop) renders above torso and below both hand parts; forearms above the page's side edges (fans drape over the edges) - as built in build_rigged_layout.py
- Note: Angles are screen-clockwise-positive degrees in the renderer (PIL rotate is CCW-positive; the renderer negates).
- Note: Viewer-left = Zero's RIGHT (front 3/4 card).
- Note: Wing parts carry ball overlaps around their proximal joints (duplicated pixels, listed per side); boundaries follow the limb axis, not horizontal slices.
- Note: Torso includes synthesized hidden-area completion under both wing footprints (flat fill from his own torso/shirt pixels + re-inked contour); completion pixels are FLAGGED synthesized, they are not card pixels.
- Note: Shirt and necklace are accessory parts parented to torso; sleeves cap the shoulder pivots at rest z-order. Poses may override z (grip pose: forearms/hands above shirt, page between forearms and hands).
- Note: Tail is a copy-layer of the rear feather skirt (unchanged from v1).
- QC verdict: The proof rig. All 5 gates pass, incl. the T1-01 two-hand grip articulation test with the crossword page parented to both hands.

### Dig - PROVEN
- Parts: 13 | PSD: dig-rig-v2.psd | QC sheet: rigs/qc/dig.png
- G1: coverage 176963/176963 px, missed 0, flat diff >8: 304 px (joint-disc alpha artifact family), max 59
- Completion: 31827 px synthesized (flagged in rig JSON) | neck skirt: 4227 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, crest
- Note: Beak is OPEN in the card: upper/lower are visually separate; this build keeps the head as one part with the open beak (a beak split is a drawing job, catalogued in CUTOUT-PROGRAM).
- Note: No tail visible in the card pose (behind body); no tail part.

### Brine - INCOMPLETE - SOURCE CROPPED
- Parts: 10 | PSD: brine-rig-v2.psd | QC sheet: rigs/qc/brine.png
- G1: coverage 234236/234236 px, missed 0, flat diff >8: 339 px (joint-disc alpha artifact family), max 58
- Completion: 38692 px synthesized (flagged in rig JSON) | neck skirt: 3438 px
- Layer manifest (back -> front): torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, beak_upper, beak_lower
- Note: PARTIAL BY SOURCE: the approved card is cropped at mid-shorts - no leg/foot art exists. Leg chains cannot be built or gated; the rig is head/beak/wings/torso only until a full-body card exists. Do NOT invent legs.
- Note: Beak is two parts (upper/lower+pouch) per RIG-PLAN.
- QC verdict: Card ends at mid-shorts: no leg art exists. Everything above the crop is built and passes all applicable gates (incl. the two-part beak). Legs cannot be built or gated until a full-body card exists - not invented.

### Paka - PROVEN
- Parts: 15 | PSD: paka-rig-v2.psd | QC sheet: rigs/qc/paka.png
- G1: coverage 150201/150201 px, missed 0, flat diff >8: 509 px (joint-disc alpha artifact family), max 54
- Completion: 33253 px synthesized (flagged in rig JSON) | neck skirt: 4513 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, lei, head, flower
- Note: RAISE BAND LIMIT: her wing roots are thin where they hug the torso; beyond ~35 deg at the shoulder a background wedge opens at the wing root. Program fix = a drawn wing-root cap substitution part (drawing job, catalogued).
- Note: Flower sits over her LEFT eye (viewer-left in the front card) - verified in-card and against canon.
- Note: Lei is the SMOOTH CREAM BAND (canon); it is its own part over the torso so the head can tilt without dragging it.
- QC verdict: Raise band: beyond ~35 deg at the shoulder a wedge opens at the thin wing root - drawn wing-root cap is the catalogued fix.

### Ron Rico - PROVEN
- Parts: 16 | PSD: ronrico-rig-v2.psd | QC sheet: rigs/qc/ronrico.png
- G1: coverage 170969/170969 px, missed 0, flat diff >8: 593 px (joint-disc alpha artifact family), max 60
- Completion: 24975 px synthesized (flagged in rig JSON) | neck skirt: 3600 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, monitor, torso, shirt, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, eyepatch
- Note: SHOULDER WEDGE: at raises beyond ~45 deg a small background wedge opens under the shirt sleeve (the sleeve is shirt art; the arm rotates out from under it). Program fix = drawn shoulder-cap substitution (catalogued).
- Note: SIDEDNESS (canon locks): eyepatch over HIS LEFT eye - in the front card it sits viewer-right, verified. Ankle monitor on HIS LEFT leg (viewer-right), claimed as its own part parented to shin_L so it can never migrate.
- QC verdict: Sidedness locked: eyepatch HIS LEFT, monitor HIS LEFT (own part on shin_L). Shoulder wedge beyond ~45 deg raise, catalogued.

### Mona - PROVEN
- Parts: 16 | PSD: mona-rig-v2.psd | QC sheet: rigs/qc/mona.png
- G1: coverage 109079/109079 px, missed 0, flat diff >8: 181 px (joint-disc alpha artifact family), max 60
- Completion: 24101 px synthesized (flagged in rig JSON) | neck skirt: 1134 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shorts, top, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, flower
- Note: Separated from the shared Mona+Ika card. The map is a PROP (excluded); her left hand rests at the map's edge - fingertips that were behind the map are completed, flagged here.
- Note: Flower is RED hibiscus over her right side of head (card of record).
- QC verdict: Separated from the shared Mona+Ika card; the map is a prop (excluded) - her left hand's covered fingertips are completed and flagged in the rig notes.

### Ika - PROVEN
- Parts: 16 | PSD: ika-rig-v2.psd | QC sheet: rigs/qc/ika.png
- G1: coverage 113251/113251 px, missed 0, flat diff >8: 384 px (joint-disc alpha artifact family), max 55
- Completion: 17790 px synthesized (flagged in rig JSON) | neck skirt: 2161 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, belly, shirt, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, scrunchie
- Note: Separated from the shared Mona+Ika card; Mona's head fragment and the map (prop) excluded by mask. His right hand held the map's lower edge - covered fingers are completed, flagged.
- Note: Beak is open in the card; kept as one head part (split is a drawing job, catalogued).
- QC verdict: Separated from the shared card; map excluded. Mild fill striping at the shirt/belly boundary in big right-arm moves.

### YNI mongoose (shared rig) - PROVEN - SHARED x4
- Parts: 14 | PSD: yni-rig-v2.psd | QC sheet: rigs/qc/yni.png
- G1: coverage 183925/183925 px, missed 0, flat diff >8: 378 px (joint-disc alpha artifact family), max 45
- Completion: 32246 px synthesized (flagged in rig JSON) | neck skirt: 3424 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shirt, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: The solo card is HATLESS (the straw hat lives on the group card's leftmost mongoose - a variant accessory, not part of this rig).
- Note: ONE mongoose rig serves all four YNI Guyz (Keone, Ku, Kimo, Kainoa) with shirt-color overlays - built from the blue-shirt solo card. Name<->color mapping is Ryan's open call; the rig itself is color-agnostic below the shirt overlay.
- QC verdict: One mongoose rig serves Keone, Ku, Kimo, Kainoa via shirt-color overlays. Name<->color mapping is still Ryan's open call.

### The Great Manx - PROVEN
- Parts: 13 | PSD: manx-rig-v2.psd | QC sheet: rigs/qc/manx.png
- G1: coverage 253435/253435 px, missed 0, flat diff >8: 161 px (joint-disc alpha artifact family), max 60
- Completion: 15497 px synthesized (flagged in rig JSON) | neck skirt: 4063 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, muumuu, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: NO TAIL PART - the Manx is tailless; canon-correct, not a gap.
- Note: Muumuu is the completion surface (torso + dress as one garment system); her raised left paw carries the V-sign - fingers are part of hand_L.
- QC verdict: Tailless by canon (no tail part is correct).

### Meouii cat (shared rig, Country unit) - PROVEN - SHARED x4
- Parts: 14 | PSD: cat-rig-v2.psd | QC sheet: rigs/qc/cat.png
- G1: coverage 176077/176077 px, missed 0, flat diff >8: 618 px (joint-disc alpha artifact family), max 56
- Completion: 37982 px synthesized (flagged in rig JSON) | neck skirt: 2677 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shorts, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: ONE cat rig serves all four Meouii Cats as colorway overlays (black/white shorts = Country unit of record, from his solo card). The group card's scenic background cannot be extracted cleanly, so the solo card is the anchor - per the Style Anchor Rule.
- QC verdict: One cat rig serves all four Meouii Cats as colorway overlays (Country unit of record). Nit: striped smear at the tail/shorts boundary under the right hand's footprint.

### Erv - PROVEN
- Parts: 14 | PSD: erv-rig-v2.psd | QC sheet: rigs/qc/erv.png
- G1: coverage 215525/215525 px, missed 0, flat diff >8: 182 px (joint-disc alpha artifact family), max 39
- Completion: 31156 px synthesized (flagged in rig JSON) | neck skirt: 3526 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, shorts, tank, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: Toad proportions: head sits low on the torso (no visible neck) - the neck skirt is widened to 18px to seal the head joint.

### Harmony - PROVEN
- Parts: 13 | PSD: harmony-rig-v2.psd | QC sheet: rigs/qc/harmony.png
- G1: coverage 125147/125147 px, missed 0, flat diff >8: 177 px (joint-disc alpha artifact family), max 60
- Completion: 7661 px synthesized (flagged in rig JSON) | neck skirt: 0 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, tank, upperarm_L, forearm_L, upperarm_R, forearm_R, hand_L, hand_R, head
- Layer override [uncross_R]: forearm_R/hand_R ride ABOVE forearm_L (z 21/24 vs 19/23 in rest stack - already the rest order; recorded so the manifest states it)
- Layer override [uncross_L]: same stack as rest; L chain stays below R chain at the crossing point
- Note: REST POSE IS ARMS-CROSSED: the chains are cut along the folded paths (R arm passes over L at the chest - see the layer manifest: R chain z 20-24 sits above L chain z 18-23 at the crossing). Uncrossing rotates the folded chains out; torso completion (fill_reach 220) rebuilds the tank top behind them.
- QC verdict: Rest pose is arms-crossed; chains cut along the fold, layer order at the crossing is in the manifest. Hairline waist band in arm-move test poses - flagged for Ryan's eye.

### Toothpick Charley - PROVEN
- Parts: 8 | PSD: charley-rig-v2.psd | QC sheet: rigs/qc/charley.png
- G1: coverage 163637/163637 px, missed 0, flat diff >8: 292 px (joint-disc alpha artifact family), max 58
- Completion: 0 px synthesized (flagged in rig JSON) | neck skirt: 1810 px
- Layer manifest (back -> front): fin_dorsal, tail_fin, body_lower, body_upper, fin_pec_R, fin_pec_L, head, hat
- Note: BEND BAND LIMIT: rigid-part FK on a wide two-segment body holds to about +/-6 deg at the waist; beyond that a corner wedge opens (the professional fix is a mesh deformer or drawn bend substitutions - named program requirement in CUTOUT-PROGRAM). His screen business is upright posturing and fin gestures, inside the band.
- Note: FISH RIG: no arms/legs - the body is a two-segment chain (upper/lower) with the tail fin as the base segment's tip, pectoral fins as flappers, dorsal fin fixed to the back. The fedora is its own part on the head. The toothpick in his mouth is part of the head art (too thin to separate).
- QC verdict: Fish rig: two-segment body + fins + fedora. Rigid-FK bend band ~+/-6 deg at the waist; bigger bends need a deformer or drawn bend substitutions (program requirement, see CUTOUT-PROGRAM).

### Johnny Conure - PROVEN
- Parts: 9 | PSD: johnny-rig-v2.psd | QC sheet: rigs/qc/johnny.png
- G1: coverage 164768/164768 px, missed 0, flat diff >8: 143 px (joint-disc alpha artifact family), max 58
- Completion: 5592 px synthesized (flagged in rig JSON) | neck skirt: 2864 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, wing_R, head, pompadour
- Note: His folded wing is ONE part (it lies flat along the body in the card; a split wing chain needs a drawn open-wing substitution - catalogued). Red chest patch rides the torso.
- QC verdict: Folded wing is one part; an open-wing split needs a drawn substitution (catalogued).

### Iau - PROVEN
- Parts: 14 | PSD: iau-rig-v2.psd | QC sheet: rigs/qc/iau.png
- G1: coverage 241090/241090 px, missed 0, flat diff >8: 834 px (joint-disc alpha artifact family), max 56
- Completion: 30460 px synthesized (flagged in rig JSON) | neck skirt: 5615 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, necklace, head
- Note: Shell necklace is its own part over the torso (rides the chest, not the head). Tusks are part of the head art.
- QC verdict: Raise band ~+/-35 deg (thick arms overlap the torso deeply).

### Block - PROVEN - DOG SKELETON A
- Parts: 13 | PSD: block-rig-v2.psd | QC sheet: rigs/qc/block.png
- G1: coverage 190863/190863 px, missed 0, flat diff >8: 0 px (joint-disc alpha artifact family), max 0
- Completion: 27776 px synthesized (flagged in rig JSON) | neck skirt: 1824 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, tank, upperarm_L, forearm_L, upperarm_R, forearm_R, hand_L, hand_R, head
- Note: REST POSE IS ARMS-CROSSED (R chain over L at the chest, z 20-24 over 18-23 - see layer manifest). ONE dog skeleton serves Block & Tackle; this is the Block unit (heavier build).
- QC verdict: Rest pose arms-crossed (manifest records the crossing order). Uncrossing reveals an over-large chest-fur fill triangle - nit.

### Tackle - PROVEN - DOG SKELETON B
- Parts: 14 | PSD: tackle-rig-v2.psd | QC sheet: rigs/qc/tackle.png
- G1: coverage 150424/150424 px, missed 0, flat diff >8: 295 px (joint-disc alpha artifact family), max 60
- Completion: 34729 px synthesized (flagged in rig JSON) | neck skirt: 1400 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, tank, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: Dog skeleton unit 2 (leaner build) on the shared Block & Tackle skeleton.
- QC verdict: Same skeleton family as Block, leaner build, own masks. Tank reads wide when arms raise (garment's real silhouette + side fill).

### Lulu - PROVEN
- Parts: 14 | PSD: lulu-rig-v2.psd | QC sheet: rigs/qc/lulu.png
- G1: coverage 168939/168939 px, missed 0, flat diff >8: 240 px (joint-disc alpha artifact family), max 60
- Completion: 1333 px synthesized (flagged in rig JSON) | neck skirt: 2896 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shirt, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: Dog skeleton with Lulu's own masks (floral shirt, tail out).
- QC verdict: Dog skeleton, own masks (floral shirt claimed whole so flowers can't ride the arms).

### Toaster Alton - PROVEN - CANDIDATE CARD
- Parts: 15 | PSD: alton-rig-v2.psd | QC sheet: rigs/qc/alton.png
- G1: coverage 143334/143334 px, missed 0, flat diff >8: 555 px (joint-disc alpha artifact family), max 60
- Completion: 13215 px synthesized (flagged in rig JSON) | neck skirt: 1725 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head, horns, hat
- Note: Wardrobe lock: pork-pie hat + tie ONLY, no suit/shirt - the v3 CANDIDATE card matches the corrected spec. Card approval status is Ryan's to confirm (filename still says CANDIDATE); the rig is built so it is ready the moment he rules.
- Note: His left arm rests RAISED (hoof up, performing pose); the chain follows the raised path.
- QC verdict: Built on toaster-alton-card-v3-CANDIDATE (pork pie + tie only, the corrected spec). Card approval is Ryan's to confirm - rig is ready the moment he rules.

### Gold Stars - Bass - PROVEN - CANDIDATE CARD
- Parts: 14 | PSD: gsbass-rig-v2.psd | QC sheet: rigs/qc/gsbass.png
- G1: coverage 160987/160987 px, missed 0, flat diff >8: 129 px (joint-disc alpha artifact family), max 60
- Completion: 41982 px synthesized (flagged in rig JSON) | neck skirt: 2402 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, prop, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The bass guitar is a PROP (excluded by mask); the body behind it is completed and flagged. Grip points: hand_R on the neck, hand_L at the body - the prop parents to hand_L in layout.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Bass guitar is a prop part (z 15). Goat skeleton unit 1.

### Gold Stars - Guitar - PROVEN - CANDIDATE CARD
- Parts: 14 | PSD: gsguitar-rig-v2.psd | QC sheet: rigs/qc/gsguitar.png
- G1: coverage 162885/162885 px, missed 0, flat diff >8: 113 px (joint-disc alpha artifact family), max 58
- Completion: 35097 px synthesized (flagged in rig JSON) | neck skirt: 1800 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, prop, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The red guitar is a PROP (excluded); body behind it completed. Grip: hand_L on the neck, hand_R strums at the body.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Red guitar is a prop part (z 15). Goat skeleton unit 2.

### Gold Stars - Drums - PROVEN - CANDIDATE CARD, SEATED
- Parts: 10 | PSD: gsdrums-rig-v2.psd | QC sheet: rigs/qc/gsdrums.png
- G1: coverage 205087/205087 px, missed 0, flat diff >8: 88 px (joint-disc alpha artifact family), max 56
- Completion: 76408 px synthesized (flagged in rig JSON) | neck skirt: 977 px
- Layer manifest (back -> front): tail, torso, prop, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The drum KIT is scenery (excluded). His LEGS are behind the kit in the card and are NOT built (no leg art exists in the open; he performs seated at the kit, so the rig is upper-body by design of the source). Drumsticks ride the hand parts. This is the chicken-skeleton drummer per RIG-PLAN.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Drum kit is a prop part. NO LEGS: they are behind the kit in the card; he performs seated, so the rig is upper-body by design of the source. Chicken skeleton (per RIG-PLAN).

### Gold Stars - Sax - PROVEN - CANDIDATE CARD
- Parts: 14 | PSD: gssax-rig-v2.psd | QC sheet: rigs/qc/gssax.png
- G1: coverage 171781/171781 px, missed 0, flat diff >8: 61 px (joint-disc alpha artifact family), max 51
- Completion: 43055 px synthesized (flagged in rig JSON) | neck skirt: 973 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head, prop
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The saxophone is a PROP (excluded); his hands grip it inside the excluded zone, so the hand parts end at the instrument's edge - in layout the sax parents across both hands. Body behind the sax is completed and flagged. Ram skeleton unit 1 of 3. thigh_L is PARTIAL - its upper outer section is behind the sax in the card; flagged, not invented.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Saxophone is a prop part. thigh_L partial (behind the sax in the card) - flagged, not invented. Ram skeleton unit 1.

### Gold Stars - Trombone - PROVEN - CANDIDATE CARD
- Parts: 14 | PSD: gstbone-rig-v2.psd | QC sheet: rigs/qc/gstbone.png
- G1: coverage 185132/185132 px, missed 0, flat diff >8: 33 px (joint-disc alpha artifact family), max 53
- Completion: 19794 px synthesized (flagged in rig JSON) | neck skirt: 1344 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head, prop, prop_slide
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The trombone is a PROP (excluded) - its slide is a moving prop part in layout; the rig's left hand grips the slide brace point. Ram skeleton unit 2 of 3.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Trombone is a prop part (its slide is a moving prop in layout). Ram skeleton unit 2.

### Gold Stars - Trumpet - PROVEN - CANDIDATE CARD
- Parts: 14 | PSD: gstpt-rig-v2.psd | QC sheet: rigs/qc/gstpt.png
- G1: coverage 167041/167041 px, missed 0, flat diff >8: 150 px (joint-disc alpha artifact family), max 59
- Completion: 8109 px synthesized (flagged in rig JSON) | neck skirt: 549 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, tie, head, prop
- Note: CANDIDATE card - approval is Ryan's call; rig built ready.
- Note: The trumpet is a PROP (excluded); both hands grip at the valve cluster. Ram skeleton unit 3 of 3.
- Note: The instrument is a PROP PART (own layer, z 15: above the torso, below the gripping hands); it can be hidden/replaced in layout without touching the character.
- QC verdict: Trumpet is a prop part. Ram skeleton unit 3.

### Chico (rooster rig) - PROVEN - ROOSTER SKELETON
- Parts: 16 | PSD: chico-rig-v2.psd | QC sheet: rigs/qc/chico.png
- G1: coverage 176804/176804 px, missed 0, flat diff >8: 238 px (joint-disc alpha artifact family), max 58
- Completion: 33162 px synthesized (flagged in rig JSON) | neck skirt: 2077 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shorts, tank, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head, comb
- Note: THE rooster skeleton: all roosters build on Chico's design (canon). His hands are BOXING GLOVES (hand parts include the gloves). Tail feathers are one part on the back.
- QC verdict: The rooster skeleton: Banzai, Tragedy, Luis ride it as color overlays (congregant canon). Hands are boxing gloves.

### Chey (hen rig) - PROVEN - HEN SKELETON
- Parts: 15 | PSD: chey-rig-v2.psd | QC sheet: rigs/qc/chey.png
- G1: coverage 164895/164895 px, missed 0, flat diff >8: 129 px (joint-disc alpha artifact family), max 59
- Completion: 16694 px synthesized (flagged in rig JSON) | neck skirt: 1114 px
- Layer manifest (back -> front): tail, thigh_R, thigh_L, shin_R, shin_L, torso, shirt, upperarm_L, forearm_L, upperarm_R, forearm_R, hand_L, hand_R, head, comb
- Note: THE hen skeleton: all hens build on Chey's design (canon). REST POSE IS ARMS-CROSSED (R chain over L, z 20-24 over 18-23 - see layer manifest).
- QC verdict: The hen skeleton: Cee, Lala ride it as color overlays. Rest pose arms-crossed (manifest records the crossing order).

### Honu - PROVEN
- Parts: 14 | PSD: honu-rig-v2.psd | QC sheet: rigs/qc/honu.png
- G1: coverage 97876/97876 px, missed 0, flat diff >8: 157 px (joint-disc alpha artifact family), max 59
- Completion: 9379 px synthesized (flagged in rig JSON) | neck skirt: 1831 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, shorts, top, upperarm_L, forearm_L, upperarm_R, forearm_R, hand_L, hand_R, head
- Note: Human rig. REST POSE IS ARMS-CROSSED (R over L at the chest - see layer manifest). Hair bun rides the head part.
- QC verdict: Human rig; rest pose arms-crossed (manifest records the crossing order).

### Unka Rhamen - PROVEN
- Parts: 15 | PSD: unka-rig-v2.psd | QC sheet: rigs/qc/unka.png
- G1: coverage 148530/148530 px, missed 0, flat diff >8: 343 px (joint-disc alpha artifact family), max 59
- Completion: 17439 px synthesized (flagged in rig JSON) | neck skirt: 2095 px
- Layer manifest (back -> front): thigh_R, thigh_L, shin_R, shin_L, torso, shorts, tank, belt, upperarm_R, upperarm_L, forearm_R, forearm_L, hand_R, hand_L, head
- Note: Human rig; belt is its own part over the shorts. Grey-streak hair and bun ride the head part.
- QC verdict: Human rig. Nit: rectangular claim-edge tabs at the waist sides when the arms move away.

### Jackson - INCOMPLETE - SOURCE CROPPED
- Parts: 10 | PSD: jackson-rig-v2.psd | QC sheet: rigs/qc/jackson.png
- G1: coverage 181328/181328 px, missed 0, flat diff >8: 11 px (joint-disc alpha artifact family), max 35
- Completion: 36569 px synthesized (flagged in rig JSON) | neck skirt: 8 px
- Layer manifest (back -> front): tail, torso, wrap, upperarm_L, forearm_L, upperarm_R, forearm_R, hand_L, hand_R, head
- Note: PARTIAL BY SOURCE: the card is cropped at the wrap - no leg art exists below it. The rig is head/torso/crossed arms/curled tail; legs cannot be built or gated until a full-body card exists. Do NOT invent legs.
- Note: REST POSE IS ARMS-CROSSED (R over L - see layer manifest). His casque horns ride the head part.
- QC verdict: Card ends at the wrap: no leg art exists. Head/torso/crossed arms/curled tail are built and pass all applicable gates. Legs cannot be built or gated until a full-body card exists - not invented.
