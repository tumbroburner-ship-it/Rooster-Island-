#!/usr/bin/env python3
"""
GATE 5 proof — Zero's signature working pose: the T1-01 grip.

Page held UP at chest height, BOTH hands gripping its side edges,
arms articulated at shoulder + elbow, page PARENTED to the hands:
the page's transform is solved FROM the solved hand positions
(its edge points sit exactly on the hands' grip points), so the
page follows the hands by construction — the opposite of the
Iteration 2 paste, where the page was placed and hands pasted over.

Arm poses are solved by least squares over (shoulder, elbow, wrist)
against: grip-point targets (hard), fan-tip direction (the feathers
must drape down the page edges), elbow placement (elbows down-out,
the newspaper pose). Page texture: the approved CROSSWORD-SHEET
prop, perspective-rectified from its own plate (page_extract quad).
"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_rig_v2 import load_rig, render_pose, global_point, chain_of  # noqa: F401  (render_pose kept for callers)

RIGD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/workspace/rooster-island")
OUTP = os.path.join(RIGD, "props")
os.makedirs(OUTP, exist_ok=True)

# ---------- page texture: rectify the approved prop ----------
def find_coeffs(target, source):
    m = []
    for p1, p2 in zip(source, target):
        m.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        m.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    return np.array(np.linalg.solve(np.matrix(m, dtype=float),
                                    np.array(target).reshape(8))).reshape(8)

def warp(img, quad, out_w, out_h):
    rect = [(0, 0), (out_w, 0), (out_w, out_h), (0, out_h)]
    return img.transform((out_w, out_h), Image.PERSPECTIVE,
                         find_coeffs(quad, rect), Image.BICUBIC)

sheet = Image.open(os.path.join(
    ROOT, "bible/props/crossword-pack/CROSSWORD-SHEET.webp")).convert("RGB")
GRID_QUAD = [(218, 362), (1000, 215), (1300, 985), (352, 1145)]  # TL TR BR BL on the prop plate
page_tex = warp(sheet, GRID_QUAD, 880, 880)
page_tex_path = os.path.join(OUTP, "crossword-page-rect.png")
page_tex.save(page_tex_path)
# page texture with a paper margin: paste the grid onto a slightly
# larger sheet of its own paper color, border inked like the prop's
paper = Image.new("RGB", (920, 920), (243, 228, 196))
paper.paste(page_tex, (20, 20))
from PIL import ImageDraw
ImageDraw.Draw(paper).rectangle([4, 4, 915, 915], outline=(40, 32, 24), width=5)
paper_rgba = paper.convert("RGBA")

# ---------- solve the arms ----------
rig, parts, layers = load_rig()
TARGETS = {  # where each hand's grip point must land (master coords)
    "R": np.array([234.0, 498.0]),
    "L": np.array([470.0, 486.0]),
}
ELBOWS = {"R": np.array([190.0, 470.0]), "L": np.array([525.0, 455.0])}
TIPDIR = {"R": np.array([-0.10, 0.99]), "L": np.array([0.10, 0.99])}
TIPS = {"hand_R": (148.0, 616.0), "hand_L": (430.0, 566.0)}
NAMES = {"R": ("upperarm_R", "forearm_R", "hand_R"),
         "L": ("upperarm_L", "forearm_L", "hand_L")}

def solve_arm(side, seed):
    up, fo, ha = NAMES[side]
    grip = np.array(parts[ha]["grip_point_master"], float)
    tip = np.array(TIPS[ha], float)
    elbow_rest = np.array(parts[fo]["pivot_master"], float)
    def resid(a):
        pose = {up: a[0], fo: a[1], ha: a[2]}
        gp = np.array(global_point(parts, pose, ha, grip))
        tp = np.array(global_point(parts, pose, ha, tip))
        ep = np.array(global_point(parts, pose, fo, elbow_rest))
        d = tp - gp
        d = d / max(np.linalg.norm(d), 1e-6)
        return np.concatenate([gp - TARGETS[side],
                               90.0 * (d - TIPDIR[side]),
                               0.12 * (ep - ELBOWS[side])])
    # wide joint bounds (the grip geometry needs a deep elbow fold);
    # the shoulder prior + tip weight keep the solution anatomical
    bnds = {"R": ([-55, 80, -120], [45, 168, 60]),
            "L": ([-45, -168, -60], [55, -80, 120])}
    lo, hi = bnds[side]
    sol = least_squares(resid, seed, bounds=(lo, hi))
    return {up: sol.x[0], fo: sol.x[1], ha: sol.x[2]}, resid(sol.x)

pose = {"torso": 2.0, "head": 3.0, "crest": 2.0}
report = {}
pose_r, res_r = solve_arm("R", (-45, 150, -55))
pose.update(pose_r); report["R"] = (pose_r, float(np.linalg.norm(res_r[:2])))
pose_l, res_l = solve_arm("L", (15, -95, 60))
pose.update(pose_l); report["L"] = (pose_l, float(np.linalg.norm(res_l[:2])))
for side, (p, gerr) in report.items():
    print(side, {k: round(v, 1) for k, v in p.items()}, "grip err px:", round(gerr, 2))

# ---------- page quad FROM the solved grips (parenting) ----------
phi = math.radians(-3.0)
u = np.array([math.cos(phi), math.sin(phi)])
v = np.array([-math.sin(phi), math.cos(phi)])
fR, fL = 0.52, 0.52
PL = np.array(global_point(parts, pose, "hand_R", parts["hand_R"]["grip_point_master"]))
PR = np.array(global_point(parts, pose, "hand_L", parts["hand_L"]["grip_point_master"]))
# PR - PL = Wp*u + (fL - fR)*Hp*v. When the grips share a v-fraction
# the height is unconstrained by the grips; the prop is a square
# sheet, so Hp follows Wp from the texture's aspect (1:1).
if abs(fL - fR) < 0.02:
    Wp = float((PR - PL) @ u)
    Hp = Wp
else:
    A = np.stack([u, (fL - fR) * v], axis=1)
    Wp, Hp = np.linalg.solve(A, PR - PL)
    Hp = float(np.clip(Hp, 150, 280)); Wp = float(np.clip(Wp, 150, 320))
TL = PL - fR * Hp * v
TR = TL + Wp * u
BR = TR + Hp * v
BL = TL + Hp * v
# held-page tilt: pull the top edge slightly toward the viewer center
cen = (TL + BR) / 2
TLt = cen + (TL - cen) * np.array([0.97, 0.92])
TRt = cen + (TR - cen) * np.array([0.97, 0.92])
quad = [tuple(TLt), tuple(TRt), tuple(BR), tuple(BL)]
print("page quad:", [(round(x), round(y)) for x, y in quad], "Wp Hp:", round(Wp), round(Hp))

page_layer = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
# warp the paper texture directly into the page quad on a full canvas
coeffs = find_coeffs([(0, 0), (920, 0), (920, 920), (0, 920)], quad)
page_full = paper_rgba.transform((720, 720), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
page_layer.alpha_composite(page_full)

# ---------- render with the MANIFEST's grip stack ----------
# The stack comes from zero.rig.v2.json layer_manifest
# .pose_overrides["T1-01 grip"] (declared in specs.py): the page
# (prop:page) sits above shirt/necklace and BELOW the forearms —
# the forearms lie over the page's side edges — and both hands lie
# above the page. No hardcoded order lives here any more (B1/B2).
from render_rig_v2 import render_from_manifest
canvas = render_from_manifest(rig, layers, pose,
                              pose_name="T1-01 grip",
                              prop_layers={"page": page_layer})
GRIPD = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "grip-work")
os.makedirs(GRIPD, exist_ok=True)
canvas.save(os.path.join(GRIPD, "grip-canvas.png"))
bg = Image.new("RGBA", (720, 720), (232, 222, 196, 255))
bg.alpha_composite(canvas)
bg.convert("RGB").save(os.path.join(GRIPD, "grip-plain.png"))
bg.crop((120, 260, 620, 700)).resize((1000, 880)).convert("RGB").save(
    os.path.join(GRIPD, "grip-crop.png"))
json.dump({"pose_PIL_deg": pose, "page_quad": quad,
           "grip_err_px": {s: report[s][1] for s in report}},
          open(os.path.join(GRIPD, "grip-solution.json"), "w"), indent=1)
print("rendered grip pose")
