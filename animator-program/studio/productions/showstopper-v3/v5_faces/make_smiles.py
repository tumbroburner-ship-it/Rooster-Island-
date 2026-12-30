#!/usr/bin/env python3
"""Preview smile heads for the YNI Guyz by warping copies of each rig's head.png.
Usage: RI_REPO=/path/to/repo python3 make_smiles.py
Without RI_REPO, looks for the repo above this script, then in ../repo.
Needs numpy, Pillow and opencv-python-headless. Original rig files are only read."""
import json, os
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent

def find_rigs():
    cands = [Path(os.environ["RI_REPO"])] if os.environ.get("RI_REPO") else []
    cands += list(HERE.parents) + [HERE.parent / "repo"]
    for c in cands:
        r = c / "animator-program/studio/rigs"
        if r.is_dir():
            return r
    raise SystemExit("Set RI_REPO to the Rooster Island repo")

# Mouth coordinates in head.png pixels: (x, y, full-strength upward lift).
# top/bottom bound the warp vertically so the nose, eyes and lower outline stay put.
# chin: optional upward shift of the middle of the mouth (Yellow's frown).
MOUTHS = {
    "yni-red":    dict(corners=[(46, 128, 7), (152, 127, 7)], top=104, bottom=158, rx=32, ry=25, nose=(105, 139, 17, 13)),
    "yni-blue":   dict(corners=[(62, 126, 7), (141, 125, 7)], top=106, bottom=155, rx=31, ry=25, nose=(101, 135, 18, 13)),
    "yni-yellow": dict(corners=[(60, 147, 1), (101, 147, 8)], top=128, bottom=165, rx=34, ry=27, nose=None),
    "yni-green":  dict(corners=[(70, 90, 7)], top=74, bottom=113, rx=30, ry=24, nose=None),
}

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def warp(bgra, m, strength):
    h, w = bgra.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lift_field = np.zeros((h, w), np.float32)
    for cx, cy, lift in m["corners"]:
        # compact-support smooth bump centered slightly above the corner,
        # so the raised corner lands inside the lifted area
        r2 = ((xx - cx) / m["rx"]) ** 2 + ((yy - (cy - lift * 0.5)) / m["ry"]) ** 2
        bump = np.where(r2 < 1.0, (1.0 - np.minimum(r2, 1.0)) ** 2, 0.0)
        lift_field += lift * bump.astype(np.float32)
    mid = float(np.mean([c[1] for c in m["corners"]]))
    upper_end = m["top"] + (12 if m["nose"] is not None else max(8, min(c[1] for c in m["corners"]) - m["top"]))
    mask = smoothstep(m["top"], upper_end, yy) * (1.0 - smoothstep(mid + 8, m["bottom"], yy))
    if m["nose"] is not None:
        nx, ny, nrx, nry = m["nose"]
        # keep the central nose and philtrum area calmer
        central = 1.0 - smoothstep(nrx, nrx + 10, np.abs(xx - nx))
        nose_v = 1.0 - smoothstep(ny, ny + nry, yy)
        mask = mask * (1.0 - central * nose_v)
    lift_field *= (mask * strength).astype(np.float32)
    # inverse sampling directly: output pixel takes the pixel below it
    src_y = yy + lift_field

    # warp premultiplied color to avoid dark fringes
    a = bgra.astype(np.float32)
    alpha = a[..., 3:4] / 255.0
    pm = np.concatenate([a[..., :3] * alpha, a[..., 3:4]], axis=2)
    out = cv2.remap(pm, xx, src_y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = np.clip(out, 0, 255)
    oa = out[..., 3:4]
    rgb = np.where(oa > 0.5, out[..., :3] * 255.0 / np.maximum(oa, 1e-6), 0)
    res = np.clip(np.rint(np.concatenate([rgb, oa], axis=2)), 0, 255).astype(np.uint8)
    # keep the original silhouette exactly, and leave everything outside the warp untouched
    res[..., 3] = bgra[..., 3]
    untouched = (np.abs(src_y - yy) < 1e-4)
    res[untouched] = bgra[untouched]
    res[bgra[..., 3] == 0] = bgra[bgra[..., 3] == 0]
    return res

def main():
    rigs = find_rigs()
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    font = ImageFont.truetype(font_path, 34) if Path(font_path).exists() else ImageFont.load_default(size=34)
    rows = []
    meta = {}
    TW = 520
    for name, m in MOUTHS.items():
        rig = json.loads((rigs / f"{name}.rig.v2.json").read_text())
        head = rig["parts"]["head"]
        src = cv2.imread(str(rigs / head["file"]), cv2.IMREAD_UNCHANGED)
        if src is None or src.ndim != 3 or src.shape[2] != 4:
            raise SystemExit(f"Could not read RGBA head for {name}")
        d = HERE / "v5_faces" / f"{name}-parts-v2"
        d.mkdir(parents=True, exist_ok=True)
        half = warp(src, m, 0.5)
        full = warp(src, m, 1.0)
        cv2.imwrite(str(d / "head_smile_half.png"), half)
        cv2.imwrite(str(d / "head_smile.png"), full)
        meta[name] = {"size": [src.shape[1], src.shape[0]], "bbox_master": rig["variants"]["head_sing"]["bbox_master"],
                      "half": f"v5_faces/{name}-parts-v2/head_smile_half.png", "full": f"v5_faces/{name}-parts-v2/head_smile.png"}

        # face crop: from just below the hat down to the chin, full head width trimmed to content
        h, w = src.shape[:2]
        ys = [c[1] for c in m["corners"]]
        if name == "yni-green":
            box = (20, 34, 155, 134)
        else:
            y1 = min(h, max(ys) + 22)
            y0 = max(0, y1 - int(round(w * 0.62)))
            box = (18, y0, w - 18, y1)
        tiles = []
        for label, arr in [("original", src), ("half", half), ("full", full)]:
            im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA)).crop(box)
            th = int(round(TW * im.height / im.width))
            im = im.resize((TW, th), Image.Resampling.LANCZOS)
            bg = Image.new("RGBA", im.size, (238, 232, 220, 255))
            bg.alpha_composite(im)
            tile = Image.new("RGB", (TW, th + 48), (24, 18, 14))
            tile.paste(bg.convert("RGB"), (0, 48))
            title = name.replace("yni-", "").capitalize()
            if name == "yni-yellow" and label != "original":
                label += " smirk"
            ImageDraw.Draw(tile).text((12, 5), f"{title} - {label}", fill=(255, 240, 210), font=font)
            tiles.append(tile)
        rows.append(tiles)
        diff = np.any(full != src, axis=2)
        yy, xx = np.nonzero(diff)
        print(name, src.shape[1], src.shape[0], "changed bbox", (int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())) if len(xx) else None)

    gap = 6
    H = sum(r[0].height for r in rows) + gap * (len(rows) - 1)
    sheet = Image.new("RGB", (TW * 3 + gap * 2, H), (24, 18, 14))
    y = 0
    for r in rows:
        for i, t in enumerate(r):
            sheet.paste(t, (i * (TW + gap), y))
        y += r[0].height + gap
    sheet.save(HERE / "v5_faces" / "smile-preview.jpg", quality=92)
    (HERE / "v5_faces" / "smile-faces.json").write_text(json.dumps(meta, indent=2))
    print(HERE / "smile-preview.jpg", sheet.size)

if __name__ == "__main__":
    main()
