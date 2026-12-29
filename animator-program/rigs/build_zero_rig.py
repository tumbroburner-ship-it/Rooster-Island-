#!/usr/bin/env python3
"""
Build Zero's movable puppet from his approved card art.

Source of record: art/zero-cockatoo.jpg (== art/zero-reference-ryan.jpg,
the card named in bible/characters/zero.md). NOTHING is redrawn from text:
the silhouette is extracted from the card by ink-barrier flood fill (the
method proven on the Blazer profile sprite), then sliced into jointed
parts by polygon/color masks in card space. Every part pixel comes from
the card.

Format choice: layered PNG parts, not SVG. The card is raster ink art;
automatic SVG tracing (potrace-style) quantizes the ink line and loses
the soft anti-aliased edge and flat-but-textured fills. PNG parts keep
the card's exact pixels; the RIG (pivots/parents/z-order) is format-
agnostic JSON, so parts can be re-cut as SVG later without changing
the rig or the renderer.

Anatomy note: Zero is a cockatoo in front 3/4 view; his wings are his
arms (upper wing / mid wing / feather-finger hand). Viewer-left = Zero's
RIGHT side. The card shows no true tail (front view, tail occluded
behind the body) -- the tail part is a copy-layer of the rear feather
skirt along the body's lower edge, behind the torso; a profile card
will be needed for a true tail. See RIG-PLAN.md.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/rooster-island")
SRC = os.path.join(ROOT, "art/zero-cockatoo.jpg")
OUT = os.path.join(ROOT, "animator-program/rigs")
PARTS = os.path.join(OUT, "zero-parts")
os.makedirs(PARTS, exist_ok=True)
W = H = 720

im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
lum = a.mean(axis=2)

# ---- extract silhouette: ink-barrier flood fill from the border ----
ink = ndimage.binary_dilation(lum < 110, iterations=2)
lab, _ = ndimage.label(~ink)
border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
inside = ~np.isin(lab, list(border))
lab2, n2 = ndimage.label(inside)
sizes = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
inside = lab2 == (1 + int(np.argmax(sizes)))
dist = ndimage.distance_transform_edt(inside)
alpha = np.minimum(np.where(inside, 255, 0), np.clip(dist * 90, 0, 255)).astype(np.uint8)
sprite = im.convert("RGBA")
sprite.putalpha(Image.fromarray(alpha))
sprite.save(os.path.join(OUT, "zero-master-sprite.png"))
solid = alpha > 40

def poly_mask(pts):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m) > 0

def disc_mask(cx, cy, r):
    yy, xx = np.mgrid[0:H, 0:W]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

red = (R > 120) & (R - G > 45) & (R - B > 35)
orange = (R > 170) & (G > 100) & (G < 205) & (B < 120) & (R - B > 70)
dark = lum < 150

claimed = np.zeros((W, H), bool)
masks = {}

def claim(name, mask):
    global claimed
    m = mask & solid & ~claimed
    masks[name] = m
    claimed |= m
    return m

# claim order = priority (accessories & extremities before big regions)
claim("crest", poly_mask([(125, 0), (310, 0), (310, 168), (125, 168)]) & orange)
claim("beak", poly_mask([(368, 128), (470, 118), (514, 160), (506, 236), (470, 270), (408, 264), (370, 226), (358, 174)]) & dark)
claim("necklace", poly_mask([(292, 282), (350, 300), (400, 302), (448, 282), (450, 318), (405, 354), (348, 360), (298, 336)]) & ~red)
claim("shirt", poly_mask([(150, 222), (505, 222), (505, 522), (150, 522)]) & red)
# Zero's RIGHT arm = viewer-left wing (the big one)
claim("hand_R", poly_mask([(138, 505), (268, 492), (278, 560), (250, 622), (160, 632), (132, 580)]))
claim("forearm_R", poly_mask([(160, 448), (272, 442), (276, 520), (140, 540), (148, 478)]) | disc_mask(214, 470, 30))
claim("upperarm_R", poly_mask([(172, 388), (276, 384), (274, 456), (166, 456)]) | disc_mask(224, 420, 30))
# Zero's LEFT arm = viewer-right wing (partly behind torso)
claim("hand_L", poly_mask([(424, 498), (508, 488), (512, 556), (472, 592), (430, 560)]))
claim("forearm_L", poly_mask([(442, 438), (506, 432), (510, 500), (438, 505)]) | disc_mask(473, 480, 26))
claim("upperarm_L", poly_mask([(446, 384), (504, 380), (506, 446), (444, 448)]) | disc_mask(464, 406, 26))
# legs: viewer-left = Zero's RIGHT
claim("foot_R", poly_mask([(228, 618), (368, 612), (370, 692), (315, 708), (236, 688)]) & dark)
claim("shin_R", poly_mask([(258, 560), (332, 558), (334, 630), (260, 632)]))
claim("thigh_R", poly_mask([(242, 478), (362, 476), (364, 594), (246, 596)]) | disc_mask(300, 540, 30))
claim("foot_L", poly_mask([(348, 600), (514, 596), (516, 662), (352, 664)]) & dark)
claim("shin_L", poly_mask([(372, 556), (438, 554), (440, 614), (374, 616)]))
claim("thigh_L", poly_mask([(358, 486), (456, 484), (458, 598), (360, 600)]) | disc_mask(405, 544, 30))
# head & torso get what remains in their regions; leftovers fall back by height
claim("head", poly_mask([(205, 110), (285, 50), (420, 46), (492, 95), (514, 170), (492, 256), (462, 320), (408, 350), (298, 346), (232, 302), (206, 215)]))
claim("torso", poly_mask([(164, 238), (300, 285), (448, 278), (498, 270), (500, 514), (452, 594), (384, 608), (272, 602), (232, 560), (222, 486), (162, 478), (158, 330)]))
leftover = solid & ~claimed
# assign each leftover pixel to the NEAREST claimed part (fringes and the
# small background pockets enclosed between the toes follow their owner)
ids = np.zeros((W, H), np.int32)
for i, n in enumerate(masks, 1):
    ids[masks[n]] = i
names = list(masks)
_, inds = ndimage.distance_transform_edt(~claimed, return_indices=True)
nearest_id = ids[inds[0], inds[1]]
for i, n in enumerate(names, 1):
    masks[n] |= leftover & (nearest_id == i)
print("leftover pixels reassigned to nearest part:", int(leftover.sum()), "of", int(solid.sum()))

# tail: copy-layer of the rear feather skirt (NOT part of the partition).
# Narrow center fan only: the first cut used the full skirt band and its
# corners peeked out as stray ink beside the legs when the arm raised
# (bend-test QC, 2026-12-28). The fan stays behind torso/legs in every
# test pose and only its tips show below the body's lower edge.
tail_mask = poly_mask([(300, 548), (420, 548), (446, 614), (274, 614)]) & solid
masks["tail"] = tail_mask

# ---- part metadata: pivot (master coords), parent, z (back->front) ----
META = {
    # name:        pivot        parent       z
    "tail":       ((350, 548), "torso",     0),
    "thigh_L":    ((405, 544), "root",      1),
    "shin_L":     ((404, 602), "thigh_L",   2),
    "foot_L":     ((405, 638), "shin_L",    3),
    "torso":      ((350, 515), "root",      4),
    "upperarm_L": ((461, 378), "torso",     5),
    "forearm_L":  ((474, 480), "upperarm_L", 6),
    "hand_L":     ((466, 534), "forearm_L", 7),
    "thigh_R":    ((302, 540), "root",      8),
    "shin_R":     ((297, 600), "thigh_R",   9),
    "foot_R":     ((296, 642), "shin_R",    10),
    "upperarm_R": ((226, 368), "torso",     11),
    "forearm_R":  ((218, 470), "upperarm_R", 12),
    "hand_R":     ((202, 550), "forearm_R", 13),
    "shirt":      ((350, 300), "torso",     14),
    "necklace":   ((368, 318), "torso",     15),
    "crest":      ((268, 132), "head",      16),
    "head":       ((350, 312), "torso",     17),
    "beak":       ((388, 172), "head",      18),
}
arr = np.asarray(sprite)
parts = {}
for name, (pivot, parent, z) in META.items():
    m = masks[name]
    ys, xs = np.where(m)
    if len(xs) == 0:
        print("EMPTY PART", name); continue
    x0, x1 = max(0, xs.min() - 4), min(W, xs.max() + 5)
    y0, y1 = max(0, ys.min() - 4), min(H, ys.max() + 5)
    part = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    sub = m[y0:y1, x0:x1]
    part[sub] = arr[y0:y1, x0:x1][sub]
    fn = f"zero-parts/{name}.png"
    Image.fromarray(part).save(os.path.join(OUT, fn))
    parts[name] = {
        "file": fn, "bbox_master": [int(x0), int(y0), int(x1), int(y1)],
        "pivot_master": list(pivot),
        "pivot_part": [int(pivot[0] - x0), int(pivot[1] - y0)],
        "parent": parent, "rest_rotation_deg": 0, "z": z,
        "pixels": int(m.sum()),
    }
    print(f"{name:12s} px={int(m.sum()):6d} bbox={x0},{y0}-{x1},{y1} pivot={pivot}")

rig = {
    "character": "Zero",
    "format": "layered PNG parts + JSON rig (v1)",
    "source_art": "art/zero-cockatoo.jpg (approved card of record, bible/characters/zero.md)",
    "master_canvas": [W, H],
    "root_pivot_master": [350, 515],
    "notes": [
        "Angles are screen-clockwise-positive degrees in the renderer.",
        "Viewer-left = Zero's RIGHT (front 3/4 card).",
        "Shirt and necklace are accessory parts parented to torso.",
        "Tail is a copy-layer of the rear feather skirt: the front card occludes the true tail.",
        "Sleeves stay with the shirt (torso) and act as shoulder caps over the wing pivots.",
    ],
    "parts": parts,
}
with open(os.path.join(OUT, "zero.rig.json"), "w") as f:
    json.dump(rig, f, indent=1)
cov = sum(v["pixels"] for k, v in parts.items() if k != "tail")
print(f"partition coverage: {cov}/{int(solid.sum())} = {cov/solid.sum():.3f}")
print("rig written:", os.path.join(OUT, "zero.rig.json"))
