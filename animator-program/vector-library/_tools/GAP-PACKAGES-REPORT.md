# Gap package build report — charley, quicksilver, op + uss-conch-frame (2026-12-30)

Built locally on the desk (no GitHub, no pod contact, nothing wired into
the renderer or chain data — a render is running from a synced copy).
Characters built by `vector-library/_tools/build_missing_packages.py`
(extended with the three new entries; same process as the seven before
them: palette sampled from the character's OWN studio rig parts with
Master P4 anchor enforcement, every rig-contract part traced
palette-locked via `build_library.trace_rgba`, opaque-render guard on).
Prop built by `studio/props/vectored/_tools/build_props.py` (the prop
added to its PROPS registry; same pipeline as batch 1).

Verification, the chain's own test, replicated exactly: every part in
each studio rig JSON exists as `vector-library/<lib>/rig-parts/<part>.svg`,
and every SVG renders RGBA through cairosvg (an RGB render is what the
chain's `load_rig` rejects). **Palette check clean on all 42 character
parts and both prop views — zero non-palette fills anywhere.**

## charley → `vector-library/charley/` — BUILT, 11 parts

- **Design verified: the TUNA.** The cut parts are Toothpick Charley the
  fish — `fin_dorsal`, `fin_pec_L/R`, `tail_fin`, blue two-segment body,
  fedora, toothpick in the mouth part (eyeballed on the rig's qc.png).
  The `art/charley-johnny-concept-*.webp` files were NOT used as cutting
  sources; the package traces the already-cut rig parts only.
- Parts (the whole rig contract): fin_dorsal, body_lower, body_upper,
  tail_fin, fin_pec_R, fin_pec_L, head, hat, mouth, eye_L, eye_closed_L.
- Palette: NEW, 24 colours (16 base + 8 P4 anchors). The anchors were
  load-bearing: the toothpick's tan (#daac70) sat 99.9 from the nearest
  base colour — unanchored, the trace would have collapsed Charley's
  signature prop into a body tone. Eye white #fef7eb (dist 59.3) and the
  pupil black were anchored the same way.
- **Can perform:** the pilot's plant — wordless, back to camera (block
  ~133) — and any business the single-view rig supports: upright
  posturing, fin gestures, blink (eye_closed_L). He HAS a mouth part,
  so a flap channel exists in the package.
- **Limits, plainly:** ONE view only. The rig is a side/three-quarter
  view with a single eye (eye_L; no eye_R, no front view in the rig).
  The face boards (`art/boards-gemini-batch6/charley-face-parts-v1.webp`,
  `art/boards-gemini-batch10-redos-b/charley-face-parts-v2.webp`) hold a
  FRONT-view face set — paired eyes in open/half/closed states, brows,
  five mouth/toothpick variants — that is **not cut into the rig and not
  in this package**; using it is a future rig-cut job, not a trace job.
  Weakest trace: `mouth` (the toothpick), cutout mode, IoU 0.705 — a
  thin diagonal sliver of a part; the silhouette is thin by nature.
  Rig's own note stands: waist bend holds to ±6° on rigid FK.

## quicksilver → `vector-library/quicksilver/` — BUILT, 16 parts

- Parts (the whole rig contract): tail, torso, shorts, thigh_R/L,
  shin_R/L, upperarm_R/L, forearm_R/L, hand_R/L, head, foot_L, foot_R —
  cut from his own figure in the Meouii Cats group anchor (fluffy
  Siamese, pink shorts; feet per
  `art/boards-gemini-batch12-feet-b/quicksilver-feet-v1.webp`).
- Palette: NEW, 19 colours (16 base + 3 P4 anchors — his pink shorts
  #eb6a8e and a head tone were unanchored in the base cut).
- **Can perform:** full body performance — walk, gesture, tail, reaction
  business — once wired.
- **Cannot perform dialogue, plainly:** the rig has NO mouth parts and
  no separate eye parts; his face is baked into `head` (the same class
  as Town's rig). His dialogue blocks will still fail loud after wiring
  until a face/mouth sheet is cut for him. Small-part envelope: the rig
  is native group-anchor resolution (~301 px tall), so the small parts
  trace soft — shin_L IoU 0.861, foot_L fidelity 42.5% px off —
  silhouettes sound, edges feathered, same class as the YNI brow/eye
  parts in the previous build.

## op → `vector-library/op/` — BUILT, 15 parts

- **The check found source art on file** (this item was "build only if
  parts exist" — they do): `studio/rigs/op/` + `animator-program/rigs/
  op-parts-v2/` with `op.rig.v2.json`, feet board
  `art/boards-gemini-batch12-feet-b/op-feet-v1.webp`. So O.P. was built,
  not reported missing.
- Parts (the whole rig contract): tail, torso, thigh_R/L, shin_R/L,
  upperarm_R/L, forearm_R/L, hand_R/L, head, foot_L, foot_R. Grey tabby
  in an orange tank top — the tank is the torso garment, so there is
  **no shorts part, by design** (the rig's own notes; nothing invented).
- Palette: NEW, 15 colours, sampled from his own parts; no P4 anchors
  needed adding (every modal colour already within merge distance).
- **Can / cannot perform:** same face situation as Quicksilver — no
  mouth parts, no separate eye parts, face baked into `head`. Body
  performance yes once wired; his dialogue blocks still fail loud until
  a face/mouth sheet is cut.

## uss-conch-frame → `studio/props/vectored/uss-conch-frame/` — BUILT, 2 views

- From the approved mockup `studio/props/gemini-packet/mockups/
  08-uss-conch-frame.jpg`, palette-locked to the mockup's own colours
  (18 colours, at the batch cap — same as betting-book).
- `frame-front.svg` — the framed ship painting: 1,262 paths, IoU 0.996.
- `frame-back.svg` — frame back, hinged panel open, paper inside:
  490 paths, IoU 0.995.
- Zero non-palette fills; viewBox on both SVGs; `palette.json`,
  `stats.json`, `src/` crops and `preview.png` filed per the batch-1
  layout; entry appended to the props `MANIFEST.md`.
- Named loss: the front's 49.1% fidelity-off is the painting's soft
  sky/sea/cloud shading flattening into 18 palette steps (the batch's
  documented loss class — cf. book-open at 32.5%); geometry and every
  drawn feature survive, silhouette IoU 0.996.

## Part-resolution check (the chain's own test)

| rig | lib | parts | missing | non-RGBA renders |
|---|---|---|---|---|
| charley | charley | 11 | none | none |
| quicksilver | quicksilver | 16 | none | none |
| op | op | 15 | none | none |

## Required follow-up (chain side, NOT done here — per instructions)

1. `render_ep01_vec.py` `RIG_TO_LIB` must gain `"charley": "charley"`,
   `"quicksilver": "quicksilver"`, `"op": "op"` — until it does, the
   shipped renderer still fails these rigs loud (previously named
   blocks 108, 110, 111, 129, 130, 131, 132, plus Charley's ~133).
2. `PROP_VIEWS` must gain `"uss-conch-frame": {"front":
   "uss-conch-frame/frame-front.svg", "back":
   "uss-conch-frame/frame-back.svg"}` and `prop_tracks` must be
   authored for insert blocks 51, 53, 68, 69 (with the MAIN RULE gate:
   ≥2 keys, net motion) — that is what actually unblocks those inserts.
3. `vector-library/MANIFEST.md` still has no entries for the rig-parts
   packages (the seven from the earlier build or these three) — left as
   the earlier build left it.
4. Still blocking after wiring: quicksilver and op dialogue (no mouth
   parts exist — a face-sheet cut is Ryan's art call, nothing invented
   here), and the rest of the 26 fails outside this task's scope (radio
   insert, cold-open plates, SKIFF layers).


---

# Pass 2 addendum — gap sheets into the chain (2026-12-30, later)

The three Gemini gap sheets (generated from Ryan's own reference art,
eyeballed PASS against their anchors) were run through the Master
protocols and wired into the chain locally. Desk only: no pod
contact, no GitHub. Tools: `vector-library/_tools/build_gap_faces.py`
(cats) and `vector-library/_tools/build_skiff.py` (skiff). Backups of
every edited file sit beside the originals as `*-pre-pass2.*`.

## Quicksilver — mouths + closed eyes CUT from the sheet

From `art/boards-gemini-gapfill/quicksilver-face-parts-v1.webp`: the
four standalone mouth units are a matched set with the head's baked
nose+mouth system, so they were registered by that system (scale =
rig system width / unit-1 system width, units hung from the rig nose
top, centred on the rig mouth centre) and background-keyed by
distance from the sheet's own cream. **Unit 4 (the wide fang grin)
was NOT used** — it overhangs the rig head's mask; unit 3 is the
open state that fits the head. Cut: `mouth` (unit 1), `mouth_half`
(unit 2), `mouth_open` (unit 3). Closed-eye arcs were cut from sheet
head #2 and placed on the rig's own eye centres at head-width scale:
`eye_closed_L/R`. All five parts traced palette-locked (P4): palette
19 → 24 colours, five anchors added from the parts' own modal
colours (ink black, a grey, the mouth reds/pinks). Composites of all
three mouth states over the rig head were eyeballed before tracing:
closed covers the baked mouth, half and open sit on the muzzle and
read clean. His dialogue blocks (108, 110) now PERFORM, and he
performs in the ensembles (125, 133, 168).

## O.P. — mouths CUT from the sheet; closed eyes NOT cut

From `art/boards-gemini-gapfill/op-character-sheet-v1.webp` (faces 1,
2, 4). His package already had all 15 body parts; only the mouths
were missing. The sheet's face row exaggerates the nose and lengthens
the muzzle versus the rig head, so registration is by the mouth
itself: one shared scale from the closed mouth (sheet face-1 smile
width → rig baked smile width, both measured at the same ink
definition), each state placed by its ink pixel-mean centre onto the
rig mouth's ink centre. The fur is a soft shaded gradient, so colour
keying cannot isolate the mouths — the cuts are ink masks (the
mouth's own line work plus its hole-filled interior; tongue, mouth
red and fangs ride inside the outline), with the chin outline and
muzzle-shading arc excluded by component rules and a hard row cap.
Cut: `mouth` (face 1), `mouth_half` (face 2), `mouth_open` (face 4,
the O gape). Traced palette-locked: palette 15 → 17 (two anchors from
the half-open mouth's reds). Composites eyeballed: half and open sit
clean on the mouth and cover the baked smile's centre (its ends peek
as cheek lines — natural). **One honest limit:** the sheet's closed
smile is a deeper w than the rig head's baked smile, so the closed
overlay reads as a slightly bolder smile rather than an exact
overlay; the half/open states — what dialogue actually flaps — are
clean. **Closed eyes were not cut:** face 5's closed-eye arcs are
fused into a single ink component with the cheek stripes and face
outline (one 381px-wide component spans both arcs), so they cannot
be paper-doll cut without redrawing. The renderer does not consume
eye parts (no blink code); noted here so the gap is on record. His
dialogue block (111) now PERFORMS, and he performs in the ensembles.

## SKIFF — vehicle layers for block 119 CUT from the sheet

From `art/boards-gemini-gapfill/skiff-vehicle-sheet-v1.webp`, flood-
keyed paper-doll cuts into `studio/props/vehicle-layers/`:
`skiff-r-profile.png` (847×279, bow right — block 119 travels
left-to-right; never flipped), `skiff-l-profile.png` and
`skiff-34.png` (package completeness), and `skiff-prop.png` — the
outboard propeller, colour-selected from the r-profile's lower unit
(the blades are a muted warm tan; the shaft/skeg beside them are
blue-grey), the rotating part the renderer slaves to travelled
distance. Geometry measured and written to `vec_chain_data.json`'s
`vehicle_geometry["skiff-r-profile"]`: prop hub (39.6, 243.3),
r 28.0, ref (423.0, waterline 174.7 = 58% of hull depth). The sprite
was composited on block 119's plate at the wired staging
(VEH_TARGET_W 0.30, VEH_GROUND[119] = 0.56, mid-channel between the
moored hulls) and eyeballed: scale and waterline sit right. The
renderer gained the minimal boat extension: `_vehicle_kind` knows
"skiff", VEH_CRUISE/VEH_STATE_SPRITE carry the cruise sprite,
VEH_WHEEL["skiff"] = "skiff-prop", `_veh_ref` reads 'props' + 'ref'
geometry, and the C8 gate accepts wheels OR props. Block 119 now
resolves VEHICLE (camera pan_right as authored, no skipped tracks).

## Charley — wired; block 132 still fails, named

`RIG_TO_LIB` gained charley/quicksilver/op (the follow-up §1 above is
done). Charley performs in 130 and 131. **Block 132 still fails**
— "speaker rig 'charley' has no mouth shapes; it cannot speak in
this chain." His only line ("On my water, Paka.") needs a
mouth_half/mouth_open, and they do not exist in his art: his rig
`mouth` part is the toothpick alone (29×26) over a baked closed
mouth line, and neither face board's mouth units fit his rig head —
the batch-6 board's snout wedges belong to the turnaround head (a
different, blunter snout drawing) and the batch-10 board's are front
view. Cutting them onto this head would misalign the whole muzzle,
so nothing was faked. The fix is a Charley mouth sheet drawn on his
rig head's own snout, Ryan's call.

## Wiring (all local)

- `render_ep01_vec.py`: RIG_TO_LIB += charley/quicksilver/op;
  PROP_VIEWS += uss-conch-frame (front/back); the skiff vehicle
  extension above; docstring updated (Conch no longer listed as
  missing; skiff prop layer described).
- `vec_chain_data.json`: prop_tracks authored for the Conch inserts
  **51, 53, 68, 69** (frame-front, slow-settle class — the MAIN
  RULE's slight-adjustment class, same as blocks 2/65; camera hold
  as authored) and for **66** (map-half-b continuation, picking up
  at block 65's end state); placements authored for the seven solo
  blocks on their plates' established solo conventions (108/110
  quicksilver and 129 quicksilver at the shack/flotilla solo
  (0.44, 0.22, 0.70) of blocks 109/121–123; 111 op at the shack-
  interior solo (0.44, 0.22, 0.70) of blocks 106/107; 130/131/132
  charley at (0.44, 0.16, 0.78), in the flotilla solo family).
  Placements are desk-authored staging from those conventions —
  Ryan can move any of them.
- POSED3 was not edited.

## Verify — the chain's own gate, run locally

Before Pass 2: **119 perform / 14 plate-only / 14 vehicle / 3 prop /
26 fail**. After: **128 perform / 14 plate-only / 15 vehicle /
8 prop / 11 fail**. Fifteen blocks cleared, no regressions (the
deltas account exactly):

- PROP (+5): 51, 53, 68, 69 (USS Conch frame), 66 (map
  continuation).
- VEHICLE (+1): 119 (skiff).
- PERFORM (+9): 108, 110, 111, 125, 129, 130, 131, 133, 168
  (the cats' dialogue and ensemble blocks, and Charley's plant).

**Remaining 11 fails, named:** 0, 1 — cold open, no plate mapped
(Ryan's plate ruling, untouched). 3, 4, 22, 23 — the radio inserts
(no radio vector on file). 8, 9 — the torn map scrap inserts (no
vector; the map halves are a different subject). 47 — the
book-page drawing insert (no vector). 132 — Charley mouths, above.
175 — the souvenir conch continuation: its first pass (174) rides
plate-only by the chain's own design, and the matching vector
subject is ambiguous (souvenir-tray vs plated-conch), so no prop
track was invented for it.

Render proofs of the newly cleared blocks were NOT run here — the
chain verify is the desk gate, and episode renders belong to the
pod session; the new blocks ride Pass 2's render when it runs.
