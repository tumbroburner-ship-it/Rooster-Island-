"""Apply authored camera moves, freeze, and fade to rendered frames.

Working, local, deterministic. Uses Pillow. Does not invent a move:
unknown names fail. Frames stay under the production folder.
"""

from __future__ import annotations

from pathlib import Path

from .paths import STUDIO_DIR
from .yamlio import load_yaml

MOVES_PATH = STUDIO_DIR / "camera-moves.yaml"


def load_moves(path: Path = MOVES_PATH) -> dict:
    return load_yaml(path) if path.exists() else {"moves": {}, "output_size": [1280, 720]}


def ease(kind: str, u: float) -> float:
    u = 0.0 if u < 0 else 1.0 if u > 1 else u
    kind = (kind or "smooth").lower()
    if kind == "linear":
        return u
    if kind == "in":
        return u * u
    if kind == "out":
        return 1.0 - (1.0 - u) * (1.0 - u)
    if kind == "hold":
        return 0.0 if u < 1.0 else 1.0
    # smoothstep
    return u * u * (3.0 - 2.0 * u)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def resolve_move(spec, catalog: dict | None = None) -> dict:
    catalog = catalog or load_moves()
    moves = catalog.get("moves") or {}
    if spec is None or spec == "":
        spec = "hold"
    if isinstance(spec, str):
        name = spec
        authored = moves.get(name)
        if authored is None:
            raise SystemExit(f"unknown camera move '{name}'")
        return {
            "move": name,
            "start": dict(authored["start"]),
            "end": dict(authored["end"]),
            "ease": "smooth",
        }
    if isinstance(spec, dict):
        name = spec.get("move") or spec.get("name") or "hold"
        authored = moves.get(name)
        if authored is None:
            raise SystemExit(f"unknown camera move '{name}'")
        start = dict(authored["start"])
        end = dict(authored["end"])
        start.update(spec.get("start") or {})
        end.update(spec.get("end") or {})
        return {
            "move": name,
            "start": start,
            "end": end,
            "ease": spec.get("ease") or "smooth",
            "lag": spec.get("lag"),
            "shake": spec.get("shake"),
            "impacts": spec.get("impacts") or [],
            "start_time": spec.get("start"),
            "end_time": spec.get("end"),
        }
    raise SystemExit(f"camera spec must be a name or object, not {type(spec)}")


def _impact_shake(t: float, impacts: list, amount: float) -> dict:
    """Shake only near an impact, then settle. amount is a fraction of the frame."""
    for hit in impacts:
        dt = t - float(hit)
        if 0.0 <= dt <= 0.18:
            falloff = 1.0 - dt / 0.18
            return {"x_shake": amount * falloff, "y_shake": -amount * 0.6 * falloff}
    return {}


def window_at(move: dict, u: float) -> dict:
    e = ease(move.get("ease") or "smooth", u)
    start, end = move["start"], move["end"]
    return {
        "zoom": _lerp(float(start["zoom"]), float(end["zoom"]), e),
        "x": _lerp(float(start["x"]), float(end["x"]), e),
        "y": _lerp(float(start["y"]), float(end["y"]), e),
    }


def contain_subjects(win: dict, canvas: list[int], boxes: list[tuple[float, float, float, float]]) -> dict:
    """Keep authored camera motion, but do not crop a subject's head or body."""
    boxes = [b for b in boxes if b]
    if not boxes:
        return win
    w, h = float(canvas[0]), float(canvas[1])
    left = min(b[0] for b in boxes) - 16
    top = min(b[1] for b in boxes) - 16
    right = max(b[2] for b in boxes) + 16
    bottom = max(b[3] for b in boxes) + 8
    need_w = max(1.0, right - left)
    need_h = max(1.0, bottom - top)
    max_zoom = min(w / need_w, h / need_h)
    out = dict(win)
    out["zoom"] = min(float(win["zoom"]), max_zoom)
    cw, ch = w / out["zoom"], h / out["zoom"]
    cx = (left + right) / 2.0
    cy = (top + bottom) / 2.0
    out["x"] = min(max(cx / w, (cw / 2.0) / w), 1.0 - (cw / 2.0) / w)
    out["y"] = min(max(cy / h, (ch / 2.0) / h), 1.0 - (ch / 2.0) / h)
    # Preserve a readable pan by keeping some of the authored x shift when it still fits.
    authored_cx = float(win["x"]) * w
    if left >= authored_cx - cw / 2.0 and right <= authored_cx + cw / 2.0:
        out["x"] = float(win["x"])
    return out


def crop_frame(image, win: dict, out_size: tuple[int, int]):
    from PIL import Image

    w, h = image.size
    zoom = max(float(win["zoom"]), 1e-6)
    cw = w / zoom
    ch = h / zoom
    cx = float(win["x"]) * w
    cy = float(win["y"]) * h
    left = cx - cw / 2.0 + float(win.get("x_shake") or 0.0) * w
    top = cy - ch / 2.0 + float(win.get("y_shake") or 0.0) * h
    # Keep the window on the canvas.
    if left < 0:
        left = 0
    if top < 0:
        top = 0
    if left + cw > w:
        left = w - cw
    if top + ch > h:
        top = h - ch
    box = (left, top, left + cw, top + ch)
    cropped = image.resize(out_size, resample=Image.Resampling.BICUBIC, box=box)
    return cropped


def apply_camera_to_frames(
    frames_dir: Path,
    dest_dir: Path,
    move_spec,
    fps: float,
    duration: float,
    freeze: dict | None = None,
    fade: dict | None = None,
    catalog: dict | None = None,
    subjects: list | None = None,
    canvas: list | None = None,
) -> tuple[int, float]:
    """Read frame_*.png, write camera-passed frames. Returns (count, duration)."""
    from PIL import Image, ImageEnhance

    catalog = catalog or load_moves()
    out_size = tuple(catalog.get("output_size") or [1280, 720])
    frames = sorted(frames_dir.glob("frame_*.png"))
    if not frames:
        raise SystemExit(f"no frames in {frames_dir}")

    move = resolve_move(move_spec, catalog)
    dest_dir.mkdir(parents=True, exist_ok=True)
    for old in dest_dir.glob("frame_*.png"):
        old.unlink()

    freeze_at = None
    hold_s = 0.0
    if freeze:
        if freeze.get("at") is not None:
            freeze_at = float(freeze["at"])
        hold_s = float(freeze.get("hold") or freeze.get("duration") or 0.0)
        if freeze.get("hold_beats") is not None and freeze.get("hold") is None:
            # hold_beats converted earlier into hold seconds when a grid exists
            pass

    fade_s = 0.0
    if fade:
        fade_s = float(fade.get("duration") or 0.0)

    # Load source frames
    images = [Image.open(p).convert("RGB") for p in frames]
    src_count = len(images)
    src_duration = duration if duration > 0 else (src_count - 1) / float(fps)

    # Build timeline of source indices, inserting freeze holds.
    timeline: list[int] = list(range(src_count))
    if freeze_at is not None:
        freeze_idx = min(src_count - 1, max(0, int(round(freeze_at * fps))))
        hold_frames = int(round(hold_s * fps))
        timeline = list(range(freeze_idx + 1)) + [freeze_idx] * hold_frames + list(
            range(freeze_idx + 1, src_count)
        )

    out_count = len(timeline)
    out_duration = (out_count - 1) / float(fps) if out_count else 0.0
    fade_start = max(0.0, out_duration - fade_s) if fade_s > 0 else None

    for i, src_i in enumerate(timeline):
        t = i / float(fps)
        u = 0.0 if src_duration <= 0 else min(1.0, (src_i / float(fps)) / src_duration)
        win = window_at(move, u)
        if move.get("lag"):
            lag_u = max(0.0, u - float(move["lag"]))
            win = window_at(move, lag_u)
        if move.get("shake") and move.get("impacts"):
            win = dict(win)
            win.update(_impact_shake(t, move.get("impacts") or [], float(move.get("shake") or 0.0)))
        if subjects and canvas:
            win = contain_subjects(win, canvas, subjects)
        framed = crop_frame(images[src_i], win, out_size)
        if fade_start is not None and t >= fade_start and fade_s > 0:
            fade_u = min(1.0, (t - fade_start) / fade_s)
            framed = ImageEnhance.Brightness(framed).enhance(1.0 - fade_u)
        framed.save(dest_dir / f"frame_{i:05d}.png")

    for im in images:
        im.close()
    return out_count, out_duration
