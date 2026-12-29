#!/usr/bin/env python3
"""
Apply the LAYER CONTRACT (specs.py, audit fixes 2026-12-28) to the
built rig JSONs — WITHOUT rebuilding part pixels:

  * layer_manifest.rest_z_order_back_to_front := specs.REST_ORDERS
    (accessories below head, wind props at the front);
  * every part's z renumbered to its index in that order (z is an
    index OF the manifest);
  * layer_manifest.pose_overrides := the structured stacks from
    specs (no prose);
  * instrument parts re-parented to the hand(s) their spec notes
    name, with follows/grip_hands recorded (audit B9);
  * torso accessories flagged below_head + an overlap_rules entry
    in the manifest (audit B10);
  * gstbone: registers prop_slide (split by
    split_gstbone_slide.py) and the re-cropped prop body.

Zero is NOT migrated here — he is rebuilt by build_zero_rig_v2.py,
which now emits specs.ZERO_LAYER_MANIFEST itself (audit B6).
"""
import json, os, sys
import numpy as np
from PIL import Image

RIGD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RIGD)
import specs
import layer_manifest as lm

NOTE = ("Layer contract re-emitted 2026-12-28 (Claude audit fixes): "
        "the manifest is the contract — see specs.py LAYER CONTRACT "
        "and AUDIT-FIXES-2026-12-28.md.")


def part_pixels(path):
    a = np.asarray(Image.open(path))
    return int((a[..., 3] > 0).sum())


def migrate(name):
    spec = specs.SPECS[name]
    path = os.path.join(RIGD, f"{name}.rig.v2.json")
    rig = json.load(open(path))
    parts = rig["parts"]

    if name == "gstbone":
        rec = json.load(open(os.path.join(
            RIGD, "gstbone-parts-v2", "slide-split.json")))
        pb = rec["prop_bbox"]
        parts["prop"]["bbox_master"] = pb
        parts["prop"]["pixels"] = part_pixels(
            os.path.join(RIGD, "gstbone-parts-v2", "prop.png"))
        sb = rec["prop_slide_bbox"]
        parts["prop_slide"] = {
            "file": "gstbone-parts-v2/prop_slide.png",
            "bbox_master": sb,
            "pivot_master": list(specs._chain_pivot(spec, "hand_L")),
            "pivot_part": [specs._chain_pivot(spec, "hand_L")[0] - sb[0],
                           specs._chain_pivot(spec, "hand_L")[1] - sb[1]],
            "parent": "hand_L", "rest_rotation_deg": 0, "z": -1,
            "pixels": part_pixels(os.path.join(
                RIGD, "gstbone-parts-v2", "prop_slide.png")),
        }

    # instrument parenting (B9)
    for pname, info in specs.PROP_PARENTING.get(name, {}).items():
        p = parts[pname]
        p["parent"] = info["parent"]
        if info["parent"] in spec["tree"] or info["parent"] == "torso":
            piv = specs._chain_pivot(spec, info["parent"]) \
                if info["parent"] != "torso" else spec["root"]
            p["pivot_master"] = list(piv)
            p["pivot_part"] = [piv[0] - p["bbox_master"][0],
                               piv[1] - p["bbox_master"][1]]
        p["role"] = info.get("role", "instrument")
        p["follows"] = info["follows"]
        p["grip_hands"] = info["grip_hands"]

    # accessory flags (B10)
    accs = specs.ACCESSORY_BELOW_HEAD.get(name, [])
    for acc in accs:
        parts[acc]["below_head"] = True

    # the contract itself
    order = list(specs.REST_ORDERS[name])
    assert set(order) == set(parts), (name, set(order) ^ set(parts))
    for i, n in enumerate(order):
        parts[n]["z"] = i
    man = {"rest_z_order_back_to_front": order,
           "pose_overrides": spec["pose_overrides"]}
    if accs:
        man["overlap_rules"] = [{
            "rule": "torso_accessory_below_head",
            "parts": accs,
            "detail": "torso-parented accessories stack below the "
                      "head in every declared stack, so they can "
                      "never paint over chin or face (audit B10)"}]
    if name in specs.PROP_PARENTING:
        man["prop_parenting"] = specs.PROP_PARENTING[name]
    rig["layer_manifest"] = man
    if NOTE not in rig.get("notes", []):
        rig.setdefault("notes", []).append(NOTE)
    lm.validate_rig(rig, check_files_in=RIGD)
    with open(path, "w") as f:
        json.dump(rig, f, indent=1)
    print(f"{name}: migrated ({len(parts)} parts, "
          f"{len(man['pose_overrides'])} pose stacks)")


if __name__ == "__main__":
    for n in specs.SPECS:
        migrate(n)
    print("all rigs migrated + validated")
