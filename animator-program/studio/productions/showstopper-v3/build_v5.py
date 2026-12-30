#!/usr/bin/env python3
"""Showstopper v5: v4 plus half and full smile faces for characters that are not singing.

Showstopper v4: v3 layout/coverage unchanged, plus Godot finishing (color grade,
warm PointLight2D stage pools with per-section shifts, light vignette) and vocal-energy mouth sync.

Showstopper v3 final: locked placement-3 props/IK/mics/Stevie-Wonder keys,
Godot 2D finishing stack (WorldEnvironment grade, CanvasModulate + PointLight2D pools,
additive light glows, rim-light shader, vignette+grain screen shader),
beat-locked continuous multicam render, ffmpeg assembly with hard cuts + section dissolves."""
import json, math, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

import os
V3 = Path(__file__).resolve().parent
REPO = Path(os.environ.get("RI_REPO") or V3.parents[3])
PROD = REPO / "animator-program/studio/productions/showstopper-test"
STUDIO = REPO / "animator-program/studio"
RIGS = STUDIO / "rigs"
GODOT_DIR = REPO / "animator-program/godot-rigs"
GODOT_BIN = Path(os.environ.get("GODOT_BIN") or Path.home() / "tools/godot/Godot_v4.8-stable_linux.x86_64")
PP = V3 / "props"
AUDIO = Path(os.environ.get("SHOWSTOPPER_AUDIO") or PROD / "audio/showstopper-medley.m4a")
OUT_NAME = "showstopper-v5.mp4"
FINISHING = os.environ.get("V5_FINISHING", os.environ.get("V4_FINISHING", "1")) != "0"

BG = V3 / "v5_bg"
FG = V3 / "v5_fg"
SHOTS = V3 / "v5_shots"
FR = V3 / "v5_frames"
for d in (BG, FG, SHOTS, FR):
    d.mkdir(parents=True, exist_ok=True)

FPS = 12
DISSOLVE = 0.5  # 6 frames at 12 fps
DISSOLVE_AFTER = {4, 7, 10, 16}  # only at 4 major section changes; all other cuts hard
SONG_END = 117.6667
K = 2688 / 1280.0
PLATE = Image.open(V3 / "golden-palms-stage.jpg").convert("RGB")

POS = {
    "yni-red":    {"cx": 270.0, "feet": 540.0, "scale": 0.50},
    "yni-green":  {"cx": 995.0, "feet": 540.0, "scale": 0.50},
    "yni-blue":   {"cx": 465.0, "feet": 652.0, "scale": 0.58},
    "yni-yellow": {"cx": 745.0, "feet": 652.0, "scale": 0.58},
}
DRAW_ORDER = ["yni-red", "yni-green", "yni-blue", "yni-yellow"]
BASE = json.loads((V3 / "placement4/solved_poses.json").read_text())
BASE["yni-green"] = {"torso": 0, "head": 0, "tail": 0, "upperarm_R": 18, "forearm_R": 12, "upperarm_L": -18, "forearm_L": -12}

# Exact mic targets from placement-3.jpg
BOOM = Image.open(PP / "boom-mic-v3.png").convert("RGBA")
HEAD_PT = (266.0, 68.0)
BASE_PT = (80.0, 612.0)
MIC_TARGETS = {
    "yni-red":    (214.0, 326.0, -1, 545.0),
    "yni-blue":   (402.0, 402.0, -1, 657.0),
    "yni-yellow": (812.0, 400.0, +1, 657.0),
    "yni-green":  (1055.0, 280.0, +1, 545.0),
}

# Stage light & bulb positions in 1280x720 wide coordinates
STAGE_LIGHTS = [
    ("yni-red",    275.0, 380.0, 240.0, 0.0),
    ("yni-blue",   485.0, 460.0, 255.0, 1.0),
    ("yni-yellow", 790.0, 460.0, 255.0, 2.0),
    ("yni-green",  960.0, 360.0, 245.0, 3.0),
]
STAGE_GLOWS = [
    (580.0, 148.0, 56.0, 0.32, 0.0),
    (640.0, 144.0, 60.0, 0.35, 0.8),
    (700.0, 148.0, 56.0, 0.32, 1.6),
    (380.0, 168.0, 42.0, 0.26, 2.2),
    (900.0, 168.0, 42.0, 0.26, 3.1),
    (465.0, 198.0, 32.0, 0.22, 0.5),
    (815.0, 198.0, 32.0, 0.22, 1.9),
]

def load_rig(name):
    return json.loads((RIGS / f"{name}.rig.v2.json").read_text())

def layer_states(rig):
    st = base_layer_states(rig)
    rd = load_rig(rig)
    hs = rd["variants"]["head_sing"]
    play = st["play"]
    for kind in ("half", "full"):
        name = "head_smile_half" if kind == "half" else "head_smile"
        prop = {"name": name, "parent": "head", "after": "head",
                "file": str(V3 / "v5_faces" / f"{rig}-parts-v2" / f"{name}.png"),
                "bbox_master": hs["bbox_master"]}
        st[name] = {"order": play["order"] + [name], "props": play["props"] + [prop]}
    return st

def base_layer_states(rig):
    rd = load_rig(rig)
    hs = rd["variants"]["head_sing"]
    hs_prop = {"name": "head_sing", "parent": "head", "after": "head",
               "file": hs["file"], "bbox_master": hs["bbox_master"]}
    body = ["tail", "thigh_R", "thigh_L", "shin_R", "shin_L", "torso"]
    if rig == "yni-blue":
        inst = {"name": "show-bass", "parent": "torso", "after": "forearm_L",
                "bbox_master": [0, 0, 720, 720], "file": str(PP / "user-bass-v3.png")}
        order = body + ["upperarm_L", "forearm_L", "show-bass", "upperarm_R", "forearm_R", "head"]
        props = [inst]
    elif rig == "yni-yellow":
        inst = {"name": "show-guitar", "parent": "torso", "after": "forearm_L",
                "bbox_master": [0, 0, 720, 720], "file": str(PP / "user-guitar-v3.png")}
        order = body + ["upperarm_L", "forearm_L", "show-guitar", "upperarm_R", "forearm_R", "head"]
        props = [inst]
    elif rig == "yni-red":
        kit = {"name": "drum-kit", "parent": "root", "after": "torso",
               "bbox_master": [65, 290, 655, 704], "file": str(PP / "user-drums-v3.png")}
        stR = {"name": "stick-R", "parent": "forearm_R", "after": "forearm_R",
               "bbox_master": [85, 375, 167, 466], "file": str(PP / "stick-R-v3.png")}
        stL = {"name": "stick-L", "parent": "forearm_L", "after": "forearm_L",
               "bbox_master": [552, 375, 634, 466], "file": str(PP / "stick-L-v3.png")}
        order = body + ["drum-kit", "upperarm_R", "upperarm_L", "forearm_R", "stick-R", "forearm_L", "stick-L", "head"]
        props = [kit, stR, stL]
    else:
        kL = {"name": "keys-L", "parent": "root", "after": "torso",
              "bbox_master": [25, 315, 285, 700], "file": str(PP / "rhodes-left-v3.png")}
        kR = {"name": "keys-R", "parent": "root", "after": "keys-L",
              "bbox_master": [435, 315, 695, 700], "file": str(PP / "rhodes-right-v3.png")}
        order = body + ["keys-L", "keys-R", "upperarm_R", "upperarm_L", "forearm_R", "forearm_L", "head"]
        props = [kL, kR]
    return {"play": {"order": order, "props": props},
            "sing": {"order": order + ["head_sing"], "props": props + [hs_prop]}}

# Double-time beat grid (~137 BPM) from score/beat-grid.yaml
def load_beats():
    beats = []
    for line in (V3 / "inputs/beat-grid.yaml").read_text().splitlines():
        line = line.strip()
        if line.startswith("- "):
            try: beats.append(float(line[2:]))
            except ValueError: pass
    dbl = []
    for a, b in zip(beats, beats[1:]):
        dbl.append(a); dbl.append((a + b) / 2.0)
    dbl.append(beats[-1])
    return dbl

BEATS = load_beats()

def beat_pulse(t, width=0.15):
    best = 0.0
    for b in BEATS:
        d = abs(t - b)
        if d < width:
            best = max(best, 0.5 + 0.5 * math.cos(math.pi * d / width))
        if b > t + width:
            break
    return best

SECTIONS = [
    (0.0,   18.33, 0.72),  # Intro
    (18.33, 32.08, 0.52),  # Ballad 1
    (32.08, 53.33, 1.00),  # Upbeat 1
    (53.33, 74.33, 0.58),  # Ballad 2 / Harmony
    (74.33, 88.42, 0.90),  # Build
    (88.42, 118.0, 1.00),  # Finale
]

def energy_at(t):
    pts = [((a + b) / 2.0, e) for a, b, e in SECTIONS]
    if t <= pts[0][0]: return pts[0][1]
    for (t0, e0), (t1, e1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return e0 + (e1 - e0) * u
    return pts[-1][1]

def section_finishing(t_mid, view, t0):
    """Per-section mood lighting & grade projected into the shot's camera view."""
    vx, vy, vw, ow, oh = view
    z = ow / vw
    if t_mid < 18.33:
        amb, lcol, lene, sat, con, bri, vig = "#f1e9e1", "#ffd296", 0.52, 1.05, 1.07, 1.02, 0.25
    elif t_mid < 32.08:
        amb, lcol, lene, sat, con, bri, vig = "#e6e3ea", "#ffd8a6", 0.62, 1.00, 1.08, 1.01, 0.30
    elif t_mid < 53.33:
        amb, lcol, lene, sat, con, bri, vig = "#f3eadd", "#ffd690", 0.58, 1.08, 1.08, 1.03, 0.24
    elif t_mid < 74.33:
        amb, lcol, lene, sat, con, bri, vig = "#e8e4ea", "#ffd49e", 0.60, 1.02, 1.08, 1.01, 0.29
    elif t_mid < 88.42:
        amb, lcol, lene, sat, con, bri, vig = "#f4ebdd", "#ffd488", 0.60, 1.08, 1.08, 1.03, 0.24
    else:
        amb, lcol, lene, sat, con, bri, vig = "#f5ebda", "#ffcf7c", 0.65, 1.10, 1.09, 1.04, 0.22

    lights = []
    for _, lx, ly, lrad, ph in STAGE_LIGHTS:
        px = (lx - vx) * z
        py = (ly - vy) * z
        pr = lrad * z
        if -pr <= px <= ow + pr and -pr <= py <= oh + pr:
            lights.append({"x": round(px, 1), "y": round(py, 1), "radius": round(pr, 1),
                           "color": lcol, "energy": round(lene * 0.45, 3), "phase": ph})
    glows = []
    for gx, gy, grad, ga, ph in STAGE_GLOWS:
        px = (gx - vx) * z
        py = (gy - vy) * z
        pr = grad * z
        if -pr <= px <= ow + pr and -pr <= py <= oh + pr:
            glows.append({"x": round(px, 1), "y": round(py, 1), "radius": round(pr, 1),
                          "color": "#ffd28a", "alpha": ga, "phase": ph})
    return {
        "t0": round(t0, 4),
        "grade_enabled": True,
        "brightness": bri,
        "contrast": con,
        "saturation": sat,
        "ambient": amb,
        "lights": lights,
        "glows": [],
        "rim_strength": 0.0,
        "vignette": round(vig * 0.8, 3),
        "grain": 0.0,
    }

VOCAL = [(3.80, 4.70), (6.40, 14.45), (18.30, 31.20), (32.10, 36.40), (37.60, 50.50),
         (52.90, 72.50), (73.40, 85.40), (88.00, 113.50)]
def is_vocal(t):
    return any(a <= t <= b for a, b in VOCAL)

# Vocal-energy mouth track (inputs/mouth-track.json), one open/closed flag per 12 fps frame.
MOUTH = json.loads((V3 / "inputs/mouth-track.json").read_text())["open"]

def mouth_open(tg):
    f = int(math.floor(tg * FPS + 1e-6))
    return bool(MOUTH[min(max(f, 0), len(MOUTH) - 1)])

# Smile cycle in global song frames, staggered per character and continuous across cuts.
# Each cycle: half 3 frames, full 39-48 frames, half 3 frames, then rest.
SMILE_CYCLES = {
    "yni-red":    (0,  78, 42),
    "yni-green":  (37, 84, 48),
    "yni-blue":   (19, 81, 45),
    "yni-yellow": (55, 87, 39),
}

def smile_at(rig, tg):
    offset, period, hold = SMILE_CYCLES[rig]
    f = (int(math.floor(tg * FPS + 1e-6)) - offset) % period
    if f < 3:
        return "head_smile_half"
    if f < 3 + hold:
        return "head_smile"
    if f < 6 + hold:
        return "head_smile_half"
    return "play"

def pose_at(rig, tg, singer, idx):
    e = energy_at(tg)
    bp = dict(BASE[rig])
    beat = 60.0 / 68.0
    ph = {"yni-red": 0.0, "yni-blue": 0.6, "yni-yellow": 1.2, "yni-green": 1.8}[rig]
    sway = math.sin(2 * math.pi * tg / (4 * beat) + ph)
    nod = beat_pulse(tg)
    p = {
        "torso": 1.5 * e * sway,
        "head": 1.6 * e * math.sin(2 * math.pi * (tg - 0.15) / (4 * beat) + ph) + 2.2 * e * nod,
        "tail": 2.4 * e * math.sin(2 * math.pi * (tg - 0.22) / (4 * beat) + ph),
        "__dy": 1.5 * e * nod,
        "__dx": 1.6 * e * sway,
    }
    p.update(bp)
    if rig == "yni-red":
        # alternating hits on double-time beats, sticks attached in Godot move with forearms
        alt = math.sin(2 * math.pi * tg / (2 * (60.0 / 137.0)))
        hitR = beat_pulse(tg) if alt >= 0 else beat_pulse(tg) * 0.35
        hitL = beat_pulse(tg) if alt < 0 else beat_pulse(tg) * 0.35
        p["forearm_R"] = bp["forearm_R"] - 12.0 * e * hitR
        p["forearm_L"] = bp["forearm_L"] + 12.0 * e * hitL
        p["upperarm_R"] = bp["upperarm_R"] - 2.5 * e * hitR
        p["upperarm_L"] = bp["upperarm_L"] + 2.5 * e * hitL
    elif rig == "yni-green":
        pr = beat_pulse(tg)
        pl = beat_pulse(tg - 0.219)
        p["forearm_R"] = bp["forearm_R"] + 6.0 * e * pr
        p["forearm_L"] = bp["forearm_L"] - 6.0 * e * pl
        p["upperarm_R"] = bp["upperarm_R"] + 1.5 * e * pr
        p["upperarm_L"] = bp["upperarm_L"] - 1.5 * e * pl
    elif rig == "yni-blue":
        pl = math.sin(2 * math.pi * tg / (60.0 / 137.0))
        p["forearm_R"] = bp["forearm_R"] + 6.0 * e * pl
        p["upperarm_R"] = bp["upperarm_R"] + 1.5 * e * pl
        # fretting arm stays locked to torso so hand stays glued to neck
    elif rig == "yni-yellow":
        st = math.sin(2 * math.pi * tg / (60.0 / 137.0))
        p["forearm_R"] = bp["forearm_R"] + 8.0 * e * st
        p["upperarm_R"] = bp["upperarm_R"] + 2.0 * e * st
    singing = singer and mouth_open(tg)
    layers = "sing" if singing else "play"
    if not singer or not is_vocal(tg):
        layers = smile_at(rig, tg)
    return {k: round(v, 2) for k, v in p.items()}, layers

# Live multicam coverage plan
ALL = DRAW_ORDER
PLAN = {
    1:  ("wide",   ALL, ["yni-red"]),
    2:  ("single", ["yni-red"], ["yni-red"]),
    3:  ("wide",   ALL, ["yni-red", "yni-blue"]),
    4:  ("two",    ["yni-blue", "yni-yellow"], []),
    5:  ("wide",   ALL, ["yni-blue"]),
    6:  ("single", ["yni-blue"], ["yni-blue"]),
    7:  ("wide",   ALL, ["yni-blue"]),
    8:  ("wide",   ALL, ["yni-yellow", "yni-red"]),
    9:  ("two",    ["yni-blue", "yni-yellow"], ["yni-yellow"]),
    10: ("single", ["yni-yellow"], ["yni-yellow"]),
    11: ("wide",   ALL, ["yni-red"]),
    12: ("split",  ALL, ALL),
    13: ("single", ["yni-green"], ["yni-red", "yni-green"]),
    14: ("wide",   ALL, ["yni-green", "yni-blue"]),
    15: ("single", ["yni-green"], ["yni-green"]),
    16: ("two",    ["yni-blue", "yni-yellow"], ["yni-yellow", "yni-green"]),
    17: ("wide",   ALL, ALL),
    18: ("two",    ["yni-blue", "yni-yellow"], ["yni-red", "yni-blue"]),
    19: ("wide",   ALL, ALL),
}

def view_for(kind, who=None):
    if kind == "wide":
        return (0.0, 0.0, 1280.0, 1280, 720)
    if kind == "two":
        vw = 780.0
        cx = (POS["yni-blue"]["cx"] + POS["yni-yellow"]["cx"]) / 2.0
        return (cx - vw / 2.0, 200.0, vw, 1280, 720)
    if kind == "single":
        p = POS[who]
        if who == "yni-green":
            vw = 620.0
            return (p["cx"] - vw / 2.0, 150.0, vw, 1280, 720)
        vw = 540.0 if who in ("yni-blue", "yni-yellow") else 560.0
        top = 260.0 if who in ("yni-blue", "yni-yellow") else 160.0
        return (p["cx"] - vw / 2.0, top, vw, 1280, 720)
    if kind == "panel":
        p = POS[who]
        vw = 580.0
        cx = p["cx"]
        top = 265.0 if who in ("yni-blue", "yni-yellow") else 160.0
        return (cx - vw / 2.0, top, vw, 618, 338)

def clamp_view(v):
    vx, vy, vw, ow, oh = v
    vh = vw * oh / ow
    vx = max(0.0, min(1280.0 - vw, vx))
    vy = max(0.0, min(720.0 - vh, vy))
    return (vx, vy, vw, ow, oh)

def render_bg(view, path):
    vx, vy, vw, ow, oh = view
    z = ow / vw
    box = (vx * K, vy * K, (vx + vw) * K, (vy + vw * oh / ow) * K)
    im = PLATE.resize((ow, oh), Image.Resampling.LANCZOS, box=box).convert("RGBA")
    sh = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    for r, p in POS.items():
        cx = (p["cx"] - vx) * z
        fy = (p["feet"] - vy) * z
        rx = 72 * p["scale"] / 0.5 * z
        ry = 9 * z
        d.ellipse([cx - rx, fy - ry, cx + rx, fy + ry], fill=(40, 18, 6, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    im.alpha_composite(sh)
    im.convert("RGB").save(path)

def render_fg(view, path):
    vx, vy, vw, ow, oh = view
    z = ow / vw
    fg = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    for r, (hx_t, hy_t, side, floor_y) in MIC_TARGETS.items():
        h = (floor_y - hy_t) / (BASE_PT[1] - HEAD_PT[1]) * BOOM.height * z
        w = h * BOOM.width / BOOM.height
        m = BOOM.resize((max(2, round(w)), max(2, round(h))), Image.Resampling.LANCZOS)
        sx, sy = w / BOOM.width, h / BOOM.height
        if side < 0:
            x0 = (hx_t - vx) * z - HEAD_PT[0] * sx
        else:
            m = m.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            x0 = (hx_t - vx) * z - (BOOM.width - HEAD_PT[0]) * sx
        y0 = (hy_t - vy) * z - HEAD_PT[1] * sy
        fg.alpha_composite(m, (round(x0), round(y0)))
    fg.save(path)

def char_placement(view, rig):
    vx, vy, vw, ow, oh = view
    z = ow / vw
    p = POS[rig]
    sc = p["scale"] * z
    ox = (p["cx"] - vx) * z - 360.0 * sc
    oy = (p["feet"] - vy) * z - 685.0 * sc
    return {"scale": round(sc, 4), "offset": [round(ox, 2), round(oy, 2)], "mirror": False}

def char_doc(rig, view, t0, dur, singers):
    keys = []
    n = int(math.ceil(dur * FPS)) + 1
    for i in range(n + 1):
        t = min(i / FPS, dur)
        pose, lay = pose_at(rig, t0 + t, rig in singers, DRAW_ORDER.index(rig))
        keys.append({"t": round(t, 4), "pose": pose, "ease": "smooth", "layers": lay})
        if t >= dur:
            break
    return {"id": rig, "rig": rig, "placement": char_placement(view, rig), "fps": FPS, "duration": dur,
            "layer_states": layer_states(rig), "keys": keys}

def generate():
    tl = {int(s["shot_id"].split(".")[1]): s for s in json.loads((V3 / "inputs/timeline.json").read_text())["shots"]}
    manifest = []
    for num in range(1, 20):
        kind, vis, singers = PLAN[num]
        s = float(tl[num]["start"])
        d = float(tl[num]["duration"])
        # Extend tail by DISSOLVE if this shot dissolves into the next shot
        extra_tail = DISSOLVE if num in DISSOLVE_AFTER else 0.0
        t0 = s
        dur = round(d + extra_tail, 4)
        t_mid = s + d * 0.5
        tag = f"shot-{num:02d}"
        m = {"shot_num": num, "tag": tag, "kind": kind, "start": s, "duration": d,
             "render_dur": dur, "t0": t0, "dissolve_out": extra_tail}
        if kind == "split":
            m["panels"] = []
            for pi, r in enumerate(DRAW_ORDER, 1):
                v = clamp_view(view_for("panel", r))
                bg = BG / f"{tag}-p{pi}.png"; render_bg(v, bg)
                fg = FG / f"{tag}-p{pi}.png"; render_fg(v, fg)
                doc = {"fps": FPS, "duration": dur, "size": [618, 338], "background": str(bg),
                       "foreground_layers": [{"file": str(fg)}],
                       "characters": [char_doc(c, v, t0, dur, set(singers)) for c in DRAW_ORDER]}
                if FINISHING:
                    fin = section_finishing(t_mid, v, t0)
                    fin["vignette"] = 0.0
                    doc["finishing"] = fin
                p = SHOTS / f"{tag}-p{pi}.json"; p.write_text(json.dumps(doc))
                m["panels"].append(str(p))
        else:
            who = vis[0] if kind == "single" else None
            v = clamp_view(view_for(kind, who))
            bg = BG / f"{tag}.png"; render_bg(v, bg)
            fg = FG / f"{tag}.png"; render_fg(v, fg)
            doc = {"fps": FPS, "duration": dur, "size": [1280, 720], "background": str(bg),
                   "foreground_layers": [{"file": str(fg)}],
                   "characters": [char_doc(c, v, t0, dur, set(singers)) for c in DRAW_ORDER]}
            if FINISHING:
                doc["finishing"] = section_finishing(t_mid, v, t0)
            p = SHOTS / f"{tag}.json"; p.write_text(json.dumps(doc))
            m["shot_json"] = str(p)
        manifest.append(m)
    (V3 / "v5_manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest

def run_godot(anim, out):
    out = Path(out)
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", str(GODOT_BIN), "--path", str(GODOT_DIR),
           "--script", "src/main.gd", "--rendering-driver", "opengl3", "--",
           "--anim", str(anim), "--rigs", str(RIGS), "--frames", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Godot failed {anim}: {r.stderr[-800:]}")

BOXES = [(14, 14, 618, 338), (648, 14, 618, 338), (14, 368, 618, 338), (648, 368, 618, 338)]
def composite_split(dirs, out):
    out = Path(out)
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    series = [sorted(Path(d).glob("frame_*.png")) for d in dirs]
    n = min(len(s) for s in series)
    for i in range(n):
        c = Image.new("RGB", (1280, 720), "#140c08")
        for s, (x, y, w, h) in zip(series, BOXES):
            c.paste(Image.open(s[i]).convert("RGB"), (x, y))
        c.save(out / f"frame_{i:05d}.png")

def render_shot(m):
    tag = m["tag"]; fdir = FR / tag
    if m["kind"] == "split":
        pds = []
        for pi, pj in enumerate(m["panels"], 1):
            pd = FR / f"{tag}-p{pi}"; run_godot(pj, pd); pds.append(pd)
        composite_split(pds, fdir)
    else:
        run_godot(m["shot_json"], fdir)
    print("DONE", tag, flush=True)

def assemble(manifest):
    # Assemble exact frame-accurate sequence with hard cuts + 0.5s dissolves at section changes, then mux audio via ffmpeg
    clips_dir = V3 / "v5_clips"
    if clips_dir.exists(): shutil.rmtree(clips_dir)
    clips_dir.mkdir()

    # Build a single continuous ffmpeg filter_complex across the 19 shot image sequences
    inputs = []
    for m in manifest:
        tag = m["tag"]
        n_frames = int(round(m["render_dur"] * FPS))
        inputs += ["-framerate", str(FPS), "-i", str(FR / tag / "frame_%05d.png")]

    # Use xfade for dissolves and concat/xfade(0) — cleanest: xfade chain with exact offsets!
    # Wait: xfade with duration=0 isn't supported; instead group hard-cut runs with concat and join the 5 section blocks with 4 xfades!
    # Even simpler and 100% frame-accurate: compute exact 12fps timeline frames? No, ffmpeg xfade across 5 section clips is super clean!
    sections = []
    cur = []
    for m in manifest:
        cur.append(m)
        if m["dissolve_out"] > 0:
            sections.append(cur)
            cur = []
    if cur:
        sections.append(cur)

    sec_videos = []
    for si, grp in enumerate(sections, 1):
        # Write concat demuxer list for this section's PNG frames (exact frame count per shot!)
        lst = clips_dir / f"sec_{si:02d}.txt"
        lines = []
        for idx_in_grp, m in enumerate(grp):
            fs = sorted((FR / m["tag"]).glob("frame_*.png"))
            is_last = (idx_in_grp == len(grp) - 1)
            dur = m["render_dur"] if is_last else m["duration"]
            nf = min(len(fs), int(round(dur * FPS)))
            for f in fs[:nf]:
                lines.append(f"file '{f}'\nduration {1.0/FPS:.8f}")
        # repeat last frame per ffmpeg concat demuxer spec
        if lines:
            last_f = lines[-1].splitlines()[0]
            lines.append(last_f)
        lst.write_text("\n".join(lines) + "\n")
        sv = clips_dir / f"sec_{si:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
               "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-preset", "fast",
               "-pix_fmt", "yuv420p", str(sv)]
        subprocess.run(cmd, check=True, capture_output=True)
        # Measure actual duration
        dur_sec = sum(m["duration"] for m in grp) + (grp[-1]["dissolve_out"] if grp[-1]["dissolve_out"] > 0 else 0.0)
        sec_videos.append((sv, dur_sec, grp[-1]["dissolve_out"]))

    # Join the 5 section videos with 4 smooth 0.5s dissolves + audio
    out_mp4 = V3 / OUT_NAME
    cmd = ["ffmpeg", "-y"]
    for sv, _, _ in sec_videos:
        cmd += ["-i", str(sv)]
    cmd += ["-i", str(AUDIO)]

    # Build xfade filter chain
    fc = []
    cur_label = "[0:v]"
    offset = sec_videos[0][1] - sec_videos[0][2]
    for i in range(1, len(sec_videos)):
        d_tr = sec_videos[i - 1][2]
        nxt_label = f"[v{i}]"
        fc.append(f"{cur_label}[{i}:v]xfade=transition=fade:duration={d_tr:.3f}:offset={offset:.3f}{nxt_label}")
        cur_label = nxt_label
        offset += sec_videos[i][1] - sec_videos[i][2]

    audio_idx = len(sec_videos)
    cmd += [
        "-filter_complex", ";".join(fc),
        "-map", cur_label,
        "-map", f"{audio_idx}:a:0",
        "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg assemble failed: " + r.stderr[-1200:])
    sz_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"ASSEMBLED {out_mp4} ({sz_mb:.2f} MB)")

def make_contact_sheet(manifest):
    # 4x5 contact sheet of mid-frames of all 19 shots
    tw, th = 400, 225
    cols, rows = 4, 5
    sheet = Image.new("RGB", (cols * tw, rows * th), "#120c08")
    draw = ImageDraw.Draw(sheet)
    for i, m in enumerate(manifest):
        fs = sorted((FR / m["tag"]).glob("frame_*.png"))
        mid = fs[min(len(fs) - 1, len(fs) // 2)]
        im = Image.open(mid).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        x = (i % cols) * tw
        y = (i // cols) * th
        sheet.paste(im, (x, y))
        lbl = f"S{m['shot_num']:02d} {m['kind']} {m['start']:.1f}s"
        draw.rectangle([x + 4, y + 4, x + 150, y + 22], fill=(15, 10, 8))
        draw.text((x + 8, y + 7), lbl, fill=(255, 232, 185))
    sheet.save(V3 / "v5-contact-sheet.jpg", quality=90)
    print("SAVED contact-sheet.jpg")

if __name__ == "__main__":
    man = generate()
    print(f"Generated {len(man)} shots; rendering with 4 Godot workers...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(render_shot, m) for m in man]
        for f in as_completed(futs):
            f.result()
    print("ALL 19 SHOTS RENDERED", flush=True)
    assemble(man)
    make_contact_sheet(man)
