# Showstopper v3 (first rough)

Editable source for the Showstopper live-band rough cut. Lives at `animator-program/studio/productions/showstopper-v3/`.

Lineup: Red drums, Green keys (back row); Blue bass, Yellow guitar (front row).

- `build_v3_final.py`: shot plan, placement, motion, Godot render and ffmpeg assembly.
- `placement4/solved_poses.json`: base poses. `solve_placement4.py` regenerates them (optional).
- `props/`, `golden-palms-stage.jpg`, `inputs/`: art and timing. Audio comes from `../showstopper-test/audio/`.
- `final_shots/`: generated shot files (absolute paths from the original machine; the build rewrites them).
- Godot finishing support is in `animator-program/godot-rigs/src/main.gd` and is off in this cut.

## Rebuild
Needs Python 3 with Pillow and numpy, ffmpeg, xvfb-run and Godot 4.8.

    GODOT_BIN=/path/to/godot python3 animator-program/studio/productions/showstopper-v3/build_v3_final.py

Output: `showstopper-v3.mp4` in this folder.
