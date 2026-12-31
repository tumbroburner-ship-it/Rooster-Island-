# FEATURE REPORT — prop/insert path + wheel-spin (Master C8)

Desk work on `render_ep01_vec.py`, local only, NOT pushed (parent pushes).
Written against ANIMATION-MASTER.md as the law. Files changed:
`render_ep01_vec.py`, `vec_chain_data.json` (prop_tracks ×3,
vehicle_geometry ×6 sprites + provenance note).

Verify after both features (and after the ellipse fix below):
**perform 116 / plate-only 14 / vehicle 7 / prop 3 / fail 36** of 176.
The vehicle (7) and prop (3) buckets are exactly what these two features
added. The perform/fail movement since the features landed (was 39
perform / 119 fail) is the concurrent coverage pass (poses, placements,
ensembles, plate landings), not these features; neither feature bucket
regressed.

---

## FEATURE 1 — PROP / INSERT PATH: **PASS**

Insert/prop blocks previously failed loud with no prop path in the
chain. There is now a prop performance path:

- **Prop registry** (`PROP_VIEWS`) over the palette-locked vector props
  already on file in `studio/props/vectored/` — the batch-1 traces per
  its MANIFEST: betting-book (closed/open), plated-conch
  (side/top/flake), map-half-a (flat/folded), map-half-b (flat),
  price-sticker (flat/peeled), souvenir-tray. 11 SVGs. No new art.
- **Loading**: `load_prop` rasterizes a prop view via cairosvg at
  viewBox × supersample, disk-cached in `vec-layer-cache/props/`.
- **Performance**: `prop_tracks` in `vec_chain_data.json` pose a prop
  over the block's plate by the block's own beat data — keyframes of
  centre (cx, cy), height fraction (h) and rotation, interpolated with
  the arriving key's easing; the view (e.g. book open → closed) steps
  at its key. The prop composites over the plate, before puppets, and
  joins the camera-guard union. A gap block's authored
  `camera_intent[0]` is honoured when it is in the closed camera set.
- **MAIN RULE gate**: `_resolve_prop` fails loud if a track has fewer
  than 2 keys or no net motion — a held still cannot ride this path.
  An insert block with no prop track fails with a reason naming its
  subject (extracted from the block's own pose_fallback).

Tracks authored from the blocks' own beat data:

- **Block 2** — betting-book, open view, slow settle keys across the
  21.0 s held insert (cy 0.60 → 0.612, h 0.315 → 0.345, rot −1.4° → 0;
  camera push_in from the gap block's camera_intent).
- **Block 25** — betting-book open → closed, the beat's own arc
  ("moves down a page… closes it"): dip key at t=1.1, view swap to
  closed at t=1.9, settled by t=3.0. The page-mid-turn instant is not
  a view on file and is not faked. Paka's wing/stake not depicted.
- **Block 65** — map-half-b, flat view. Half B identified by the
  beat's own words ("conch-rock shapes, sightline ending in a
  standing mark" = ASSET-LIST #7 verbatim). Settle keys h 0.84 →
  0.88, rot 0.8° → 0 over 5.0 s, camera push_in as authored.

### Evidence

- Chain verify: prop bucket = **3** (blocks 2, 25, 65).
- Dry render, block 65 — frames at t=0.2 / t=4.8 inspected: PASS.
  Map Half B fills the frame over the Hut night plate; both
  conch-rock drawings, the dashed routes and the standing mark are
  visible; push-in/settle is evident between frames.
- Dry render, block 25 — frames at t=0.3 / t=1.5 / t=2.6 inspected:
  PASS. t=0.3 shows the open book (tally columns, the gold conch and
  the scratched-through pencil conch of the traced art) over Mango's
  exterior plate; t=2.6 shows the closed book after the 1.9 s swap
  key, reframed by the push-in.
- Block 2 was not dry-rendered (21 s held insert; it rides the same
  code path as block 25). Stated plainly rather than implied.
- The prop staging keys are first-pass values authored from the beat
  data; their placement/scale are subject to Ryan's QC eye, like any
  staging.

### Remaining insert fails — named missing props (by design)

- **Blocks 3, 22** — the radio on its crate: no radio vector exists
  anywhere on file.
- **Block 47** — the full-frame book-page drawing of beat 2.13:
  book-open.svg is the book object, not that drawing. Not faked.
- **Blocks 51, 53, 68, 69** — the USS Conch framed picture: a mockup
  exists (08-uss-conch-frame.jpg) but was never vectored.

---

## FEATURE 2 — WHEEL-SPIN (Master C8): **PASS**

### Root cause

The vehicle sequencer already had wheel-overlay spin code
(angle = −degrees(S/r)), but `studio/props/vehicle-layers/
vehicle-sprites.json` carries wheel geometry **only for the batch-13
LEFT-facing sprites**. The performed sprites are the batch-14
RIGHT-facing set (blazer-r-*, coronet-r-*), which have no geometry
entries — the wheel lookup returned an empty list, the overlays never
fired, and the vehicles translated with **no wheel rotation**: exactly
the C8 debt. Wheel sprites exist (blazer-wheel.png 457×457,
coronet-wheel.png 452×451, direction-neutral).

### What was built

- **Geometry measured** for all six performed sprites and recorded in
  `vec_chain_data.json` (`vehicle_geometry` + provenance note):
  - Five profile sprites by prep_vehicle_geom.py's own ring-scan
    method (scores 0.91–1.00), visually overlay-verified:
    blazer-r-profile-driver (155,196,56),(479,193,55);
    blazer-r-brake (148,206,57),(475,275,52);
    blazer-r-squat (171,248,53),(483,167,57);
    blazer-r-air (159,216,59),(477,156,52);
    coronet-r-profile (173,160,39),(539,139,42);
    coronet-r-brake (160,159,44),(547,186,41).
  - **coronet-r-roll** (front-3/4 view): the ring scan fails on it
    (locks onto door panels). Two hand measurements also failed the
    composite check in dry render — caught because the overlays
    visibly missed the drawn tires. Final values were read from
    native-resolution crops of the body-only composite:
    **ellipses [88, 154, 20, 42] and [330, 216, 32, 46]**
    (hub centres + tire ellipse radii). The failure history is
    recorded in the chain data note, not buried.
- **Ellipse support**: a 3/4 tire is an ellipse [cx, cy, rx, ry]. The
  tire's outline is a fixed ellipse — the wheel plane never moves,
  only the pattern turns inside it — so the overlay rotates the wheel
  art in its own circular space first, then squashes it into the
  drawn tire's ellipse box. (The first implementation squashed first
  and rotated the ellipse; a rotated ellipse does not fit its own
  axis-aligned box and the overlay clipped. Caught in the composite
  check, fixed.) Spin angle = −S/ry for ellipses, −S/r for circles.
- **Vehicle path in the vec renderer** (`_resolve_vehicle` /
  `render_vehicle_block`), porting the sequencer's authored
  conventions: state-sprite map, wheelbase normalisation, target
  widths (blazer 0.46 / coronet 0.48 of plate width), the authored
  ground table, drift and formation offsets, roll tilt on profile
  sprites. Continuation blocks ride their basis block's tracks at
  basis-frame offset (96→95, 98→97, 103→102). Camera from the track
  or the gap block's camera_intent, closed set enforced. A plate is
  required, same rule as characters.
  - **C8 gate at resolve**: every sprite reachable from the block's
    keyed states must have measured geometry and existing PNGs, or
    the block fails loud naming the sprite. Wheels cannot silently
    not turn.
  - **Camera guard**: the house `camera_guard.guard_track`, as the
    sequencer runs it. Vehicles traverse the frame (C7) — a pursuer
    mid-entry is legitimately part-out in the opening frames — so
    the strict character guard does not apply; guard_track
    grows/shifts the window to hold the formation and **names any
    frame it cannot fully contain as unframable in the block log**.
    Best effort shown, never hidden.
- The wheel layer composites the wheel sprite over each drawn wheel
  at angle = −degrees(S/r_plate), S = trapezoid integral of the
  track's authored v (0–820 plate px/s across tracks).

### Evidence

- Chain verify: vehicle bucket = **7** — blocks **80, 95, 96, 97,
  98, 100, 124**. Block 124 performs its BLAZER track; its BAIT CART
  track is skipped and named in the block log (the sequencer's
  convention). **Block 119 (SKIFF) fails loud**: no layers or wheel
  art on file.
- **C8 identity, numeric**: for every wheel of every sprite in every
  state at four distances, the reported final angle equals
  −degrees(S/r_plate) — **96 cases, worst deviation 0.0047°**, which
  is entirely the 0.01° rounding of the reported angles. The contact
  patch's surface speed is the ground speed; nothing slides.
- Dry renders inspected:
  - **Block 95** (both cars, fork-night plate): frames t=0.3 / 4.0 /
    8.3 — Coronet enters from behind, nose-to-tail by t=8.3; wheel
    overlays sit on the drawn tires; block log shows the Coronet's
    front wheel at −4,828° over 6,137 plate px, matching S/r.
  - **Block 96** (continuation riding 95's tracks): frame t=4.0 —
    formation clean.
  - **Block 80** (Coronet, incl. the roll state): frame t=5.0 —
    ellipse overlays hug both 3/4 tires, hubs centred.
  - Guard logs are carried in every vehicle block log (frames
    adjusted, unframable frames named, max shift/growth).

### Caveats, stated plainly

- Wheels slave to the authored track integral S — the sequencer's
  own convention in both chains. The slow formation drift (~47 px/s)
  is not wheel-slaved in either chain.
- Occupants in-cab are not composited by the vehicle path (same as
  the sequencer).
- **Unmasked by this feature**: vehicle blocks **85, 88, 91, 92, 99,
  102, 103** now fail on the PLATE gate — they previously hid behind
  the vehicle gate. That is the next plate-mapping tranche (chase
  geography); mapping them is a separate desk decision, not done here.
- Merging the measured geometry into `vehicle-sprites.json` would
  fix the same latent gap in the v3 sequencer. Not done — parent's
  call.

---

## Environment note

All renders ran locally with the vector-proof venv
(PIL 13.0.0 + cairosvg) and ffmpeg at /usr/bin/ffmpeg. Dry-render
frames were written to /tmp/feature-frames/ (ephemeral; the block
logs carry the numbers). Nothing was pushed to GitHub.
