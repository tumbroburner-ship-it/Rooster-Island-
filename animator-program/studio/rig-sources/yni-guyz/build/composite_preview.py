import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
WORK = HERE
PREVIEW = HERE.parent / "preview"
OUT_LINEUP = PREVIEW / "lineup.png"
COMP_FRAMES = WORK / "preview-frames"
os.makedirs(PREVIEW, exist_ok=True)
os.makedirs(COMP_FRAMES, exist_ok=True)

CHARS = ["yni-blue", "yni-green", "yni-red", "yni-yellow"]
LABELS = ["yni-blue", "yni-green", "yni-red", "yni-yellow"]

# 1280x720 stage canvas for preview.mp4 & lineup.png
W, H = 1280, 720

# Warm Rooster Island cream/sand studio backdrop with subtle stage floor
bg = Image.new("RGBA", (W, H), (244, 236, 218, 255))
bdr = ImageDraw.Draw(bg)
# Subtle warm floor band
bdr.rectangle([0, 595, W, H], fill=(228, 214, 188, 255))
bdr.line([(0, 595), (W, 595)], fill=(196, 178, 148, 255), width=2)

# Subtle contact shadows under each character
SCALE = 0.80  # 720 * 0.80 = 576px canvas per character
SW, SH = int(720 * SCALE), int(720 * SCALE)
# Place 4 characters evenly across 1280px width (centers at 210, 495, 785, 1070)
CENTERS = [215, 495, 780, 1065]
Y_TOP = 92  # foot_y=685 -> 92 + 685*0.80 = 640 (sits right on the floor band!)

shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sdr = ImageDraw.Draw(shadow_layer)
for cx in CENTERS:
    sdr.ellipse([cx - 88, 626, cx + 88, 654], fill=(120, 102, 76, 55))
shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))
bg = Image.alpha_composite(bg, shadow_layer)

# 1. Build lineup.png from Godot frame_00000 (rest pose)
lineup = bg.copy()
for cx, cname in zip(CENTERS, CHARS):
    im = Image.open(f"{WORK}/frames-{cname}/frame_00000.png").convert("RGBA")
    im_s = im.resize((SW, SH), Image.LANCZOS)
    lineup.alpha_composite(im_s, (cx - SW // 2, Y_TOP))

ldr = ImageDraw.Draw(lineup)
for cx, lbl in zip(CENTERS, LABELS):
    ldr.text((cx - 28, 672), lbl, fill=(65, 52, 38, 255))
lineup.convert("RGB").save(OUT_LINEUP)
print("Wrote", OUT_LINEUP)

# 2. Composite all 145 frames for preview.mp4
n_frames = 145
for fi in range(n_frames):
    frame = bg.copy()
    for cx, cname in zip(CENTERS, CHARS):
        im = Image.open(f"{WORK}/frames-{cname}/frame_{fi:05d}.png").convert("RGBA")
        im_s = im.resize((SW, SH), Image.LANCZOS)
        frame.alpha_composite(im_s, (cx - SW // 2, Y_TOP))
    frame.convert("RGB").save(f"{COMP_FRAMES}/frame_{fi:05d}.png")
print(f"Composited {n_frames} preview frames")
