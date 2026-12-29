#!/usr/bin/env python3
"""
Ep2 regression: diff the keyframe engine's output (ep02-keyframe-script.json,
built from ep02-beats.json) against the hand-built fullset command list
(ep02-fullset-commands.json) it generalizes.

Compares: header fields, block count and order, per-block durations, and
every SHARED block field (deep equality). Fields the keyframe script adds
(visual_mode, pose_track, pose_fallback, gap_renderable_by_rig) are
excluded from the equality check and reported separately as the pose
track's contribution.

  python3 validate_ep02.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADDITIVE = {"visual_mode", "pose_track", "pose_fallback", "gap_renderable_by_rig"}


def strip(block):
    return {k: v for k, v in block.items() if k not in ADDITIVE}


def main():
    eng = json.loads((HERE / "ep02-keyframe-script.json").read_text())
    ref = json.loads((HERE.parent / "ep02-fullset-commands.json").read_text())

    print("== HEADER ==")
    for key in ["episode", "run", "script", "output", "font", "font_color",
                "outline_color", "slate_bg", "timing_model", "gap_summary"]:
        same = eng.get(key) == ref.get(key)
        print(f"  {'OK ' if same else 'DIFF'} {key}")
        if not same:
            print(f"    engine: {eng.get(key)}\n    ref:    {ref.get(key)}")
    for key in ["file", "pick", "loop", "target_mean_db", "cue_notes"]:
        same = eng["music"].get(key) == ref["music"].get(key)
        print(f"  {'OK ' if same else 'DIFF'} music.{key}")

    eb, rb = eng["blocks"], ref["blocks"]
    print(f"\n== BLOCKS ==\n  engine {len(eb)} | reference {len(rb)}")
    order_e = [(b["type"], b.get("scene"), b.get("beat")) for b in eb]
    order_r = [(b["type"], b.get("scene"), b.get("beat")) for b in rb]
    print(f"  order identical: {order_e == order_r}")
    dur_e = [b["duration"] for b in eb]
    dur_r = [b["duration"] for b in rb]
    print(f"  durations identical: {dur_e == dur_r} "
          f"(engine total {sum(dur_e):.1f}s | ref total {sum(dur_r):.1f}s)")

    diffs = 0
    for i, (a, b) in enumerate(zip(eb, rb)):
        sa, sb = strip(a), b
        if sa != sb:
            diffs += 1
            print(f"  DIFF block {i} ({a['type']} sc{a.get('scene')} "
                  f"beat {a.get('beat')}):")
            for k in sorted(set(sa) | set(sb)):
                if sa.get(k) != sb.get(k):
                    print(f"    {k}:\n      engine: {sa.get(k)}\n      ref:    {sb.get(k)}")
    print(f"  shared-field diffs: {diffs}")

    print("\n== POSE TRACK ADDITIONS ==")
    n = 0
    for b in eb:
        for p in b.get("pose_track", []):
            n += 1
            poses = [k["pose"] for k in p["keys"]
                     if k["pose"] not in ("neutral",)]
            print(f"  sc{b['scene']} beat {b['beat']} [{b['type']}]: "
                  f"{p['character']} -> {poses[0] if poses else '?'} "
                  f"(matched '{p['matched']}' in {p['source_field']})")
    print(f"  pose entries: {n} across "
          f"{sum(1 for b in eb if b.get('pose_track'))} blocks; "
          f"gap blocks renderable by rig: "
          f"{sum(1 for b in eb if b.get('gap_renderable_by_rig'))}")

    ok = (order_e == order_r and dur_e == dur_r and diffs == 0)
    print(f"\nREGRESSION: {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
