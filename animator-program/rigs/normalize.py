#!/usr/bin/env python3
"""
Card -> normalized sprite (720x720 RGBA, transparent background).

This is the normalization rigbuild.py consumes. The original run wrote
its output to /tmp/roster/norm, which died with /tmp; this script is
the reconstruction, reverse-engineered from the shipped rigs (their
gate1 silhouette counts and part-union bounding boxes are the record):

  * extraction = the ink-barrier flood fill proven on Zero
    (build_zero_rig.py): ink = lum<110 dilated x2; the silhouette is
    the interior component(s) the ink seals off from the border;
    alpha ramps with distance from the edge (dist*90).
  * placement = the extracted character is scaled so its bbox height
    is 690 px, pasted horizontally centered, bottom edge at y=709
    (so a full-height character spans y 20..709).
  * shared cards: charley/johnny separate by connected component and
    each fits 690 alone; mona/ika are one merged component, split by
    nearest-seed assignment, and share ONE scale (Mona's fit) so the
    pair keeps its card scale lock — Ika lands 625 px tall, as shipped.

Verified against the shipped rigs: silhouette counts reproduce
exactly for 11 rigs and within ~0.3% (edge noise) for the rest,
EXCEPT ika: the flood fill cannot seal her crest feather tips, so
her sprite is ~606 px tall vs the shipped 625 (about 7.7k silhouette
px short at the crest). Her shipped rig is untouched; the divergence
is named in REBUILD-RESTORE.md. See that file for the full table.

Outputs live in rigs/norm/ — DURABLE project storage. Intermediates
never go to /tmp (../CUTOUT-PROGRAM.md, save-everything rule).
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

RIGD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/workspace/rooster-island")
NORM = os.path.join(RIGD, "norm")
W = H = 720
FIT_H = 690
BOTTOM = 709


def extract_alpha(im):
    """Ink-barrier flood fill: returns (alpha, labels, sizes) of the
    interior components sealed off from the border by ink."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = a.mean(axis=2)
    ink = ndimage.binary_dilation(lum < 110, iterations=2)
    lab, _ = ndimage.label(~ink)
    border = set(np.unique(np.concatenate(
        [lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    inside = ~np.isin(lab, list(border))
    lab2, n2 = ndimage.label(inside)
    sizes = (ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
             if n2 else np.zeros(0))
    return lab2, sizes


def sprite_from_mask(im, keep):
    """RGBA sprite of the card with alpha only where `keep` (a boolean
    mask in card space), alpha ramped by distance from the edge."""
    dist = ndimage.distance_transform_edt(keep)
    alpha = np.minimum(np.where(keep, 255, 0),
                       np.clip(dist * 90, 0, 255)).astype(np.uint8)
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(alpha))
    return out


def place(sprite, scale=None):
    """Crop to the solid bbox, scale (default: fit height FIT_H),
    paste centered-x with the bottom edge at BOTTOM."""
    a = np.asarray(sprite)[..., 3] > 40
    ys, xs = np.where(a)
    crop = sprite.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w, h = crop.size
    s = FIT_H / h if scale is None else scale
    nw, nh = round(w * s), round(h * s)
    r = crop.resize((nw, nh), Image.BILINEAR)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(r, ((W - nw) // 2, BOTTOM - nh + 1))
    return canvas


def normalize_solo(card_path):
    im = Image.open(card_path).convert("RGB")
    lab2, sizes = extract_alpha(im)
    keep = lab2 == (1 + int(np.argmax(sizes)))
    return place(sprite_from_mask(im, keep))


def normalize_components(card_path):
    """Two-character card whose characters are separate components
    (charley/johnny): each fits FIT_H alone, largest first."""
    im = Image.open(card_path).convert("RGB")
    lab2, sizes = extract_alpha(im)
    order = np.argsort(-sizes)
    out = []
    for i in order[:2]:
        out.append(place(sprite_from_mask(im, lab2 == (i + 1))))
    return out  # [larger, smaller]


def normalize_pair_shared(card_path):
    """Mona/Ika: one merged component (they hold the same map).
    Split by nearest seed (Mona seeds x<850, Ika seeds x>1050 in card
    space), then ONE shared scale from the taller figure (Mona)."""
    im = Image.open(card_path).convert("RGB")
    lab2, sizes = extract_alpha(im)
    keep = lab2 == (1 + int(np.argmax(sizes)))
    yy, xx = np.mgrid[0:keep.shape[0], 0:keep.shape[1]]
    seed = np.zeros(keep.shape, np.int32)
    # Ika seeds first: her head+beak band sits lower than Mona's beak
    # and reaches left to x~860; her body is x>1000.
    seed[keep & ((xx > 1000) |
                 ((yy > 440) & (yy < 740) & (xx > 860)))] = 2
    # Mona: left body + her higher beak band.
    seed[keep & (seed == 0) & ((xx < 810) |
                 ((yy > 380) & (yy < 578) & (xx < 960)))] = 1
    _, inds = ndimage.distance_transform_edt(
        seed == 0, return_indices=True)
    owner = seed[inds[0], inds[1]]
    mona = keep & (owner == 1)
    ika = keep & (owner == 2)
    sm = sprite_from_mask(im, mona)
    si = sprite_from_mask(im, ika)
    am = np.asarray(sm)[..., 3] > 40
    ys, _ = np.where(am)
    s = FIT_H / (ys.max() - ys.min() + 1)
    return place(sm, s), place(si, s)


def build_all(todo=None):
    import specs
    os.makedirs(NORM, exist_ok=True)
    results = {}
    for name, spec in specs.SPECS.items():
        if todo and name not in todo:
            continue
        card = os.path.join(ROOT, spec["source"].split(" ")[0])
        if name in ("charley", "johnny"):
            big, small = normalize_components(card)
            sp = big if name == "charley" else small
        elif name in ("mona", "ika"):
            m, i = normalize_pair_shared(card)
            sp = m if name == "mona" else i
        else:
            sp = normalize_solo(card)
        sp.save(os.path.join(NORM, spec["sprite"]))
        solid = np.asarray(sp)[..., 3] > 40
        results[name] = int(solid.sum())
        print(f"{name}: {spec['sprite']} solid={results[name]}")
    return results


if __name__ == "__main__":
    build_all(sys.argv[1:] or None)
