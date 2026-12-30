# End-to-end animation pipeline — design

*Built 2026-12-29. Open-source core, Runpod as the optional GPU host.
The tools do not invent story or canon. Medium Rare is never depicted.*

Once the bible/codex is in the repo with rigged characters and
backgrounds, a production is:

**screenplay → beats → score → animate → voice punch-ins → assemble**

Showstopper is the first real test later. This document describes the
machinery. It does not lock Showstopper blocking, lyrics, or color
assignments.

## What is working vs interface only

| Piece | Status |
|---|---|
| Fountain → editable beat sheets | Working (existing) |
| Score attach, librosa grid, manual BPM fallback | Working |
| Per-section tempo and section boundaries | Working |
| Beats/bars snapped to the grid | Working |
| Formations for 4+ performers | Working |
| Color variants of a shared rig | Working as tint stand-ins until overlay art exists |
| Held props via `layer_states` | Working (placeholder art until props land) |
| Looping / beat-synced actions | Working |
| Camera push-in, pull-out, pan, hold, easing | Working (post-render crop) |
| Freeze and fade | Working |
| Split-screen layouts (each panel frames one performer) | Working |
| Per-line voice takes and single-line replace | Working |
| Mix voice over score, assemble MP4 | Working |
| Runpod dry-run and mock/local backends | Working |
| Runpod live pod start/stop client | Exercised: a live render succeeded on an RTX 4090 |
| ACE-Step score generation | Interface only (`score --generate` writes a job spec) |
| Chatterbox clone | Optional hook to `voice-cloner/clone_speak.py` |
| Rhubarb lip-sync timing | Optional hook if the `rhubarb` binary is installed |
| Wan 2.2 / ComfyUI video | On hold by owner decision. No AI video in this build. |
| Sequence QC before render | Working (`ri.py qc`) |
| Idle motion, hit timing, chase camera and parallax | Working lean core |

## Stages, inputs, outputs

| Stage | Command | Reads | Writes |
|---|---|---|---|
| Beats | `ri.py beats <name>` | `screenplay.fountain`, cast, locations, poses | `beats/scene-XX.yaml` |
| Score | `ri.py score <name>` | track, optional `score/sections.yaml`, `--bpm` | `score/track.*`, `score.yaml`, `beat-grid.yaml`; snaps beat-sheet durations |
| Animate | `ri.py animate <name>` | beats, grid, formations, layouts, variants, props, rigs | `render/shots/`, `render/picture.mp4`, `render/timeline.json` |
| Voice | `ri.py voice <name>` | beat-sheet line ids, takes | `audio/voice/<line>/`, `audio/mix/` |
| Assemble | `ri.py assemble <name>` | picture, score, voice mix | `render/final.mp4` |
| Status | `ri.py status [name]` | production folders | printed table |
| Runpod | `ri.py runpod <name>` | production inputs | `runpod/` package and log (gitignored) |

`ri.py pipeline <name>` runs beats → score → animate → voice → assemble
when a track is already in the production.

The earlier animatic path (`compile`, `render`, `run`) still works.

## File contracts

```
studio/
  bible/                  codex home; empty until Ryan files it
  formations.yaml         4+ performer slots
  camera-moves.yaml       authored moves
  split-layouts.yaml      split-screen panel grids
  color-variants.yaml     shared-rig variants
  props/catalog.yaml      held props, parent part, bbox
  audit/gpu-layout.yaml   diffusion-over-layouts audit gate (not_cleared)
  productions/<name>/
    screenplay.fountain
    cast.yaml             optional production overlay
    beats/scene-XX.yaml
    score/sections.yaml   optional per-section start/end/bpm
    score/beat-grid.yaml
    audio/voice/<line-id>/takes/ and current.wav
    render/               caches, not committed
```

Beat-sheet fields the later stages read, in addition to the original
shot keys:

- `section` — score section id; beat numbers are local to that section
- `duration_beats` / `duration_bars`
- `camera` — `push-in`, `pull-out`, `pan-left`, `pan-right`, `hold`
- `formation` — name from `formations.yaml`
- `layout: split-2x2` (or another `split-layouts.yaml` name)
- `split_screen.panels[]` — optional per-panel character and framing
- `freeze.at_beat` / `freeze.hold_beats`
- `fade.duration_beats`
- character `color`, `prop`, `loop`

A missing pose, formation, layout, color, prop, or section is reported.
Nothing is invented.

## Score: one BPM is not assumed

A production may lock a single `--bpm`, let librosa estimate one grid,
or file `score/sections.yaml`:

```yaml
sections:
  - id: ballad
    start: 0.0
    end: 24.0
    bpm: 72
  - id: strut
    start: 24.0
    end: 48.0
    bpm: 100
```

Each section keeps its own tempo and boundaries. A shot names
`section:` and times itself in that section's beats. If a section has
no `bpm`, librosa estimates that window; if that fails, the stage asks
for a BPM. Showstopper's ~118s medley can change tempo from the ballad
through the chant finale without forcing one global grid.

## Animate: split-screen

A vintage-TV harmony shot is a beat-sheet option, not a special case
hidden in code:

```yaml
layout: split-2x2
camera: hold
```

The animate stage renders one panel per performer, each with its own
framing (default `close`), then composites the authored layout. Panel
count comes from the layout file. The stage does not invent a fifth
panel or a missing singer.

Layer-manifest rules are unchanged: draw order still comes from
`layer_manifest.rest_z_order_back_to_front`, and props enter through
machine-readable `layer_states`.

## Voice punch-ins

Each dialogue line has its own folder. `--replace LINE --take FILE`
adds a new take for that line only. Other lines keep their current
takes. Placeholder tones are for samples, not clones.

## Local vs Runpod

| Work | Where |
|---|---|
| Beats, score grid, animate (Godot + camera/split), voice mix, assemble | Local CPU |
| Chatterbox clone | Local CPU, or GPU later with approval |
| ACE-Step | Runpod later, after approval; hook only |
| Wan 2.2 / AI video | On hold by owner decision. Do not run. |
| Runpod runner | REST API v2. HTTPS proxy agent is the preferred transport; SSH is a fallback. Dry-run and mock never leave the machine. |

## Approval gates

1. Creative substance stays Ryan's. Agents format and flag; they do not add story.
2. GPU work needs explicit `--approve` on that run.
3. GPU integration of rigged layouts (diffusion over those layouts, Wan, ComfyUI) also needs `studio/audit/gpu-layout.yaml` cleared. It is `not_cleared` today. A plain Godot render on a pod still needs `--approve` and does not need this audit gate.
4. Runpod defaults to dry-run. `--execute` without `--approve` refuses.
5. Max runtime and spend cap are enforced before a start.
6. The pod this run created is **terminated** in a `finally` block, including on failure. A stopped pod still bills storage. A failed teardown is reported loudly. Existing pods on the account are never touched.
7. The only required credential is `RUNPOD_API_KEY`. The runner generates an ephemeral SSH key and passes the public key at pod creation. The public repo holds no secrets and no pod IDs.

## First live render

REST API v1 (`https://rest.runpod.io/v1`) was retired on 2026-11-15. Use v2.

The only environment variable required:

```bash
export RUNPOD_API_KEY=...   # already in the environment on the render machine
```

Prepare the sample, then one command:

```bash
cd animator-program
python3 pipeline/ri.py beats yni-guyz-sample-not-canon
python3 pipeline/ri.py runpod yni-guyz-sample-not-canon --job animate --execute --approve --backend runpod --max-usd 1 --max-minutes 30
```

The live path was exercised: after the transport fixes, a render succeeded on an RTX 4090. Default spend cap is $1. The runner checks `GET /v2/billing/balance` before creating a pod. If a GPU type returns HTTP 400 because no instances are available, the runner tries other GPU types and both SECURE and COMMUNITY clouds, skipping any placement whose catalog price would exceed the spend cap. A plain Godot animate job needs `--approve` and does not need the audit gate. Diffusion over rigged layouts still needs `studio/audit/gpu-layout.yaml` cleared. The preferred transport is `https://<pod-id>-8080.proxy.runpod.net` with a per-run bearer token, because outbound SSH may be blocked.
8. QC: approved/ vs quarantine/ still applies at hand-off. This pipeline writes `render/final.mp4`; filing is a separate DONE step.

## Sequence QC

`python3 pipeline/ri.py qc <production>` compiles the beat sheets and
checks the sequenced keyframes before a render. The report lands in
`render/qc/sequence-report.md`. It flags dropped or unsupported actions,
characters frozen past the hold threshold, timing drift, cut-off
characters, wrong cast counts, wide shots with small performers, camera
moves that barely read, split-screen panels that still show the whole
stage, and screen-direction flips with no on-screen turn.
It also checks layers on every compiled shot: body-part order from back
to front, held instruments behind the hands and in front of the torso,
mouth swaps that keep `head_sing` directly in front of the head, performer
overlap that matches stage depth, feet on the stage floor, a foreground
layer so mics and stage instruments stay in front of the performers, and
missing or duplicated parts.

Characters with no authored action get offset idle motion. Explicit
holds and freeze beats are exempt from the freeze check.

## Fight and chase core

`ANIMATION-MASTER.md` fight and chase rules, lean implementation:

- shots may set `fps: 24`
- `hit` is wind-up, a 1–2 frame strike, an impact hold, and a slower recovery that overshoots
- `hit-react` staggers head, then torso, then feet
- `facing` mirrors a rig; `side_lock` is recorded for QC
- a shot may `detach` a prop
- `background_layers` scroll at different rates
- wheel rotation is matched to ground travel
- chase cameras may lag, and shake only on named impacts

## Sample

`studio/productions/pipeline-sample-not-canon/` is a short SAMPLE. It
is not canon. Four SAMPLE performers, two tempos, a split-screen shot,
camera moves, freeze-to-fade, and a replaced voice line.
