# THE CUTOUT PROGRAM — making riggable FLA-type files, cleanly

*Written 2026-12-28 (HST) under Ryan's directive: "we need to go back
and figure out how to make riggable Fla. Type files cleanly." This is
the program that turns an approved character card into a puppet that
can actually be posed — the fix for the defect Ryan caught in the
still-maker's Iteration 2 layout: "cut with a scissor and never rig
at elbow, shoulder."*

## Why v1 failed (the lesson, on record)

The v1 Zero rig (`rigs/build_zero_rig.py`) sliced the card into
**horizontal bands** and called them upperarm / forearm / hand. At
rest the bands recomposite perfectly — and the moment a "forearm"
rotates, the band swings like a trapdoor: slice edge across the limb,
ink fragments inside the shirt, the fan nowhere a hand should be.
A fair one-joint test (forearm_R +115°, everything else at rest)
produces a paper flap, not a limb. Rest-pose fidelity is not
rigging. A part is only a part if it is cut **along the anatomy** and
can **rotate at its joint without opening**.

## The clean method (the program spec)

### (a) Part plan from an anatomy template — joints first
Parts are defined by **joint lines**, never by convenience slices.
For a bird wing: shoulder → elbow → wrist → fingertip, with the
pivots placed at the anatomical joint centers read off the card's
own geometry (where the limb narrows, where the fan begins). The
limb axis is a polyline through the pivots; every pixel of the limb
is assigned to the segment it is nearest to, so boundaries fall
**perpendicular to the axis at the joints**. Same template thinking
for every skeleton in RIG-PLAN.md (legs: hip → knee → ankle; neck:
a shallow joint — see (b)).

### (b) Joint overlap — a part must own its joint
Every distal part carries a **ball of overlap** around its proximal
joint: the full disc of radius *r* around the pivot, clipped to the
limb, **duplicated** (the pixels stay in the proximal part too).
A disc centered on the pivot is rotation-invariant coverage — the
joint cannot open a gap at any angle. Sizing: *r* ≥ 0.55 × the
limb's width at the joint, placed where the art is smooth (a disc
full of strong ink features would show its rotation; flat feather
and fur are ideal).
**Shallow joints are the exception that proves the rule:** the neck
is not a ball joint. A disc around the neck pivot missed the wedge a
tilting head opens, because the wedge runs along the head's whole
lower edge. Shallow joints get an **edge skirt** instead: the head
carries a ~14px skirt of the surface beneath its own footprint edge.
Rule: **discs at ball joints, skirts at shallow joints — every joint
gets overlap that follows its geometry.**

### (c) Hidden-area completion — what a part hides must exist
When a part rotates away, whatever it covered at rest becomes
visible. If that art was never drawn (the card draws the wing *over*
the body), the rig must complete it **before** the part is allowed
to move:
1. **Real pixels first** — if another approved pose of the same
   character shows the hidden area, use those pixels.
2. **Extend his own art** — flat fill grown from the character's own
   adjacent non-ink pixels (nearest-fill), with the outer contour
   re-inked in the card's ink color and line weight. Synthesized
   pixels are **flagged as synthesized** in the rig JSON — never
   passed off as card pixels.
3. **GPU inpainting** (authorized by Ryan, 2026-12-28 19:55 HST —
   "if we got to burn GPU getting these characters rigged right
   it's fine") — inpaint the completion zone in the character's own
   ink/palette on the pod, anchored on the card, when a zone is too
   textured for flat fill. Same gates apply to GPU-assisted parts.

### (d) Pivot solving
Pivots sit at anatomical joint centers, verified by the bend tests,
not by eye alone: a wrong pivot shows up as the part *sliding* as it
rotates. Grip/contact points are defined per part in the rig JSON
(the point that touches a held prop's edge — for a fan hand, the
contact point inboard of the fan base, so the fan overlaps the edge
and reads as a grip). The renderer's forward kinematics is verified
against rendered pixels (predicted vs measured position ≤ 1px)
before any pose is trusted.

### (e) Outputs — the FLA-type package
True `.fla` is Adobe-proprietary; no open writer exists, and this
program does not pretend otherwise. Our FLA-type deliverable, per
rig:
- **PNG parts** (the card's exact pixels; raster, because the cards
  are raster ink — see RIG-PLAN.md's format decision),
- **JSON rig** (parts, pivots, parents, z-order, grip points,
  overlap/completion bookkeeping, gate results),
- **layered PSD** (Animate imports layered PSD directly, layers →
  symbols; layer stack = rig z-order, verified by read-back).
That package *is* the FLA-type file: same parts, same pivots, same
stack, in formats that outlive any one vendor's tool.

**SAVE-EVERYTHING RULE (director's standing rule, locked here
2026-12-29 after the /tmp loss):** every intermediate this program
produces or consumes — normalized sprites, part masks, debug renders,
pose solutions, frame sequences — lives under the project tree
(`animator-program/…`, e.g. `rigs/norm/` for the normalized sprites).
`/tmp` is for scratch that may die, never for inputs: nothing a
later step needs may be written there. (The roster rollout broke
this rule: the normalized sprites lived in `/tmp/roster/norm` and
died with it. Repaired 2026-12-29 — see `rigs/REBUILD-RESTORE.md`.)

### (f) The gates (every rig, before it joins the library)
1. **Partition + rest recomposite** — base partition covers 100% of
   the silhouette; the rest pose recomposites pixel-identical to the
   master sprite (flattened comparison; the only tolerated diffs are
   the measured soft-alpha edge pixels inside overlap discs, counted
   and reported, never waved through).
2. **Bend test** — wave + crouch, plus a **joint stress pass**:
   every limb joint driven to its working extremes both directions;
   no gaps, no slice edges, no detached ink.
3. **Sidedness** — asymmetric accessories against the bible
   (Ron Rico's eyepatch LEFT / monitor LEFT, Paka's flower LEFT).
4. **Scale** — rig height recorded; cross-checked against the locks.
5. **ARTICULATION TEST** (new) — the character strikes its signature
   working poses with **props parented to the hands** (the prop's
   transform is solved *from* the solved hand positions — the prop
   follows the hands by construction), and the pose is judged
   against the director's standard: joints bent at the pivots, no
   paste seams, the prop *held*, not placed. For Zero: the T1-01
   raised-page two-hand grip.

---

## THE PROOF — Zero's wing chain, rebuilt (2026-12-28)

Builder: `rigs/build_zero_rig_v2.py` → `rigs/zero-parts-v2/` +
`rigs/zero.rig.v2.json` + `rigs/zero-rig-v2.psd` (v1 untouched).

**Wing chains re-cut on the axis.** Pivots — R (viewer-left, his
right): shoulder (230,398), elbow (230,480), wrist (226,542);
L: shoulder (486,400), elbow (487,464), wrist (480,508).
Ball overlaps (duplicated pixels): R elbow r54 (+4,285px), R wrist
r48 (+3,840px); L elbow r36 (+1,110px), L wrist r38 (+1,568px).
At the shoulder the axis cut's own territory already contains the
root disc (0 added px — measured, not assumed).

**Torso completion.** 1,704px synthesized into the torso under the
two wing footprints (nearest-fill from his own torso/shirt pixels)
+ 366px of re-inked contour. Flagged synthesized in the rig JSON.

**Neck skirt.** +3,336px of torso/necklace pixels copied into the
head as a 14px edge skirt. (A pivot disc was tried first — r58 — and
*failed*: the wedge runs along the edge, not around the pivot. The
failure and the fix are both the program working as intended.)

**Gate results (Zero v2):**
- G1: coverage 164,155/164,155 = **100%**. Rest recomposite,
  flattened on the card background: 166px differ at all (0.03% of
  canvas), **1px** differs by >8, max 31 — all of it soft-alpha edge
  pixels inside the overlap discs (double-blend firming). Alpha
  inside the silhouette: 706px with Δα>8, max Δα 75, confined to
  joint-disc outlines; the RGB effect is the ≤1px->8 figure above.
- G2: elbow stress forearm_R +120°/−70°, forearm_L −120°, shoulder
  cross-fold +120° — **no gaps, no slice edges** (compare the v1
  fair-bend flap). Named nits: (i) shoulder rotations beyond ~±35°
  can show a small background wedge under the sleeve, *outside* the
  completed span — the sleeve cap covers the working band; (ii) the
  far-side completion seam is faintly visible in the wings-removed
  diagnostic at 300% zoom; it does not appear in posed composites.
- G3: Zero carries no asymmetric accessory — pass by inspection
  (crest sweep is head art, unmirrored in the rig; the layout's
  mirror is a placement choice, and Zero has no sidedness lock).
- G4: height on the 720 master ≈ 695px (crest y9 → foot y704),
  unchanged from v1.
- **G5 ARTICULATION — PASS (ready for Ryan's eye).** Pose solved by
  least squares over (shoulder, elbow, wrist) per arm against grip
  targets + fan-drape direction + elbow placement. Solved angles
  (PIL degrees): upperarm_R −47.5 / forearm_R +129.9 / hand_R −37.9;
  upperarm_L +24.8 / forearm_L −99.4 / hand_L +120.0; torso +2,
  head +3. Grip-point error: **R 0.47px, L 5.47px**. The page
  (approved CROSSWORD-SHEET prop, perspective-rectified from its own
  plate — `rigs/props/crossword-page-rect.png`) is parented: its
  quad [(231,387), (462,376), (478,604), (240,616)], 238×238 master
  px, is **solved from the two grip points**, so the page sits
  exactly where the hands put it. Result, composited into the Hut X
  Change plate at Iteration 2's exact placement:
  `still-maker/candidates/T1-01-layout-RIGGED.png` — page held UP
  at chest height, both fans draped over its side edges, elbows
  bent, forearms over the counter glass per T1-01 of record, throat
  sealed, no scissor seams at any joint. Pose script:
  `rigs/pose_zero_grip.py`; layout script:
  `rigs/build_rigged_layout.py`; renderer: `rigs/render_rig_v2.py`
  (forward kinematics verified ≤1px against rendered pixels).
- PSD: 19 layers, stack order verified by read-back (beak top …
  tail bottom); PSD composite vs the rest render **inside the
  silhouette: 0px differ by >8, max diff 1**.

**Defects the proof caught and the program absorbed:**
1. v1's slice-cut itself (see above) → axis cuts + joint overlap.
2. The neck wedge at a mere +3° head tilt → edge-skirt rule for
   shallow joints. *Any* joint that can rotate gets overlap —
   including ones nobody posed yet.
3. Grip point first defined at the fan's base — the fan then merely
   *touched* the page edge. Moved to the fan's contact point so the
   fan overlaps the edge → grip points are contact points, always.

**Not built — named program requirements, not workarounds:**
- **Lower-beak split** (dialogue): split along the mouth line;
  complete the upper beak's underside from the beak's own shading +
  a dark mouth interior. Method is (c) applied to the beak; queued
  as the next cutout job on Zero.
- **Eyelid / pupil parts**: the card's eyes are painted open and
  glaring; lids are *new art in his ink*, a drawing job, not a
  cutout job. Not faked from the card.
- **Profile parts**: no approved profile card exists. Rigging never
  precedes an approved card (Style Anchor Rule) — the profile rig
  waits on the card, exactly as RIG-PLAN.md already had it.
- **Forward/raised forearm variant**: catalogued in Iteration 2 as
  missing. The proof showed the deep elbow fold (130°) strikes the
  grip without it, so the variant is *not* needed for T1-01; it
  remains the right part for poses the fold can't reach (page held
  high with straighter arms). Drawing it is a GPU/drawing job under
  (c)'s discipline when a beat actually calls for it.
- **GPU inpainting of completion zones**: authorized, specced in
  (c)(3), **not run** — the procedural completion passed this
  proof's QC, and the pod was not started for work the local method
  had already closed. GPU spend this proof: **$0.00**. The first
  GPU jobs when the route is used: completion-zone inpainting for
  textured characters (Brine's pouch, the cats' fur), and variant
  drawing per above.

**Verdict:** the cutout method is proven end-to-end on the hardest
test we had — the exact frame the director rejected now stands
posed by its joints. Zero's v2 rig is **ready for Ryan's eye**, and
the method above is the template for the remaining 22 rigs in
RIG-PLAN.md order.

---

## AMENDMENT (2026-12-28, director's requirements) — layer manifests + audit gate

**Layer manifest is a required deliverable.** Every rig JSON carries
`layer_manifest.rest_z_order_back_to_front` (the full z stack) and
`layer_manifest.pose_overrides` (any pose where the stack changes —
crossed-arm rigs record which chain rides on top at the crossing;
the T1-01 grip records the page's place in the stack). "Right
layer" is a checkable fact in the file, not an eyeball. The PSD
layer stack is the same order (verified by read-back).

**The GPU integration re-run is audit-gated.** When the pod opens
for the integration pass over a rigged layout, the pass is gated on
a CLAUDE AUDIT of the compositing code and the layer manifests —
layer order verified per frame BEFORE the pod starts, per the
director's audit-gate rule (2026-12-28 ~19:40 HST). The pass does
not run on unaudited code. (This run: the pod was never started —
procedural completion passed every gate locally; GPU spend $0.00.
The GPU inpainting path remains the specced third resort for
completion zones, behind real pixels and palette extension.)

---

## CRAFT GROUNDING (director's note, 2026-12-28 ~20:00 HST: "Take a class in animation if you have to")

The method above was not improvised; it is the established cutout
craft, and where the first draft of this program conflicted with
established practice, practice won. What we adopt, and where it
changed a step:

**From the classical principles (Thomas & Johnston's 12; Richard
Williams, *The Animator's Survival Kit*):**
- **Arcs** — limbs move on arcs around their pivots, never on
  straight slides. In this program: posing is rotation-only at
  anatomical pivots (no part translation in the FK solve), and the
  keyframe engine's motion paths between poses should be arc-
  interpolated, not linear. (Posing rule, step d.)
- **Overlap and follow-through** — extremities lag the root.
  Program form: the part hierarchy itself (hand lags forearm lags
  upper arm) plus the pose vocabulary's secondary offsets (crest,
  tail, lei get their own pivots so they can be offset a beat
  behind the head/torso — Williams's "overlapping action" applied
  to posed rigs).
- **Anticipation / staging** — a pose must read before it moves.
  Program form: Gate 5's articulation test is judged at stage
  distance in a single still frame (the Showstopper lock criteria
  inherit this: poses blind-identifiable in one wide frame).
- **Slow in / slow out** — belongs to the keyframe engine's easing,
  recorded here so the rig contract doesn't promise it: rigs store
  rest pose + pivots only; timing curves live in the engine.

**From professional cutout practice (Toon Boom Harmony / Adobe
Animate puppet discipline):**
- **Parts are drawn as complete shapes, traced from the model,
  each on its own layer, attached to pegs in a hierarchy under one
  master peg** (Harmony rigging docs). Our translation: parts are
  complete shapes — the joint-overlap discs and edge skirts exist
  precisely so no part is a "slice" of its neighbor; pivots live in
  the rig JSON (the peg data), not baked into the drawings;
  parents form one hierarchy under a single root.
- **Peg pivots over drawing pivots** — Harmony recommends setting
  pivots on the peg, and also recording them on the drawing layer
  for later retrieval. We store `pivot_master` AND `pivot_part`
  (the same point in part-local coords) for exactly that reason.
- **Drawing substitutions** — the professional answer to poses a
  rigid part can't strike: swap in a variant drawing (mouth
  library, hand library, a forward/raised forearm). This program's
  "part variants" ARE drawing substitutions under their trade
  name; the roster run catalogued the needed ones per character
  (Paka's wing-root cap, Ron Rico's shoulder cap, Johnny's open
  wing, beak splits, eyelid/pupil sets) as drawing jobs rather than
  faking them with rotation.
- **Layer discipline via composites / z-order** — Harmony
  determines drawing order through the composite stack; a pose
  that needs a different order nudges z explicitly. Our layer
  manifest + pose overrides are that discipline made checkable.
- **Cutters (masks)** — Harmony's cutter node masks one drawing
  against another. Our exclusions (props, the shared-card map,
  another character's fragment) are cutter operations performed at
  build time and recorded in the spec, not at render time.

**From the Floyd County / *Archer* pipeline (AWN interviews with
the production team):**
- **Animation is separate from drawing**: the illustration team
  draws KEY POSES for every action and costume; animators work the
  puppets in After Effects. Our split is the same: cards/plates
  are the illustration department; rigs + the keyframe engine are
  the puppet department; nothing downstream invents what the
  illustration didn't draw (this is also the studio's pipeline
  doctrine: screenplay → storyboard → beats → keyframe rigging).
- **Rotation points placed to economize drawings** — Archer's
  illustrators put rotation points at the forearm and wrist so one
  drawing serves many poses. Our pivot solving does the same, and
  Gate 2's stress pass verifies the economy is real (the part
  actually survives its working band).
- **Bodies separated into components "much like an action figure,"
  with libraries of head angles and mouths** — the part-library
  model: shared skeletons with per-character libraries (our
  mongoose/cat/dog/rooster/hen shared rigs with color overlays
  are the same economy, and the substitution catalogues are the
  head/mouth libraries in embryo).

**Conflicts found, and how they resolved:**
1. *First-draft partition (slice the card into convenience
   regions)* vs *parts drawn complete with overlap built in* —
   practice won; that conflict IS the v1 failure this program
   exists to fix (joint overlap, step b).
2. *Our nearest-fill completion* vs *the professional preference
   for drawn hidden areas* — drawn art wins where it exists
   (second poses of the same limb are used first, step c); the
   procedural fill is the fallback, is FLAGGED in the rig JSON,
   and is bounded by the fill-reach and surface rules the roster
   run derived (below). GPU inpainting remains third resort.
3. *Rigid FK for wide body segments* vs *Harmony's mesh/bone
   deformers* — practice uses deformers for bending bodies; our
   renderer is rigid. The honest resolution is a BAND LIMIT, not
   a faked pass: Charley's waist holds ±~6°, recorded in his
   roster entry, and a deformer (or drawn bend substitutions) is
   a named program requirement for bigger bends.
4. *One master pose per character* vs *Archer's key-pose
   libraries* — a single front card cannot yield profile or
   raised-arm drawings; those are catalogued as drawing jobs.
   Rigging never precedes an approved card, and never invents the
   missing view.

---

## THE ROSTER ROLLOUT (2026-12-28 evening) — the method, generalized

Director's expansion (~19:57 HST): "Slide over every character you
have for full rigging then shoot a list of who we have when pau."
The Zero method was generalized into `rigs/rigbuild.py` (spec-
driven: `rigs/specs.py`) and rolled across the whole roster in
RIG-PLAN order. Full results: `RIG-ROSTER.md` (the pau list is its
headline). 28 roster rigs + Zero; every one ships PNG parts + JSON
rig with layer manifest + layered PSD (`rigs/export_psd.py`).

**Method deltas the rollout forced (each one a defect that became
a program rule):**
- **Claim priority** — color-keyed accessories claim first, then
  limb chains, then tails, then head, then torso. Patterned
  garments claim their FULL silhouette (a "first" claim), or their
  pattern rides the arms (Erv's shorts flowers, Lulu's shirt,
  Manx's muumuu flowers — the last also needs an avoid-color on
  the arm claims).
- **Full-limb claims + axis re-cut** — for tapered limbs, claim the
  whole limb outline on the first chain part and let the axis
  re-cut split it; per-segment rectangles starve bent chains.
- **Completion samples the completion surface's own rows** — the
  fill for a torso footprint comes from the TORSO's rows (a guitar
  across the chest fills with suit, never with the beard that
  shares the row), with a nearest-body base fill underneath. The
  fill is bounded by `fill_reach` (folded-flat wings get 200+;
  free-hanging arms get ~25) and by the same-row-run rule with
  small-gap bridging; it stops 3px inside the silhouette edge so
  it can't double-composite under the part's own outline.
- **Edge un-blending** — extraction alpha is synthetic, so edge
  pixels are character color pre-blended with the card background;
  the builder un-blends them against the card's own background
  color at load. Rest composites stay exact and rotated parts no
  longer drag light fringe shards onto the body.
- **Band overlap for wide segments** — ball discs don't cover wide
  body joints; the distal segment also carries a band of the
  proximal segment's rows (Charley's waist).
- **Structural fixup** — a chain part whose segment captures no
  pixels (short tip segment; a grip inside a prop zone) takes its
  nearest pixels from its largest sibling, so every named part in
  the contract exists for the keyframe engine.
- **Props are parts** — held instruments and the shared-card map
  are claimed as PROP PARTS on their own layer (z between torso
  and hands), parented to the torso, with the body completed
  behind them. Excluding them (the first attempt) left striped
  fill slabs; as parts they render exactly as drawn and can be
  hidden or re-parented in layout.
- **Crossed-arm rigs** — arms crossed at rest are cut along the
  folded paths, with the crossing order recorded in the layer
  manifest (the upper chain's z sits above the lower's at the
  crossing) and the torso completed behind both (Harmony, Block,
  Chey, Honu, Jackson).
- **Shared cards are severed, not wished apart** — Mona/Ika and
  Charley/Johnny were separated with hard alpha severs at the
  contact lines plus exclusion masks; the map stayed a prop.
- **Cropped sources stay cropped** — Brine (mid-shorts) and
  Jackson (at the wrap) are proven above the crop and marked
  INCOMPLETE; legs were not invented. The Gold Stars drummer's
  legs are behind his kit in the card — seated rig, upper body
  by design of the source.

**GPU spend for the rollout: $0.00** — the pod was never started;
procedural completion passed every gate. Ryan's GPU authorization
for rig work stands for the named drawing-substitution jobs if
they are ever taken to the GPU, with the audit gate above.

---

## CLAUDE AUDIT (2026-12-28) — verdict: NOT CLEARED

The audit gate above was run: [AUDIT-2026-12-28.md](AUDIT-2026-12-28.md)
(compositing code + all 30 layer manifests + all 30 PSD stacks +
the T1-01 test frame). **Verdict: NOT CLEARED — the GPU integration
re-run does not start.** Five blockers: no code reads the layer
manifest (B1); Zero's T1-01 grip override is prose, incomplete, and
partly contradicted by the code (B2); the final frame's two-pass
counter stack is declared nowhere (B3); per-frame layer changes
are not expressible in the data model (B4); run_integrate.py will
integrate any composite, including the rejected one (B5). The
frame's pixels stack as intended — the *records and code* do not
yet guarantee it. Clearance conditions are listed in the audit.

---

## Claude audit packet (2026-12-28)

A handable external-audit packet now exists at
`animator-program/claude-audit-packet/` (zipped:
`claude-audit-packet.zip`) — brief, the compositing/integration
code, all 30 rig layer manifests, and the T1-01 test case. The GPU
integration re-run stays parked until Claude's external verdict
(CLEARED / NOT CLEARED) comes back through Ryan; the internal agent
audit (AUDIT-2026-12-28.md) is a mechanical pre-check only and does
not substitute for it.
