#!/usr/bin/env python3
"""
Pose renderer for rig v2 (shared by the gate tests and the grip proof).

Same skeletal method as render_bend_test.py: full-canvas part layers,
each part rotated about its own pivot, then its parent's, up to the
root. Angles here are PIL degrees (CCW-positive as viewed) — the rig
JSON stores them as screen-clockwise, so callers pass PIL values and
the keyframe engine negates on write. Supports per-pose z-order
overrides and extra layers (props) inserted relative to named parts,
which is how prop parenting is composited.
"""
import json, os
import numpy as np
from PIL import Image

import layer_manifest as lm

RIGD = os.path.dirname(os.path.abspath(__file__))
W = H = 720


def load_rig(rigfile="zero.rig.v2.json"):
    rig = json.load(open(os.path.join(RIGD, rigfile)))
    parts = rig["parts"]
    layers = {}
    for name, p in parts.items():
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(Image.open(os.path.join(RIGD, p["file"])),
                            (p["bbox_master"][0], p["bbox_master"][1]))
        layers[name] = lay
    return rig, parts, layers


def chain_of(parts, name):
    out, cur = [], name
    while cur != "root":
        out.append(cur)
        cur = parts[cur]["parent"]
    return out


def render_pose(parts, layers, pose=None, zorder=None, extras=None, root_dy=0):
    """pose: {part: PIL degrees}. zorder: full back->front list of part
    names — callers should take it from the layer manifest (see
    render_from_manifest); the z-sort fallback exists only for legacy
    callers and agrees with the manifest because z is now an index OF
    the manifest order. extras: list of (layer_image, after_part)
    composited right after the named part in z order (after_part=None
    composites at the very back)."""
    pose = pose or {}
    if zorder is None:
        zorder = [n for n, _ in sorted(parts.items(), key=lambda kv: kv[1]["z"])]
    chains = {n: chain_of(parts, n) for n in parts}
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    extras = extras or []
    for img, after in extras:
        if after is None:
            canvas.alpha_composite(img)
    for name in zorder:
        lay = layers[name]
        for anc in chains[name]:
            ang = pose.get(anc, 0.0)
            if ang:
                lay = lay.rotate(ang, resample=Image.BILINEAR,
                                 center=tuple(parts[anc]["pivot_master"]))
        canvas.alpha_composite(lay)
        for img, after in extras:
            if after == name:
                canvas.alpha_composite(img)
    if root_dy:
        moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        moved.alpha_composite(canvas, (0, int(root_dy)))
        canvas = moved
    return canvas


def render_from_manifest(rig, layers, pose=None, pose_name=None,
                         prop_layers=None, root_dy=0):
    """Render a rig using the LAYER MANIFEST's declared stack for the
    pose state (rest stack when pose_name is None) — the contract
    path (audit B1/B4). prop_layers maps a prop name ('page') to its
    image for 'prop:<name>' entries in the declared stack."""
    parts = rig["parts"]
    if pose_name:
        order = lm.pose_order(rig, pose_name)
        slots = lm.prop_slots(rig, pose_name)
    else:
        order = lm.rest_order(rig)
        slots = []
    zorder = [e for e in order if not lm.is_prop(e)]
    extras = []
    for prop, after in slots:
        if prop_layers and prop in prop_layers:
            extras.append((prop_layers[prop], after))
    return render_pose(parts, layers, pose, zorder=zorder,
                       extras=extras, root_dy=root_dy)


def global_point(parts, pose, part, point_master):
    """Where a rest-pose master point of `part` lands after posing:
    apply the part's own rotation, then each ancestor's, about their
    pivots (PIL convention: positive angle = CCW as viewed, y down —
    PIL rotate() rotates the IMAGE counter-clockwise, which moves a
    point clockwise in standard orientation; the matrix below matches
    PIL exactly: it is the inverse of the image-content rotation)."""
    import math
    x, y = float(point_master[0]), float(point_master[1])
    for anc in chain_of(parts, part):
        ang = pose.get(anc, 0.0)
        if not ang:
            continue
        cx, cy = parts[anc]["pivot_master"]
        t = math.radians(ang)
        # PIL Image.rotate(angle) rotates content CCW in image coords
        # (y-axis down), i.e. a point at angle a moves to a + ang in
        # screen terms where angles are measured clockwise-positive
        # visually... empirically PIL rotate(+a) moves content
        # counter-clockwise AS VIEWED. In (x, y-down) coordinates that
        # is: [cos, sin; -sin, cos] applied with t = -a in math sense.
        # We use the standard image-coords rotation that PIL performs:
        dx, dy = x - cx, y - cy
        x = cx + dx * math.cos(t) + dy * math.sin(t)
        y = cy - dx * math.sin(t) + dy * math.cos(t)
    return (x, y)
