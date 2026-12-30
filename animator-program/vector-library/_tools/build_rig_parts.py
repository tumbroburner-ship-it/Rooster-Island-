#!/usr/bin/env python3
"""Rig-parts vectorization — the missing link of FIX 1 (2026-12-30).

The vector library held each character's turnaround views + face parts,
but the BODY parts the rigs pose existed only as PNGs inside the studio
rig packages. This tool traces those studio rig part PNGs (cut from
Ryan's approved card art) through the library's own palette-locked
VTracer process (build_library.trace_rgba — stacked mode, cutout
fallback on the IoU guard) and files the SVGs as:

    vector-library/<character>/rig-parts/<part>.svg

Geometry (pivots, parents, bboxes, z-order) stays where it lives: the
studio rig package's *.rig.v2.json. The renderer rasterizes these SVGs
at render resolution and poses them with that rig data.

Only characters WITH a library palette can be traced palette-locked.
Studio rigs without a library package (mona, ika, the yni Guyz, ...)
are reported as UNMAPPED and skipped — their blocks fail loud in the
vector renderer until their palettes exist. No substitute palette is
ever borrowed from another character.

Usage: build_rig_parts.py [studio_name ...]   (default: all mapped)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_library as bl
from PIL import Image

BASE = Path.home() / "workspace/rooster-island/animator-program"
STUDIO = BASE / "studio" / "rigs"
LIB = BASE / "vector-library"

# studio rig name -> vector-library character (palette source)
PALETTE_MAP = {
    "zero": "zero",
    "brine": "brine",
    "erv": "erv",
    "jackson": "jackson",
    "paka": "paka",
    "ronrico": "ron-rico",
    "dig": "dig",
    "cat": "country",
}


def speckle_for(img):
    m = min(img.width, img.height)
    return 4 if m < 100 else 6 if m < 200 else 8


def build(studio_name):
    lib_name = PALETTE_MAP[studio_name]
    rig_dir = STUDIO / studio_name
    rig_file = next(rig_dir.glob("*.rig.v2.json"))
    rig = json.loads(rig_file.read_text())
    palette = json.loads((LIB / lib_name / "palette.json").read_text())["colors"]
    out_dir = LIB / lib_name / "rig-parts"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats = {"character": lib_name, "studio_rig": studio_name,
             "rig_file": str(rig_file.relative_to(BASE)),
             "palette_colors": len(palette), "parts": {}}
    bad_total = []
    for part, pdata in rig["parts"].items():
        src = rig_dir / pdata["file"]
        img = Image.open(src).convert("RGBA")
        out = out_dir / f"{part}.svg"
        _, mode, iou = bl.trace_rgba(img, out, palette, speckle_for(img))
        st = bl.svg_stats(out)
        bad = bl.palette_check(out, palette)
        white = Image.new("RGBA", img.size, (255, 255, 255, 255))
        white.alpha_composite(img)
        fid = bl.fidelity_white(white.convert("RGB"), out)
        stats["parts"][part] = {
            "source": str(src.relative_to(BASE)), **st,
            "trace_mode": mode, "alpha_iou": iou,
            "non_palette_fills": bad, "fidelity": fid}
        if bad:
            bad_total.append((part, bad))
        print(f"   {lib_name}/{part}: {st['paths']} paths, mode {mode}, "
              f"IoU {iou}, fid {fid['pct_pixels_off_gt16']}% off")
    (LIB / lib_name / "rig-parts-stats.json").write_text(
        json.dumps(stats, indent=2))
    print(f"== {lib_name}: {len(stats['parts'])} rig parts traced, "
          f"palette violations: {bad_total}")
    return bad_total


if __name__ == "__main__":
    names = sys.argv[1:] or list(PALETTE_MAP)
    violations = []
    for n in names:
        if n not in PALETTE_MAP:
            print(f"== {n}: UNMAPPED (no library palette) — skipped")
            continue
        violations += build(n)
    unmapped = [d.name for d in sorted(STUDIO.iterdir())
                if d.is_dir() and d.name not in PALETTE_MAP]
    print("UNMAPPED studio rigs (no library palette):", ", ".join(unmapped))
    if violations:
        print("PALETTE VIOLATIONS:", violations)
        sys.exit(1)
    print("palette check: clean on every traced part")
