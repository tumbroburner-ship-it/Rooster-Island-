# Showstopper v4 (polish pass)

Lives in the same folder as v3 and reuses its art and timing. The v3 files are unchanged.

- `build_v4.py`: the v3 build with Godot finishing on (color grade, warm stage-light pools that shift by section, light vignette; glow, rim light and grain off) and mouths driven by `inputs/mouth-track.json`. Layout, coverage, cuts and singer assignments match v3.
- `vocal_sync.py`: estimates the vocal from the mixed song (center channel, 300-3000 Hz band-pass, syllable envelope, 2-frame minimum hold) and writes the mouth track.
- `inputs/mouth-track.json`: the mouth track used for this render.
- The Godot finishing code is in `animator-program/godot-rigs/src/main.gd` on this branch.

## Rebuild
Needs Python 3 with Pillow and numpy, ffmpeg, xvfb-run and Godot 4.8.

    GODOT_BIN=/path/to/godot python3 animator-program/studio/productions/showstopper-v3/build_v4.py

Output: `showstopper-v4.mp4` in this folder, with generated files in `v4_*`. Set `V4_FINISHING=0` to render without finishing.

To regenerate the mouth track (optional):

    python3 vocal_sync.py ../showstopper-test/audio/showstopper-medley.m4a inputs/mouth-track.json
