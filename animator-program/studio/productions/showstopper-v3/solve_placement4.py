#!/usr/bin/env python3
"""placement-4: exact neck-through-fretting-hand fit + Green dual inward-facing keyboards."""
import json, math, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

import os
V3 = Path(__file__).resolve().parent
REPO = Path(os.environ.get("RI_REPO") or V3.parents[3])
STUDIO = REPO / "animator-program/studio"
RIGS = STUDIO / "rigs"
GODOT_DIR = REPO / "animator-program/godot-rigs"
GODOT_BIN = Path(os.environ.get("GODOT_BIN") or Path.home() / "tools/godot/Godot_v4.8-stable_linux.x86_64")
PP = V3 / "props"
OUT = V3 / "placement4"
OUT.mkdir(exist_ok=True)

POS = {
    "yni-red":    {"cx": 270.0, "feet": 540.0, "scale": 0.50},
    "yni-green":  {"cx": 995.0, "feet": 540.0, "scale": 0.50},
    "yni-blue":   {"cx": 465.0, "feet": 652.0, "scale": 0.58},
    "yni-yellow": {"cx": 745.0, "feet": 652.0, "scale": 0.58},
}
DRAW_ORDER = ["yni-red", "yni-green", "yni-blue", "yni-yellow"]
ANCH = {
    "bass":   {"strum": (245.0, 675.0), "fret": (485.0, 325.0)},
    "guitar": {"strum": (150.0, 650.0), "fret": (132.0, 340.0)},
}

def load_rig(name):
    return json.loads((RIGS / f"{name}.rig.v2.json").read_text())

def rot_pt(p, c, deg):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca + y * sa, c[1] - x * sa + y * ca)

def hand_tip_rest(rig_name, side):
    d = load_rig(rig_name)["parts"]
    fa = Image.open(RIGS / f"{rig_name}-parts-v2/forearm_{side}.png").convert("RGBA")
    b = d[f"forearm_{side}"]["bbox_master"]
    piv = d[f"forearm_{side}"]["pivot_master"]
    al = np.asarray(fa)[:, :, 3]
    ys, xs = np.nonzero(al > 40)
    pts = np.stack([b[0] + xs / fa.width * (b[2] - b[0]), b[1] + ys / fa.height * (b[3] - b[1])], axis=1)
    dist = np.hypot(pts[:, 0] - piv[0], pts[:, 1] - piv[1])
    mask = (dist >= np.percentile(dist, 76)) & (dist <= np.percentile(dist, 94))
    return tuple(pts[mask].mean(axis=0))

def fk_hand(rig_name, side, ua_deg, fa_deg):
    d = load_rig(rig_name)["parts"]
    p = hand_tip_rest(rig_name, side)
    p = rot_pt(p, d[f"forearm_{side}"]["pivot_master"], fa_deg)
    p = rot_pt(p, d[f"upperarm_{side}"]["pivot_master"], ua_deg)
    return p

def solve_arm_ik(rig_name, side, target, ua_bounds, fa_bounds):
    best = (1e9, 0.0, 0.0)
    for ua in np.linspace(ua_bounds[0], ua_bounds[1], 55):
        for fa in np.linspace(fa_bounds[0], fa_bounds[1], 55):
            h = fk_hand(rig_name, side, ua, fa)
            err = math.hypot(h[0] - target[0], h[1] - target[1])
            if err < best[0]:
                best = (err, float(ua), float(fa))
    _, ua0, fa0 = best
    for step in [1.5, 0.3]:
        for dua in (-step, 0, step):
            for dfa in (-step, 0, step):
                ua = max(ua_bounds[0], min(ua_bounds[1], ua0 + dua))
                fa = max(fa_bounds[0], min(fa_bounds[1], fa0 + dfa))
                h = fk_hand(rig_name, side, ua, fa)
                err = math.hypot(h[0] - target[0], h[1] - target[1])
                if err < best[0]:
                    best = (err, ua, fa)
        _, ua0, fa0 = best
    return round(ua0, 2), round(fa0, 2)

def bake_inst_through_hand(src_path, anchors, strum_master, hand_L, scale, out_name):
    """Fixed believable scale & strum point; orient neck angle so neck line passes directly through hand_L (offset -4y so fingers grip from behind/below)."""
    aS = np.array(anchors["strum"], float)
    aF = np.array(anchors["fret"], float)
    vs = aF - aS
    S = np.array(strum_master, float)
    F_tgt = np.array([hand_L[0], hand_L[1] - 4.0], float)
    vt = F_tgt - S
    rot = math.atan2(vt[1], vt[0]) - math.atan2(vs[1], vs[0])
    c, sn = math.cos(rot), math.sin(rot)
    R = np.array([[c, -sn], [sn, c]])
    M = R.T / scale
    off = aS - M @ S
    src = Image.open(src_path).convert("RGBA")
    out = src.transform((720, 720), Image.Transform.AFFINE,
                        (M[0, 0], M[0, 1], off[0], M[1, 0], M[1, 1], off[1]),
                        resample=Image.Resampling.BICUBIC)
    p = PP / out_name
    out.save(p)
    ang_up = -math.degrees(math.atan2(vt[1], vt[0]))
    print(f"Baked {out_name}: scale={scale}, angle_up={ang_up:.1f}°, S={np.round(S,1)}, hand_L={np.round(hand_L,1)}")
    return str(p)

# Clean natural fretting poses (no sleeve clipping) -> neck aimed right through fretting hand!
b_uaL, b_faL = -34.0, 78.0
y_uaL, y_faL = -34.0, 78.0
b_hL = fk_hand("yni-blue", "L", b_uaL, b_faL)
y_hL = fk_hand("yni-yellow", "L", y_uaL, y_faL)

bS = (335.0, 472.0)
gS = (338.0, 474.0)
bass_path = bake_inst_through_hand(PP / "user-bass.png", ANCH["bass"], bS, b_hL, 0.39, "user-bass-v3.png")
guit_path = bake_inst_through_hand(PP / "user-guitar.png", ANCH["guitar"], gS, y_hL, 0.45, "user-guitar-v3.png")
b_uaR, b_faR = solve_arm_ik("yni-blue", "R", (bS[0] + 5, bS[1] - 4), (-10, 80), (0, 110))
y_uaR, y_faR = solve_arm_ik("yni-yellow", "R", (gS[0] + 5, gS[1] - 4), (-10, 80), (0, 110))

# Green: two inward-facing keyboards (screen-left mirrored Rhodes, screen-right Rhodes), Green's hands on each!
rw, rh = 260, 385
rh_r = Image.open(PP / "user-keys.png").convert("RGBA").resize((rw, rh), Image.Resampling.LANCZOS)
rh_r.save(PP / "rhodes-right-v3.png")
rh_l = rh_r.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
rh_l.save(PP / "rhodes-left-v3.png")

# Background & foreground mics
plate = Image.open(V3 / "golden-palms-stage.jpg").convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).convert("RGBA")
sh = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
d = ImageDraw.Draw(sh)
for r, p in POS.items():
    rx = 72 * p["scale"] / 0.5
    d.ellipse([p["cx"] - rx, p["feet"] - 9, p["cx"] + rx, p["feet"] + 9], fill=(40, 18, 6, 110))
sh = sh.filter(ImageFilter.GaussianBlur(5))
plate.alpha_composite(sh)
plate.convert("RGB").save(OUT / "bg.png")

fg = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
boom = Image.open(PP / "boom-mic-v3.png").convert("RGBA")
HEAD_PT = (266.0, 68.0); BASE_PT = (80.0, 612.0)
MIC_TARGETS = {
    "yni-red":    (214.0, 326.0, -1, 545.0),
    "yni-blue":   (402.0, 402.0, -1, 657.0),
    "yni-yellow": (812.0, 400.0, +1, 657.0),
    "yni-green":  (1055.0, 280.0, +1, 545.0),
}
for r, (hx_t, hy_t, side, floor_y) in MIC_TARGETS.items():
    h = (floor_y - hy_t) / (BASE_PT[1] - HEAD_PT[1]) * boom.height
    w = h * boom.width / boom.height
    m = boom.resize((max(2, round(w)), max(2, round(h))), Image.Resampling.LANCZOS)
    sx, sy = w / boom.width, h / boom.height
    if side < 0:
        x0 = hx_t - HEAD_PT[0] * sx
    else:
        m = m.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        x0 = hx_t - (boom.width - HEAD_PT[0]) * sx
    y0 = hy_t - HEAD_PT[1] * sy
    fg.alpha_composite(m, (round(x0), round(y0)))
fg.save(OUT / "fg.png")

red_pose = {"torso": 0, "head": 0, "tail": 0, "upperarm_R": 28, "forearm_R": 74, "upperarm_L": -28, "forearm_L": -74}
green_pose = {"torso": 0, "head": 0, "tail": 0, "upperarm_R": -6, "forearm_R": 6, "upperarm_L": 6, "forearm_L": -6}
poses_out = {
    "yni-red": red_pose,
    "yni-green": green_pose,
    "yni-blue": {"torso": 0, "head": 0, "tail": 0, "upperarm_R": b_uaR, "forearm_R": b_faR, "upperarm_L": b_uaL, "forearm_L": b_faL},
    "yni-yellow": {"torso": 0, "head": 0, "tail": 0, "upperarm_R": y_uaR, "forearm_R": y_faR, "upperarm_L": y_uaL, "forearm_L": y_faL},
}
(OUT / "solved_poses.json").write_text(json.dumps(poses_out, indent=2))

chars = []
for r in DRAW_ORDER:
    p = POS[r]; sc = p["scale"]
    pl = {"scale": sc, "offset": [round(p["cx"] - 360 * sc, 2), round(p["feet"] - 685 * sc, 2)], "mirror": False}
    body = ["tail", "thigh_R", "thigh_L", "shin_R", "shin_L", "torso"]
    pose = poses_out[r]
    if r == "yni-blue":
        inst = {"name": "show-bass", "parent": "torso", "after": "forearm_L", "bbox_master": [0, 0, 720, 720], "file": bass_path}
        order = body + ["upperarm_L", "forearm_L", "show-bass", "upperarm_R", "forearm_R", "head"]
        states = {"play": {"order": order, "props": [inst]}}
    elif r == "yni-yellow":
        inst = {"name": "show-guitar", "parent": "torso", "after": "forearm_L", "bbox_master": [0, 0, 720, 720], "file": guit_path}
        order = body + ["upperarm_L", "forearm_L", "show-guitar", "upperarm_R", "forearm_R", "head"]
        states = {"play": {"order": order, "props": [inst]}}
    elif r == "yni-red":
        kit = {"name": "drum-kit", "parent": "root", "after": "torso", "bbox_master": [65, 290, 655, 704], "file": str(PP / "user-drums-v3.png")}
        stR = {"name": "stick-R", "parent": "forearm_R", "after": "forearm_R", "bbox_master": [85, 375, 167, 466], "file": str(PP / "stick-R-v3.png")}
        stL = {"name": "stick-L", "parent": "forearm_L", "after": "forearm_L", "bbox_master": [552, 375, 634, 466], "file": str(PP / "stick-L-v3.png")}
        order = body + ["drum-kit", "upperarm_R", "upperarm_L", "forearm_R", "stick-R", "forearm_L", "stick-L", "head"]
        states = {"play": {"order": order, "props": [kit, stR, stL]}}
    else:
        # Two inward-facing keyboards flanking Green (left hand on right Rhodes, right hand on left mirrored Rhodes)
        kL = {"name": "keys-L", "parent": "root", "after": "torso", "bbox_master": [25, 315, 25 + rw, 315 + rh], "file": str(PP / "rhodes-left-v3.png")}
        kR = {"name": "keys-R", "parent": "root", "after": "keys-L", "bbox_master": [435, 315, 435 + rw, 315 + rh], "file": str(PP / "rhodes-right-v3.png")}
        order = body + ["keys-L", "keys-R", "upperarm_R", "upperarm_L", "forearm_R", "forearm_L", "head"]
        states = {"play": {"order": order, "props": [kL, kR]}}
    chars.append({"id": r, "rig": r, "placement": pl, "fps": 12, "duration": 0.1,
                  "layer_states": states, "keys": [{"t": 0, "pose": pose, "layers": "play"}, {"t": 0.1, "pose": pose, "layers": "play"}]})

doc = {"fps": 12, "duration": 0.1, "size": [1280, 720], "background": str(OUT / "bg.png"),
       "foreground_layers": [{"file": str(OUT / "fg.png")}], "characters": chars}
(OUT / "placement.json").write_text(json.dumps(doc))
fr = OUT / "frames"
if fr.exists(): shutil.rmtree(fr)
fr.mkdir()
cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", str(GODOT_BIN), "--path", str(GODOT_DIR),
       "--script", "src/main.gd", "--rendering-driver", "opengl3", "--",
       "--anim", str(OUT / "placement.json"), "--rigs", str(RIGS), "--frames", str(fr)]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr[-1000:]); raise SystemExit(1)
im = Image.open(sorted(fr.glob("frame_*.png"))[0]).convert("RGB")
im.save(V3 / "placement-4.jpg", quality=92)
im.crop((320, 340, 920, 660)).resize((900, 480), Image.Resampling.LANCZOS).save(OUT / "zoom-front.jpg", quality=92)
im.crop((800, 200, 1260, 560)).resize((800, 626), Image.Resampling.LANCZOS).save(OUT / "zoom-green.jpg", quality=92)
print("SAVED placement-4.jpg")
