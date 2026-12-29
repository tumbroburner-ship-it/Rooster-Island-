#!/usr/bin/env python3
"""Seed the pose/action library from the Godot test-pose exports.

Each test pose becomes a named action: ease into the authored pose and
hold it. `rest` is the empty pose. Harmony's uncross poses declare
layer_states as "same as rest", matching the manifest prose. Zero has
no specs.py test-pose export; his library is rest plus the authored
grip from examples/demo_zero.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))

from ri_pipeline.paths import GODOT_RIGS, POSES_DIR  # noqa: E402
from ri_pipeline.yamlio import dump_yaml  # noqa: E402


def keys_for_pose(name: str, pose: dict) -> list:
    if name == "rest" or not pose:
        return [{"t": 0.0, "pose": {}}]
    return [
        {"t": 0.0, "pose": {}, "ease": "smooth"},
        {"t": 0.4, "name": name, "pose": dict(pose), "ease": "hold"},
    ]


def poses_from_test_file(path: Path) -> dict:
    data = json.loads(path.read_text())
    poses = {}
    for key in data.get("keys", []):
        name = key.get("name")
        if name:
            poses[name] = dict(key.get("pose") or {})
    return poses


def seed() -> None:
    POSES_DIR.mkdir(parents=True, exist_ok=True)
    test_dir = GODOT_RIGS / "examples" / "test-poses"
    written = []
    for path in sorted(test_dir.glob("*.test-poses.json")):
        rig = path.name.replace(".test-poses.json", "")
        poses = poses_from_test_file(path)
        actions = {"rest": {"keys": keys_for_pose("rest", {})}}
        for name, pose in poses.items():
            actions[name] = {"keys": keys_for_pose(name, pose)}
        doc = {
            "rig": rig,
            "source": f"godot-rigs/examples/test-poses/{path.name}",
            "actions": actions,
        }
        if rig == "harmony":
            # Manifest prose: uncross keeps the rest stack. Empty object =
            # "same as rest", which the animator requires before it will
            # play a key named uncross_R / uncross_L.
            doc["layer_states"] = {"uncross_R": {}, "uncross_L": {}}
        dump_yaml(
            POSES_DIR / f"{rig}.yaml",
            doc,
            header=(
                f"Action library for rig '{rig}'. Edit poses here; the compiler\n"
                "only plays actions listed in this file. Seeded from the rig test poses."
            ),
        )
        written.append(rig)

    # Zero: no test-pose export. Seed rest + the authored grip demo.
    demo = json.loads((GODOT_RIGS / "examples" / "demo_zero.json").read_text())
    grip_pose = {}
    for key in demo.get("keys", []):
        if key.get("name") == "grip":
            grip_pose = dict(key.get("pose") or {})
            break
    zero = {
        "rig": "zero",
        "source": "godot-rigs/examples/demo_zero.json (Zero has no specs.py test-pose export)",
        "layer_states": demo.get("layer_states") or {},
        "actions": {
            "rest": {"keys": keys_for_pose("rest", {})},
            "grip": {
                "layers": "grip",
                "keys": [
                    {"t": 0.0, "pose": {}, "ease": "smooth"},
                    {
                        "t": 0.4,
                        "name": "grip",
                        "layers": "grip",
                        "pose": grip_pose,
                        "ease": "hold",
                    },
                ],
            },
        },
    }
    dump_yaml(
        POSES_DIR / "zero.yaml",
        zero,
        header=(
            "Action library for rig 'zero'. Seeded from the authored grip demo.\n"
            "Add more poses here when they are authored; the compiler will not invent them."
        ),
    )
    written.append("zero")
    print(f"wrote {len(written)} libraries to {POSES_DIR}")


if __name__ == "__main__":
    seed()
