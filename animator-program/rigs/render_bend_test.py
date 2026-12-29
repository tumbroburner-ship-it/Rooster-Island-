#!/usr/bin/env python3
"""
Render Zero's bend test from zero.rig.json.

Skeletal method: each part is a full-canvas layer in master (card) space.
A part's global pose = its own rotation about its own pivot, then its
parent's rotation about the parent's pivot, and so on up to the root --
applied as successive whole-layer PIL rotations about the fixed master
pivot points, which is exactly that composition. Angles are PIL degrees
(positive = counter-clockwise as viewed; verified empirically against
the hand/shoulder geometry before posing).

Poses are keyframed and smoothstep-interpolated. This is the pose track
the future keyframe engine will write from screenplay beats.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.expanduser("~/workspace/rooster-island")
RIGD = os.path.join(ROOT, "animator-program/rigs")
rig = json.load(open(os.path.join(RIGD, "zero.rig.json")))
PARTS = rig["parts"]
W = H = 720
FPS, DUR = 30, 3.0

# full-canvas layers, back to front
layers = {}
for name, p in PARTS.items():
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(Image.open(os.path.join(RIGD, p["file"])),
                          (p["bbox_master"][0], p["bbox_master"][1]))
    layers[name] = layer
ZORDER = [n for n, _ in sorted(PARTS.items(), key=lambda kv: kv[1]["z"])]

def chain(name):
    out, cur = [], name
    while cur != "root":
        out.append(cur)
        cur = PARTS[cur]["parent"]
    return out

CHAINS = {n: chain(n) for n in PARTS}

# ---- keyframe script (PIL degrees; root_dy in master px) ----
NEUTRAL = {n: 0.0 for n in PARTS}
KEYS = [
    (0.00, {}, 0),
    (0.65, {"upperarm_R": -132, "forearm_R": 28, "hand_R": -10, "head": -6,
            "crest": -10, "beak": 6, "torso": -3, "upperarm_L": 8}, -4),
    (1.25, {"upperarm_R": -126, "forearm_R": 20, "hand_R": 8, "head": -5,
            "crest": -8, "beak": 4, "torso": -3, "upperarm_L": 8}, -4),
    (1.70, {"upperarm_R": -58, "forearm_R": 12, "head": -2, "crest": -3}, 6),
    (2.20, {"torso": 9, "head": -6, "thigh_R": -17, "shin_R": 24, "foot_R": -9,
            "thigh_L": 17, "shin_L": -24, "foot_L": 9, "upperarm_R": 16,
            "forearm_R": 6, "upperarm_L": -14, "forearm_L": -6, "tail": 13}, 42),
    (2.55, {"torso": 8, "head": -5, "thigh_R": -16, "shin_R": 22, "foot_R": -8,
            "thigh_L": 16, "shin_L": -22, "foot_L": 8, "upperarm_R": 15,
            "forearm_R": 5, "upperarm_L": -13, "forearm_L": -5, "tail": 12}, 38),
    (3.00, {}, 0),
]

def smooth(t):
    return t * t * (3 - 2 * t)

def pose_at(t):
    for (t0, p0, d0), (t1, p1, d1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            u = smooth((t - t0) / (t1 - t0)) if t1 > t0 else 0
            pose = {n: p0.get(n, 0.0) + (p1.get(n, 0.0) - p0.get(n, 0.0)) * u
                    for n in PARTS}
            dy = d0 + (d1 - d0) * u
            break
    else:
        pose, dy = dict(NEUTRAL), 0
    # hand flutter while the wave is up
    if 0.65 <= t <= 1.45:
        env = math.sin(math.pi * (t - 0.65) / 0.8)
        pose["hand_R"] += math.sin((t - 0.65) * 2 * math.pi * 2.2) * 10 * env
    return pose, dy

def render_frame(t):
    pose, dy = pose_at(t)
    char = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name in ZORDER:
        layer = layers[name]
        for anc in CHAINS[name]:
            ang = pose[anc]
            if ang:
                layer = layer.rotate(ang, resample=Image.BILINEAR,
                                     center=tuple(PARTS[anc]["pivot_master"]))
        char.alpha_composite(layer)
    # plate: plain warm cream + ground band + soft shadow
    frame = Image.new("RGB", (1280, 720), (239, 227, 200))
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle([0, 640, 1280, 720], fill=(226, 208, 172))
    scale = 0.86
    cw = int(W * scale)
    char_s = char.resize((cw, int(H * scale)), Image.BILINEAR)
    ox, oy = 640 - cw // 2, 40 + int(dy * scale)
    squash = 1.0 + max(0, dy) / 260.0
    d.ellipse([640 - 150 * squash, 636, 640 + 150 * squash, 662],
              fill=(120, 100, 70, 90))
    frame.paste(char_s, (ox, oy), char_s)
    return frame

outdir = os.path.join(ROOT, "animator-program/rigs/frames-bend-test")
os.makedirs(outdir, exist_ok=True)
n = int(FPS * DUR)
for i in range(n):
    render_frame(i / FPS).save(f"{outdir}/f{i:03d}.png")
    if i % 30 == 0:
        print("frame", i)
# QC stills
render_frame(0.95).save(os.path.join(ROOT, "animator-program/rigs/qc-zero-wave.png"))
render_frame(2.35).save(os.path.join(ROOT, "animator-program/rigs/qc-zero-crouch.png"))
render_frame(0.0).save(os.path.join(ROOT, "animator-program/rigs/qc-zero-neutral.png"))
out = os.path.join(ROOT, "animator-program/rig-zero-bend-test.mp4")
subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i",
                f"{outdir}/f%03d.png", "-c:v", "libx264", "-pix_fmt",
                "yuv420p", "-crf", "18", out], check=True,
               capture_output=True)
print("wrote", out)
