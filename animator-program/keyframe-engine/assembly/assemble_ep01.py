#!/usr/bin/env python3
"""Assemble the Episode 1 movie from per-block vec-chain renders.

Design (Ryan's ruling, 2026-12-30 17:13 HST): ASSEMBLE ONLY THE RENDERED
BLOCKS. No held plates, no black holds, no still substitutes of any kind —
the Animation Master's no-stills rule governs the assembly too. The
assembler walks the 176 blocks in episode order (blocked-manifest.json)
and includes a block if and only if its render exists:

  block-NNNN.mp4 present in --blocks-dir  -> included, in episode order
  otherwise                               -> skipped, named in the accounting

Block files are named block-NNNN.mp4 (zero-padded 4), the naming used by
render_ep01_vec.py (OUT_DIR / f"block-{only:04d}.mp4"). File existence is
the only test, so a Pass 2 render dropped into the blocks dir is picked up
automatically on the next run and Pass 1 blocks are never re-rendered.

Because skipped blocks leave the picture, the dub is CUT to match: the body
dub was mixed for the full 856.0 s timeline, so for each skipped block the
assembler removes that block's exact POSED3 duration from the audio at the
correct offset (offsets come from blocked-manifest.json — block order,
durations, status). Every kept block's audio stays sample-aligned with its
picture. When no blocks are skipped, the dub is used whole and uncut —
that is the final complete assembly.

Then Ryan's master opener is spliced on the head. Dub source, in priority
order:
  --audio FILE   an explicit body-dub file (e.g. EP01-BODY-DUB.mp4)
  --vo-stem      keyframe-engine/EP01-VO-STEM.wav (VO only, 856.000 s)
  (default)      extract the body audio from the combined rough mp4,
                 starting at the opener master's exact duration

Usage:
  python3 assemble_ep01.py --blocks-dir /path/to/drive-out \
      --out EP01-ASSEMBLED.mp4
  python3 assemble_ep01.py --dry-run     # accounting only, writes nothing
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KE = HERE.parent  # keyframe-engine/
DEFAULT_MANIFEST = HERE / "blocked-manifest.json"
DEFAULT_OPENER = Path.home() / "workspace/rooster-island/bible/music/OPENER-MASTER-FINAL.mp4"
DEFAULT_ROUGH = KE / "EP01-PAKAS-GAMBIT-ROUGH.mp4"
DEFAULT_VO_STEM = KE / "EP01-VO-STEM.wav"

W, H, FPS = 1280, 720, 30
VF = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
      f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},setsar=1,format=yuv420p")
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "medium"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def decide(block, blocks_dir, simulate):
    """Return (included, source_path_or_None).

    Dry-run simulates the manifest's expected outcome (every non-FAIL block
    renders); a real run tests file existence only, so Pass 2 files are
    picked up even before the manifest is regenerated.
    """
    if simulate:
        return block["status"] != "fail", None
    cand = blocks_dir / f"block-{block['block']:04d}.mp4"
    return cand.exists(), cand if cand.exists() else None


def make_segment(src, block, seg_path):
    dur = f"{block['duration_s']:.3f}"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
         "-vf", VF, "-t", dur, "-an", *ENC, str(seg_path)])


def cut_dub(full_dub, kept_intervals, out_path):
    """Concatenate only the kept [start, end) intervals of the full-timeline
    dub, in order, so the audio matches the rendered-only picture."""
    if not kept_intervals:
        raise SystemExit("no rendered blocks — nothing to assemble")
    parts, labels = [], []
    for j, (start, end) in enumerate(kept_intervals):
        parts.append(f"[0:a]atrim=start={start:.4f}:end={end:.4f},"
                     f"asetpts=N/SR/TB[a{j}]")
        labels.append(f"[a{j}]")
    fc = ";".join(parts) + ";" + "".join(labels) + \
        f"concat=n={len(kept_intervals)}:v=0:a=1[aout]"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(full_dub),
         "-filter_complex", fc, "-map", "[aout]",
         "-c:a", "pcm_s16le", str(out_path)])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blocks-dir", type=Path,
                    help="directory of block-NNNN.mp4 renders (required unless --dry-run)")
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    ap.add_argument("--opener", type=Path, default=DEFAULT_OPENER)
    ap.add_argument("--rough", type=Path, default=DEFAULT_ROUGH,
                    help="combined rough mp4 to extract the body dub from (default source)")
    ap.add_argument("--audio", type=Path,
                    help="explicit body dub file (overrides --vo-stem and rough extraction)")
    ap.add_argument("--vo-stem", action="store_true",
                    help="use EP01-VO-STEM.wav as the body audio instead of the rough's dub")
    ap.add_argument("--out", type=Path, default=HERE / "EP01-ASSEMBLED.mp4")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the accounting from the manifest only; write nothing")
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text())
    blocks = manifest["blocks"]
    body_total = manifest["body_duration_s"]

    if not args.dry_run and args.blocks_dir is None:
        raise SystemExit("--blocks-dir is required for a real run (or use --dry-run)")

    # ---- per-block accounting + dub-cut intervals -------------------------
    decisions = []          # (block, included, source)
    kept_intervals = []     # [start, end) on the full body timeline
    n_in = n_out = 0
    sec_in = sec_out = 0.0
    skipped = []
    cursor = 0.0
    for b in blocks:
        included, src = decide(b, args.blocks_dir, args.dry_run)
        decisions.append((b, included, src))
        start, end = cursor, cursor + b["duration_s"]
        cursor = end
        if included:
            kept_intervals.append((start, end))
            n_in += 1
            sec_in += b["duration_s"]
            print(f"block {b['block']:3d} beat {b['beat']:<5} rendered   "
                  f"{b['duration_s']:6.2f}s")
        else:
            n_out += 1
            sec_out += b["duration_s"]
            skipped.append(b["block"])
            print(f"block {b['block']:3d} beat {b['beat']:<5} SKIPPED    "
                  f"{b['duration_s']:6.2f}s  (no render on file)")
    opener_dur = probe_duration(args.opener) if args.opener.exists() else 57.65
    print(f"\naccounting: rendered {n_in} blocks ({sec_in:.1f}s), "
          f"skipped {n_out} blocks ({sec_out:.1f}s cut)")
    if skipped:
        print(f"skipped blocks: {skipped}")
    print(f"full body timeline: {body_total:.3f}s over {len(blocks)} blocks; "
          f"assembled body: {sec_in:.3f}s; opener: {opener_dur:.2f}s; "
          f"total runtime: {opener_dur + sec_in:.2f}s")

    if args.dry_run:
        print("dry run — nothing written.")
        return 0

    # ---- build segments and concat the body (rendered blocks only) --------
    tmp = Path(tempfile.mkdtemp(prefix="ep01-assembly-", dir=HERE))
    try:
        list_file = tmp / "concat.txt"
        lines = []
        i = 0
        for b, included, src in decisions:
            if not included:
                continue
            seg = tmp / f"segment-{i:04d}.mp4"
            i += 1
            make_segment(src, b, seg)
            lines.append(f"file '{seg}'")
        list_file.write_text("\n".join(lines))
        body_video = tmp / "body-video.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", str(list_file), "-c", "copy", str(body_video)])

        # ---- dub: extract the full-timeline dub, then cut it to picture ---
        full_dub = tmp / "dub-full.wav"
        if args.audio:
            dub_src, offset = args.audio, 0.0
        elif args.vo_stem:
            dub_src, offset = DEFAULT_VO_STEM, 0.0
        else:
            dub_src, offset = args.rough, opener_dur
        if not Path(dub_src).exists():
            raise SystemExit(f"dub source not found: {dub_src}")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(dub_src),
             "-ss", f"{offset:.4f}", "-vn", "-t", f"{body_total:.3f}",
             "-c:a", "pcm_s16le", str(full_dub)])
        if n_out == 0:
            dub = full_dub  # complete assembly — dub used whole, uncut
            print("no skipped blocks: dub used whole (final complete assembly)")
        else:
            dub = tmp / "dub-cut.wav"
            cut_dub(full_dub, kept_intervals, dub)
            print(f"dub cut: removed {sec_out:.3f}s across {n_out} skipped "
                  f"blocks; cut dub is {probe_duration(dub):.3f}s "
                  f"(picture body {sec_in:.3f}s)")
        body_dub = tmp / "body-dub.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(body_video), "-i", str(dub),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
             str(body_dub)])

        # ---- splice the opener (recipe mirrors final_chain.sh) ------------
        fc = ("[0:v]scale=1280:720:force_original_aspect_ratio=decrease,"
              "pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1[v0];"
              "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
              "[1:v]setsar=1[v1];"
              "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
              "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(args.opener),
             "-i", str(body_dub), "-filter_complex", fc,
             "-map", "[v]", "-map", "[a]", *ENC,
             "-c:a", "aac", "-b:a", "192k", str(args.out)])
    finally:
        if not args.keep_temp:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            print(f"temp kept: {tmp}")

    final = probe_duration(args.out)
    print(f"\nwrote {args.out} — probed duration {final:.2f}s "
          f"(expected {opener_dur + sec_in:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
