#!/usr/bin/env python3
"""
Generalized clean-cutout rig builder (the CUTOUT-PROGRAM method,
rolled across the roster). Spec-driven: each character in specs.py
declares coarse claim polygons, limb chains (joint pivots on the
anatomy), accessory color claims, exclusions (props/instruments that
are NOT body parts), and test poses. The builder does:

  claims -> 100% partition (leftover to nearest part)
  chains -> axis re-cut + ball overlap at every joint (duplicated px)
  head   -> edge skirt over the neck (shallow-joint overlap)
  torso  -> hidden-area completion under moving chains and under
            excluded prop footprints (nearest-fill + re-inked contour)
  gates  -> G1 partition/rest-recomposite measured and stored
  render -> rest + spec test poses (the G2/G5 visual gate sheets)

Outputs per character: rigs/<name>-parts-v2/*.png,
rigs/<name>.rig.v2.json (with layer_manifest), rigs/qc/<name>.png.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import layer_manifest as lm

RIGD = os.path.dirname(os.path.abspath(__file__))
NORM = os.path.join(RIGD, "norm")  # durable: rigs/norm (normalize.py)
W = H = 720
INK = (38, 30, 22)

def poly_mask(pts):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m) > 0

def disc(cx, cy, r):
    yy, xx = np.mgrid[0:H, 0:W]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    t = np.clip((wx * vx + wy * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
    return np.hypot(wx - t * vx, wy - t * vy)

yy, xx = np.mgrid[0:H, 0:W]

# ---------------- renderer (chain method, verified on Zero) ----------------
def chain_of(parts, name):
    out, cur = [], name
    while cur != "root":
        out.append(cur)
        cur = parts[cur]["parent"]
    return out

def render(parts, layers, pose=None, zorder=None):
    pose = pose or {}
    if zorder is None:
        zorder = [n for n, _ in sorted(parts.items(), key=lambda kv: kv[1]["z"])]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name in zorder:
        lay = layers[name]
        for anc in chain_of(parts, name):
            ang = pose.get(anc, 0.0)
            if ang:
                lay = lay.rotate(ang, resample=Image.BILINEAR,
                                 center=tuple(parts[anc]["pivot_master"]))
        canvas.alpha_composite(lay)
    dy = int(pose.get("__dy", 0))
    if dy:
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(canvas, (0, dy))
        return out
    return canvas

def load_layers(rigdir_parts, parts):
    layers = {}
    for name, p in parts.items():
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(Image.open(os.path.join(RIGD, p["file"])),
                            (p["bbox_master"][0], p["bbox_master"][1]))
        layers[name] = lay
    return layers

# ---------------- builder ----------------
def build(spec):
    name = spec["name"]
    sprite = Image.open(os.path.join(NORM, spec["sprite"])).convert("RGBA")
    arr = np.asarray(sprite).astype(np.int32)
    # un-blend edge pixels from the card's own background color: the
    # extraction alpha is synthetic, so edge RGBs are character color
    # pre-blended with the card bg; recovering the character color
    # keeps rest composites exact on the card bg and stops light
    # fringe shards appearing when a part rotates onto the body
    _al = arr[..., 3].astype(np.float32) / 255.0
    _faint = (arr[..., 3] > 0) & (arr[..., 3] < 40)
    if _faint.sum() > 50:
        _bgc = np.median(arr[_faint][:, :3], axis=0)
        _edge = (arr[..., 3] > 0) & (arr[..., 3] < 250)
        _a3 = np.clip(_al, 0.25, 1.0)[..., None]
        _rec = (arr[..., :3].astype(np.float32) - (1.0 - _a3) * _bgc) / _a3
        arr[..., :3] = np.where(_edge[..., None], np.clip(_rec, 0, 255), arr[..., :3])
    solid = arr[..., 3] > 40
    solid0 = solid.copy()
    # exclusions: props/instruments are not body parts
    for poly in spec.get("exclude", []):
        solid &= ~poly_mask(poly)
    R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = (R + G + B) / 3.0
    preds = {
        "red": (R > 110) & (R - G > 40) & (R - B > 30),
        "blue": (B > 90) & (B - R > 25) & (G > 60),
        "green": (G > 80) & (G - R > 18) & (G - B > 5),
        "dark": lum < 95,
        "black": lum < 70,
        "white": (lum > 205) & (np.abs(R - B) < 30),
        "cream": (R > 200) & (G > 175) & (B > 130) & (R - B > 30),
        "yellow": (R > 170) & (G > 140) & (B < 130),
        "gold": (R > 165) & (G > 120) & (G < 185) & (B < 110) & (R - B > 80),
        "orange": (R > 175) & (G > 85) & (G < 165) & (B < 110),
        "purple": (R > 90) & (B > 110) & (R - G > 25) & (B - G > 20),
        "brown": (R > 80) & (R < 170) & (G > 45) & (G < 115) & (B < 85) & (R - B > 25),
        "teal": (G > 95) & (B > 95) & (R < 110) & (np.abs(G - B) < 45),
        "pink": (R > 180) & (G > 90) & (G < 160) & (B > 110) & (R - B > 40),
        "magenta": (R > 150) & (G < 115) & (B > 55) & (R - G > 60),
        "grey": (np.abs(R - G) < 22) & (np.abs(G - B) < 22) & (lum > 90) & (lum < 190),
        "cream_loose": (lum > 172) & ((R - B) < 48) & ((R - G) < 38),
    }
    claimed = np.zeros((W, H), bool)
    masks = {}
    def claim(pname, mask):
        nonlocal claimed
        m = mask & solid & ~claimed
        masks[pname] = m
        claimed |= m
    def _prio(c):
        n = c[0]
        if len(c) > 3 and c[3] == "first":
            return (0, 5)
        if len(c) > 2 and c[2]:
            return (0, 0)
        if n.startswith(("upperarm", "forearm", "hand", "thigh", "shin", "fin")):
            return (1, 0)
        if n == "tail":
            return (1, 1)
        if n in ("head", "beak_upper", "beak_lower"):
            return (2, 0)
        if n == "torso":
            return (3, 0)
        return (4, 0)
    for c in sorted(spec["claims"], key=_prio):
        pname, poly = c[0], c[1]
        pred = c[2] if len(c) > 2 else None
        m = poly_mask(poly)
        if pred:
            m = m & preds[pred]
        if len(c) > 3 and c[3] and c[3] != "first":
            m = m & ~preds[c[3]]
        claim(pname, m)
    leftover = solid & ~claimed
    ids = np.zeros((W, H), np.int32)
    names = list(masks)
    for i, n in enumerate(names, 1):
        ids[masks[n]] = i
    if leftover.any():
        _, inds = ndimage.distance_transform_edt(~claimed, return_indices=True)
        nid = ids[inds[0], inds[1]]
        for i, n in enumerate(names, 1):
            masks[n] |= leftover & (nid == i)
    # chains: axis re-cut + ball overlaps
    chain_info = {}
    for ch in spec.get("chains", []):
        pn = ch["parts"]; J = ch["joints"]; radii = ch["radii"]
        union = np.zeros((W, H), bool)
        for p in pn:
            union |= masks[p]
        dists = [seg_dist(xx, yy, *J[i], *J[i + 1]) for i in range(len(J) - 1)]
        owner = np.argmin(np.stack(dists), axis=0)
        newm = {}
        for i, p in enumerate(pn):
            newm[p] = union & (owner == i)
        for i in range(1, len(pn)):
            newm[pn[i]] |= union & disc(*J[i], radii[i - 1])
            if ch.get("band"):
                jy = J[i][1]
                rows = union[max(0, jy - 12):jy + 13]
                xs_u = np.where(rows.any(axis=0))[0]
                if len(xs_u):
                    strip = (yy >= jy) & (yy <= jy + ch["band"]) & \
                            (xx >= xs_u.min()) & (xx <= xs_u.max())
                    newm[pn[i]] |= union & strip
        # structural fixup: a chain part whose segment captures no
        # union pixels (short tip segment, grip inside an excluded
        # prop zone) takes its nearest union pixels from the largest
        # sibling (capped at a quarter of that sibling) so every
        # named part exists for the engine
        for i, p in enumerate(pn):
            if not newm[p].any():
                d = seg_dist(xx, yy, *J[i], *J[i + 1])
                sib = max((q for q in pn if q != p),
                          key=lambda q: int(newm[q].sum()))
                cap = max(1, int(newm[sib].sum()) // 4)
                kth = np.sort(d[newm[sib]])[:cap]
                if len(kth):
                    take = newm[sib] & (d <= kth[-1])
                    newm[sib] &= ~take
                    newm[p] = take
        added = {pn[i]: int((newm[pn[i]] & ~masks[pn[i]]).sum()) for i in range(len(pn))}
        masks.update(newm)
        chain_info[ch["name"]] = {"joints": [list(j) for j in J],
                                  "radii": list(radii), "overlap_px": added}
    # island cleanup: drop small disconnected components from every
    # part (claim-boundary debris - a scar line or a neighbor's edge
    # caught in a polygon) and reassign them to the nearest part;
    # components holding the part's pivot always stay
    _all_ids = np.zeros((W, H), np.int32)
    _names = list(masks)
    for _i, _n in enumerate(_names, 1):
        _all_ids[masks[_n]] = _i
    _chain_parts = set()
    for _ch in spec.get("chains", []):
        _chain_parts.update(_ch["parts"])
    _orphans = np.zeros((W, H), bool)
    for _n in _names:
        if _n not in _chain_parts:
            continue
        _lab, _cnt = ndimage.label(masks[_n])
        if _cnt <= 1:
            continue
        _sizes = ndimage.sum(np.ones_like(_lab), _lab, range(1, _cnt + 1))
        _pv = spec["pivots"].get(_n)
        _gp = spec.get("grips", {}).get(_n)
        _order = np.argsort(-_sizes)
        _kept = 0
        for _rank, _ci0 in enumerate(_order):
            _ci = int(_ci0) + 1
            _comp = _lab == _ci
            if _rank == 0 or _sizes[_ci0] >= 200 or _kept >= 300:
                _kept += int(_sizes[_ci0])
                continue
            if _pv is not None and _comp[_pv[1], _pv[0]]:
                continue
            if _gp is not None and _comp[_gp[1], _gp[0]]:
                continue
            masks[_n] &= ~_comp
            _orphans |= _comp
    if _orphans.any():
        _keep = np.zeros((W, H), bool)
        for _n in _names:
            _keep |= masks[_n]
        _ids2 = np.zeros((W, H), np.int32)
        for _i, _n in enumerate(_names, 1):
            _ids2[masks[_n]] = _i
        _, _inds = ndimage.distance_transform_edt(~_keep, return_indices=True)
        _nid = _ids2[_inds[0], _inds[1]]
        for _i, _n in enumerate(_names, 1):
            masks[_n] |= _orphans & (_nid == _i)
    # head edge skirt (shallow joint)
    skirt_px = 0
    if spec.get("neck_skirt"):
        head = spec["neck_skirt"]["head"]
        under = np.zeros((W, H), bool)
        for u in spec["neck_skirt"]["under"]:
            under |= masks[u]
        add = ndimage.binary_dilation(masks[head], iterations=spec["neck_skirt"].get("px", 14)) & under & ~masks[head]
        masks[head] |= add
        skirt_px = int(add.sum())
    # torso hidden-area completion (under chains + excluded footprints)
    comp_px = 0
    torso_name = spec.get("completion_into")
    if torso_name:
        body = np.zeros((W, H), bool)
        for b in spec["body_parts"]:
            body |= masks[b]
        # qualifying region: same silhouette row-run as a body pixel
        # (a folded-flat limb lies ON the body; a free-hanging limb in
        # its own run does not get body fill), within the torso row band
        span = np.zeros((W, H), bool)
        body_span = ndimage.binary_dilation(body, structure=np.ones((1, 25)))
        tys = np.where(masks[torso_name].any(axis=1))[0]
        band = slice(max(0, tys.min() - 5), min(H, tys.max() + 12))
        for y in range(band.start, band.stop):
            row = solid0[y]
            if not row.any():
                continue
            d = np.diff(np.concatenate([[0], row.view(np.int8), [0]]))
            starts = np.where(d == 1)[0]
            ends = np.where(d == -1)[0]
            for s_, e_ in zip(starts, ends):
                if body_span[y, s_:e_].any():
                    span[y, s_:e_] = True
        hidden = np.zeros((W, H), bool)
        for ch in spec.get("chains", []):
            if ch.get("complete_under", True) and ch["name"].startswith(("arm", "wing")):
                for p in ch["parts"]:
                    hidden |= masks[p]
        for p in spec.get("complete_parts", []):
            hidden |= masks[p]
        for poly in spec.get("exclude", []):
            hidden |= poly_mask(poly)
        completion = hidden & span & ~body & solid0
        # keep the fill 3px inside the silhouette edge: an opaque fill
        # touching the soft edge would double-composite under the arm's
        # own anti-aliased outline and darken the rest render
        completion &= ndimage.distance_transform_edt(solid0) >= 3
        reach = spec.get("fill_reach", 60)
        completion &= ndimage.distance_transform_edt(~body) <= reach
        # row-wise fill: a completion pixel takes the color of the
        # body surface in its OWN row (inset 6px from the body edge to
        # skip the ink line) - preserves horizontal garment bands
        # (shirt/belly/shorts) and works for dark-plumage characters
        # base fill: nearest body pixel (median of its 5x5 window to
        # skip ink lines) - guarantees body colors everywhere; the
        # row-wise pass below refines it where the row has body runs
        _, _inds = ndimage.distance_transform_edt(~body, return_indices=True)
        _src = arr[_inds[0], _inds[1], :3].astype(np.float32)
        comp_rgb = _src.copy()
        _pad = np.pad(arr[..., :3].astype(np.float32), ((2, 2), (2, 2), (0, 0)), mode="edge")
        _med = np.stack([_pad[_inds[0] + dy, _inds[1] + dx]
                         for dy in range(5) for dx in range(5)])
        comp_rgb = np.median(_med, axis=0)
        for y in range(H):
            cxs = np.where(completion[y])[0]
            if len(cxs) == 0:
                continue
            # sample the COMPLETION SURFACE's own rows (the torso part),
            # not any body part - a guitar across the chest must fill
            # with suit, not with the beard that shares the row
            brow = masks[torso_name][y]
            if not brow.any():
                continue
            d = np.diff(np.concatenate([[0], brow.view(np.int8), [0]]))
            starts = np.where(d == 1)[0]
            ends = np.where(d == -1)[0] - 1
            for x in cxs:
                if x < starts[0]:
                    sx = min(starts[0] + 6, ends[0])
                elif x > ends[-1]:
                    sx = max(ends[-1] - 6, starts[-1])
                else:
                    k = 0
                    for i in range(len(starts)):
                        if starts[i] <= x <= ends[i] or (i + 1 < len(starts) and x < starts[i + 1]):
                            k = i
                            break
                    sx = min(starts[k] + 6, ends[k]) if x < starts[k] else max(ends[k] - 6, starts[k])
                win = arr[y, max(0, sx - 2):sx + 3, :3]
                comp_rgb[y, x] = np.median(win, axis=0)
        outer = np.zeros((W, H), bool)
        ys_c, xs_c = np.where(completion)
        if len(xs_c):
            cxm = xs_c.mean()
            for y in range(H):
                xs = np.where(completion[y])[0]
                if len(xs):
                    if xs.min() < cxm:
                        outer[y, xs.min():xs.min() + 3] = completion[y, xs.min():xs.min() + 3]
                    if xs.max() > cxm:
                        outer[y, xs.max() - 2:xs.max() + 1] = completion[y, xs.max() - 2:xs.max() + 1]
        comp_px = int(completion.sum())
        if os.environ.get("RIGDEBUG"):
            dbg = np.zeros((H, W, 3), np.uint8)
            dbg[completion] = (255, 0, 0)
            dbg[hidden & ~completion] = (0, 0, 255)
            os.makedirs(os.path.join(RIGD, "qc"), exist_ok=True)
            Image.fromarray(dbg).save(os.path.join(
                RIGD, "qc", f"debug-{name}-completion.png"))
    else:
        completion = np.zeros((W, H), bool)
        outer = np.zeros((W, H), bool)
        comp_rgb = arr[..., :3]
    # write parts
    outdir = os.path.join(RIGD, f"{name}-parts-v2")
    os.makedirs(outdir, exist_ok=True)
    parts = {}
    for pname, (parent, z) in spec["tree"].items():
        if pname == "root":
            continue
        m = masks[pname]
        write_m = m
        extra = None
        if pname == torso_name:
            write_m = m | completion | outer
        ys, xs = np.where(write_m)
        if len(xs) == 0:
            print(f"  !! EMPTY PART {name}/{pname}")
            continue
        x0, x1 = max(0, xs.min() - 4), min(W, xs.max() + 5)
        y0, y1 = max(0, ys.min() - 4), min(H, ys.max() + 5)
        part = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        sub = m[y0:y1, x0:x1]
        part[sub] = arr[y0:y1, x0:x1][sub].astype(np.uint8)
        if pname == torso_name:
            cm = completion[y0:y1, x0:x1]
            part[cm] = np.concatenate([comp_rgb[y0:y1, x0:x1][cm],
                                       np.full((int(cm.sum()), 1), 255, np.uint8)], axis=1)
            om = outer[y0:y1, x0:x1]
            part[om, :3] = INK
            part[om, 3] = 255
        pivot = spec["pivots"].get(pname)
        if pivot is None:
            for ch in spec.get("chains", []):
                if pname in ch["parts"]:
                    pivot = ch["joints"][ch["parts"].index(pname)]
                    break
        assert pivot is not None, f"no pivot for {name}/{pname}"
        fn = f"{name}-parts-v2/{pname}.png"
        Image.fromarray(part).save(os.path.join(RIGD, fn))
        parts[pname] = {"file": fn, "bbox_master": [int(x0), int(y0), int(x1), int(y1)],
                        "pivot_master": list(pivot),
                        "pivot_part": [int(pivot[0] - x0), int(pivot[1] - y0)],
                        "parent": parent, "rest_rotation_deg": 0, "z": z,
                        "pixels": int(m.sum())}
        if pname in spec.get("grips", {}):
            parts[pname]["grip_point_master"] = list(spec["grips"][pname])
    # LAYER CONTRACT: the spec's declared rest_order IS the stack.
    # z is renumbered to the part's index in that order (z is an
    # index OF the manifest, never an independent source of order),
    # and every render below uses the declared order explicitly.
    declared = spec.get("rest_order")
    if declared:
        zorder = [n for n in declared if n in parts]
        unbuilt = [n for n in declared if n not in parts]
        assert not [n for n in parts if n not in declared], \
            f"{name}: built parts missing from rest_order"
    else:
        zorder = [n for n, _ in sorted(parts.items(),
                                       key=lambda kv: kv[1]["z"])]
        unbuilt = []
    for i, n in enumerate(zorder):
        parts[n]["z"] = i
    # G1: rest recomposite vs normalized sprite
    layers = load_layers(RIGD, parts)
    rec = np.asarray(render(parts, layers, zorder=zorder)).astype(np.int32)
    card = np.asarray(Image.open(os.path.join(NORM, spec["sprite"])).convert("RGB")).astype(np.int32)
    def flatten(rgba, bgimg):
        a = rgba[..., 3:4] / 255.0
        return (rgba[..., :3] * a + bgimg * (1 - a)).astype(np.int32)
    # sprite bg is transparent in norm pngs; flatten both on cream
    cream = np.full((H, W, 3), (238, 230, 205), np.int32)
    d = np.abs(flatten(rec, cream) - flatten(arr, cream)).max(axis=2)
    sil = solid.copy()
    rec_alpha = np.asarray(render(parts, layers, zorder=zorder))[..., 3] > 40
    g1 = {"part_pixels_sum": int(sum(p["pixels"] for p in parts.values())),
          "missed_silhouette_px": int((sil & ~rec_alpha).sum()),
          "coverage_px": int((sil & rec_alpha).sum()),
          "silhouette_px": int(sil.sum()),
          "flat_diff_px": int(((d > 0) & sil).sum()),
          "flat_diff_gt8_px": int(((d > 8) & sil).sum()),
          "flat_max_diff": int(d[sil].max()) if sil.any() else 0}
    # contract extras, stamped exactly as migrate_rigs.py stamps
    # them, so a rebuild and a migration produce the same contract:
    # accessory flags (B10) + instrument parenting records (B9)
    for acc in spec.get("accessory_below_head", []):
        if acc in parts:
            parts[acc]["below_head"] = True
    for pname, info in spec.get("prop_parenting", {}).items():
        if pname in parts:
            parts[pname]["parent"] = info["parent"]
            parts[pname]["role"] = info.get("role", "instrument")
            parts[pname]["follows"] = info["follows"]
            parts[pname]["grip_hands"] = info["grip_hands"]
    # structured pose stacks, filtered to the parts this build made
    overrides = {}
    for pose, ov in spec.get("pose_overrides", {}).items():
        ov2 = dict(ov)
        ov2["z_order_back_to_front"] = [
            e for e in ov["z_order_back_to_front"]
            if e in parts or lm.is_prop(e)]
        overrides[pose] = ov2
    manifest = {"rest_z_order_back_to_front": zorder,
                "pose_overrides": overrides}
    accs = [a for a in spec.get("accessory_below_head", []) if a in parts]
    if accs:
        manifest["overlap_rules"] = [{
            "rule": "torso_accessory_below_head",
            "parts": accs,
            "detail": "torso-parented accessories stack below the "
                      "head in every declared stack, so they can "
                      "never paint over chin or face (audit B10)"}]
    if spec.get("prop_parenting"):
        manifest["prop_parenting"] = spec["prop_parenting"]
    rig = {"character": spec["display"], "format": "layered PNG parts + JSON rig (v2, clean cutout)",
           "source_art": spec["source"], "master_canvas": [W, H],
           "root_pivot_master": spec["root"],
           "layer_manifest": manifest,
           "post_build_parts": [n for n in
                                spec.get("post_build_parts", [])
                                if n in unbuilt],
           "chains": chain_info, "neck_skirt_px": skirt_px,
           "completion_px": comp_px, "gate1": g1,
           "notes": spec.get("notes", []), "parts": parts}
    with open(os.path.join(RIGD, f"{name}.rig.v2.json"), "w") as f:
        json.dump(rig, f, indent=1)
    # QC sheet: rest + test poses on cream, rest on dark
    os.makedirs(os.path.join(RIGD, "qc"), exist_ok=True)
    tiles = []
    def tile(canvas, bgc):
        bg = Image.new("RGBA", (W, H), bgc + (255,))
        bg.alpha_composite(canvas)
        return bg.convert("RGB").resize((360, 360))
    tiles.append(tile(render(parts, layers, zorder=zorder), (238, 230, 205)))
    tiles.append(tile(render(parts, layers, zorder=zorder), (120, 40, 40)))
    for pname_, pose in spec.get("test_poses", {}).items():
        ov = overrides.get(pname_, {})
        zo = [e for e in ov.get("z_order_back_to_front", zorder)
              if not lm.is_prop(e)]
        tiles.append(tile(render(parts, layers, pose, zorder=zo),
                          (238, 230, 205)))
    sheet = Image.new("RGB", (360 * len(tiles), 360), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 360, 0))
    sheet.save(os.path.join(RIGD, "qc", f"{name}.png"))
    print(f"{name}: parts={len(parts)} G1 gt8={g1['flat_diff_gt8_px']} max={g1['flat_max_diff']} "
          f"cov={g1['coverage_px']}/{g1['silhouette_px']} comp={comp_px} skirt={skirt_px}")
    return rig

if __name__ == "__main__":
    import specs
    todo = sys.argv[1:] or list(specs.SPECS)
    for n in todo:
        build(specs.SPECS[n])
