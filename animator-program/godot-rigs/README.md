# Godot rig animator (Rooster Island)

A small, standalone Godot 4 project (GDScript) that loads the show's 2D
cutout rigs (`*.rig.v2.json`, including Zero's older schema), builds the joint
hierarchy on the stored pivots, animates between authored key poses in a JSON
file, and renders PNG frames that one command turns into an MP4. Several
characters can share one shot; camera framings come from the authored
`camera-kit.json` and are never invented at render time.

Drop this folder into `animator-program/` as `animator-program/godot-rigs/`.

## Requirements

- Godot 4.x (developed and tested with 4.8 stable). Set `GODOT=/path/to/godot`
  if it is not on `PATH` as `godot`. Keep the binary outside this folder.
- ffmpeg (for the MP4).
- xvfb (`xvfb-run`) when there is no display. `render.sh` uses it automatically
  when `DISPLAY` is unset. Rendering uses the OpenGL compatibility renderer
  (llvmpipe is fine). `--headless` cannot render frames, so it is used only for
  validation and tests.

## Quick start

```bash
cd animator-program/godot-rigs
export GODOT=/path/to/godot

# check every bundled manifest loads (placeholder art)
$GODOT --headless --path . --script src/main.gd -- --check-rigs ../studio/rigs --placeholder

# automated tests
./run_tests.sh

# render the demo animations (placeholder shapes, since part art is not bundled)
./render.sh examples/demo_iau.json out/iau.mp4 --placeholder --frames out/iau_frames
./render.sh examples/demo_zero.json out/zero.mp4 --placeholder
./render.sh examples/demo_two_shot.json out/two.mp4 --placeholder
```

`render.sh ANIM.json OUT.mp4 [options]`

| option | meaning |
|---|---|
| `--rigs DIR` | folder with `<rig>.rig.v2.json` and the `<rig>-parts-v2/` folders (default: `../studio/rigs`) |
| `--placeholder` | draw stand-in shapes for missing part art |
| `--frames DIR` | keep the PNG frames (transparent unless a background is set) |
| `--background IMG` | background image, scaled to the frame |
| `--background-color '#rrggbb'` | solid background colour |
| `--validate` | load and check only, no rendering, no GL needed |

Relative paths are resolved from the directory you run the command in.
Without `--frames`, frames are written beside the MP4 in a hidden folder that
is removed afterwards. Nothing is written to `/tmp`.

## Rigs and art

The 30 rig manifests live in `animator-program/studio/rigs/`, in the same
flat layout as the cutout program: `<name>.rig.v2.json` next to
`<name>-parts-v2/` and the PSD. Part images are read from the `file` path
in each manifest, relative to the manifest's folder, e.g.
`studio/rigs/iau-parts-v2/head.png`. The part PNGs are not in the repo yet.
When the real part folders are copied in next to the manifests, they load
with no code change.
Each part image must be exactly the size of its `bbox_master`
(`[x0, y0, x1, y1]`), and it is placed at `(x0, y0)` on the master canvas.

Without `--placeholder`, a missing part image is an error. With it, a missing
part is drawn as a simple inked shape from its bbox and pivots (limbs as
capsules from the pivot toward the child joint, other parts as ellipses), with
a dot at the pivot.

## Geometry and angle convention

The pose is computed exactly as `render_rig_v2.py` / `rigbuild.py` do: each
part's full-canvas layer is rotated about its own pivot, then about its
parent's pivot, and so on up to the root, all about the stored rest pivots.
The whole rig is then shifted by `__dx` / `__dy`.

**Angles are degrees, positive = counter-clockwise as viewed on screen.**
This is the PIL `Image.rotate()` convention, checked empirically: PIL
`rotate(+90)` moves a mark below the pivot to the right of the pivot. Both
renderers pass pose angles straight to `PIL.Image.rotate`, so the test poses in
`specs.py` and the solved grip poses use this convention. Godot's 2D rotation is
clockwise-positive, so the animator applies `-angle`.

Note: Zero's manifest says "Angles are screen-clockwise-positive degrees in the
renderer (PIL rotate is CCW-positive; the renderer negates)." The renderer code
does not negate, so that note does not describe the code. This project follows
the code.

`rest_rotation_deg` is 0 in every part of all 30 manifests and is not applied.

## Draw order

Draw order comes from `layer_manifest.rest_z_order_back_to_front`, not from the
per-part `z` values and not from the hierarchy. The order must list every part
exactly once, or loading fails.

Per-pose layering is declared in the animation file under `layer_states`:

```json
"layer_states": {
  "grip": {
    "props": [{"name": "page", "after": "forearm_L", "parent": "torso",
               "file": "page.png", "bbox_master": [236, 430, 470, 640]}]
  },
  "grip_full": {
    "order": ["tail", "...", "forearm_L", "page", "hand_R", "..."],
    "props": [{"name": "page", "parent": "hand_R", "bbox_master": [236, 430, 470, 640]}]
  }
}
```

- `order` is a full back-to-front list of parts plus the props declared in that
  state. It must cover them exactly once.
- Without `order`, the rest order is used and each prop is inserted directly
  after the part named by its `after`.
- `parent` (optional) makes the prop follow that part's full chain, as a child
  of it would. Without it the prop stays fixed on the canvas (apart from the
  rig offset). A prop can be rotated by its own key `"prop:<name>"`, about the
  centre of its bbox.
- A prop image may be a cropped image placed at `bbox_master`, or, with no
  `bbox_master`, a full-canvas image placed at (0, 0). In placeholder mode a
  missing prop image is drawn as a stand-in inside `bbox_master`.

A key switches layer state with `"layers": "<state>"`, or `"layers": "rest"` to
go back to the rest order. The state holds until a later key changes it. A key
whose `"name"` matches a layer state or a manifest `pose_overrides` entry also
selects it.

The existing `pose_overrides` are prose. If a key references one and the
animation does not declare a machine-readable `layer_states` entry of that
name, rendering stops with an error quoting the prose. Nothing is ignored
silently. For example, the exported Harmony test poses stop at `uncross_R`
until you add:

```json
"layer_states": {"uncross_R": {}, "uncross_L": {}}
```

which declares "same as rest", as Harmony's prose says.

## Animation JSON

```json
{
  "rig": "iau",
  "fps": 24,
  "duration": 6.0,
  "size": [1280, 720],
  "placement": {"scale": 1.0, "offset": [0, 0], "mirror": false},
  "background": "bg.png",
  "background_color": "#eee6cd",
  "placeholder": false,
  "follow_through": {"lag": 0.06, "parts": ["tail", "necklace"]},
  "layer_states": {},
  "keys": [
    {"t": 0.0, "pose": {}},
    {"t": 0.8, "pose": {"forearm_R": 100, "hand_R": 15, "forearm_L": -100, "hand_L": -15}},
    {"t": 1.4, "name": "fold", "pose": {"forearm_R": 100, "hand_R": 15, "forearm_L": -100, "hand_L": -15}},
    {"t": 2.2, "pose": {}, "ease": "linear"}
  ]
}
```

- `pose` maps part names to angles. A part not listed in a key is at rest (0)
  in that key, as in the renderers' pose dicts. `__dx` and `__dy` move the
  whole rig (positive `__dy` is down).
- `ease` on a key shapes the motion from that key to the next: `smooth`
  (default, slow in / slow out, smoothstep), `linear`, `in`, `out`, `hold`.
  Angles are interpolated directly, so every part turns on an arc about its
  pivot.
- `follow_through.lag` (seconds) delays each part's own angle by
  `lag * (depth - 1)`, where depth counts joints from the root. Parts on the
  root have no delay, their children lag by one `lag`, and so on, so
  extremities trail. `parts` optionally limits which parts lag. Before time 0
  the first key is held.
- `size` is the output frame (default: the rig's master canvas). `placement`
  scales, offsets and optionally mirrors the rig on that frame.
- `duration` defaults to the last key's time. Frames run from 0 to duration
  inclusive, at `fps`.
- Paths inside the animation (`background`, prop `file`) are relative to the
  animation file.

## Multi-character shots and camera framings

A shot file can put several rigs on one frame:

```json
{
  "fps": 24,
  "duration": 4.0,
  "framing": "two-shot",
  "background_color": "#d9c7a3",
  "placeholder": true,
  "characters": [
    {"id": "dig", "rig": "dig", "slot": "left", "keys": [{"t": 0, "pose": {}}]},
    {"id": "iau", "rig": "iau", "slot": "right", "keys": [{"t": 0, "pose": {}}]}
  ]
}
```

`framing` names an entry in `camera-kit.json` (`wide`, `two-shot`, `medium`,
`close`). Each character's `slot` (`left`, `center`, `right`) takes that
framing's authored scale and offset. A character may instead set its own
`placement`. Each rig still draws with its own layer manifest; characters
stack in list order, later in front. Single-rig files keep working unchanged.

Unknown framings and unknown slots fail loudly.

## Exporting the test poses

```bash
python3 tools/export_test_poses.py /path/to/specs.py examples/test-poses
```

Writes `<rig>.test-poses.json` for each rig in `specs.py`: rest, then each test
pose, held, returning to rest between poses. `examples/test-poses/` holds the
export from the specs of 2026-12-28.

## Errors

The animator stops with a non-zero exit and an `ERROR:` line for: a missing
manifest or part image, a part image of the wrong size, a parent that is not a
part or `root`, a parent cycle, a draw order that does not cover the parts
(and props) exactly once, an unknown part in a pose, an unknown layer state, a
referenced prose override, a prop with a bad parent or `after`, and an unknown
ease.

## Tests

`./run_tests.sh` runs `tests/run_tests.gd` headless. It checks that all 30
manifests load, the rotation sign, hierarchy transforms against the
`render_rig_v2.global_point` formula, that draw order follows the manifest,
the loud failures listed above, easing, `__dy`, follow-through, layer states
and prop insertion, plus multi-character shots and authored framings.

## Limitations

- Rigid parts only: no mesh deformation, no part translation other than the
  whole-rig offset. Camera framings are still placements from the authored
  kit. Moving camera (push-in, pan, hold), freeze, fade, and split-screen
  compositing live in the animate stage (`pipeline/ri.py animate`), which
  renders with this engine and then applies the authored move.
- Shared-rig color overlays (YNI Guyz, Meouii Cats, and the other riders)
  are not painted yet. A shot may set `tint` on a character as a SAMPLE
  stand-in so copies of one rig can be told apart. Tint is not a design.
- A character may set `tint` (`#rrggbb`) to modulate its sprites.
- Layer state changes are cuts at the key, not blends.
- Placeholder shapes are stand-ins built from bounding boxes. They show
  pivots and motion, not the characters' designs.
- The T1-01 counter stack (character behind the counter, then forearms, page
  and hands over it) is a layout composite, not a rig pose, and is not
  reproduced here.
- MP4 has no alpha. Transparent frames are flattened onto the background
  colour, or white if none is given. Use `--frames` for transparent PNGs.

## License

The owner has not chosen a license for this code. Godot is MIT. ffmpeg is
used as an external tool.
