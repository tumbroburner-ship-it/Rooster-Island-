# Animator program

Screenplay in, animatic out. You write Fountain pages, the tools make
beat sheets you can edit, those become keyframes for the Godot rig
animator, and the shots assemble into a scene animatic.

The tools do not invent story or motion. If a character, action, or
location is unknown, they say so and wait. Medium Rare is voice only
and is never drawn.

## Studio layout

Everything the pipeline reads lives under `studio/`, on relative paths.
Clone the repo and you have the same folders.

```
animator-program/
  studio/
    rigs/                 rig JSON, part PNG folders, PSDs
    props/                held objects
    backgrounds/          location plates
    poses/                action library, one YAML per rig
    cast.yaml             screenplay names → rigs
    locations.yaml        known locations
    BOARD.md              shared job board
    productions/<name>/
      screenplay.fountain
      beats/              editable beat sheets
      audio/              optional line recordings
  godot-rigs/             the Godot animator
  pipeline/               Fountain → beats → keyframes → render
  setup.sh                check that this clone can run
```

`studio/rigs/` uses the same flat layout as the cutout program:
`iau.rig.v2.json` next to `iau-parts-v2/` and the PSD. Copy that folder
straight in. The 30 JSON manifests are already there. Part art is not
in the repo yet; placeholder shapes cover demos.

Empty folders keep a README that says what belongs there. Render
caches stay in `productions/<name>/render/` and are not committed.

## One-time check

```bash
cd animator-program
./setup.sh
```

That reports Python, PyYAML, ffmpeg, Godot, and the studio files.
Install anything it marks `MISS`. Godot 4.x: set `GODOT=/path/to/godot`
if it is not on your PATH as `godot`.

## Writer workflow

1. Put the screenplay in `studio/productions/<name>/screenplay.fountain`.
2. Optionally add Fountain notes for direction:

   ```
   [[shot: two-shot]]
   [[location: sample-stage]]
   [[action: DIG raise]]
   [[place: IAU right]]
   [[duration: 4]]
   ```

   Actions must already exist in `studio/poses/<rig>.yaml`. The library
   starts with `rest` plus each rig's test poses (`fold`, `raise`,
   `crouch`, and the character-specific ones).

3. Make beat sheets:

   ```bash
   python3 pipeline/ri.py beats <name>
   ```

   Open `studio/productions/<name>/beats/scene-01.yaml` and edit shots,
   who is on stage, placement, actions, dialogue, and timing.
   Re-running `beats` after a screenplay revision keeps your edits.

4. Compile and render:

   ```bash
   python3 pipeline/ri.py compile <name>
   python3 pipeline/ri.py render <name>
   ```

   Or all three steps:

   ```bash
   python3 pipeline/ri.py run <name>
   ```

   The animatic lands in `studio/productions/<name>/render/animatic-final.mp4`.
   Subtitles are optional (`--no-subtitles` to skip). Drop wav files in
   `audio/` named after the line id (`1.1.d1.wav`) to mix them in.
   There is no lip sync.

5. If something is unresolved, the report names the scene and shot.
   Fix the beat sheet or the library, then compile again. `--draft`
   skips unresolved items so you can look at a rough cut.

## Sample (not canon)

`studio/productions/sample-not-canon/` is a short SAMPLE. It is not
canon. Two characters share one two-shot.

```bash
python3 pipeline/ri.py run sample-not-canon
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
in `godot-rigs/camera-kit.json`.

Studio protocol: `../STUDIO-PROTOCOL.md`. Tool research (not installed):
`STUDIO-TOOL-RESEARCH.md`.
