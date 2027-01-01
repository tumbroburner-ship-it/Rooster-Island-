# BAND RIG LOG — Toaster Alton & the Gold Stars — 2027-01-01

**Turnarounds approved by Ryan 2026-12-31** ("perfect turnarounds, ready
for next stage") — that approval was the go for this build. Source art:
`art/boards-gemini-batch16-band/` (7 sheets, 2048×1152, four views each),
designs anchored on the character cards
(`art/toaster-alton-card-v3-CANDIDATE.webp`,
`art/goldstars-*-card-v*-CANDIDATE.webp`) and
`bible/characters/toaster-alton-gold-stars.md`.

Executed under Animation Master rules R1–R4 and the PAPER-DOLL RULE with
the same rebuild system as the 29-character rebuild
(`animator-program/fullres-rebuild/`, FULLRES-REBUILD-LOG.md conventions):
every art pixel comes from the approved batch-16 sheets; the retired 720px
packages served as boundary GUIDES only (warped part masks), never as an
art source. Each member's parts list is the ESTABLISHED list from their
existing 720 package — nothing invented, nothing dropped silently (the one
exclusion, the GS Drums kit, is logged in his section).

**Naming:** the task names map to the established folder names the whole
system is keyed to — alton → `alton`, gs-bass → `gsbass`, gs-drums →
`gsdrums`, gs-guitar → `gsguitar`, gs-sax → `gssax`, gs-trombone →
`gstbone`, gs-trumpet → `gstpt`. Packages live at
`animator-program/studio/rigs/<member>/fullres-v1/` (part PNGs at full
res, `<member>.rig.v2.json`, layered PSD, qc.png). All seven old 720
packages are marked `"superseded"` in their manifests and kept as the
parts-list record.

**Method per member:** extract the three-quarter sprite from the approved
sheet → foreign-fragment cleanup (batch-16 boards have soft view
separation; disconnected specks from neighbouring views erased — Alton's
three-quarter carried 3,324px of them) → partition into ink-bounded
regions claimed by the warped 720 guides → chain re-cut with ball
overlaps. The sheet poses differ substantially from the card poses, so
ALL seven members' joints were re-measured on the sheet sprites by
visual grounding (the Mona/Brine pattern), including a new leg chain
grounded for GS Drums. Instrument guides were eroded before the claim
(`guide_erode` in each cfg) and the built props were then trimmed to
hand-drawn instrument outlines (`prop_trim.py`), because the card-warped
prop guides overshot onto the body wherever the card pose differs from
the sheet pose. Under-prop completion (`add_completion.py`) duplicates
each instrument's footprint into the parts drawn below it, colored with
the build's own nearest-body median recipe — the body surface hidden
behind an instrument now exists, so the instrument can move without
opening a background hole. Disconnected islands inside chain parts were
adjudicated BY EYE on diagnostic overlays (`fix_islands.py` /
`move_island.py`) — never auto-moved: two early auto-moves (a bass chest
band sent to the prop, a trumpet chest block sent to the tie) were
caught on QC, reverted, and re-done as supervised moves.

**Gate G1 (rest recomposite vs the sheet's three-quarter figure): all 7
builds MISSED=0, flat_diff_gt8=0, flat_max=0 — pixel-perfect,** and
re-verified after every ownership fix (islands, prop trims, completion).

**Capability (verify_capability.py): all 7 — part set complete
(missing=[]), limbs=CHAINS (jointed arm + leg chains with measured
pivots), prop anchors=2 (a finite grip anchor on each hand; three
gripping hands are thin crescents whose anchor falls back to the hand
mask's deepest interior point — gsguitar hand_L, gssax hand_L, gstpt
hand_R), feet=NO (feet are shin-terminal in every band member's
established design — no separate foot parts exist to wire), blink=NO,
flap=NO.**

**Eye/mouth states — stated plainly:** no band member has separate eye
or mouth parts in their established design; faces are baked into the
head part. No closed-eye or alternate-mouth drawing exists in the
approved turnarounds or the card art to cut a clean state from, and
matcher-guessed eye art is not shipped (main-rebuild ruling). All seven
packages carry the states in `state_variants_pending`; a supervised cut
is the open item if Ryan wants blink/flap for the band. This is the same
open item as 28 of the 29 main-rebuild characters.

**Vector re-trace:** not done for the band — no `palette.json` exists
for any of the seven (the same pre-existing gap as 11 main-rebuild
characters). The PNG rigs are complete; the re-trace is blocked on
palettes, not on the rigs.

---

## alton — Toaster Alton (frontman, vocals)

Parts list (15, established): forearm_L, forearm_R, hand_L, hand_R, hat,
head, horns, shin_L, shin_R, thigh_L, thigh_R, tie, torso, upperarm_L,
upperarm_R. No instrument (he is the singer), no prop anchors in the
established design beyond the derived hand grips.

Canvas 658×1127 (sprite 598×1067, k=1.509). Build: parts=15, empty=[].

**PASS.** Rest recomposite pixel-perfect. His small tail has no part of
its own in the established list; in the first build the tail blob rode
inside hand_R/forearm_R (it hangs exactly behind the right hand's
wrist→tip axis) and swung with the arm in test poses — the tail pixels
(5,734px island in thigh_L, 189px in hand_L) were reassigned to torso by
the supervised island fix; the tail now stays with the body in the
fold/raise poses. Minor: a torso completion edge can show at the raised
arm in the extreme raise pose (the Brine-class artifact the main rebuild
also carries). Blink/flap: pending (see header).

## gsbass — Gold Stars Bass (black goat, white tie)

Parts list (14, established): forearm_L, forearm_R, hand_L, hand_R,
head, prop (bass guitar), shin_L, shin_R, thigh_L, thigh_R, tie, torso,
upperarm_L, upperarm_R. Prop parenting (established): prop parents to
hand_L, grip hands [hand_R, hand_L] — hand_R on the neck, hand_L at the
body.

Canvas 638×1095 (sprite 578×1035, k=1.434). Build: parts=14, empty=[].

**PASS.** The raw build's prop was 99,930px — two-thirds body mass (the
chest band above the neck, both arms' overlap mass, the strap zone)
because the card pose holds the bass higher across the chest than the
sheet pose. Guide erosion (14px) plus a hand-drawn outline trim evicted
56,797px of body pixels to their nearest body parts (torso +26,160,
upperarm_L +18,301, hand_R +3,567, …); the finished prop is 31,992px of
instrument. Under-prop completion (+29,834px into torso) means the
strum test pose now swings the bass as one piece over a covered chest
instead of tearing a background wedge out of it. Noted minor: the
5,892px elbow chunk of the right arm, split off from the arm by the
bass neck in the sheet pose, rides with upperarm_R (adjudicated on the
island overlay: it is the elbow's own mass). Blink/flap: pending.

## gsdrums — Gold Stars Drums (red rooster, navy bowtie)

Parts list (established JSON: 10; part FILES on disk: 14): forearm_L,
forearm_R, hand_L, hand_R, head, prop (drum KIT), tail, torso,
upperarm_L, upperarm_R — plus the file-only thigh_L, thigh_R, shin_L,
shin_R, cut in the 720 build but never wired (the Brine/Jackson
pattern).

Canvas 607×887 (sprite 547×827, k=1.165). Build: parts=13, empty=[].

**PASS, with one design exclusion, logged plainly:** the approved
turnaround is sticks-only by design (no kit — the views stay clean for
rig cutting) and his legs are fully visible, so the four file-only leg
parts were wired from the sheet with grounded joints (leg chains added
to the spec), and the kit `prop` was EXCLUDED from the fullres part set
— it has no source in the approved sheet, and its warped guide claimed
65,813px of torso and leg in the first build, including the whole left
leg. The kit remains available as a scenery asset in the card-based 720
package; cutting it out of the card portrait (where it is baked in with
the rooster) was not attempted. The drumsticks ride the hand parts, per
the established spec note. Feet are shin-terminal (white legs, yellow
feet at the shin ends — the Erv precedent). Also fixed here: the
inherited pose-override z-orders predated the wired legs and dropped
them from pose renders; reset to the fullres rest z-order. Minor: a
thin completion seam can show at the right wrist in the bounce pose.
His torso completion is large (44,569px) because the span logic fills
under both wing arms. Blink/flap: pending.

## gsguitar — Gold Stars Guitar (spotted pygmy Nubian goat, white tie)

Parts list (14, established): forearm_L, forearm_R, hand_L, hand_R,
head, prop (red electric guitar), shin_L, shin_R, thigh_L, thigh_R,
tie, torso, upperarm_L, upperarm_R. Prop parenting (established): prop
parents to hand_L, grip hands [hand_L, hand_R] — hand_L on the neck
(the position-defining hand), hand_R strums at the body.

Canvas 631×935 (sprite 571×875, k=1.183). Build: parts=14, empty=[].

**PASS with defect (minor).** Prop trimmed by guide erosion (10px) +
outline trim: 24,669px of body mass evicted (the forearm sleeve around
the neck went back to upperarm_L/forearm_L, where it belongs); finished
prop 26,755px. Island adjudications: a 3,024px inner-thigh chunk
claimed by thigh_R moved to thigh_L (it is the left leg's inner edge);
a 304px ear-tip speck claimed by upperarm_L moved to head (it is the
tip of his long Nubian ear). Defect: in the strum test pose a small
white notch (~a few hundred px) opens at the guitar body's top horn
where the strumming hand's overlap lifts off the body — the
hand-over-prop counterpart of the under-prop completion, not covered by
it. Rest pose is pixel-perfect. Blink/flap: pending.

## gssax — Gold Stars Sax (cream-tan woolly ram, black tie)

Parts list (14, established): forearm_L, forearm_R, hand_L, hand_R,
head, prop (gold saxophone), shin_L, shin_R, thigh_L, thigh_R, tie,
torso, upperarm_L, upperarm_R. Prop parenting (established): prop
parents to hand_R, follows [hand_R, hand_L], grip hands [hand_R,
hand_L] — the sax parents across both hands; mouthpiece stays visible
at the head (front-most layer).

Canvas 601×1042 (sprite 541×982, k=1.386, IoU 0.950 — the best
registration of the seven). Build: parts=14, empty=[].

**PASS with defect (minor).** The raw prop carried his right hand, the
tie block, chest wool and a 5,527px chunk of his left leg below the
bell. Guide erosion (10px) + outline trim evicted 18,080px; under-prop
completion (+51,438px across torso/thigh/arms) backfilled the body.
Defect: in the sway test pose a smooth wool-colored completion patch
shows at the sax bow's lower-left where the bow lifts off the leg —
plausible body color, no background hole; and a small notch remains at
the bell's right rim. Rest pose is pixel-perfect. Blink/flap: pending.

## gstbone — Gold Stars Trombone (grey-brown woolly ram, black tie)

Parts list (15, established): forearm_L, forearm_R, hand_L, hand_R,
head, prop (bell/body), prop_slide (the moving slide, its own part),
shin_L, shin_R, thigh_L, thigh_R, tie, torso, upperarm_L, upperarm_R.
Prop parenting (established): prop parents to hand_R, grip [hand_R];
prop_slide parents to hand_L, grip [hand_L] — the left hand grips the
slide brace point; slide drawn above prop.

Canvas 602×913 (sprite 542×853, k=1.128). Build: parts=15, empty=[].

**PASS with defect (minor).** prop_slide came through the partition as
its own part (17,668px final; the slide-alone render is clean — no body
mass in it) and extends with the left hand in the slide test pose. The
bell prop was trimmed by erosion (8px; slide 4px) + outline trim
(14,094px evicted, incl. 3,185px of slide tube that belonged to
prop_slide), then received +14,973px of under-slide completion (final
prop count 31,221px including that hidden fill). Island adjudications: a 323px sliver of the left shin's
inner edge claimed by shin_R moved to shin_L; a 412px triangle at the
slide grip was left in hand_L (it sits at the grip point and moves with
the gripping hand — adjudicated on the overlay). Defect: in the slide
pose a dark completion wedge shows at the slide's lower end where the
slide vacates its rest position — reads as the slide's shadow side, no
background hole. Rest pose is pixel-perfect. Blink/flap: pending.

## gstpt — Gold Stars Trumpet (black woolly ram, cream face, black tie)

Parts list (14, established): forearm_L, forearm_R, hand_L, hand_R,
head, prop (gold trumpet), shin_L, shin_R, thigh_L, thigh_R, tie,
torso, upperarm_L, upperarm_R. Prop parenting (established): prop
parents to hand_R, follows [hand_R, hand_L], grip hands [hand_R,
hand_L] — both hands grip at the valve cluster; mouthpiece visible at
the head.

Canvas 648×850 (sprite 588×790, k=1.111, IoU 0.970). Build: parts=14,
empty=[].

**PASS with defects.** A 13,521px rectangular block of chest wool
claimed by forearm_R (the card pose crosses the forearm there) was
moved to torso after overlay adjudication. The trumpet was trimmed by
erosion (5px) + outline trim (13,021px of wool under the valve section
evicted to torso/forearm/head). Defects: hairline background seams open
along part boundaries in the play/bob test poses (black wool on cream
is the highest-contrast case of the seven; the seams are the rigid-part
resampling class the whole system carries), and a dark completion wedge
shows at the bell's rim in the play pose, where the test pose's
opposing hand rotations (±6°) shear the two-hand grip — a pose no
animator would set without moving the trumpet with both hands. Rest
pose is pixel-perfect. Blink/flap: pending (his puffed-cheek playing
face is baked into the head, as drawn).

---

## What remains open

1. **Blink/flap for all seven** — eye/mouth states sit in
   `state_variants_pending` in every package. No source art for a clean
   cut exists; needs a supervised cut or Ryan's ruling, same as 28 of
   the main 29.
2. **GS Drums kit at full res** — excluded by design (no source in the
   approved sheet). If Ryan wants the kit as a full-res scenery part,
   it needs its own art or a ruling to cut it from the card.
3. **Vector re-trace for all seven** — blocked on missing character
   palettes (pre-existing gap, shared with 11 main-rebuild characters).
4. **Minor pose defects** (all logged per member above): hand-over-prop
   reveal notches (gsguitar), completion patches/wedges visible in
   extreme test poses (gssax, gstbone, gstpt), hairline part-boundary
   seams under rotation (gstpt worst, all seven to some degree). Rest
   poses are pixel-perfect on all seven; none of these block use.
5. **Repo upload** — the seven packages, this log, the new tooling
   (fix_islands.py, move_island.py, prop_trim.py, add_completion.py,
   regen_qc.py) and the guide_erode/anchor-fallback changes to
   build_fullres.py go up through the parent agent's repo chain.
