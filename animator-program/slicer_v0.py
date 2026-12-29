#!/usr/bin/env python3
"""
SLICER v0 — proof of concept for Ryan's Rooster Island animator program.

Reads a structured direction (subject + vehicle + terrain + recurring event
on a beat interval + duration) and assembles a sequence from the existing
library in exact 3-SECOND INCREMENTS — the atomic unit (Grok's chase test
was five clean 3s blocks; the slicer speaks the same language).

It only re-sequences library clips. It renders nothing new, re-times
nothing, and mixes no audio. See OPEN-SOURCE-SURVEY.md for what v0 proves
and what it doesn't.

Usage:
  python3 slicer_v0.py --say "give me zero in a blazer flying through the
      jungle launching in the air every 9th beat for a 30 second chase"
  python3 slicer_v0.py --subject zero --vehicle blazer --terrain jungle \
      --event launch --every 9 --duration 30 --bpm 60
  python3 slicer_v0.py --spec direction.json

Assumption of record: unless --bpm says otherwise, 60 BPM — one beat is
one second. The assumption is printed with every block map.
"""

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # ~/workspace/rooster-island
OUT_W, OUT_H, OUT_FPS = 1280, 720, 30

# ---------------------------------------------------------------- library
# v0 registry: hand-indexed from the library on disk. Retrieval quality is
# index quality — this dict is the seed of the machine-readable catalog.
# Each entry: (path relative to repo root, [usable in-points in seconds]).
LIBRARY = {
    "travel": {
        "jungle": [
            ("bible/backgrounds/travel-stock/clips/flow-TS02-jungle-zoomout.mp4", [0.0, 2.0]),
            ("scenes/approved/flow-sc03-T01-travel.mp4", [0.0]),
        ],
    },
    "event": {
        "launch": [
            ("scenes/approved/flow-sc03-C20-jump.mp4", [0.0]),
        ],
    },
}


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def segment_pool(kind: str, key: str, block: float):
    """Flatten registry entries into (path, in_point) segments that fit."""
    pool = []
    for rel, in_points in LIBRARY[kind][key]:
        path = ROOT / rel
        if not path.exists():
            print(f"  ! library file missing, skipped: {rel}")
            continue
        dur = probe_duration(path)
        for ip in in_points:
            if ip + block <= dur + 0.05:
                pool.append((rel, path, ip))
    if not pool:
        raise SystemExit(f"No usable {kind}/{key} segments of {block}s in the library.")
    return pool


# ---------------------------------------------------------------- parsing
def parse_say(text: str) -> dict:
    """Minimal demo parser for Ryan's direction grammar."""
    t = text.lower()
    spec = {}
    m = re.search(r"every\s+(\d+)(?:th|st|nd|rd)\s+beat", t)
    if m:
        spec["every"] = int(m.group(1))
    m = re.search(r"(\d+)\s*second", t)
    if m:
        spec["duration"] = int(m.group(1))
    for terrain in ("jungle", "coast", "town", "night"):
        if terrain in t:
            spec["terrain"] = terrain
            break
    for vehicle in ("blazer", "coronet"):
        if vehicle in t:
            spec["vehicle"] = vehicle
            break
    if "launch" in t or "jump" in t:
        spec["event"] = "launch"
    for subject in ("zero", "dig", "brine", "paka"):
        if re.search(rf"\b{subject}\b", t):
            spec["subject"] = subject
            break
    return spec


# ---------------------------------------------------------------- planning
def plan_blocks(spec: dict, block: float):
    """Return the block map: one dict per increment, event blocks placed
    on the beat grid."""
    duration = float(spec["duration"])
    bpm = float(spec.get("bpm", 60))
    beat_len = 60.0 / bpm
    every = int(spec["every"])

    n_blocks = int(round(duration / block))
    # Event beats: every Nth beat, strictly inside the duration.
    event_times = []
    t = every * beat_len
    while t < duration:
        event_times.append(t)
        t += every * beat_len
    # A block is an event block if an event beat lands on its start;
    # otherwise it snaps to the block containing the beat (noted).
    event_blocks = {}
    for et in event_times:
        idx = int(math.floor(et / block + 1e-9))
        snapped = abs(idx * block - et) > 1e-6
        event_blocks[idx] = (et, snapped)

    travel_pool = segment_pool("travel", spec["terrain"], block)
    event_pool = segment_pool("event", spec["event"], block)

    blocks = []
    ti = ei = 0
    for i in range(n_blocks):
        start = i * block
        if i in event_blocks:
            rel, path, ip = event_pool[ei % len(event_pool)]
            ei += 1
            et, snapped = event_blocks[i]
            note = f"event on beat {int(round(et / beat_len))} (t={et:.1f}s)"
            if snapped:
                note += f" — snapped to block start {start:.0f}s"
            if ei > 1:
                note += f"; segment reused (#{ei})"
            blocks.append(dict(n=i + 1, start=start, kind=spec["event"],
                               rel=rel, path=path, ip=ip, note=note))
        else:
            rel, path, ip = travel_pool[ti % len(travel_pool)]
            ti += 1
            note = "travel"
            if ti > len(travel_pool):
                note += f"; segment reused (cycle #{(ti - 1) // len(travel_pool) + 1})"
            blocks.append(dict(n=i + 1, start=start, kind="travel",
                               rel=rel, path=path, ip=ip, note=note))
    return blocks, beat_len


# ---------------------------------------------------------------- assembly
def render_block(b: dict, block: float, dest: Path):
    vf = (f"scale={OUT_W}:{OUT_H}:flags=lanczos,fps={OUT_FPS},"
          f"format=yuv420p")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{b['ip']:.2f}", "-i", str(b["path"]),
         "-t", f"{block:.2f}", "-vf", vf, "-an",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         str(dest), "-y"],
        check=True)


def assemble(blocks, block: float, out_path: Path):
    with tempfile.TemporaryDirectory(prefix="slicer-v0-") as td:
        td = Path(td)
        parts = []
        for b in blocks:
            part = td / f"block-{b['n']:02d}.mp4"
            render_block(b, block, part)
            parts.append(part)
        listfile = td / "concat.txt"
        listfile.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", str(listfile), "-c", "copy", str(out_path), "-y"],
            check=True)
    # Verify: duration + full decode.
    dur = probe_duration(out_path)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_path),
                    "-f", "null", "-"], check=True)
    return dur


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Expert Slicer v0 (proof of concept)")
    ap.add_argument("--say", help="natural-language direction (demo parser)")
    ap.add_argument("--spec", help="JSON spec file")
    ap.add_argument("--subject", default="zero")
    ap.add_argument("--vehicle", default="blazer")
    ap.add_argument("--terrain", default="jungle")
    ap.add_argument("--event", default="launch")
    ap.add_argument("--every", type=int, default=9, help="event interval, in beats")
    ap.add_argument("--duration", type=int, default=30, help="total seconds")
    ap.add_argument("--bpm", type=float, default=60,
                    help="beats per minute (default 60: one beat = one second)")
    ap.add_argument("--block", type=float, default=3.0,
                    help="atomic increment in seconds (default 3)")
    ap.add_argument("--out", default=str(Path(__file__).parent / "poc-jungle-chase-30s.mp4"))
    args = ap.parse_args()

    spec = dict(subject=args.subject, vehicle=args.vehicle, terrain=args.terrain,
                event=args.event, every=args.every, duration=args.duration,
                bpm=args.bpm)
    if args.spec:
        spec.update(json.loads(Path(args.spec).read_text()))
    if args.say:
        parsed = parse_say(args.say)
        if not parsed:
            raise SystemExit("Could not parse anything from --say input.")
        spec.update(parsed)
        print(f'Parsed direction: "{args.say}"')
    block = float(args.block)

    if spec["terrain"] not in LIBRARY["travel"]:
        raise SystemExit(f"Terrain '{spec['terrain']}' not indexed in the v0 library "
                         f"(have: {', '.join(LIBRARY['travel'])}).")
    if spec["event"] not in LIBRARY["event"]:
        raise SystemExit(f"Event '{spec['event']}' not indexed in the v0 library "
                         f"(have: {', '.join(LIBRARY['event'])}).")
    if spec["duration"] % block != 0:
        raise SystemExit("Duration must be a whole number of increments.")

    blocks, beat_len = plan_blocks(spec, block)

    print(f"\nDirection: {spec['subject']} in a {spec['vehicle']}, {spec['terrain']}, "
          f"{spec['event']} every {spec['every']} beats, {spec['duration']}s")
    print(f"Assumption: {spec['bpm']:g} BPM -> 1 beat = {beat_len:.2f}s; "
          f"atomic increment = {block:g}s; output {OUT_W}x{OUT_H} @ {OUT_FPS}fps, no audio (v0)")
    print(f"\nBLOCK MAP — {len(blocks)} increments")
    for b in blocks:
        print(f"  Block {b['n']:>2}  {b['start']:>4.0f}–{b['start'] + block:<4.0f}s  "
              f"{b['kind']:<7} {b['rel']}  (in @ {b['ip']:.1f}s)  — {b['note']}")

    out_path = Path(args.out)
    dur = assemble(blocks, block, out_path)
    print(f"\nBuilt: {out_path}  ({dur:.2f}s, decode check clean)")


if __name__ == "__main__":
    main()
