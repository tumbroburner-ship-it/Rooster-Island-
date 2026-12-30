#!/usr/bin/env python3
"""Missing rig-parts packages — mona, town, ika, keone + the YNI Guyz
(2026-12-30, coverage-queue desk work).

build_rig_parts.py could only trace characters that already had a
vector-library palette. These seven studio rigs had none, so their Ep1
blocks failed loud ("rig 'X' has no vector-library package"). This tool
closes that gap with the library's own process and NO borrowed palette:

  palette  = sampled from the character's OWN studio rig part PNGs —
             the approved card art, already cut into parts. Median-cut
             over the parts' opaque pixels, then ANCHOR enforcement
             (Master rule P4, the Zero face lesson): the modal colors
             of the eye / beak / mouth / marking parts (flower,
             scrunchie, shirt, top) are checked against the palette
             and any unanchored modal color is added, sampled from
             that part itself. A palette that misses an eye or beak
             color collapses it into a neighbour and invents a wrong
             feature — that defect class is checked for explicitly.
  parts    = every part in the studio rig's *.rig.v2.json, traced with
             build_library.trace_rgba (stacked VTracer, palette-locked,
             cutout fallback on the IoU guard) — identical to
             build_rig_parts.py, including its speckle rule.
  output   = vector-library/<lib>/palette.json (new packages only;
             keone's existing palette is anchor-extended in place),
             vector-library/<lib>/rig-parts/<part>.svg,
             vector-library/<lib>/rig-parts-stats.json.

The YNI Guyz are four SEPARATE packages from four SEPARATE studio rigs
— distinct bodies, never one body recolored:
  keone      <- studio rig "yni"        (blue-shirt solo card;
               Keone's library package already existed — turnaround,
               face parts, palette — but had no rig-parts)
  yni-green  <- studio rig "yni-green"  (Ku: tallest, light line face)
  yni-red    <- studio rig "yni-red"    (Kimo: shortest, fattest)
  yni-yellow <- studio rig "yni-yellow" (Kai: medium, dark tuft + hair)

Run with the vector-proof venv python (vtracer/cairosvg live there):
  vector-proof/tools/venv/bin/python build_missing_packages.py [name ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_library as bl

BASE = Path.home() / "workspace/rooster-island/animator-program"
STUDIO = BASE / "studio" / "rigs"
LIB = BASE / "vector-library"

# lib package -> studio rig dir
PACKAGES = {
    "mona": "mona",
    "town": "town",
    "ika": "ika",
    "keone": "yni",
    "yni-green": "yni-green",
    "yni-red": "yni-red",
    "yni-yellow": "yni-yellow",
}

ANCHOR_PREFIXES = ("eye", "beak", "mouth")
ANCHOR_PARTS = {"flower", "scrunchie", "shirt", "top", "shorts", "head",
                "hat"}
ANCHOR_DIST = 20.0      # same scale as build_library merge distances
MAX_COLORS = 24


def speckle_for(img):
    m = min(img.width, img.height)
    return 4 if m < 100 else 6 if m < 200 else 8


def opaque_rgb(img):
    """(N,3) array of the part's opaque-ish pixels."""
    a = np.asarray(img.convert("RGBA"))
    sel = a[:, :, 3] > 128
    return a[:, :, :3][sel]


def modal_colors(img, k=6, min_frac=0.02):
    """The part's own dominant colors (median-cut over opaque pixels)."""
    px = opaque_rgb(img)
    if len(px) == 0:
        return []
    strip = Image.fromarray(
        px[:400_000].reshape(1, -1, 3).astype(np.uint8), "RGB")
    cols = bl.extract_palette(strip, k=24, merge_dist=10,
                              max_colors=k, min_frac=min_frac)
    return [tuple(c) for c in cols]


def base_palette(part_imgs):
    """Median-cut palette over all parts' opaque pixels, weighted by
    part area (the parts ARE the character — same union principle as
    palette_from_images over board + sheet)."""
    px = np.concatenate([opaque_rgb(im) for im in part_imgs])
    rng = np.random.default_rng(7)
    if len(px) > 600_000:
        px = px[rng.choice(len(px), 600_000, replace=False)]
    strip = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8), "RGB")
    cols = bl.extract_palette(strip, k=48, merge_dist=14,
                              max_colors=16, min_frac=0.0008)
    return [tuple(c) for c in cols]


def hexs(cols):
    return [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in cols]


def build(lib_name):
    studio_name = PACKAGES[lib_name]
    rig_dir = STUDIO / studio_name
    rig_file = next(rig_dir.glob("*.rig.v2.json"))
    rig = json.loads(rig_file.read_text())
    parts = rig["parts"]
    imgs = {}
    for part, pdata in parts.items():
        imgs[part] = Image.open(rig_dir / pdata["file"]).convert("RGBA")

    out = LIB / lib_name
    out.mkdir(parents=True, exist_ok=True)
    pal_path = out / "palette.json"
    anchors_added = []
    if pal_path.exists():
        pal_doc = json.loads(pal_path.read_text())
        palette = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
                   for c in pal_doc["colors"]]
        pal_source = pal_doc.get("source", [])
        print(f"== {lib_name}: existing palette, {len(palette)} colors "
              f"(studio rig {studio_name})")
    else:
        palette = base_palette(list(imgs.values()))
        pal_source = [rig.get("source_art", ""),
                      "studio rig part PNGs (this character's own cut "
                      "parts; palette sampled from them)"]
        print(f"== {lib_name}: NEW palette, {len(palette)} base colors "
              f"(studio rig {studio_name})")

    # ---- P4 anchor enforcement: eyes / beak / mouth / markings first
    anchor_report = {}
    for part, img in imgs.items():
        if not (part.startswith(ANCHOR_PREFIXES) or part in ANCHOR_PARTS):
            continue
        modes = modal_colors(img)
        entry = []
        for c in modes:
            d = min(float(np.linalg.norm(np.array(c, float)
                                         - np.array(p, float)))
                    for p in palette)
            added = False
            if d > ANCHOR_DIST and len(palette) < MAX_COLORS:
                palette.append(c)
                anchors_added.append(
                    {"part": part, "color": f"#{c[0]:02x}{c[1]:02x}"
                                           f"{c[2]:02x}",
                     "nearest_palette_dist": round(d, 1)})
                added = True
            entry.append({"color": f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}",
                          "nearest_dist": round(d, 1), "added": added})
        anchor_report[part] = entry
    if anchors_added:
        print(f"   anchors added: {anchors_added}")

    palette_hex = hexs(palette)
    pal_doc = {"character": lib_name, "colors": palette_hex,
               "source": pal_source}
    if anchors_added:
        pal_doc["anchors_added_2026-12-30"] = anchors_added
    pal_path.write_text(json.dumps(pal_doc, indent=2))

    # ---- trace every rig part, palette-locked (build_rig_parts recipe)
    out_dir = out / "rig-parts"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats = {"character": lib_name, "studio_rig": studio_name,
             "rig_file": str(rig_file.relative_to(BASE)),
             "palette_colors": len(palette_hex),
             "palette_anchors": anchor_report,
             "anchors_added": anchors_added, "parts": {}}
    bad_total = []
    for part, img in imgs.items():
        svg = out_dir / f"{part}.svg"
        _, mode, iou = bl.trace_rgba(img, svg, palette_hex,
                                     speckle_for(img))
        # opaque-render guard: a part whose source is (near-)fully
        # opaque can trace to an SVG cairosvg renders as RGB (no alpha
        # channel), and the chain's load_rig alpha_composite rejects
        # RGB layers ("images do not match"). The yni mouth_lower is
        # the live case: 5 transparent corner px in the source, lost
        # by the stacked trace. Cutout mode preserves them at equal
        # IoU — re-trace in cutout when the render has no alpha.
        from io import BytesIO
        import cairosvg
        import vtracer
        rendered = Image.open(BytesIO(cairosvg.svg2png(url=str(svg))))
        if rendered.mode != "RGBA":
            tmp = svg.with_suffix(".tmp.png")
            img.save(tmp)
            vtracer.convert_file(
                str(tmp), str(svg),
                bl.vt_config(palette_hex, speckle_for(img), 3.0,
                             "cutout"))
            tmp.unlink()
            iou2 = bl._coverage_iou(img, svg)
            if iou2 >= iou - 0.01:
                mode, iou = "cutout-opaque-guard", iou2
        st = bl.svg_stats(svg)
        bad = bl.palette_check(svg, palette_hex)
        white = Image.new("RGBA", img.size, (255, 255, 255, 255))
        white.alpha_composite(img)
        fid = bl.fidelity_white(white.convert("RGB"), svg)
        stats["parts"][part] = {
            "source": str((rig_dir / parts[part]["file"])
                          .relative_to(BASE)),
            **st, "trace_mode": mode, "alpha_iou": iou,
            "non_palette_fills": bad, "fidelity": fid}
        if bad:
            bad_total.append((part, bad))
        print(f"   {lib_name}/{part}: {st['paths']} paths, mode {mode}, "
              f"IoU {iou}, fid {fid['pct_pixels_off_gt16']}% off")
    (out / "rig-parts-stats.json").write_text(json.dumps(stats, indent=2))
    print(f"== {lib_name}: {len(stats['parts'])} rig parts traced, "
          f"palette violations: {bad_total}")
    return bad_total


if __name__ == "__main__":
    names = sys.argv[1:] or list(PACKAGES)
    violations = []
    for n in names:
        if n not in PACKAGES:
            print(f"== {n}: not in this build list — skipped")
            continue
        violations += build(n)
    if violations:
        print("PALETTE VIOLATIONS:", violations)
        sys.exit(1)
    print("palette check: clean on every traced part")
