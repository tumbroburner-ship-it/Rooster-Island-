#!/usr/bin/env python3
"""Wheel geometry for the batch-13 vehicle layers (vectorised
ring scan): a tire is a filled dark disc, so a candidate
centre/radius scores by how dark the ring at 0.92r and the disc
interior are. Writes vehicle-sprites.json beside the layers."""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "studio", "props", "vehicle-layers")

NAMES = ["blazer-profile-driver", "blazer-profile-passenger",
         "blazer-brake", "blazer-squat", "coronet-profile",
         "coronet-brake", "coronet-air"]


def find_wheels(body, name):
    ba = np.asarray(body.split()[-1]).astype(np.float32) / 255.0
    brgb = np.asarray(body.convert("RGB")).astype(np.float32)
    dark = ((brgb.sum(axis=2) < 330) & (ba > 0.5)).astype(np.float32)
    h, w = dark.shape
    ang = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)

    def scan(exclude_cx=None, r_lo=None, r_hi=None):
        best = (0.0, 0, 0, 0)
        ys_c = np.arange(int(0.52 * h), int(0.97 * h), 3)
        xs_c = np.arange(int(0.05 * w), int(0.96 * w), 3)
        r_lo = int(0.065 * w) if r_lo is None else r_lo
        r_hi = int(0.145 * w) if r_hi is None else r_hi
        for r in range(r_lo, r_hi + 1, 2):
            RX = xs_c[None, :, None] + (ca * r * 0.92)[None, None, :]
            RY = ys_c[:, None, None] + (sa * r * 0.92)[None, None, :]
            ring = dark[np.clip(RY.astype(int), 0, h - 1),
                        np.clip(RX.astype(int), 0, w - 1)].mean(axis=2)
            IX = xs_c[None, :, None] + (ca * r * 0.45)[None, None, :]
            IY = ys_c[:, None, None] + (sa * r * 0.45)[None, None, :]
            inner = dark[np.clip(IY.astype(int), 0, h - 1),
                         np.clip(IX.astype(int), 0, w - 1)].mean(axis=2)
            score = ring * 0.75 + inner * 0.25
            if exclude_cx is not None:
                score[:, np.abs(xs_c - exclude_cx) < r * 1.7] = 0
            iy, ix = np.unravel_index(np.argmax(score), score.shape)
            if score[iy, ix] > best[0]:
                best = (float(score[iy, ix]), int(xs_c[ix]),
                        int(ys_c[iy]), r)
        return best

    s1 = scan()
    # a profile's two wheels share a radius — couple the second
    # scan to the first pick's r (an uncoupled scan can lock onto
    # the dark hub inside the second tire and undersize it)
    s2 = scan(exclude_cx=s1[1], r_lo=int(s1[3] * 0.85),
              r_hi=int(s1[3] * 1.18))
    picks = sorted([(s1[1], s1[2], s1[3]), (s2[1], s2[2], s2[3])])
    print(name, "scores", round(s1[0], 2), round(s2[0], 2),
          "wheels", picks)
    return [list(map(float, p)) for p in picks]


geom = {}
for name in NAMES:
    if name == "coronet-profile":
        path = os.path.join(HERE, "..", "studio", "props",
                            "cutouts", "coronet-cutout.png")
    else:
        path = os.path.join(OUT, name + ".png")
    body = Image.open(path).convert("RGBA")
    geom[name] = {"size": list(body.size),
                  "wheels": find_wheels(body, name)}
json.dump(geom, open(os.path.join(OUT, "vehicle-sprites.json"), "w"),
          indent=1)
print("geometry written")
