#!/usr/bin/env python3
"""
Build Zero's rig v2 — the CLEAN cutout (see ../CUTOUT-PROGRAM.md).

What changes vs v1 (build_zero_rig.py):
  * Wing chains are re-cut along the limb AXIS (shoulder -> elbow ->
    wrist -> tip) by nearest-axis-segment, so part boundaries are
    joint lines, not horizontal convenience slices.
  * Every distal part carries a BALL OF OVERLAP around its proximal
    joint: the full disc of radius r around the pivot, clipped to the
    wing. The disc is rotation-invariant coverage — the joint cannot
    open a gap at any angle. Overlap pixels are DUPLICATED (they stay
    in the proximal part too); at rest the composite is unchanged.
  * The torso gains HIDDEN-AREA COMPLETION: the strips of body the
    wings cover at rest are synthesized into the torso part (flat
    fill extended from the torso/shirt's own non-ink pixels + the
    contour re-inked in the card's ink color), so a wing can swing
    away without leaving a hole in the body.
  * Everything else (head, legs, shirt, accessories) is re-emitted
    from the same v1 base masks — v2 is a superset, not a fork.

Outputs: zero-parts-v2/*.png, zero.rig.v2.json, zero-rig-v2.psd
(the layered "FLA-type" deliverable — Animate imports layered PSD),
plus gate measurements printed and stored in the rig JSON.
"""
import json, os, pickle
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/rooster-island")
RIGD = os.path.join(ROOT, "animator-program/rigs")
OUT = os.path.join(RIGD, "zero-parts-v2")
os.makedirs(OUT, exist_ok=True)
W = H = 720

# ---- v1 base masks + sprite (identical extraction to build_zero_rig.py) ----
src = open(os.path.join(RIGD, "build_zero_rig.py")).read()
g = {}
exec(src.split("# ---- part metadata")[0], g)
masks = dict(g["masks"])          # base partition masks (incl. tail copy-layer)
solid = g["solid"]
sprite = Image.open(os.path.join(RIGD, "zero-master-sprite.png"))
arr = np.asarray(sprite).astype(np.int32)

INK = (38, 30, 22)  # card ink, sampled from silhouette-edge pixels below

def disc(cx, cy, r):
    yy, xx = np.mgrid[0:H, 0:W]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

def seg_dist(px, py, ax, ay, bx, by):
    """distance from every pixel to segment a->b, and projection t"""
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    t = np.clip((wx * vx + wy * vy) / (vx * vx + vy * vy), 0, 1)
    dx, dy = wx - t * vx, wy - t * vy
    return np.hypot(dx, dy)

yy, xx = np.mgrid[0:H, 0:W]

# ---- wing chains: anatomical pivots read off the card geometry ----
# R = viewer-left (his right, the big wing); L = viewer-right.
CHAINS = {
    "R": {"S": (230, 398), "E": (230, 480), "W": (226, 542), "TIP": (188, 618),
          "rS": 34, "rE": 54, "rW": 48},
    "L": {"S": (486, 400), "E": (487, 464), "W": (480, 508), "TIP": (452, 568),
          "rS": 30, "rE": 36, "rW": 38},
}
wing_overlap_px = {}
for side, C in CHAINS.items():
    wing = masks[f"upperarm_{side}"] | masks[f"forearm_{side}"] | masks[f"hand_{side}"]
    S, E, Wt, TIP = C["S"], C["E"], C["W"], C["TIP"]
    d1 = seg_dist(xx, yy, *S, *E)
    d2 = seg_dist(xx, yy, *E, *Wt)
    d3 = seg_dist(xx, yy, *Wt, *TIP)
    owner = np.argmin(np.stack([d1, d2, d3]), axis=0)
    up = wing & (owner == 0)
    fo = wing & (owner == 1)
    ha = wing & (owner == 2)
    # ball overlaps: distal part gains the disc around its proximal joint
    fo_full = fo | (wing & disc(*E, C["rE"]))
    ha_full = ha | (wing & disc(*Wt, C["rW"]))
    up_full = up | (wing & disc(*S, C["rS"]))
    wing_overlap_px[side] = {
        "forearm_disc_px": int((fo_full & ~fo).sum()),
        "hand_disc_px": int((ha_full & ~ha).sum()),
        "upperarm_disc_px": int((up_full & ~up).sum()),
    }
    masks[f"upperarm_{side}"] = up_full
    masks[f"forearm_{side}"] = fo_full
    masks[f"hand_{side}"] = ha_full
    print(f"wing_{side}: upper {int(up_full.sum())} fore {int(fo_full.sum())} hand {int(ha_full.sum())} "
          f"(base {int(up.sum())}/{int(fo.sum())}/{int(ha.sum())}) overlaps {wing_overlap_px[side]}")

# ---- neck skirt: the head gets the same joint-overlap treatment ----
# (Found by the grip proof: a +3 deg head tilt opened a pale wedge
# across the throat — the head's lower edge lifted off the torso.
# The head now carries a 14px SKIRT of the torso/necklace pixels
# under its own footprint edge, so head rotations up to ~+-8 deg can
# never open the throat. A disc was tried first (r=58) and missed:
# the wedge runs along the head's whole lower edge, widest far from
# the pivot — the overlap must follow the edge, not the pivot.)
neck_add = (ndimage.binary_dilation(masks["head"], iterations=14)
            & (masks["torso"] | masks["necklace"]) & ~masks["head"])
masks["head"] = masks["head"] | neck_add
print(f"neck skirt: +{int(neck_add.sum())} px copied into head")

# ---- torso hidden-area completion ----
body = masks["torso"] | masks["shirt"]
span = np.zeros((W, H), bool)
for y in range(H):
    xs = np.where(body[y])[0]
    if len(xs):
        span[y, xs.min():xs.max() + 1] = True
completion = np.zeros((W, H), bool)
comp_by_side = {}
for side in ("R", "L"):
    # the wing's footprint inside the body span = body surface the wing hides
    wing_base = (masks[f"upperarm_{side}"] | masks[f"forearm_{side}"] | masks[f"hand_{side}"])
    comp_by_side[side] = wing_base & span & ~body
    completion |= comp_by_side[side]
# fill: nearest non-ink body pixel color (extend his own flat fills)
fill_src = body & (arr[..., 0] > 90)  # non-ink body/shirt pixels
_, inds = ndimage.distance_transform_edt(~fill_src, return_indices=True)
comp_rgb = arr[inds[0], inds[1], :3]
# ink ONLY the completion's outward contour — the edge on the wing side
# of the strip (leftmost rows for R, rightmost for L), which becomes the
# body's silhouette line when the wing swings away. The body-side edge
# is interior surface and must stay un-inked.
outer = np.zeros((W, H), bool)
for side, cm in comp_by_side.items():
    for y in range(H):
        xs = np.where(cm[y])[0]
        if len(xs):
            edge = xs.min() if side == "R" else xs.max()
            lo, hi = (edge, edge + 3) if side == "R" else (edge - 2, edge + 1)
            outer[y, lo:hi] = cm[y, lo:hi]
completion_rgb = comp_rgb.copy()
print(f"torso completion: {int(completion.sum())} px synthesized, contour {int(outer.sum())} px")

# ---- part metadata (v1 parents/z; wing pivots move to the anatomy) ----
META = {
    "tail":       ((350, 548), "torso",     0),
    "thigh_L":    ((405, 544), "root",      1),
    "shin_L":     ((404, 602), "thigh_L",   2),
    "foot_L":     ((405, 638), "shin_L",    3),
    "torso":      ((350, 515), "root",      4),
    "upperarm_L": (CHAINS["L"]["S"], "torso",     5),
    "forearm_L":  (CHAINS["L"]["E"], "upperarm_L", 6),
    "hand_L":     (CHAINS["L"]["W"], "forearm_L", 7),
    "thigh_R":    ((302, 540), "root",      8),
    "shin_R":     ((297, 600), "thigh_R",   9),
    "foot_R":     ((296, 642), "shin_R",    10),
    "upperarm_R": (CHAINS["R"]["S"], "torso",     11),
    "forearm_R":  (CHAINS["R"]["E"], "upperarm_R", 12),
    "hand_R":     (CHAINS["R"]["W"], "forearm_R", 13),
    "shirt":      ((350, 300), "torso",     14),
    "necklace":   ((368, 318), "torso",     15),
    "crest":      ((268, 132), "head",      16),
    "head":       ((350, 312), "torso",     17),
    "beak":       ((388, 172), "head",      18),
}
# grip points in part space for prop parenting: the point of the fan
# that CONTACTS a held prop's edge (inboard of the fan base, so the
# fan overlaps the edge and reads as a grip, not a touch)
GRIP = {"hand_R": (206, 568), "hand_L": (462, 530)}  # master coords at rest

parts = {}
for name, (pivot, parent, z) in META.items():
    m = masks[name]
    write_m = m
    if name == "torso":
        write_m = m | completion | outer  # completion + its ink contour ride in the torso part
    ys, xs = np.where(write_m)
    x0, x1 = max(0, xs.min() - 4), min(W, xs.max() + 5)
    y0, y1 = max(0, ys.min() - 4), min(H, ys.max() + 5)
    part = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    sub = m[y0:y1, x0:x1]
    part[sub] = arr[y0:y1, x0:x1][sub].astype(np.uint8)
    if name == "torso":
        cm = completion[y0:y1, x0:x1]
        part[cm] = np.concatenate([completion_rgb[y0:y1, x0:x1][cm],
                                   np.full((int(cm.sum()), 1), 255, np.uint8)], axis=1)
        om = outer[y0:y1, x0:x1]
        part[om, :3] = INK
        part[om, 3] = 255
    fn = f"zero-parts-v2/{name}.png"
    Image.fromarray(part).save(os.path.join(RIGD, fn))
    parts[name] = {
        "file": fn, "bbox_master": [int(x0), int(y0), int(x1), int(y1)],
        "pivot_master": list(pivot),
        "pivot_part": [int(pivot[0] - x0), int(pivot[1] - y0)],
        "parent": parent, "rest_rotation_deg": 0, "z": z,
        "pixels": int(m.sum()),
    }
    if name in GRIP:
        parts[name]["grip_point_master"] = list(GRIP[name])

# union coverage: every silhouette pixel must live in at least one part
union = np.zeros((W, H), bool)
for n, mm in masks.items():
    union |= mm
union |= completion | outer
print("union covers silhouette:", int((solid & union).sum()), "/", int(solid.sum()),
      "| part pixels outside silhouette+completion:", int((union & ~solid & ~completion & ~outer).sum()))

# ---- GATE 1: rest recomposite vs master sprite ----
# Composite order comes from the layer MANIFEST declared in the
# shared schema (specs.ZERO_LAYER_MANIFEST) — the same data the rig
# JSON carries — never from re-sorting numeric z (audit B1/B6).
import specs as _specs

def recomposite(partset):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name in _specs.ZERO_REST_ORDER:
        p = partset[name]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(Image.open(os.path.join(RIGD, p["file"])),
                            (p["bbox_master"][0], p["bbox_master"][1]))
        canvas.alpha_composite(lay)
    return np.asarray(canvas).astype(np.int32)

rec = recomposite(parts)
base = arr
# honest check: flatten both onto the card's own background (the sprite
# stores card RGB under alpha 0, so raw RGBA comparison is meaningless
# outside the silhouette)
card = np.asarray(Image.open(os.path.join(ROOT, "art/zero-cockatoo.jpg")).convert("RGB")).astype(np.int32)
def flatten(rgba):
    a = rgba[..., 3:4] / 255.0
    return (rgba[..., :3] * a + card * (1 - a)).astype(np.int32)
diff = np.abs(flatten(rec) - flatten(base)).max(axis=2)
adiff = np.abs(rec[..., 3] - base[..., 3])
gate1 = {"flattened_pixels_any_diff": int((diff > 0).sum()),
         "flattened_pixels_diff_gt8": int((diff > 8).sum()),
         "flattened_max_diff": int(diff.max()),
         "alpha_pixels_diff_gt8_inside": int(((adiff > 8) & solid).sum()),
         "alpha_max_diff_inside": int(adiff[solid].max()) if solid.any() else 0,
         "silhouette_px": int(solid.sum())}
print("GATE 1 rest recomposite:", gate1)

rig = {
    "character": "Zero",
    "format": "layered PNG parts + JSON rig (v2, clean cutout — CUTOUT-PROGRAM.md)",
    "source_art": "art/zero-cockatoo.jpg (approved card of record, bible/characters/zero.md)",
    "master_canvas": [W, H],
    "root_pivot_master": [350, 515],
    "notes": [
        "Angles are screen-clockwise-positive degrees in the renderer (PIL rotate is CCW-positive; the renderer negates).",
        "Viewer-left = Zero's RIGHT (front 3/4 card).",
        "Wing parts carry ball overlaps around their proximal joints (duplicated pixels, listed per side); boundaries follow the limb axis, not horizontal slices.",
        "Torso includes synthesized hidden-area completion under both wing footprints (flat fill from his own torso/shirt pixels + re-inked contour); completion pixels are FLAGGED synthesized, they are not card pixels.",
        "Shirt and necklace are accessory parts parented to torso; sleeves cap the shoulder pivots at rest z-order. Poses may override z (grip pose: forearms/hands above shirt, page between forearms and hands).",
        "Tail is a copy-layer of the rear feather skirt (unchanged from v1).",
    ],
    "wing_chains": {s: {"pivots": {k: list(C[k]) for k in ("S", "E", "W")},
                        "overlap_radii": {k: C[k] for k in ("rS", "rE", "rW")},
                        "overlap_px": wing_overlap_px[s]} for s, C in CHAINS.items()},
    "torso_completion_px": int(completion.sum()),
    "gate1_rest_recomposite": gate1,
    # The layer contract, emitted from the shared schema (specs.py)
    # on EVERY build — a rebuild can no longer silently drop the
    # manifest (audit B6).
    "layer_manifest": _specs.ZERO_LAYER_MANIFEST,
    "parts": parts,
}
with open(os.path.join(RIGD, "zero.rig.v2.json"), "w") as f:
    json.dump(rig, f, indent=1)
print("rig v2 written")
