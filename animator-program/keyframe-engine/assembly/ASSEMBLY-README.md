# EP01 Assembly Package — "Paka's Gambit"

Purpose: turn the vec-chain renderer's per-block output into the Episode 1
movie the moment the pod render completes. **Rendered blocks only** —
Ryan's ruling, 2026-12-30 17:13 HST. There are no held plates, no black
holds, and no still substitutes anywhere in the assembly: the Animation
Master's no-stills rule governs the assembly too. A block that has not
rendered is simply not in the movie yet, and it is named in the accounting.

## What's here

| File | What it is |
|---|---|
| `blocked-manifest.json` | The 176-block ordered list: status (perform / plate-only / vehicle / prop / fail), POSED3 duration, mapped plate — plus the 26 FAIL blocks with beat numbers and fail reasons. Built by `build_manifest.py` from `vec-out/verify-report.json`, `ep01-keyframe-script-POSED3.json`, and `vec_chain_data.json`. FAIL blocks carry `assembly_default: "skip"`. |
| `assemble_ep01.py` | The assembler. ffmpeg via subprocess. Prints a per-block accounting and the total runtime. |
| `build_manifest.py` | Regenerates `blocked-manifest.json`. Re-run after any re-verify. |

## How a block gets into the movie

The renderer is a per-beat exporter: `render_ep01_vec.py` writes one file
per block, named **`block-NNNN.mp4`** (zero-padded 4 — `block-0000.mp4` …
`block-0175.mp4`), confirmed from the renderer source
(`OUT_DIR / f"block-{only:04d}.mp4"`). Block mp4s are silent 1280×720@30
h264.

The test is **file existence only**, in episode order:

- `block-NNNN.mp4` exists in the blocks dir → the block is in the movie.
- It doesn't → the block is skipped and named in the printed accounting.

Included segments are normalized to 1280×720@30 and concatenated. The
**cut dub** (below) is laid under the body, and Ryan's master opener
(`bible/music/OPENER-MASTER-FINAL.mp4`, 57.65 s) is spliced on the head
using the same recipe as `final_chain.sh`.

## The dub cut

The body dub was mixed for the full 856.0 s timeline, so it cannot simply
be laid under a shorter picture — every kept block's audio must stay
aligned with its picture. The assembler therefore cuts the dub to match:

1. Extract the full body dub (856.0 s) from the dub source.
2. Walk `blocked-manifest.json` in order, tracking each block's
   `[start, end)` interval on the full timeline from its POSED3 duration.
3. Keep exactly the intervals of the blocks that are in the movie and
   concatenate them (ffmpeg `atrim` + `concat`). Each skipped block's
   exact duration is removed at the correct offset; nothing else moves.
4. If **no** blocks are skipped, the dub is used whole and uncut — that
   run is the final complete assembly.

Dub sources, in priority order:

- Default: the body audio is **extracted from the combined rough**
  (`EP01-PAKAS-GAMBIT-ROUGH.mp4`), starting at the opener master's exact
  probed duration (57.6458 s). That is the working dub exactly as
  delivered — music bed at 0.35 under the VO stem at full level (the
  `final_chain.sh` mix). `EP01-BODY-DUB.mp4` itself exists only as a
  pod-side intermediate and is not on this disk.
- `--audio FILE`: use an explicit body dub instead (e.g. an
  `EP01-BODY-DUB.mp4` pulled off the pod).
- `--vo-stem`: use `EP01-VO-STEM.wav` — voices only, no music bed. The
  stem is **856.000 s**, sample-aligned to the body.
- **Timing check: POSED3's 176 block durations sum to exactly 856.0 s** —
  the cut points land exactly on block boundaries, with no drift.

## Run it

```sh
# accounting only — writes nothing
python3 assemble_ep01.py --dry-run

# the real assembly, against the pod's pulled output folder
python3 assemble_ep01.py \
  --blocks-dir /path/to/drive-out \
  --out EP01-ASSEMBLED.mp4
```

`--blocks-dir` is an argument precisely so the same script runs against
the pod's `drive-out` folder (or a local pull of it) wherever it lives.

## Dry-run accounting (2026-12-30, current chain state)

Simulating the in-flight pod run (every non-FAIL block renders; the 26
FAIL blocks are skipped and cut from the dub):

| Kind | Blocks | Seconds |
|---|---|---|
| rendered (in the movie) | 150 (119 perform + 14 plate-only + 14 vehicle + 3 prop) | 729.8 |
| skipped (cut from picture **and** dub) | 26 | 126.2 |
| **assembled body** | **150** | **729.8** |
| opener | | 57.65 |
| **total runtime** | | **787.45 s (13:07.45)** |

Skipped blocks: 0, 1, 3, 4, 8, 9, 22, 23, 47, 51, 53, 66, 68, 69, 108,
110, 111, 119, 125, 129, 130, 131, 132, 133, 168, 175 — the cold-open
pair, the unvectored inserts (radio, map scraps, book page, USS Conch
picture, souvenir conch), the Quicksilver / O.P. / Charley blocks, and
the beat-119 skiff. Full reasons per block are in
`blocked-manifest.json`.

## Pass 2

When the gap art lands (O.P. sheet, Quicksilver face sheet, the beat-119
skiff, the cold-open plate ruling) and those blocks are rendered:

1. Drop the new `block-NNNN.mp4` files into the **same** blocks dir.
   Names are deterministic, so nothing else moves and Pass 1 blocks are
   never re-rendered.
2. If the chain was re-verified, re-run `python3 build_manifest.py` so
   the manifest's statuses match the new verify report.
3. Re-run `assemble_ep01.py` with the same arguments. File existence
   wins: each Pass 2 block joins the movie, and the dub cut for its
   interval disappears — the cut dub grows back toward the full 856.0 s
   as the picture does, in lockstep.
4. Check the printed accounting: the skipped count and the cut duration
   should drop by exactly the blocks Pass 2 delivered. When the skipped
   count reaches zero, the assembly is the complete episode — full
   picture, full uncut dub, total runtime 913.65 s (15:13.65).

## Notes

- The assembler never invents art and never fills time: a missing block
  is absent and named in the accounting — never a held plate, a black
  card, a substitute character, or a borrowed still.
- The finish pass (grade/grain/vignette per `FINISH-MAP.md`) still runs
  on the Final only, after assembly — it is not part of this script.
