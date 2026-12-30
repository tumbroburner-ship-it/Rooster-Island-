# Showstopper v5 (smile faces)

Unzip into `animator-program/studio/productions/showstopper-v3/`, alongside the v3 and v4 files. All v5 filenames are new.

- `build_v5.py`: based on `build_v4.py`. Adds `head_smile_half` and `head_smile` layer states, attached to the head in the same way as `head_sing`, with all existing props and layer order kept.
- Characters that are not singing in a shot, and all characters outside the vocal windows, cycle through original, half smile, full smile (about 3-4 seconds), half smile and rest. Cycles differ per character. Assigned singers keep their v4 mouth sync during vocal windows.
- `v5_faces/`: eight smile head PNGs, two for each of Red, Blue, Yellow and Green, plus `make_smiles.py`. The PNGs are the same size and registration as each rig's `head.png`.
- The build loads these PNGs directly from `v5_faces/`. No changes to the repo's rig files are needed.

## Rebuild
Needs the v3/v4 files in this folder, including `inputs/beat-grid.yaml`, `inputs/timeline.json` and `inputs/mouth-track.json`, plus Python 3 with Pillow and numpy, ffmpeg, xvfb-run and Godot 4.8.

    GODOT_BIN=/path/to/godot python3 animator-program/studio/productions/showstopper-v3/build_v5.py

Output: `showstopper-v5.mp4`, with generated files in `v5_*` and `v5-contact-sheet.jpg`. `RI_REPO`, `GODOT_BIN` and `SHOWSTOPPER_AUDIO` work as in v4. Set `V5_FINISHING=0` to render without finishing.

Optional: regenerate the smile PNGs (needs OpenCV/opencv-python-headless):

    python3 animator-program/studio/productions/showstopper-v3/v5_faces/make_smiles.py
