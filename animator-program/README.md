# Animator program

Screenplay in, finished picture out. You write Fountain pages, the
tools make beat sheets you can edit, a score locks the beat grid,
animation renders picture, voice punch-ins land on their own takes,
and assemble muxes picture, score, and voice.

The tools do not invent story or motion. If a character, action,
location, formation, layout, or section is unknown, they say so and
wait. Medium Rare is voice only and is never drawn.

Design of the full pipeline: [PIPELINE-DESIGN.md](PIPELINE-DESIGN.md).

## Studio layout

Everything the pipeline reads lives under `studio/`, on relative paths.
Clone the repo and you have the same folders.

```
animator-program/
  studio/
    bible/                codex home (empty until filed)
    rigs/                 rig JSON, part PNG folders, PSDs
    props/                held objects + catalog.yaml
    backgrounds/          location plates
    poses/                action library, one YAML per rig
    formations.yaml       4+ performer slots
    camera-moves.yaml     push-in, pull-out, pan, hold
    split-layouts.yaml    split-screen panel grids
    color-variants.yaml   shared-rig variants
    audit/gpu-layout.yaml GPU layout audit gate
    cast.yaml             screenplay names → rigs
    locations.yaml        known locations
    BOARD.md              shared job board
    productions/<name>/
      screenplay.fountain
      beats/
      score/              track, sections, beat grid
      audio/voice/        per-line takes
      render/             picture and final MP4 (not committed)
  godot-rigs/             the Godot animator
  pipeline/               one CLI for every stage
  setup.sh                check that this clone can run
```

`studio/rigs/` uses the same flat layout as the cutout program:
`iau.rig.v2.json` next to `iau-parts-v2/` and the PSD. The 30 JSON
manifests are already there. Part art is not in the repo yet;
placeholder shapes cover demos.

## One-time check

```bash
cd animator-program
./setup.sh
```

That reports Python, PyYAML, numpy, Pillow, librosa, ffmpeg, Godot,
and the studio files. Install anything it marks `MISS`. Godot 4.x:
set `GODOT=/path/to/godot` if it is not on your PATH as `godot`.

## Writer workflow

1. Put the screenplay in `studio/productions/<name>/screenplay.fountain`.
2. Optionally add Fountain notes for direction:

   ```
   [[shot: wide]]
   [[location: sample-stage]]
   [[section: ballad]]
   [[duration_beats: 8]]
   [[formation: line-4]]
   [[layout: split-2x2]]
   [[camera: push-in]]
   [[action: DIG raise]]
   [[color: SAMPLE-A sample-blue]]
   [[prop: SAMPLE-A sample-mic]]
   [[freeze: at_beat 7 hold_beats 2]]
   [[fade: duration_beats 2]]
   ```

   Actions must already exist in `studio/poses/<rig>.yaml`.
   Formations, layouts, camera moves, colors, and props must already
   be authored. Split-screen is a beat-sheet option: each panel frames
   its own performer.

3. Beats, then score, then picture, voice, and assemble:

   ```bash
   python3 pipeline/ri.py beats <name>
   python3 pipeline/ri.py score <name> --attach track.wav
   python3 pipeline/ri.py score <name> --attach track.wav --sections score/sections.yaml
   python3 pipeline/ri.py score <name> --bpm 118          # manual fallback
   python3 pipeline/ri.py animate <name>
   python3 pipeline/ri.py voice <name> --placeholder
   python3 pipeline/ri.py voice <name> --replace 1.1.d1 --take new.wav
   python3 pipeline/ri.py assemble <name>
   python3 pipeline/ri.py status
   ```

   Score does not assume one global BPM. `score/sections.yaml` can
   change tempo and boundaries per section. Shot timing in beats or
   bars snaps to that section's grid.

   The earlier animatic path still works:

   ```bash
   python3 pipeline/ri.py run <name>
   ```

4. GPU / Runpod (dry-run by default; this repo does not start a pod
   unless you pass `--execute --approve` yourself):

   ```bash
   python3 pipeline/ri.py runpod <name> --job animate
   python3 pipeline/ri.py runpod <name> --job animate --execute --approve --backend mock
   ```

   The live path was exercised and a render succeeded on an RTX 4090.
   A live render needs only `RUNPOD_API_KEY` in the environment.
   REST API v1 is retired; the runner uses `https://api.runpod.io/v2`.
   Default spend cap is $1. If a GPU type has no instances, the runner
   falls back through other GPU types and clouds within that cap.
   HTTPS proxy transport is preferred when outbound SSH is blocked.
   A plain Godot render needs `--approve`. The audit gate applies to
   diffusion over rigged layouts.

   ```bash
   python3 pipeline/ri.py beats yni-guyz-sample-not-canon
   python3 pipeline/ri.py runpod yni-guyz-sample-not-canon --job animate --execute --approve --backend runpod --max-usd 1 --max-minutes 30
   ```

   ACE-Step, Chatterbox, Rhubarb, and Wan 2.2 are optional hooks.
   See PIPELINE-DESIGN.md for what is fully working versus interface
   only.

## Samples (not canon)

`studio/productions/sample-not-canon/` is the original two-shot
animatic sample.

`studio/productions/pipeline-sample-not-canon/` is the end-to-end
sample: four performers, two tempos, split-screen, camera moves,
freeze-to-fade, and a replaced voice line.

`studio/productions/yni-guyz-sample-not-canon/` renders the four
real-art YNI Guyz rigs. Singing actions open the mouth with
`head_sing.png`.

```bash
python3 pipeline/tools/run_sample.py
```

## Tests

```bash
cd animator-program
python3 -m unittest discover -s pipeline/tests -v
cd godot-rigs && ./run_tests.sh
```

## Godot animator

See `godot-rigs/README.md`. Several characters can share one shot.
Camera framings (`wide`, `two-shot`, `medium`, `close`) are authored
in `godot-rigs/camera-kit.json`. The animate stage adds formations,
split-screen, camera moves, freeze, and fade on top of that renderer.

Studio protocol: `../STUDIO-PROTOCOL.md`. Tool research (not installed):
`STUDIO-TOOL-RESEARCH.md`.
