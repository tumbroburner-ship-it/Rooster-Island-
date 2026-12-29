#!/usr/bin/env python3
"""
Export Zero rig v2 as a layered PSD — the "FLA-type" deliverable.

.fla is Adobe-proprietary (no open writer exists); Adobe Animate
imports layered PSD directly (each layer -> optionally a movie clip),
so PNG parts + JSON rig + this layered PSD is our FLA-type package:
same parts, same pivots (in the JSON), same z-order (layer stack,
top layer = front).

Run with the venv python (pytoshop):  ~/workspace/rooster-island/animator-program/.venv/bin/python export_zero_psd.py
"""
import json, os
import numpy as np
from PIL import Image
import pytoshop
from pytoshop import layers as psl

RIGD = os.path.dirname(os.path.abspath(__file__))
rig = json.load(open(os.path.join(RIGD, "zero.rig.v2.json")))
parts = rig["parts"]
W, H = rig["master_canvas"]

# composite (rest pose) for the PSD's merged image data
sys_path = RIGD
import sys
sys.path.insert(0, sys_path)
import layer_manifest as lm
from render_rig_v2 import load_rig, render_from_manifest
_, parts2, layers2 = load_rig()
comp = render_from_manifest(rig, layers2)
comp_np = np.asarray(comp)  # RGBA HxWx4

psd = pytoshop.PsdFile(num_channels=4, height=H, width=W)
psd.color_mode = 3  # RGB

layer_records = []
# Layer order comes from the MANIFEST (the contract), never from
# re-sorting numeric z (audit B1). PSD records are stored TOP-first
# = manifest order reversed.
for name in reversed(lm.rest_order(rig)):
    p = parts[name]
    img = Image.open(os.path.join(RIGD, p["file"]))
    a = np.asarray(img)
    x0, y0 = p["bbox_master"][0], p["bbox_master"][1]
    from collections import OrderedDict
    chans = OrderedDict()
    for ch in (-1, 0, 1, 2):  # alpha, R, G, B channel ids
        plane = a[..., 3] if ch == -1 else a[..., ch]
        chans[ch] = psl.ChannelImageData(image=plane.astype(np.uint8))
    rec = psl.LayerRecord(
        name=name,
        top=y0, left=x0, bottom=y0 + img.height, right=x0 + img.width,
        channels=chans,
        opacity=255,
    )
    layer_records.append(rec)

psd.layer_and_mask_info = psl.LayerAndMaskInfo(
    layer_info=psl.LayerInfo(layer_records=layer_records))
from pytoshop.image_data import ImageData
psd.image_data = ImageData(channels=np.stack(
    [comp_np[..., i].astype(np.uint8) for i in range(4)]))

out = os.path.join(RIGD, "zero-rig-v2.psd")
with open(out, "wb") as f:
    psd.write(f)
print("wrote", out, os.path.getsize(out), "bytes,", len(layer_records), "layers")
