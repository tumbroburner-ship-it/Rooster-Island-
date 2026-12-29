#!/usr/bin/env python3
"""
Split the Gold Stars trombone prop into TWO declared parts
(audit B9): `prop` (bell/body section, follows hand_R) and
`prop_slide` (the moving slide, follows hand_L — the spec note says
the left hand grips the slide brace point).

Method (geometry, from the part's own pixels):
  * the tube bundle's axis is the first principal component of the
    prop's alpha mask, oriented grip -> crook (u along the tubes,
    v across them);
  * the drawn grip hand (brown pixels at the proximal end) sets the
    cut: u_cut just distal to the hand;
  * the bell flare sits far on the -v side of the axis and always
    stays with the body;
  * slide = alpha with u > u_cut and v above the bell line, PLUS a
    16px proximal tuck band inside the tube band (duplicated pixels,
    the same overlap principle as the limb balls) so the slide's
    cut end stays covered by the body tubes at rest;
  * body = alpha minus the slide's core (the tuck band is shared).

Outputs: overwrites gstbone-parts-v2/prop.png (body) and writes
gstbone-parts-v2/prop_slide.png. The rig JSON registration (part
record, parents, pivots, manifest) is done by migrate_rigs.py.
"""
import json, os
import numpy as np
from PIL import Image

RIGD = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(RIGD, "gstbone-parts-v2")

rig = json.load(open(os.path.join(RIGD, "gstbone.rig.v2.json")))
bbox = rig["parts"]["prop"]["bbox_master"]  # x0, y0, x1, y1 in master
img = Image.open(os.path.join(PARTS, "prop.png")).convert("RGBA")
a = np.asarray(img).astype(np.int32)
alpha = a[..., 3] > 40
ys, xs = np.where(alpha)
pts = np.stack([xs, ys], axis=1).astype(float)
cen = pts.mean(axis=0)
cov = np.cov((pts - cen).T)
vals, vecs = np.linalg.eigh(cov)
axis = vecs[:, np.argmax(vals)]
if axis @ np.array([1.0, 1.0]) < 0:
    axis = -axis
perp = np.array([-axis[1], axis[0]])
rel = pts - cen
u = rel @ axis
v = rel @ perp

# The cut: proximal of it, each axis cross-section spans the bell
# flare and the grip (v range ~[-146, +124]); distal of it, the
# cross-section is the pure tube band (v within ~[-19, +55]) — the
# long outer tubes + crook that ARE the slide on a real trombone.
# u_cut = the first u where the v-extent collapses to the tube band
# and stays there.
edges = np.arange(u.min(), u.max(), 10.0)
u_cut = float(u.max())
for lo in edges:
    m = u >= lo
    if m.sum() and v[m].min() > -60 and v[m].max() < 65:
        u_cut = float(lo)
        break
print(f"axis={axis.round(2)} u range [{u.min():.0f},{u.max():.0f}] "
      f"u_cut={u_cut:.0f} (tube band beyond)")

uu = (np.stack(np.meshgrid(np.arange(img.width), np.arange(img.height)),
               axis=-1).astype(float) - cen) @ axis
vv = (np.stack(np.meshgrid(np.arange(img.width), np.arange(img.height)),
               axis=-1).astype(float) - cen) @ perp
BELL_V = -45.0     # bell flare lives below this v (axis-relative)
TUCK = 16.0        # proximal overlap band, in axis px
slide_core = alpha & (uu > u_cut) & (vv > BELL_V)
slide = alpha & (uu > u_cut - TUCK) & (vv > BELL_V)
body = alpha & ~slide_core
print(f"slide px={int(slide.sum())} (core {int(slide_core.sum())}), "
      f"body px={int(body.sum())}, total alpha={int(alpha.sum())}")

def emit(mask, fn):
    out = np.zeros_like(a)
    out[mask] = a[mask]
    ys2, xs2 = np.where(mask)
    x0, x1 = max(0, xs2.min() - 4), min(img.width, xs2.max() + 5)
    y0, y1 = max(0, ys2.min() - 4), min(img.height, ys2.max() + 5)
    Image.fromarray(out[y0:y1, x0:x1].astype(np.uint8)).save(
        os.path.join(PARTS, fn))
    return [bbox[0] + int(x0), bbox[1] + int(y0),
            bbox[0] + int(x1), bbox[1] + int(y1)]

nb = emit(body, "prop.png")
ns = emit(slide, "prop_slide.png")
print("prop bbox_master:", nb)
print("prop_slide bbox_master:", ns)
json.dump({"prop_bbox": nb, "prop_slide_bbox": ns,
           "u_cut": u_cut, "axis": axis.tolist()},
          open(os.path.join(PARTS, "slide-split.json"), "w"), indent=1)
