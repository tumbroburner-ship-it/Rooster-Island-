from pathlib import Path
import json, os

RIGS = str(Path(__file__).resolve().parents[3] / "rigs")
WORK = str(Path(__file__).resolve().parent)
CHARS = ["yni-blue", "yni-green", "yni-red", "yni-yellow"]

# Base starter poses (angle convention: degrees, + = CCW, - = CW)
BASE_POSES = {
    "rest": {
        "upperarm_R": 24, "forearm_R": 10,
        "upperarm_L": -24, "forearm_L": -10,
        "torso": 0, "head": 0, "tail": 0,
        "thigh_R": 0, "shin_R": 0, "thigh_L": 0, "shin_L": 0,
    },
    "arms_wide": {
        "upperarm_R": -52, "forearm_R": -14,
        "upperarm_L": 52, "forearm_L": 14,
        "torso": 0, "head": 4, "tail": 14,
        "thigh_R": 6, "shin_R": -6, "thigh_L": -6, "shin_L": 6,
        "__dy": -8,
    },
    "sway_left": {
        "torso": 7, "head": -5, "tail": -16,
        "upperarm_R": 16, "forearm_R": 26,
        "upperarm_L": -10, "forearm_L": -18,
        "thigh_R": 12, "shin_R": -14, "thigh_L": 6, "shin_L": -8,
        "__dx": -14, "__dy": 6,
    },
    "sway_right": {
        "torso": -7, "head": 5, "tail": 16,
        "upperarm_R": 10, "forearm_R": 18,
        "upperarm_L": -16, "forearm_L": -26,
        "thigh_R": -6, "shin_R": 8, "thigh_L": -12, "shin_L": 14,
        "__dx": 14, "__dy": 6,
    },
    "sing": {
        "torso": -4, "head": 7, "tail": 10,
        "upperarm_R": -14, "forearm_R": -48,
        "upperarm_L": -18, "forearm_L": 24,
        "thigh_R": 5, "shin_R": -8, "thigh_L": -5, "shin_L": 8,
        "__dy": -4,
    },
    "wave": {
        "torso": 4, "head": -6, "tail": -14,
        "upperarm_R": 26, "forearm_R": 10,
        "upperarm_L": 66, "forearm_L": 36,
        "thigh_R": 4, "shin_R": -4, "thigh_L": -4, "shin_L": 4,
    },
}

# Slight per-character flavor tweaks for the starter pose library
TWEAKS = {
    "yni-blue":   {"sing": {"head": 6, "upperarm_R": -18, "forearm_R": -52}},
    "yni-green":  {"sing": {"head": 5, "torso": -3}, "arms_wide": {"upperarm_R": -46, "upperarm_L": 46}},
    "yni-red":    {"sway_left": {"torso": 6, "__dx": -12}, "sway_right": {"torso": -6, "__dx": 12}},
    "yni-yellow": {"wave": {"head": -4, "upperarm_L": 56, "forearm_L": 28}},
}

starter_lib = {
    "format": "yni-starter-poses-v1",
    "angle_convention": "degrees, positive = counter-clockwise on screen (Godot rig.gd / PIL convention)",
    "sing_layer_note": "To display open-mouth singing, set key 'layers': 'sing' and define layer_states.sing with head_sing.png as a prop parented to 'head' after 'head' using the head's bbox_master.",
    "rigs": {},
}

for cname in CHARS:
    rig_path = os.path.join(RIGS, f"{cname}.rig.v2.json")
    rig = json.load(open(rig_path))
    head_bbox = rig["parts"]["head"]["bbox_master"]
    z_order = rig["layer_manifest"]["rest_z_order_back_to_front"]

    poses = {}
    for pname, pvals in BASE_POSES.items():
        merged = dict(pvals)
        if pname in TWEAKS.get(cname, {}):
            merged.update(TWEAKS[cname][pname])
        poses[pname] = merged
    starter_lib["rigs"][cname] = {
        "poses": poses,
        "sing_layer_state": {
            "order": z_order + ["head_sing"],
            "props": [
                {
                    "name": "head_sing",
                    "after": "head",
                    "parent": "head",
                    "file": f"{cname}-parts-v2/head_sing.png",
                    "bbox_master": head_bbox,
                }
            ],
        },
    }

    # Build 6.0s Godot animation JSON for this character
    # Wave sub-key for friendly hand wave
    wave_a = dict(poses["wave"])
    wave_b = dict(poses["wave"])
    wave_b["forearm_L"] = wave_a["forearm_L"] - 26
    wave_b["head"] = wave_a["head"] + 4

    anim = {
        "rig": cname,
        "fps": 24,
        "size": [720, 720],
        "follow_through": {"lag": 0.05, "parts": ["tail"]},
        "layer_states": {
            "rest": {
                "order": z_order,
            },
            "sing": {
                "order": z_order + ["head_sing"],
                "props": [
                    {
                        "name": "head_sing",
                        "after": "head",
                        "parent": "head",
                        "file": f"{cname}-parts-v2/head_sing.png",
                        "bbox_master": head_bbox,
                    }
                ],
            }
        },
        "keys": [
            {"t": 0.0, "name": "rest",       "pose": poses["rest"]},
            {"t": 0.9, "name": "sway_left",  "pose": poses["sway_left"]},
            {"t": 1.8, "name": "sway_right", "pose": poses["sway_right"]},
            {"t": 2.6, "name": "sing",       "pose": poses["sing"], "layers": "sing"},
            {"t": 3.5, "name": "arms_wide",  "pose": poses["arms_wide"], "layers": "sing"},
            {"t": 4.3, "name": "wave_a",     "pose": wave_a, "layers": "rest"},
            {"t": 4.7, "name": "wave_b",     "pose": wave_b},
            {"t": 5.1, "name": "wave_a2",    "pose": wave_a},
            {"t": 6.0, "name": "rest_end",   "pose": poses["rest"]},
        ],
    }
    with open(os.path.join(WORK, f"anim_{cname}.json"), "w") as f:
        json.dump(anim, f, indent=1)

with open(os.path.join(RIGS, "yni-starter-poses.json"), "w") as f:
    json.dump(starter_lib, f, indent=1)

print("Wrote yni-starter-poses.json and 4 anim JSONs")
