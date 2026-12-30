"""Split-screen composite: several panels, each framing its own performer."""

from __future__ import annotations

from pathlib import Path

from .paths import STUDIO_DIR
from .yamlio import load_yaml

LAYOUTS_PATH = STUDIO_DIR / "split-layouts.yaml"


def load_layouts(path: Path = LAYOUTS_PATH) -> dict:
    data = load_yaml(path) if path.exists() else {}
    return data.get("layouts") or {}


def resolve_layout(name: str, layouts: dict | None = None) -> dict:
    layouts = layouts if layouts is not None else load_layouts()
    if name not in layouts:
        raise SystemExit(
            f"unknown split-screen layout '{name}'. Known: {', '.join(sorted(layouts)) or '(none)'}"
        )
    return layouts[name]


def panel_boxes(layout: dict) -> list[tuple[int, int, int, int]]:
    """Return (x, y, w, h) for each panel, even dimensions for H.264."""
    width, height = layout.get("size") or [1280, 720]
    cols = int(layout.get("columns") or 1)
    rows = int(layout.get("rows") or 1)
    gap = int(layout.get("gap") or 0)
    inner_w = width - gap * (cols + 1)
    inner_h = height - gap * (rows + 1)
    pw = inner_w // cols
    ph = inner_h // rows
    pw -= pw % 2
    ph -= ph % 2
    boxes = []
    for r in range(rows):
        for c in range(cols):
            x = gap + c * (pw + gap)
            y = gap + r * (ph + gap)
            boxes.append((x, y, pw, ph))
    return boxes


def composite_panel_frames(
    panel_frame_dirs: list[Path],
    dest_dir: Path,
    layout: dict,
) -> int:
    from PIL import Image, ImageDraw

    boxes = panel_boxes(layout)
    if len(panel_frame_dirs) > len(boxes):
        raise SystemExit(
            f"layout has {len(boxes)} panels but {len(panel_frame_dirs)} panel renders were given"
        )
    width, height = layout.get("size") or [1280, 720]
    border = layout.get("border") or "#1a120c"
    series = []
    for folder in panel_frame_dirs:
        frames = sorted(folder.glob("frame_*.png"))
        if not frames:
            raise SystemExit(f"no frames in {folder}")
        series.append(frames)
    count = min(len(s) for s in series)
    dest_dir.mkdir(parents=True, exist_ok=True)
    for old in dest_dir.glob("frame_*.png"):
        old.unlink()
    for i in range(count):
        canvas = Image.new("RGB", (int(width), int(height)), border)
        draw = ImageDraw.Draw(canvas)
        for p, frames in enumerate(series):
            x, y, w, h = boxes[p]
            im = Image.open(frames[i]).convert("RGB")
            im = im.resize((w, h), resample=Image.Resampling.BICUBIC)
            canvas.paste(im, (x, y))
            im.close()
            draw.rectangle([x, y, x + w - 1, y + h - 1], outline=border, width=3)
            inner = layout.get("inner_border")
            if inner:
                draw.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], outline=inner, width=2)
        canvas.save(dest_dir / f"frame_{i:05d}.png")
    return count
