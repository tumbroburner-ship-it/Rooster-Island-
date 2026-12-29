#!/usr/bin/env python3
"""
The corrected T1-01 layout: Zero's v2 rig in the solved grip pose,
composited into the Hut X Change plate — the direct replacement for
the Iteration 2 paste (T1-01-layout-composite.png).

The whole stack is DECLARED in Zero's layer manifest
(layer_manifest.layout_stacks["T1-01"], defined in specs.py) and
this builder only executes it (audit B1/B3):

  pass 1  character — the manifest's "T1-01 grip" pose stack
          (page included at its declared prop slot);
  pass 2  plate restore — plate pixels pasted back over the COUNTER
          REGION, so the body sits behind the counter. The region's
          boundary is derived from the PLATE ONLY (counter_boundary
          below): the counter's own top edge in the plate's
          geometry. It never touches any character composite — the
          old builder measured its boundary from the REJECTED
          Iteration-2 paste, which could erase any part reaching
          outside the old paste's columns (audit B5);
  pass 3  overpass — the grip-stack parts that cross the counter
          (page, forearms, hands), re-composited MASKED TO THE
          COUNTER REGION: they can draw over the counter glass but
          never above the counter top edge — never over head, beak
          or crest (audit B4).

Placement matches Iteration 2 (mirror, x0.57, at (1196,380)) so the
layouts stay comparable frame-for-frame.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter

RIGD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/workspace/rooster-island")
sys.path.insert(0, RIGD)

import pose_zero_grip as grip  # executes the solve; leaves pose/parts/layers/page_layer
import layer_manifest as lm
from render_rig_v2 import load_rig, render_pose, render_from_manifest

rig, parts, layers = load_rig()
pose = grip.pose
STACK = rig["layer_manifest"]["layout_stacks"]["T1-01"]
PLACEMENT = STACK["placement"]
SCALE = PLACEMENT["scale"]
OX, OY = PLACEMENT["offset_xy"]


def counter_boundary(plate):
    """Per-column y of the counter's top (back) edge, from the PLATE
    ONLY: the strongest vertical gradient inside the counter band
    (the glass case's back edge is the long near-horizontal
    structure there), median-smoothed across columns. Counter
    foreground = rows BELOW boundary[x]. No character composite is
    consulted — the boundary is the plate's own geometry."""
    g = np.asarray(plate.convert("RGB")).astype(float).mean(axis=2)
    PH, PW = g.shape
    gy = np.abs(np.diff(g, axis=0))
    ker = np.ones(15) / 15.0
    gys = np.apply_along_axis(
        lambda r: np.convolve(r, ker, mode="same"), 1, gy)
    y0, y1 = int(0.42 * PH), int(0.64 * PH)
    b = np.argmax(gys[y0:y1], axis=0) + y0
    return median_filter(b, size=41, mode="nearest")


plate = Image.open(os.path.join(ROOT, STACK["plate"])).convert("RGBA")
PW, PH = plate.size  # 1792x1344

# ---- pass 1: the character, in the manifest's grip stack ----
char = render_from_manifest(rig, layers, pose, pose_name="T1-01 grip",
                            prop_layers={"page": grip.page_layer})

# ---- pass 3 prep: the overpass group, in declared grip order ----
over_entries = STACK["passes"][2]["parts"]
grip_order = lm.pose_order(rig, "T1-01 grip")
over_order = [e for e in grip_order if e in over_entries]
over_zorder = [e for e in over_order if not lm.is_prop(e)]
# prop slots inside the group: each prop composites after the part
# that precedes it WITHIN the group (None = at the group's back)
over_extras, _prev = [], None
for e in over_order:
    if lm.is_prop(e):
        over_extras.append((grip.page_layer, _prev))
    else:
        _prev = e
over = render_pose(parts, layers, pose, zorder=over_zorder,
                   extras=over_extras)


def place(canvas):
    m = canvas.transpose(Image.FLIP_LEFT_RIGHT) \
        if PLACEMENT.get("mirror") else canvas
    s = m.resize((int(720 * SCALE), int(720 * SCALE)), Image.BILINEAR)
    full = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    full.alpha_composite(s, (OX, OY))
    return full


frame = plate.copy()
frame.alpha_composite(place(char))

# ---- pass 2: restore the plate over the counter region ----
boundary = counter_boundary(plate)
yy, xx = np.mgrid[0:PH, 0:PW]
counter_mask = yy > boundary[xx]
frame_np = np.asarray(frame).copy()
frame_np[counter_mask] = np.asarray(plate)[counter_mask]
frame = Image.fromarray(frame_np)

# ---- pass 3: overpass, masked to the counter region ----
over_np = np.asarray(place(over)).copy()
over_np[~counter_mask, 3] = 0  # nothing above the counter top edge
frame.alpha_composite(Image.fromarray(over_np))

out = os.path.join(ROOT, "still-maker/candidates/T1-01-layout-RIGGED.png")
frame.convert("RGB").save(out)
cols = slice(OX, OX + int(720 * SCALE))
print("wrote", out)
print("counter boundary in character columns: "
      f"y {boundary[cols].min()}..{boundary[cols].max()} "
      f"(plate-derived, no composite consulted)")
