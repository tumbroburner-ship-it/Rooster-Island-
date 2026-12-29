# Cutout rig sources

This folder is Muse's cutout-program `rigs/` tree from the 2026-12-29
handoff kit. It is kept intact so the build and verification scripts
can still find their inputs beside themselves:

- `*-rig-v2.psd` — layered PSDs
- `*-parts-v2/` and `*.rig.v2.json` — same packages copied into
  `../studio/rigs/` for the Godot animator
- `norm/` — normalized card sprites `rigbuild.py` consumes
- `qc/` — QC pose sheets
- `props/` — crossword page used by the Zero grip build
- build / verify scripts and rig docs (`RIG-ROSTER.md`, `RIG-PLAN.md`,
  `REBUILD-RESTORE.md`)

The Godot animator does not read this folder. It reads
`animator-program/studio/rigs/`.

Several scripts still contain Muse-workspace absolute paths
(`~/workspace/rooster-island`, `animator-program/rigs`). Relative
`RIGD` lookups work from this folder. Scripts that need character
cards under `art/` or plates under `bible/` will not find those
inputs in this repo.

`KIT-README.md` is the original handoff note.
