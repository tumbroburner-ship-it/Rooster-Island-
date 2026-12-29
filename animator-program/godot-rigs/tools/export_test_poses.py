#!/usr/bin/env python3
"""Export the test poses in specs.py to rig-animator animation JSON.

  python3 tools/export_test_poses.py SPECS.py OUT_DIR [--rig NAME] [--hold 0.6]

For each rig in specs.SPECS, writes OUT_DIR/<rig>.test-poses.json: rest,
then each test pose held, returning to rest between poses. Angles are
copied unchanged (positive = counter-clockwise as viewed, the renderers'
PIL convention). Pose names that the rig manifest lists in
layer_manifest.pose_overrides are written as key "name"s; if that override
is prose, the animator refuses to render until a machine-readable
layer_states entry with that name is added.
"""
import argparse, importlib.util, json, os, sys


def load_specs(path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec = importlib.util.spec_from_file_location("specs", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SPECS


def build(name, poses, hold, move):
    keys = [{"t": 0.0, "pose": {}}]
    t = 0.0
    for pname, pose in poses.items():
        t += move
        keys.append({"t": round(t, 3), "name": pname, "pose": dict(pose)})
        t += hold
        keys.append({"t": round(t, 3), "name": pname, "pose": dict(pose)})
        t += move
        keys.append({"t": round(t, 3), "pose": {}})
    return {"rig": name, "fps": 24, "keys": keys, "duration": round(t + hold, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs")
    ap.add_argument("out_dir")
    ap.add_argument("--rig")
    ap.add_argument("--hold", type=float, default=0.6)
    ap.add_argument("--move", type=float, default=0.6)
    a = ap.parse_args()
    specs = load_specs(a.specs)
    os.makedirs(a.out_dir, exist_ok=True)
    n = 0
    for name, s in specs.items():
        if a.rig and name != a.rig:
            continue
        poses = s.get("test_poses", {})
        out = os.path.join(a.out_dir, f"{name}.test-poses.json")
        with open(out, "w") as f:
            json.dump(build(name, poses, a.hold, a.move), f, indent=1)
        n += 1
    print(f"wrote {n} animation files to {a.out_dir}")


if __name__ == "__main__":
    main()
