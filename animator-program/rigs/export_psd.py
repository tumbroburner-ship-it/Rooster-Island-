#!/usr/bin/env python3
"""Generalized layered-PSD exporter for v2 rigs (the FLA-type
deliverable: Animate imports layered PSDs, one layer per part, in
the rig's z order; merged image data = the rest composite).
Run with the PSD venv python:
  ~/workspace/rooster-island/animator-program/.venv/bin/python export_psd.py <rig-name> [<rig-name> ...]"""
import json, os, sys
from collections import OrderedDict
import numpy as np
from PIL import Image
import pytoshop
from pytoshop import layers as psl
from pytoshop.image_data import ImageData

import layer_manifest as lm

RIGD = os.path.dirname(os.path.abspath(__file__))
W = H = 720

def export(name):
    rig = json.load(open(os.path.join(RIGD, f"{name}.rig.v2.json")))
    parts = rig["parts"]
    # layer order comes from the MANIFEST (the contract), never from
    # re-sorting numeric z (audit B1)
    order = lm.rest_order(rig)
    # rest composite = parts alpha-composited in manifest order
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for pname in order:
        p = parts[pname]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(Image.open(os.path.join(RIGD, p["file"])),
                            (p["bbox_master"][0], p["bbox_master"][1]))
        canvas.alpha_composite(lay)
    comp = np.asarray(canvas)
    psd = pytoshop.PsdFile(num_channels=4, height=H, width=W)
    psd.color_mode = 3  # RGB
    recs = []
    # PSD layer records are stored TOP-first = manifest order reversed
    for pname in reversed(order):
        p = parts[pname]
        img = Image.open(os.path.join(RIGD, p["file"]))
        a = np.asarray(img)
        x0, y0 = p["bbox_master"][0], p["bbox_master"][1]
        chans = OrderedDict()
        for ch in (-1, 0, 1, 2):
            plane = a[..., 3] if ch == -1 else a[..., ch]
            chans[ch] = psl.ChannelImageData(image=plane.astype(np.uint8))
        recs.append(psl.LayerRecord(
            name=pname, top=y0, left=x0, bottom=y0 + img.height,
            right=x0 + img.width, channels=chans, opacity=255))
    psd.layer_and_mask_info = psl.LayerAndMaskInfo(
        layer_info=psl.LayerInfo(layer_records=recs))
    psd.image_data = ImageData(channels=np.stack(
        [comp[..., i].astype(np.uint8) for i in range(4)]))
    out = os.path.join(RIGD, f"{name}-rig-v2.psd")
    with open(out, "wb") as f:
        psd.write(f)
    print(f"{name}: {os.path.getsize(out)} bytes, {len(recs)} layers")

if __name__ == "__main__":
    for n in sys.argv[1:]:
        export(n)
