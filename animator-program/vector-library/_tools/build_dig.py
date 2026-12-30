#!/usr/bin/env python3
"""Dig vector package — built 2026-12-30 with the library's own builder.

Dig was the one Ep1 character missing from vector-library/. His approved
board art lives in the Gemini batch-1 boards (art/boards-gemini-batch1/):
dig-turnaround-v1.jpg (4 clean views) + dig-face-parts-v1.jpg (base head,
5 eye pairs, 5 brow pairs, 5 beaks). This driver registers Dig in the
builder's CHARACTERS table with face-part seed regions measured off that
sheet (2688x1512; the builder auto-trims each seed region to ink, exactly
as for every other character) and runs the identical palette-locked
VTracer process — no substitute source, no new method.

Restack placements are a first-pass eyeball (same status as keone/erv in
the manifest): the sheet's base head is a profile head, so the catalog
eye/brow/beak pairs are placed by eye for the preview only.

Usage: build_dig.py            (runs process('dig') + registration.json)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_library as bl

BOARDS = Path.home() / "workspace/rooster-island/art/boards-gemini-batch1"

bl.CHARACTERS["dig"] = {
    "turnaround": BOARDS / "dig-turnaround-v1.jpg",
    "sheet": BOARDS / "dig-face-parts-v1.jpg",
    "parts": [
        ("base-head",    (30, 120, 1080, 1340), 32),
        ("eyes-open",    (1100, 350, 1420, 555), 8),
        ("eyes-up",      (1445, 350, 1735, 555), 8),
        ("eyes-angry",   (1755, 345, 2050, 560), 8),
        ("eyes-wide",    (2075, 350, 2340, 555), 8),
        ("eyes-sleepy",  (2385, 350, 2635, 555), 8),
        ("brows-flat",   (1100, 680, 1420, 800), 4),
        ("brows-raised", (1445, 680, 1735, 800), 4),
        ("brows-furrowed", (1755, 680, 2050, 810), 4),
        ("brows-calm",   (2075, 680, 2340, 800), 4),
        ("brows-wavy",   (2385, 680, 2635, 800), 4),
        ("beak-closed",  (1150, 970, 1405, 1270), 12),
        ("beak-grin",    (1445, 970, 1725, 1270), 12),
        ("beak-open",    (1770, 970, 2035, 1270), 12),
        ("beak-wide",    (2105, 970, 2345, 1280), 12),
        ("beak-shout",   (2400, 970, 2655, 1280), 12),
    ],
    # restack: (part, scale, cx_frac, cy_frac) on the base head canvas —
    # first-pass eyeball against the profile base head.
    "restack": [("eyes-open", 0.52, 0.68, 0.30),
                ("brows-flat", 0.52, 0.68, 0.21),
                ("beak-closed", 0.60, 0.86, 0.52)],
}

if __name__ == "__main__":
    rep = bl.process("dig")
    # registration.json in the library's format (zero's schema)
    out = bl.LIB / "dig"
    bh = rep["face_parts"]["base-head"]["size_px"]
    reg = {
        "character": "dig",
        "base_head_size_px": bh,
        "note": "First-pass eyeballed registration (Gemini batch-1 sheet); "
                "the base head is a profile head — placements are for the "
                "restack preview, same status as keone/erv first passes.",
        "placements": [
            {"part": p, "scale": s,
             "center_frac": [cx, cy],
             "offset_px": [round(cx * bh[0]), round(cy * bh[1])]}
            for p, s, cx, cy in bl.CHARACTERS["dig"]["restack"]],
    }
    (out / "registration.json").write_text(json.dumps(reg, indent=2))
    print("registration.json written")
    print("FLAGS:", rep["flags"])
