from pathlib import Path
import json, math, os
import numpy as np
from PIL import Image, ImageDraw

WORK = str(Path(__file__).resolve().parent)
RIGS = str(Path(__file__).resolve().parents[3] / "rigs")
os.makedirs(RIGS, exist_ok=True)

# Character specs on normalized 720x720 canvas
SPECS = {
    "yni-blue": {
        "norm": f"{WORK}/yni-blue-norm.png",
        "character": "YNI Guyz - Blue (blue hibiscus aloha shirt)",
        "root_pivot": [360, 485],
        "neck": [360, 260],
        "neck_cut_y": 258,
        "hip_cut_y": 500,
        "crotch_x": 360,
        "torso_x": (282, 438),
        "shoulder_R": [286, 305],
        "elbow_R": [212, 358],
        "hand_R": [125, 422],
        "shoulder_L": [434, 305],
        "elbow_L": [508, 358],
        "hand_L": [595, 422],
        "arm_rad": 44,
        "hip_R": [320, 515],
        "knee_R": [316, 590],
        "hip_L": [400, 515],
        "knee_L": [404, 590],
        "tail_pivot": [295, 535],
        "tail_cut_x": 286,
        "tail_max_y": 635,
        "shoulder_r": 30,
        "elbow_r": 22,
        "knee_r": 24,
        "mouth": {"cx": 360, "cy": 228, "rx": 18, "ry": 13, "erase_box": (325, 214, 395, 240)},
        "mullet": False,
    },
    "yni-green": {
        "norm": f"{WORK}/yni-green-norm.png",
        "character": "YNI Guyz - Green (tall slender, plain green shirt)",
        "root_pivot": [360, 445],
        "neck": [355, 195],
        "neck_cut_y": 200,
        "hip_cut_y": 445,
        "crotch_x": 360,
        "torso_x": (312, 408),
        "shoulder_R": [314, 260],
        "elbow_R": [250, 314],
        "hand_R": [165, 386],
        "shoulder_L": [406, 260],
        "elbow_L": [468, 314],
        "hand_L": [555, 386],
        "arm_rad": 34,
        "hip_R": [336, 465],
        "knee_R": [336, 565],
        "hip_L": [384, 465],
        "knee_L": [384, 565],
        "tail_pivot": [326, 495],
        "tail_cut_x": 320,
        "tail_max_y": 615,
        "shoulder_r": 24,
        "elbow_r": 16,
        "knee_r": 16,
        "mouth": {"cx": 366, "cy": 136, "rx": 15, "ry": 11, "erase_box": (336, 120, 390, 146)},
        "mullet": False,
    },
    "yni-red": {
        "norm": f"{WORK}/yni-red-norm.png",
        "character": "YNI Guyz - Red (round build, open red-orange hibiscus shirt)",
        "root_pivot": [360, 520],
        "neck": [360, 285],
        "neck_cut_y": 282,
        "hip_cut_y": 530,
        "crotch_x": 360,
        "torso_x": (262, 458),
        "shoulder_R": [278, 325],
        "elbow_R": [202, 378],
        "hand_R": [118, 442],
        "shoulder_L": [442, 325],
        "elbow_L": [518, 378],
        "hand_L": [602, 442],
        "arm_rad": 44,
        "hip_R": [314, 540],
        "knee_R": [310, 610],
        "hip_L": [406, 540],
        "knee_L": [410, 610],
        "tail_pivot": [284, 565],
        "tail_cut_x": 270,
        "tail_max_y": 642,
        "shoulder_r": 32,
        "elbow_r": 22,
        "knee_r": 26,
        "mouth": {"cx": 360, "cy": 258, "rx": 19, "ry": 14, "erase_box": (324, 244, 396, 272)},
        "mullet": False,
    },
    "yni-yellow": {
        "norm": f"{WORK}/yni-yellow-norm.png",
        "character": "YNI Guyz - Yellow (long dark hair, yellow hibiscus shirt)",
        "root_pivot": [360, 490],
        "neck": [360, 272],
        "neck_cut_y": 270,
        "hip_cut_y": 500,
        "crotch_x": 360,
        "torso_x": (282, 438),
        "shoulder_R": [286, 315],
        "elbow_R": [208, 368],
        "hand_R": [118, 428],
        "shoulder_L": [434, 315],
        "elbow_L": [512, 368],
        "hand_L": [602, 428],
        "arm_rad": 34,
        "hip_R": [324, 515],
        "knee_R": [320, 590],
        "hip_L": [396, 515],
        "knee_L": [400, 590],
        "tail_pivot": [296, 535],
        "tail_cut_x": 290,
        "tail_max_y": 635,
        "shoulder_r": 30,
        "elbow_r": 22,
        "knee_r": 24,
        "mouth": {"cx": 360, "cy": 250, "rx": 17, "ry": 12, "erase_box": (330, 238, 390, 260)},
        "mullet": True,
    },
}

Z_ORDER = [
    "tail",
    "thigh_R",
    "thigh_L",
    "shin_R",
    "shin_L",
    "torso",
    "upperarm_R",
    "upperarm_L",
    "forearm_R",
    "forearm_L",
    "head",
]

PARENTS = {
    "tail": "root",
    "torso": "root",
    "thigh_R": "root",
    "thigh_L": "root",
    "shin_R": "thigh_R",
    "shin_L": "thigh_L",
    "upperarm_R": "torso",
    "upperarm_L": "torso",
    "forearm_R": "upperarm_R",
    "forearm_L": "upperarm_L",
    "head": "torso",
}

def sample_shirt_color(arr, x, y, radius=14):
    patch = arr[max(0, y-radius):min(720, y+radius), max(0, x-radius):min(720, x+radius)]
    lum = 0.299 * patch[:, :, 0] + 0.587 * patch[:, :, 1] + 0.114 * patch[:, :, 2]
    mask = (patch[:, :, 3] > 200) & (lum > 55)
    if np.any(mask):
        return tuple(int(v) for v in np.median(patch[mask][:, :3], axis=0))
    return (180, 122, 54)

def sample_fur_color(arr, x, y, radius=10):
    patch = arr[max(0, y-radius):min(720, y+radius), max(0, x-radius):min(720, x+radius)]
    mask = (patch[:, :, 3] > 200) & (patch[:, :, 0] > 110) & (patch[:, :, 1] > 70) & (patch[:, :, 2] < 120)
    if np.any(mask):
        return tuple(int(v) for v in np.median(patch[mask][:, :3], axis=0))
    return (180, 122, 54)

def paint_sing_mouth(head_full: np.ndarray, mouth_cfg: dict, fur_rgb: tuple) -> np.ndarray:
    im = Image.fromarray(head_full.copy(), "RGBA")
    x0, y0, x1, y1 = mouth_cfg["erase_box"]
    cx, cy = mouth_cfg["cx"], mouth_cfg["cy"]
    rx, ry = mouth_cfg["rx"], mouth_cfg["ry"]

    arr = np.array(im)
    sub = arr[y0:y1, x0:x1]
    lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
    dark = (sub[:, :, 3] > 100) & (lum < 125)
    sub[dark, 0] = fur_rgb[0]
    sub[dark, 1] = fur_rgb[1]
    sub[dark, 2] = fur_rgb[2]
    arr[y0:y1, x0:x1] = sub
    im = Image.fromarray(arr, "RGBA")
    dr = ImageDraw.Draw(im)

    ink = (26, 20, 16, 255)
    inside = (74, 26, 26, 255)
    tongue = (218, 108, 92, 255)

    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=inside, outline=ink, width=3)
    dr.pieslice([cx - rx + 4, cy - 2, cx + rx - 4, cy + ry + 6], start=180, end=360, fill=tongue, outline=ink, width=2)
    m_arr = np.array(im)
    yy, xx = np.ogrid[:720, :720]
    in_mouth = (((xx - cx) / max(1, rx - 1.5)) ** 2 + ((yy - cy) / max(1, ry - 1.5)) ** 2) <= 1.0
    spill = (~in_mouth) & (yy >= cy - ry - 4) & (yy <= cy + ry + 8) & (xx >= cx - rx - 4) & (xx <= cx + rx + 4)
    base_arr = np.array(Image.fromarray(arr, "RGBA"))
    m_arr[spill] = base_arr[spill]
    im = Image.fromarray(m_arr, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=ink, width=3)
    return np.array(im)

def cut_part(full_arr: np.ndarray, mask: np.ndarray, extra_rgba: np.ndarray = None):
    out = np.zeros_like(full_arr)
    if extra_rgba is not None:
        out = extra_rgba.copy()
    m = mask & (full_arr[:, :, 3] > 0)
    out[m] = full_arr[m]
    ys, xs = np.where(out[:, :, 3] > 0)
    if len(xs) == 0:
        raise RuntimeError("Empty part mask!")
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    crop = out[y0:y1, x0:x1]
    return crop, [x0, y0, x1, y1], int((crop[:, :, 3] > 0).sum())

def half_plane_mask(X, Y, p0, p1, side=1):
    vx, vy = p1[0] - p0[0], p1[1] - p0[1]
    dot = (X - p0[0]) * vx + (Y - p0[1]) * vy
    return (dot >= 0) if side >= 0 else (dot <= 0)

def seg_dist_sq(X, Y, a, b):
    ax, ay = float(a[0]), float(a[1])
    bx, by = float(b[0]), float(b[1])
    abx, aby = bx - ax, by - ay
    denom = max(abx * abx + aby * aby, 1e-6)
    t = np.clip(((X - ax) * abx + (Y - ay) * aby) / denom, 0.0, 1.0)
    px = ax + t * abx
    py = ay + t * aby
    return (X - px) ** 2 + (Y - py) ** 2

def build_character(name: str, sp: dict):
    im = Image.open(sp["norm"]).convert("RGBA")
    arr = np.array(im)
    alpha = arr[:, :, 3] > 0
    Y, X = np.mgrid[:720, :720]

    fur_rgb = sample_fur_color(arr, sp["neck"][0], sp["neck"][1] - 20, radius=18)
    shirt_R_rgb = sample_shirt_color(arr, sp["shoulder_R"][0] + 8, sp["shoulder_R"][1] + 10, radius=12)
    shirt_L_rgb = sample_shirt_color(arr, sp["shoulder_L"][0] - 8, sp["shoulder_L"][1] + 10, radius=12)

    def disc(pt, r):
        return ((X - pt[0]) ** 2 + (Y - pt[1]) ** 2) <= (r ** 2)

    neck = sp["neck"]
    shR, elR, haR = sp["shoulder_R"], sp["elbow_R"], sp["hand_R"]
    shL, elL, haL = sp["shoulder_L"], sp["elbow_L"], sp["hand_L"]
    hiR, knR = sp["hip_R"], sp["knee_R"]
    hiL, knL = sp["hip_L"], sp["knee_L"]
    tail_p = sp["tail_pivot"]
    tx0, tx1 = sp["torso_x"]

    # 1. HEAD MASK
    head_mask = (Y <= sp["neck_cut_y"]) | disc(neck, 22)
    if sp["mullet"]:
        is_dark_hair = (arr[:, :, 0] < 95) & (arr[:, :, 1] < 80) & (arr[:, :, 2] < 65) & alpha
        hair_zone = (Y > sp["neck_cut_y"]) & (Y <= 305) & (X >= 270) & (X <= 450) & (np.abs(X - 360) > 25)
        head_mask = head_mask | (hair_zone & is_dark_hair)

    # 2. ARMS — capsule corridor around shoulder->elbow->hand, strictly outside torso x-bounds except inside shoulder disc!
    arm_r = sp["arm_rad"]
    arm_R_corridor = (seg_dist_sq(X, Y, shR, elR) <= arm_r ** 2) | (seg_dist_sq(X, Y, elR, haR) <= (arm_r * 0.9) ** 2)
    arm_L_corridor = (seg_dist_sq(X, Y, shL, elL) <= arm_r ** 2) | (seg_dist_sq(X, Y, elL, haL) <= (arm_r * 0.9) ** 2)

    # Keep arms strictly outside torso inner edge (tx0 / tx1), plus shoulder disc
    arm_R_zone = arm_R_corridor & (X <= tx0 - 1) & (Y >= sp["neck_cut_y"])
    arm_L_zone = arm_L_corridor & (X >= tx1 + 1) & (Y >= sp["neck_cut_y"])

    elbow_R_distal = half_plane_mask(X, Y, elR, haR, side=1)
    elbow_L_distal = half_plane_mask(X, Y, elL, haL, side=1)

    upperarm_R_mask = (arm_R_zone & (~elbow_R_distal)) | (disc(shR, sp["shoulder_r"]) & (Y >= sp["neck_cut_y"])) | disc(elR, sp["elbow_r"])
    forearm_R_mask  = (arm_R_zone & elbow_R_distal) | disc(elR, sp["elbow_r"])

    upperarm_L_mask = (arm_L_zone & (~elbow_L_distal)) | (disc(shL, sp["shoulder_r"]) & (Y >= sp["neck_cut_y"])) | disc(elL, sp["elbow_r"])
    forearm_L_mask  = (arm_L_zone & elbow_L_distal) | disc(elL, sp["elbow_r"])

    # 3. TAIL MASK — strictly above feet (Y <= tail_max_y) and left of leg outer edge!
    tail_mask = (Y >= sp["hip_cut_y"] - 10) & (Y <= sp["tail_max_y"]) & (X <= sp["tail_cut_x"])
    tail_extra = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(tail_extra)
    tdr.ellipse([tail_p[0] - 18, tail_p[1] - 14, tail_p[0] + 22, tail_p[1] + 24], fill=(*fur_rgb, 255))
    tail_extra_arr = np.array(tail_extra)

    # 4. LEGS (thigh_R, thigh_L, shin_R, shin_L)
    legs_zone = (Y >= sp["hip_cut_y"]) & (~tail_mask)
    leg_R_zone = legs_zone & (X <= sp["crotch_x"] + 6)
    leg_L_zone = legs_zone & (X >= sp["crotch_x"] - 6)

    thigh_R_mask = (leg_R_zone & (Y <= knR[1])) | disc(knR, sp["knee_r"]) | (disc(hiR, 26) & (X <= sp["crotch_x"] + 4))
    shin_R_mask  = (leg_R_zone & (Y >= knR[1])) | disc(knR, sp["knee_r"])

    thigh_L_mask = (leg_L_zone & (Y <= knL[1])) | disc(knL, sp["knee_r"]) | (disc(hiL, 26) & (X >= sp["crotch_x"] - 4))
    shin_L_mask  = (leg_L_zone & (Y >= knL[1])) | disc(knL, sp["knee_r"])

    def make_hip_cap(hip_pt):
        cap = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
        cdr = ImageDraw.Draw(cap)
        r = 28 if name != "yni-green" else 16
        cdr.ellipse([hip_pt[0] - r, hip_pt[1] - r - 10, hip_pt[0] + r, hip_pt[1] + r], fill=(*fur_rgb, 255))
        return np.array(cap)

    thigh_R_extra = make_hip_cap(hiR)
    thigh_L_extra = make_hip_cap(hiL)

    # 5. TORSO MASK — clean central body inside [tx0, tx1] (plus small overlap only where shirt hem flares, NEVER grabbing outer sleeves!)
    # For red's flared lower shirt hem, allow torso down below armpit (Y > shR[1] + 45) to extend slightly wider if needed
    armpit_y = shR[1] + 42
    torso_x_mask = ((X >= tx0) & (X <= tx1)) | ((Y > armpit_y) & (X >= tx0 - 16) & (X <= tx1 + 16))
    torso_mask = (
        (Y >= sp["neck_cut_y"] - 22) &
        (Y <= sp["hip_cut_y"] + 28) &
        torso_x_mask &
        (~tail_mask)
    )
    if sp["mullet"]:
        is_dark_hair = (arr[:, :, 0] < 95) & (arr[:, :, 1] < 80) & (arr[:, :, 2] < 65) & alpha
        hair_zone = (Y <= 305) & (np.abs(X - 360) > 25)
        torso_mask &= ~(hair_zone & is_dark_hair)

    torso_extra = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    ndr = ImageDraw.Draw(torso_extra)
    nr = 22 if name != "yni-green" else 13
    ndr.ellipse([neck[0] - nr, neck[1] - nr - 6, neck[0] + nr, neck[1] + nr + 6], fill=(*fur_rgb, 255))
    # Solid shirt-color shoulder caps behind torso shoulders & upperarm pivots so arm raises NEVER show armpit gaps!
    sr = sp["shoulder_r"]
    ndr.ellipse([shR[0] - sr + 6, shR[1] - sr + 6, shR[0] + sr - 2, shR[1] + sr + 4], fill=(*shirt_R_rgb, 255))
    ndr.ellipse([shL[0] - sr + 2, shL[1] - sr + 6, shL[0] + sr - 6, shL[1] + sr + 4], fill=(*shirt_L_rgb, 255))
    torso_extra_arr = np.array(torso_extra)

    def make_shoulder_cap(sh_pt, col_rgb):
        cap = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
        cdr = ImageDraw.Draw(cap)
        r = sp["shoulder_r"] - 2
        cdr.ellipse([sh_pt[0] - r, sh_pt[1] - r, sh_pt[0] + r, sh_pt[1] + r], fill=(*col_rgb, 255))
        return np.array(cap)

    ua_R_extra = make_shoulder_cap(shR, shirt_R_rgb)
    ua_L_extra = make_shoulder_cap(shL, shirt_L_rgb)

    parts_dir = os.path.join(RIGS, f"{name}-parts-v2")
    os.makedirs(parts_dir, exist_ok=True)

    part_masks = {
        "tail": (tail_mask, tail_extra_arr, sp["tail_pivot"]),
        "torso": (torso_mask, torso_extra_arr, sp["root_pivot"]),
        "thigh_R": (thigh_R_mask, thigh_R_extra, hiR),
        "thigh_L": (thigh_L_mask, thigh_L_extra, hiL),
        "shin_R": (shin_R_mask, None, knR),
        "shin_L": (shin_L_mask, None, knL),
        "upperarm_R": (upperarm_R_mask, ua_R_extra, shR),
        "upperarm_L": (upperarm_L_mask, ua_L_extra, shL),
        "forearm_R": (forearm_R_mask, None, elR),
        "forearm_L": (forearm_L_mask, None, elL),
        "head": (head_mask, None, neck),
    }

    manifest_parts = {}
    head_bbox = None
    for idx, pname in enumerate(Z_ORDER):
        mask, extra, piv = part_masks[pname]
        crop, bbox, px = cut_part(arr, mask, extra)
        out_path = os.path.join(parts_dir, f"{pname}.png")
        Image.fromarray(crop, "RGBA").save(out_path)
        if pname == "head":
            head_bbox = bbox
        manifest_parts[pname] = {
            "file": f"{name}-parts-v2/{pname}.png",
            "bbox_master": bbox,
            "pivot_master": [int(piv[0]), int(piv[1])],
            "pivot_part": [int(piv[0] - bbox[0]), int(piv[1] - bbox[1])],
            "parent": PARENTS[pname],
            "rest_rotation_deg": 0,
            "z": idx,
            "pixels": px,
        }

    # Build open-mouth singing head variant with EXACT same bbox_master as head
    sing_full = paint_sing_mouth(arr, sp["mouth"], fur_rgb)
    sing_out = np.zeros_like(sing_full)
    m = head_mask & (sing_full[:, :, 3] > 0)
    sing_out[m] = sing_full[m]
    hx0, hy0, hx1, hy1 = head_bbox
    sing_crop = sing_out[hy0:hy1, hx0:hx1]
    Image.fromarray(sing_crop, "RGBA").save(os.path.join(parts_dir, "head_sing.png"))

    manifest = {
        "character": sp["character"],
        "format": "layered PNG parts + JSON rig (v2, clean cutout)",
        "source_art": "Built from yni-mongooses.jpg + Love Note closeups (LN-02..LN-05) via clean A-pose sheets",
        "master_canvas": [720, 720],
        "root_pivot_master": sp["root_pivot"],
        "layer_manifest": {
            "rest_z_order_back_to_front": Z_ORDER,
            "pose_overrides": {},
        },
        "variants": {
            "head_sing": {
                "file": f"{name}-parts-v2/head_sing.png",
                "replaces_or_overlays": "head",
                "parent": "head",
                "bbox_master": head_bbox,
                "usage": "Attach as a layer_states prop with parent='head', after='head', and the same bbox_master for open-mouth singing.",
            }
        },
        "notes": [
            f"Newly built 2D cutout rig for {name} from group and closeup references.",
            "Joints include circular overlap caps around shoulders, elbows, knees, neck, hips, and tail base.",
            "Forearm parts include hands (forearm+hand); shin parts include feet (shin+foot).",
            "Angle convention: degrees, positive = counter-clockwise on screen (Godot rig.gd / PIL convention).",
        ],
        "parts": manifest_parts,
    }

    with open(os.path.join(RIGS, f"{name}.rig.v2.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"Built {name}: {len(manifest_parts)} parts + head_sing.png")

for cname, sp in SPECS.items():
    build_character(cname, sp)
