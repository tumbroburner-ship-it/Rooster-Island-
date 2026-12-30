#!/usr/bin/env python3
"""Underlap completion — the generalized paper-doll gap fix (2026-12-30).

THE DEFECT (Ryan, proof block 55 review): "there's a dark spot when the
wing moves." When a rig part rotates about its joint pivot, the area it
covered at rest can be left with NO painted body under it — the part
beneath was cut to the visible silhouette only, so the plate shows
through at the pivot and reads as a dark spot. Measured on Zero before
the fix: 1,795-4,625 exposed pixels inside the shoulder discs across a
+/-70 deg sweep; after: 0 at every angle.

THE FIX (paper-doll rule — paint only what is hidden behind other
parts; visible pixels stay Ryan's art untouched):
For every joint in a studio rig (a part with a pivot and a subtree),
the parts UNDER that subtree get their hidden underlap painted in:
pixels that (a) lie inside the joint's disc, (b) are covered at rest by
the subtree (it is their topmost painter), and (c) the target part does
not already paint. Fill color = the target part's OWN nearest pixel
color, so every filled pixel is the part's own palette by construction
(flat completion, the house method — the original rigs carry the same
kind of flagged completion under the wing footprints). Painted pixels
are hidden at rest by construction (the subtree draws over them), so
the rest recomposite is unchanged; they only appear when the joint
moves, flooring the pivot instead of the plate.

After painting, the changed PNG parts are re-traced into
vector-library/<char>/rig-parts/ with the library's own palette-locked
VTracer process (build_library.trace_rgba), the rig JSON is updated
(bbox_master / pivot_part / pixels / underlap_completion_px), and
rig-parts-stats.json is refreshed for the re-traced parts.

SLEEVE CARRY (--carry-sleeves, Ryan 2026-12-30, same review): "Make
sure we make the arm and sleeve move at same time." Where a sleeve
lives inside a garment part (shirt/top/wrap/...), the garment stays
with the torso when the arm rotates and the sleeve tears/slides at
the shoulder. The carry cuts the sleeve out of the garment along the
shoulder seam — the garment pixels on the arm's side of the seam,
inside the shoulder disc or over the arm chain's rest footprint —
and moves them into the upperarm part (Ryan's own pixels, relocated,
not repainted), so shoulder, sleeve and arm rotate as one unit about
the shoulder pivot. The torso is then floored under the vacated
footprint (narrow band beside the torso's mass + the shoulder-slope
zone above the pivot line, filled with the torso's own interior
median color) so the armhole shows body, not background; the
footprint beside the body stays background, as it should. Proven by
hand on Zero first (sleeve_R 9,457 px, sleeve_L 6,926 px, offer-pose
silhouette loss in the shoulder disc 225 -> 7 px).

Usage:
  inpaint_underlap.py --dry-run [studio_name ...]   (default: all mapped)
  inpaint_underlap.py --apply   [studio_name ...]
  inpaint_underlap.py --apply --carry-sleeves [studio_name ...]
  inpaint_underlap.py --palette-check [studio_name ...]
      Report-only: list each part's dominant colors that are missing
      from the character palette (the Zero face defect class — traces
      mis-assign them when the anchor color does not exist).

Characters are the PALETTE_MAP of build_rig_parts.py (studio rig name
-> vector-library character). A character whose rig package is
incomplete (missing parts, pivots, or z-order) is reported UNFIXABLE
with the reason and skipped — never silently substituted.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_library as bl
from build_rig_parts import PALETTE_MAP, speckle_for
from PIL import Image
import numpy as np

BASE = Path.home() / "workspace/rooster-island/animator-program"
STUDIO = BASE / "studio" / "rigs"
LIB = BASE / "vector-library"
CANVAS = 720  # studio rigs are authored on a 720x720 master canvas


def load_rig(studio_name):
    rig_dir = STUDIO / studio_name
    rig_file = next(rig_dir.glob("*.rig.v2.json"), None)
    if rig_file is None:
        raise ValueError(f"no *.rig.v2.json in {rig_dir}")
    rig = json.loads(rig_file.read_text())
    if "layer_manifest" not in rig or \
            "rest_z_order_back_to_front" not in rig["layer_manifest"]:
        raise ValueError("rig has no layer_manifest rest z-order")
    return rig_dir, rig_file, rig


def full_layers(rig_dir, rig):
    """{part: full-canvas RGBA image} + {part: alpha mask}."""
    imgs, alphas = {}, {}
    for name, pd in rig["parts"].items():
        src = rig_dir / pd["file"]
        if not src.exists():
            raise ValueError(f"part file missing: {src}")
        p = Image.open(src).convert("RGBA")
        bx0, by0 = pd["bbox_master"][:2]
        f = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        f.alpha_composite(p, (bx0, by0))
        imgs[name] = f
        alphas[name] = np.array(f)[:, :, 3] > 10
    return imgs, alphas


def subtree(rig, root):
    kids = {}
    for name, pd in rig["parts"].items():
        kids.setdefault(pd["parent"], []).append(name)
    out, stack = [], [root]
    while stack:
        cur = stack.pop()
        out.append(cur)
        stack.extend(kids.get(cur, []))
    return out


def nearest_colors(img, alpha, ys, xs):
    arr = np.array(img)
    sy, sx = np.where(alpha)
    pts = np.stack([sy, sx], 1)
    res = np.zeros((len(ys), 4), dtype=np.uint8)
    for i in range(0, len(ys), 3000):
        dy = ys[i:i + 3000, None] - pts[None, :, 0]
        dx = xs[i:i + 3000, None] - pts[None, :, 1]
        j = (dy * dy + dx * dx).argmin(axis=1)
        res[i:i + 3000] = arr[pts[j, 0], pts[j, 1]]
    return res


def zpositions(rig):
    """Effective z position for every part. Swap variants (beak_open,
    eye_closed_R, ...) are not in the rest z-order — they inherit the
    position of the base part they swap with."""
    z = rig["layer_manifest"]["rest_z_order_back_to_front"]
    pos = {}
    for name in rig["parts"]:
        if name in z:
            pos[name] = z.index(name)
            continue
        base = name
        for suf in ("_half", "_open", "_closed"):
            if base.endswith(suf):
                base = base[: -len(suf)]
        pos[name] = z.index(base) if base in z else len(z)
    return z, pos


def sweep_deg_for(joint):
    """Working swing range (degrees) used to MEASURE exposure at a
    joint — hidden paint is harmless, so ranges are generous for the
    joint class, but a head is not swept like a wing: at +/-65 deg a
    head 'exposes' its whole neck disc, which no pose ever does.
    Limb ranges follow the pose vocabulary's observed swings
    (Zero's offer pose drives arm.r.upper to -56)."""
    n = joint.lower()
    if "upperarm" in n or "thigh" in n:
        return 70
    if "forearm" in n or "shin" in n:
        return 50
    if "hand" in n or "foot" in n:
        return 40
    if "head" in n:
        return 15
    if "beak" in n or "mouth" in n or "eye" in n or "crest" in n \
            or "brow" in n:
        return 10
    if "torso" in n:
        return 8
    if "tail" in n:
        return 25
    return 30


def filled_silhouette(alpha_any):
    """Rest silhouette with interior holes filled (flood fill from the
    borders) — the region that is 'inside the body' for gap purposes."""
    from collections import deque
    seen = np.zeros_like(alpha_any)
    dq = deque()
    h, w = alpha_any.shape
    for x in range(w):
        for y in (0, h - 1):
            if not alpha_any[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not alpha_any[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not alpha_any[ny, nx] \
                    and not seen[ny, nx]:
                seen[ny, nx] = True
                dq.append((ny, nx))
    return alpha_any | (~alpha_any & ~seen)


def plan_character(studio_name):
    """Compute the underlap paint plan for one character.

    One target per joint: the part the joint's limb attaches to (its
    parent part; for root-parented limbs, the rig's torso). The region
    is measured, not assumed: composite the joint's subtree, sweep it
    about its pivot through +/-65 deg, and take the pixels it covers
    at rest but vacates at some angle, inside the joint disc and the
    filled rest silhouette, that the target does not already paint.
    A surface the sweep never exposes (a swap mouth, a contact seam)
    plans zero paint. Returns (rig_dir, rig_file, rig, imgs, alphas,
    plan, counts)."""
    rig_dir, rig_file, rig = load_rig(studio_name)
    parts = rig["parts"]
    z, zpos = zpositions(rig)
    imgs, alphas = full_layers(rig_dir, rig)
    rest_any = np.zeros((CANVAS, CANVAS), bool)
    for a in alphas.values():
        rest_any |= a
    filled = filled_silhouette(rest_any)
    yy, xx = np.mgrid[0:CANVAS, 0:CANVAS]
    plan = {}
    for joint, jpd in parts.items():
        if "pivot_master" not in jpd:
            continue
        parent = jpd.get("parent", "root")
        if parent == joint:
            continue
        if parent != "root" and parent in parts:
            target = parent
        elif "torso" in parts and joint != "torso":
            target = "torso"
        else:
            continue  # no anatomical underlay part — nothing safe to paint
        sub = subtree(rig, joint)
        sub_set = set(sub)
        if target in sub_set:
            continue
        cx, cy = jpd["pivot_master"]
        a = alphas[joint]
        if not a.any():
            continue
        ys0, xs0 = np.where(a)
        reach = float(np.sqrt((xs0 - cx) ** 2 + (ys0 - cy) ** 2).max())
        r = int(min(140, max(36, reach + 12)))
        disc = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        # subtree composite + everything-else composite, both in rest
        # z order; sweep the subtree about the joint pivot and collect
        # pixels the FULL composite loses (the measured wedge)
        sub_img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        rest_img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        for n in z:
            (sub_img if n in sub_set else rest_img).alpha_composite(imgs[n])
        for n in sub_set:  # variants not in the rest order ride along
            if n not in z:
                sub_img.alpha_composite(imgs[n])
        exposed = np.zeros((CANVAS, CANVAS), bool)
        sweep = sweep_deg_for(joint)
        for ang in range(-sweep, sweep + 1, 5):
            if ang == 0:
                continue
            rot = sub_img.rotate(float(ang), resample=Image.BILINEAR,
                                 center=(cx, cy))
            posed = rest_img.copy()
            # re-stack: subtree parts keep their z slots approximately
            # by drawing the rotated subtree over the static composite
            # only where the subtree is above the target; exposure is
            # measured on alpha union, which is order-independent
            pa = (np.array(posed)[:, :, 3] > 10) | \
                 (np.array(rot)[:, :, 3] > 10)
            exposed |= ~pa
        exposed &= filled
        region = disc & exposed & ~alphas[target]
        # never paint over a pixel whose visible painter at rest is a
        # part BELOW the target (the target would cover it at rest)
        zi = zpos[target]
        below = np.zeros((CANVAS, CANVAS), bool)
        above_or_self = np.zeros((CANVAS, CANVAS), bool)
        top = np.full((CANVAS, CANVAS), "", dtype=object)
        for n in z:
            top[alphas[n]] = n
        for n in parts:
            if zpos[n] < zi:
                below |= alphas[n]
            if zpos[n] >= zi:
                above_or_self |= alphas[n]
        region &= ~(below & ~above_or_self)
        # completion is an EXTENSION of the target part around the
        # joint — never a teleport across the body: keep only pixels
        # within ~26 px of the target's existing paint (a pixel farther
        # away belongs to another part's neighborhood, whose own joint
        # plan covers it)
        from PIL import ImageFilter
        near = np.array(Image.fromarray(
            (alphas[target] * 255).astype("uint8")).filter(
            ImageFilter.MaxFilter(55))) > 0
        region &= near
        if region.any():
            prev = plan.get(target, np.zeros((CANVAS, CANVAS), bool))
            plan[target] = prev | region
    counts = {t: int(m.sum()) for t, m in plan.items()}
    return rig_dir, rig_file, rig, imgs, alphas, plan, counts


GARMENT_NAMES = {"shirt", "top", "jacket", "coat", "wrap", "vest",
                 "hoodie", "robe", "dress", "blouse", "tank"}


def _dil(mask, size):
    from PIL import ImageFilter
    return np.array(Image.fromarray(
        (mask * 255).astype("uint8")).filter(
        ImageFilter.MaxFilter(size))) > 0


def _erode(mask, size):
    from PIL import ImageFilter
    return np.array(Image.fromarray(
        (mask * 255).astype("uint8")).filter(
        ImageFilter.MinFilter(size))) > 0


def _save_part(rig_dir, rig, name, img_full):
    """Crop a full-canvas part image to its (possibly grown) bbox,
    save the PNG, and refresh the rig bookkeeping for the part."""
    pd = rig["parts"][name]
    alpha = np.array(img_full)[:, :, 3] > 10
    ys, xs = np.where(alpha)
    bx0, by0, bx1, by1 = pd["bbox_master"]
    nb = [min(bx0, int(xs.min())), min(by0, int(ys.min())),
          max(bx1, int(xs.max()) + 1), max(by1, int(ys.max()) + 1)]
    img_full.crop(tuple(nb)).save(rig_dir / pd["file"])
    pd["bbox_master"] = nb
    pd["pivot_part"] = [pd["pivot_master"][0] - nb[0],
                        pd["pivot_master"][1] - nb[1]]
    pd["pixels"] = int(alpha.sum())
    return nb


def _retrace(rig_dir, rig, lib_name, palette, stats, name):
    pd = rig["parts"][name]
    src = Image.open(rig_dir / pd["file"]).convert("RGBA")
    out_svg = LIB / lib_name / "rig-parts" / f"{name}.svg"
    _, mode, iou = bl.trace_rgba(src, out_svg, palette,
                                 speckle_for(src))
    st = bl.svg_stats(out_svg)
    white = Image.new("RGBA", src.size, (255, 255, 255, 255))
    white.alpha_composite(src)
    stats.setdefault("parts", {})[name] = {
        "source": stats.get("parts", {}).get(name, {}).get(
            "source", str((rig_dir / pd["file"]).relative_to(BASE))),
        **st, "trace_mode": mode, "alpha_iou": iou,
        "non_palette_fills": bl.palette_check(out_svg, palette),
        "fidelity": bl.fidelity_white(white.convert("RGB"), out_svg)}


def carry_sleeves(studio_name, dry_run=False):
    """Move each sleeve out of its garment part into the upperarm
    part so sleeve and arm rotate as one unit (see module docstring).
    Mirrors the hand-built Zero fix. Returns a report dict; on
    dry_run nothing is written."""
    lib_name = PALETTE_MAP[studio_name]
    try:
        rig_dir, rig_file, rig = load_rig(studio_name)
    except Exception as e:
        return {"status": "UNFIXABLE",
                "reason": f"{type(e).__name__}: {e}"}
    parts = rig["parts"]
    if "torso" not in parts:
        return {"status": "SKIPPED", "reason": "no torso part"}
    imgs, alphas = full_layers(rig_dir, rig)
    rest_any = np.zeros((CANVAS, CANVAS), bool)
    for a in alphas.values():
        rest_any |= a
    filled = filled_silhouette(rest_any)
    yy, xx = np.mgrid[0:CANVAS, 0:CANVAS]
    tb = parts["torso"]["bbox_master"]
    tcx = (tb[0] + tb[2]) / 2.0
    # the torso's own interior (body) color — median of eroded-interior
    # pixels; used to floor the armhole
    interior = _erode(alphas["torso"], 15)
    tarr0 = np.array(imgs["torso"])
    if interior.any():
        body_rgb = np.median(
            tarr0[interior][:, :3], axis=0).astype(np.uint8)
    else:
        body_rgb = np.array([250, 234, 198], dtype=np.uint8)
    head_a = alphas.get("head", np.zeros((CANVAS, CANVAS), bool))
    report, changed = {}, set()
    for name in sorted(parts):
        if not name.startswith("upperarm"):
            continue
        suf = name[len("upperarm"):]
        fore = "forearm" + suf
        foot = alphas[name] | (alphas[fore] if fore in alphas
                               else np.zeros((CANVAS, CANVAS), bool))
        if "pivot_master" not in parts[name]:
            report[name] = "no pivot — skipped"
            continue
        px, py = parts[name]["pivot_master"]
        sub_ua = set(subtree(rig, name))
        cand, best = None, -1
        for g in parts:
            if g in (name, "torso", "head") or g in sub_ua \
                    or name in subtree(rig, g):
                continue
            if g.startswith(("beak", "eye", "crest", "mouth", "brow",
                             "forearm", "hand", "tail", "thigh", "shin",
                             "foot")):
                continue
            ov = int((alphas[g] & _dil(foot, 17)).sum())
            # a named garment needs only a real overlap; an unnamed
            # part must overlap massively before it is treated as the
            # sleeve's home (bare arms resting near shorts/tails are
            # not sleeves)
            if g in GARMENT_NAMES:
                if ov < 300:
                    continue
            elif ov < 2000:
                continue
            score = ov + (1_000_000 if g in GARMENT_NAMES else 0)
            if score > best:
                best, cand = score, g
        if cand is None:
            report[name] = "no garment sleeve found (already carried?)"
            continue
        seam = px + (tcx - px) * 0.55
        side = (xx < seam) if px < tcx else (xx > seam)
        disc = (xx - px) ** 2 + (yy - py) ** 2 <= 115 ** 2
        region = alphas[cand] & side & (disc | _dil(foot, 17))
        moved = int(region.sum())
        if moved < 200:
            report[name] = (f"sleeve region too small in {cand} "
                            f"({moved} px — already carried?)")
            continue
        floor = region & filled & ~alphas["torso"] & (
            _dil(alphas["torso"], 29)
            | (_dil(alphas["torso"] | head_a, 61) & (yy < py + 10)))
        report[name] = {"garment": cand, "sleeve_px": moved,
                        "armhole_floor_px": int(floor.sum())}
        if dry_run:
            continue
        g_arr = np.array(imgs[cand])
        u_arr = np.array(imgs[name])
        ys, xs = np.where(region)
        u_arr[ys, xs] = g_arr[ys, xs]
        g_arr[ys, xs] = (0, 0, 0, 0)
        imgs[cand] = Image.fromarray(g_arr)
        imgs[name] = Image.fromarray(u_arr)
        alphas[cand] = g_arr[:, :, 3] > 10
        alphas[name] = u_arr[:, :, 3] > 10
        changed.update((cand, name))
        if floor.any():
            t_arr = np.array(imgs["torso"])
            fys, fxs = np.where(floor)
            t_arr[fys, fxs] = (int(body_rgb[0]), int(body_rgb[1]),
                               int(body_rgb[2]), 255)
            imgs["torso"] = Image.fromarray(t_arr)
            alphas["torso"] = t_arr[:, :, 3] > 10
            changed.add("torso")
    if dry_run or not changed:
        return {"status": "DRY-RUN" if dry_run else "NO-CHANGE",
                "sleeves": report}
    for n in sorted(changed):
        _save_part(rig_dir, rig, n, imgs[n])
    rig.setdefault("notes", []).append(
        "SLEEVE CARRY (inpaint_underlap.py --carry-sleeves; Ryan, "
        "2026-12-30): sleeves cut out of the garment part along the "
        "shoulder seam and moved into the upperarm parts — Ryan's own "
        "pixels, relocated, not repainted — so shoulder, sleeve and "
        "arm rotate as one unit; the torso is floored under the "
        "vacated footprint in its own interior color (armhole shows "
        "body, not background). Per-arm detail in the run report.")
    rig_file.write_text(json.dumps(rig, indent=1))
    palette = json.loads(
        (LIB / lib_name / "palette.json").read_text())["colors"]
    stats_path = LIB / lib_name / "rig-parts-stats.json"
    stats = json.loads(stats_path.read_text()) \
        if stats_path.exists() else {"parts": {}}
    for n in sorted(changed):
        _retrace(rig_dir, rig, lib_name, palette, stats, n)
    stats_path.write_text(json.dumps(stats, indent=2))
    return {"status": "APPLIED", "sleeves": report,
            "changed_parts": sorted(changed)}


def apply_character(studio_name, dry_run=False, carry=False):
    lib_name = PALETTE_MAP[studio_name]
    carry_report = None
    if carry:
        carry_report = carry_sleeves(studio_name, dry_run=dry_run)
    try:
        rig_dir, rig_file, rig, imgs, alphas, plan, counts = \
            plan_character(studio_name)
    except Exception as e:
        out = {"character": lib_name, "status": "UNFIXABLE",
               "reason": f"{type(e).__name__}: {e}"}
        if carry_report is not None:
            out["sleeve_carry"] = carry_report
        return out
    if dry_run:
        out = {"character": lib_name, "status": "DRY-RUN",
               "underlap_px": counts,
               "total_underlap_px": int(sum(counts.values()))}
        if carry_report is not None:
            out["sleeve_carry"] = carry_report
        return out
    if not counts:
        out = {"character": lib_name, "status": "CLEAN",
               "underlap_px": {}, "total_underlap_px": 0}
        if carry_report is not None:
            out["sleeve_carry"] = carry_report
        return out
    palette = json.loads(
        (LIB / lib_name / "palette.json").read_text())["colors"]
    stats_path = LIB / lib_name / "rig-parts-stats.json"
    stats = json.loads(stats_path.read_text()) \
        if stats_path.exists() else {"parts": {}}
    changed = []
    for target, mask in plan.items():
        ys, xs = np.where(mask)
        out = np.array(imgs[target])
        out[ys, xs] = nearest_colors(imgs[target], alphas[target], ys, xs)
        out[ys, xs, 3] = 255
        img = Image.fromarray(out)
        pd = rig["parts"][target]
        bx0, by0, bx1, by1 = pd["bbox_master"]
        nb = [min(bx0, int(xs.min())), min(by0, int(ys.min())),
              max(bx1, int(xs.max()) + 1), max(by1, int(ys.max()) + 1)]
        img.crop(tuple(nb)).save(rig_dir / pd["file"])
        pd["bbox_master"] = nb
        pd["pivot_part"] = [pd["pivot_master"][0] - nb[0],
                            pd["pivot_master"][1] - nb[1]]
        new_alpha = np.array(img)[:, :, 3] > 10
        pd["pixels"] = int(new_alpha.sum())
        pd["underlap_completion_px"] = \
            pd.get("underlap_completion_px", 0) + int(len(ys))
        # re-trace into the vector library
        src = Image.open(rig_dir / pd["file"]).convert("RGBA")
        out_svg = LIB / lib_name / "rig-parts" / f"{target}.svg"
        _, mode, iou = bl.trace_rgba(src, out_svg, palette,
                                     speckle_for(src))
        st = bl.svg_stats(out_svg)
        white = Image.new("RGBA", src.size, (255, 255, 255, 255))
        white.alpha_composite(src)
        stats.setdefault("parts", {})[target] = {
            "source": stats.get("parts", {}).get(target, {}).get(
                "source", str((rig_dir / pd["file"]).relative_to(BASE))),
            **st, "trace_mode": mode, "alpha_iou": iou,
            "non_palette_fills": bl.palette_check(out_svg, palette),
            "fidelity": bl.fidelity_white(white.convert("RGB"), out_svg)}
        changed.append({"part": target, "painted_px": int(len(ys)),
                        "bbox_master": nb})
    rig.setdefault("notes", []).append(
        "UNDERLAP COMPLETION (inpaint_underlap.py): hidden area behind "
        "moving parts painted in from each part's own pixels — visible "
        "art untouched; painted pixels are hidden at rest and floor the "
        "joint pivots when parts swing. Counts per part in "
        "underlap_completion_px.")
    rig_file.write_text(json.dumps(rig, indent=1))
    stats_path.write_text(json.dumps(stats, indent=2))
    out = {"character": lib_name, "status": "APPLIED",
           "changed_parts": changed,
           "total_underlap_px": int(sum(counts.values()))}
    if carry_report is not None:
        out["sleeve_carry"] = carry_report
    return out


def palette_check(studio_name):
    from collections import Counter
    lib_name = PALETTE_MAP[studio_name]
    rig_dir, _rig_file, rig = load_rig(studio_name)
    pal = {c.lower() for c in json.loads(
        (LIB / lib_name / "palette.json").read_text())["colors"]}
    rows = {}
    for name, pd in rig["parts"].items():
        im = np.array(Image.open(rig_dir / pd["file"]).convert("RGBA"))
        op = im[im[:, :, 3] > 200][:, :3]
        if not len(op):
            continue
        cnt = Counter(map(tuple, op[::7]))
        missing = []
        for (r, g, b), _n in cnt.most_common(4):
            r, g, b = int(r), int(g), int(b)
            hexv = f"#{r:02x}{g:02x}{b:02x}"
            if hexv not in pal:
                # distance to nearest palette anchor
                def dist(c):
                    return int(sum((int(c[i:i + 2], 16) - v) ** 2
                                   for i, v in zip((1, 3, 5), (r, g, b))))
                nearest = min(pal, key=dist)
                missing.append({"color": hexv, "nearest_anchor": nearest,
                                "dist2": dist(nearest)})
        if missing:
            rows[name] = missing
    return {"character": lib_name, "status": "PALETTE-CHECK",
            "parts_with_unanchored_modal_colors": rows}


def main(argv):
    mode = "--dry-run"
    carry = False
    names = []
    for a in argv:
        if a in ("--dry-run", "--apply", "--palette-check"):
            mode = a
        elif a == "--carry-sleeves":
            carry = True
        else:
            names.append(a)
    names = names or list(PALETTE_MAP)
    report = {}
    for n in names:
        if n not in PALETTE_MAP:
            report[n] = {"status": "UNFIXABLE",
                         "reason": "no vector-library palette (unmapped)"}
            continue
        if mode == "--palette-check":
            try:
                report[n] = palette_check(n)
            except Exception as e:
                report[n] = {"status": "UNFIXABLE",
                             "reason": f"{type(e).__name__}: {e}"}
        else:
            report[n] = apply_character(n, dry_run=(mode == "--dry-run"),
                                        carry=carry)
        print(json.dumps({n: report[n]}, indent=1))
    out = Path(__file__).parent / "underlap-report.json"
    out.write_text(json.dumps(report, indent=1))
    print(f"report: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
