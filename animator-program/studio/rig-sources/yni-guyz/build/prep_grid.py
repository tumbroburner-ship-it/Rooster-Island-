from pathlib import Path
import os
import numpy as np
from PIL import Image, ImageDraw
from collections import deque

WORK = str(Path(__file__).resolve().parent)

# Relative target heights on 720x720 canvas, feet aligned at y=685
TARGETS = {
    "blue":   {"height": 590, "foot_y": 685},
    "green":  {"height": 655, "foot_y": 685},
    "red":    {"height": 560, "foot_y": 685},
    "yellow": {"height": 585, "foot_y": 685},
}

def remove_white_bg(im: Image.Image) -> Image.Image:
    """Flood-fill background from edges so interior whites (eyes) are preserved."""
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)
    # Candidate background: bright near-white pixels
    is_white = (r > 235) & (g > 235) & (b > 235) & (np.abs(r - g) < 18) & (np.abs(r - b) < 18)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_white[0, x]: bg[0, x] = True; q.append((0, x))
        if is_white[h-1, x]: bg[h-1, x] = True; q.append((h-1, x))
    for y in range(h):
        if is_white[y, 0]: bg[y, 0] = True; q.append((y, 0))
        if is_white[y, w-1]: bg[y, w-1] = True; q.append((y, w-1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and is_white[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    # Soften 1-2px anti-aliased fringe adjacent to bg where pixel is very bright/grayish
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # Check 1-pixel ring around bg
    padded = np.pad(bg, 1, mode='constant', constant_values=True)
    near_bg = (
        padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:] |
        padded[:-2, :-2]  | padded[:-2, 2:]  | padded[2:, :-2]   | padded[2:, 2:]
    ) & (~bg)
    lum = (0.299 * r + 0.587 * g + 0.114 * b)
    # For anti-aliased edge pixels touching bg that are bright (>180), compute proportional alpha & darken slightly toward ink
    fringe = near_bg & (lum > 160) & (np.abs(r - g) < 25) & (np.abs(r - b) < 25)
    # Map lum 160..245 -> alpha 255..0
    a_val = np.clip((245.0 - lum) / (245.0 - 160.0) * 255.0, 0, 255).astype(np.uint8)
    alpha[fringe] = a_val[fringe]
    # Remove white premultiply from fringe pixels (assume dark ink outline color ~25,20,18)
    arr[fringe, 0] = 28
    arr[fringe, 1] = 22
    arr[fringe, 2] = 18

    arr[:, :, 3] = alpha
    return Image.fromarray(arr, "RGBA")

grid_tiles = []
for name, cfg in TARGETS.items():
    raw = Image.open(f"{WORK}/yni-{name}-sheet.jpg")
    cut = remove_white_bg(raw)
    bbox = cut.getbbox()
    cropped = cut.crop(bbox)
    cw, ch = cropped.size
    scale = cfg["height"] / ch
    nw, nh = int(round(cw * scale)), int(round(ch * scale))
    # Also ensure width fits nicely inside 720 (max 680px wide)
    if nw > 680:
        scale = 680 / cw
        nw, nh = int(round(cw * scale)), int(round(ch * scale))
    resized = cropped.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    ox = (720 - nw) // 2
    oy = cfg["foot_y"] - nh
    canvas.paste(resized, (ox, oy), resized)
    canvas.save(f"{WORK}/yni-{name}-norm.png")
    print(f"{name}: orig={raw.size}, crop={cropped.size}, norm_size=({nw},{nh}), offset=({ox},{oy})")

    # Draw grid overlay for joint inspection
    vis = Image.new("RGB", (720, 720), (248, 246, 240))
    vis.paste(canvas, (0, 0), canvas)
    dr = ImageDraw.Draw(vis)
    for x in range(0, 720, 50):
        col = (220, 80, 80) if x % 100 == 0 else (200, 200, 210)
        dr.line([(x, 0), (x, 720)], fill=col, width=1)
        dr.text((x + 2, 4), str(x), fill=(180, 30, 30))
    for y in range(0, 720, 50):
        col = (220, 80, 80) if y % 100 == 0 else (200, 200, 210)
        dr.line([(0, y), (720, y)], fill=col, width=1)
        dr.text((4, y + 2), str(y), fill=(180, 30, 30))
    dr.text((280, 695), f"yni-{name}", fill=(0, 0, 0))
    grid_tiles.append(vis)

# Make 2x2 contact sheet
sheet = Image.new("RGB", (1440, 1440), (255, 255, 255))
sheet.paste(grid_tiles[0], (0, 0))
sheet.paste(grid_tiles[1], (720, 0))
sheet.paste(grid_tiles[2], (0, 720))
sheet.paste(grid_tiles[3], (720, 720))
sheet.save(f"{WORK}/grid_inspect.png")
print("Saved grid_inspect.png")
