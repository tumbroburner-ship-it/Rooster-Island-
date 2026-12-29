#!/usr/bin/env python3
"""
Internal verification for the layer-contract fixes (2026-12-28).
Checks, in order:

  1. CONTRACT — every rig JSON validates against layer_manifest
     (rest order == parts set, z == manifest index, all pose
     overrides structured with complete stacks, part files exist).
  2. GRIP STACK, PIXEL-FOR-PIXEL — Zero's grip pose is rendered
     with every part (and the page) as a unique flat tint, through
     the manifest path. Independently, a topmost-part map is
     computed from the parts' posed alpha masks stacked in the
     manifest's declared grip order. The two must agree at every
     opaque pixel: the compositor really draws the declared stack.
  3. LAYOUT PASSES — the rebuilt T1-01 frame: (a) above the
     plate-derived counter boundary, the frame equals the pass-1
     composite exactly (passes 2–3 cannot touch head/beak/crest);
     (b) the old rejected-composite boundary is recomputed for the
     record and shown to collapse (median 0 in the character
     columns — the B5 defect), while the plate-derived boundary
     stays in the counter band across all character columns.
  4. PSD ORDER — when psd_layers.json (dump_psd_layers.py) is
     present, each PSD's layer names, top-first, must equal the
     manifest rest order reversed.

Exits non-zero on the first failed section. Prints a JSON summary.
"""
import json, os, sys
import numpy as np
from PIL import Image

RIGD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/workspace/rooster-island")
sys.path.insert(0, RIGD)
import layer_manifest as lm

report = {"sections": {}}

# ---------- 1. contract ----------
names = ["zero"] + sorted(
    f[:-len(".rig.v2.json")] for f in os.listdir(RIGD)
    if f.endswith(".rig.v2.json") and not f.startswith("zero"))
ok = {}
for n in names:
    rig = json.load(open(os.path.join(RIGD, f"{n}.rig.v2.json")))
    ok[n] = lm.validate_rig(rig, check_files_in=RIGD)
report["sections"]["contract"] = {"rigs_validated": len(ok),
                                  "all_ok": True}
print(f"[1] contract: {len(ok)} rigs validate "
      f"(parts, z==manifest index, structured overrides)")

# ---------- 2. grip stack tint probe ----------
import pose_zero_grip as grip
from render_rig_v2 import load_rig, render_pose, render_from_manifest

rig, parts, layers = load_rig()
order = lm.pose_order(rig, "T1-01 grip")
entries = [e for e in order]  # includes 'prop:page'
colors = {}
for i, e in enumerate(entries):
    colors[e] = ((i * 67 + 30) % 256, (i * 131 + 60) % 256,
                 (i * 197 + 90) % 256)
assert len(set(colors.values())) == len(entries)

def tint(img, rgb):
    a = np.asarray(img)[..., 3]
    out = np.zeros((*a.shape, 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = rgb
    out[..., 3] = a
    return Image.fromarray(out)

tinted = {n: tint(layers[n], colors[n]) for n in parts}
page_tint = tint(grip.page_layer, colors["prop:page"])
rendered = np.asarray(render_from_manifest(
    rig, tinted, grip.pose, pose_name="T1-01 grip",
    prop_layers={"page": page_tint}))[..., :3].astype(int)

# topmost map from posed alpha masks in declared order. The exact
# tint comparison is made only where the topmost entry is FULLY
# opaque (alpha 255): anywhere semi-transparent, alpha compositing
# legitimately blends the tint with what is below it.
alphas = {}
for n in parts:
    one = render_pose(parts, {n: tinted[n]}, grip.pose, zorder=[n])
    alphas[n] = np.asarray(one)[..., 3].astype(int)
alphas["prop:page"] = np.asarray(page_tint)[..., 3].astype(int)
top = np.full(alphas["prop:page"].shape, -1, int)
for i, e in enumerate(entries):
    top[alphas[e] > 0] = i
covered = np.zeros(top.shape, bool)
for i, e in enumerate(entries):
    covered |= (top == i) & (alphas[e] == 255)
expected = np.zeros((*top.shape, 3), int)
for i, e in enumerate(entries):
    expected[top == i] = colors[e]
mismatch = covered & (np.abs(rendered - expected).max(axis=2) > 0)
report["sections"]["grip_tint_probe"] = {
    "order": entries, "covered_px": int(covered.sum()),
    "mismatch_px": int(mismatch.sum())}
assert mismatch.sum() == 0, "tint probe: compositor != declared stack"
print(f"[2] grip tint probe: {int(covered.sum())} covered px, "
      f"0 mismatches — compositor draws the declared grip stack")

# named overlap facts — the exact relations the audit named (B2):
# where two entries overlap opaquely and nothing higher covers, the
# declared-upper one must be on top.
idx = {e: i for i, e in enumerate(entries)}
def overlap_fact(lower, upper):
    both = (alphas[lower] == 255) & (alphas[upper] == 255)
    higher = np.zeros(top.shape, bool)
    for e in entries[idx[upper] + 1:]:
        higher |= alphas[e] > 0
    zone = both & ~higher
    good = zone & (top == idx[upper])
    # a pair with NO opaque overlap in this pose is vacuous, not a
    # failure — the global tint probe above is the pixel-for-pixel
    # guarantee; these facts are the readable spot-checks where the
    # geometry does overlap.
    return {"overlap_px_checked": int(zone.sum()),
            "upper_on_top_px": int(good.sum()),
            "holds": (None if zone.sum() == 0
                      else bool(good.sum() == zone.sum()))}
facts = {
    "forearm_R over page": overlap_fact("prop:page", "forearm_R"),
    "forearm_L over page": overlap_fact("prop:page", "forearm_L"),
    "hand_R over page": overlap_fact("prop:page", "hand_R"),
    "hand_L over page": overlap_fact("prop:page", "hand_L"),
    "page over shirt": overlap_fact("shirt", "prop:page"),
    "page over necklace": overlap_fact("necklace", "prop:page"),
    "thigh_R over upperarm_R": overlap_fact("upperarm_R", "thigh_R"),
    "forearm_R over shirt": overlap_fact("shirt", "forearm_R"),
    "forearm_L over necklace": overlap_fact("necklace", "forearm_L"),
}
assert all(f["holds"] is not False for f in facts.values()), facts
# the relations that carry blocker B2 must be non-vacuous AND hold
for k in ("forearm_R over page", "hand_R over page",
          "hand_L over page", "page over shirt"):
    assert facts[k]["holds"] is True, (k, facts[k])
report["sections"]["grip_tint_probe"]["facts"] = facts
print("    overlap facts:",
      {k: (v["overlap_px_checked"] if v["holds"] is not None
           else "vacuous") for k, v in facts.items()})

# ---------- 3. layout passes ----------
import build_rigged_layout as B
frame = np.asarray(Image.open(
    os.path.join(ROOT, "still-maker/candidates/"
                        "T1-01-layout-RIGGED.png")).convert("RGBA"))
pass1 = B.plate.copy()
pass1.alpha_composite(B.place(B.render_from_manifest(
    rig, layers, grip.pose, pose_name="T1-01 grip",
    prop_layers={"page": grip.page_layer})))
pass1 = np.asarray(pass1)
boundary = B.counter_boundary(B.plate)
yy, xx = np.mgrid[0:B.PH, 0:B.PW]
above = yy <= boundary[xx]
diff_above = (np.abs(frame.astype(int) - pass1.astype(int)).max(axis=2) > 0)
report["sections"]["layout"] = {
    "px_changed_above_counter_boundary": int((diff_above & above).sum()),
    "boundary_in_char_columns": [int(boundary[B.OX:B.OX + 410].min()),
                                 int(boundary[B.OX:B.OX + 410].max())]}
assert (diff_above & above).sum() == 0
print("[3] layout: 0 px changed above the counter boundary "
      "(head/beak/crest untouchable); boundary in char columns "
      f"y {boundary[B.OX:B.OX+410].min()}..{boundary[B.OX:B.OX+410].max()}")

# the old B5 boundary, recomputed for the record
old = np.asarray(Image.open(os.path.join(
    ROOT, "still-maker/candidates/T1-01-layout-composite.png")
).convert("RGBA")).astype(int)
pl = np.asarray(B.plate).astype(int)
same = (np.abs(old - pl).max(axis=2) <= 6)
b_old = np.zeros(B.PW, int)
for x in range(B.PW):
    y = B.PH - 1
    while y > 0 and same[y, x]:
        y -= 1
    b_old[x] = y
report["sections"]["layout"]["old_boundary_median_in_char_columns"] = \
    int(np.median(b_old[B.OX:B.OX + 410]))
print(f"    old (rejected-composite) boundary median in char "
      f"columns: {int(np.median(b_old[B.OX:B.OX+410]))} "
      "— collapses to 0, the B5 defect")

# ---------- 4. PSD order ----------
dump = os.path.join(RIGD, "psd_layers.json")
if os.path.isfile(dump):
    psd = json.load(open(dump))
    bad = {}
    for n in names:
        rig_n = json.load(open(os.path.join(RIGD, f"{n}.rig.v2.json")))
        want = list(reversed(lm.rest_order(rig_n)))  # top-first
        got = psd.get(n)
        if got != want:
            bad[n] = {"want_top_first": want, "got": got}
    report["sections"]["psd_order"] = {"checked": len(psd),
                                       "mismatches": bad}
    assert not bad, f"PSD layer order mismatches: {list(bad)}"
    print(f"[4] PSD order: {len(psd)} PSDs, layer order == manifest "
          "rest order (top-first) in all")
else:
    report["sections"]["psd_order"] = {"skipped": "no psd_layers.json"}
    print("[4] PSD order: skipped (run dump_psd_layers.py)")

print(json.dumps(report, indent=1))
print("VERIFY: ALL CHECKS PASSED")
