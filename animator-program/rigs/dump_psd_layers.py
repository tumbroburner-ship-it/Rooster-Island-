#!/usr/bin/env python3
"""Dump each rig PSD's layer names (top-first, as stored) to
psd_layers.json — the input verify_layers.py checks against the
manifest rest order. Needs pytoshop (PSD venv)."""
import json, os
import pytoshop

RIGD = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(os.listdir(RIGD)):
    if f.endswith("-rig-v2.psd"):
        name = f[:-len("-rig-v2.psd")]
        with open(os.path.join(RIGD, f), "rb") as fh:
            psd = pytoshop.PsdFile.read(fh)
        out[name] = [r.name for r in
                     psd.layer_and_mask_info.layer_info.layer_records]
json.dump(out, open(os.path.join(RIGD, "psd_layers.json"), "w"),
          indent=1)
print(f"dumped layer names for {len(out)} PSDs")
