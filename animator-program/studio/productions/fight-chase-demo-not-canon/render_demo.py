#!/usr/bin/env python3
"""Short fight and chase demo. TEST stand-ins are labeled on screen.

Fight uses the existing YNI rigs. Chase vehicles are drawn stand-ins,
not new character rigs.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ANIMATOR = HERE.parents[2]
sys.path.insert(0, str(ANIMATOR / "pipeline"))

from ri_pipeline.animate import compile_animate, render_shot_keep_frames  # noqa: E402
from ri_pipeline.camera import apply_camera_to_frames  # noqa: E402
from ri_pipeline.motion import wheel_degrees  # noqa: E402
from ri_pipeline.paths import RIGS_DIR  # noqa: E402

OUT = Path("/opt/cursor/artifacts/fight-chase-demo-not-canon.mp4")
FPS = 24
W, H = 1280, 720


def write_fight_shot() -> Path:
    beats = HERE / "beats"
    beats.mkdir(parents=True, exist_ok=True)
    (beats / "scene-01.yaml").write_text(
        """scene: 1
heading: TEST FIGHT
location: love-note-stage
shots:
- id: '1.1'
  duration: 4.0
  fps: 24
  location: love-note-stage
  camera: hold
  characters:
  - name: BLUE
    rig: yni-blue
    placement: left
    action: hit
    facing: right
    side_lock: right
  - name: RED
    rig: yni-red
    placement: right
    action: hit-react
    facing: left
    side_lock: left
    contact: 0.21
  framing: two-shot
""",
        encoding="utf-8",
    )
    written, issues = compile_animate(HERE, draft=True)
    if not written:
        raise SystemExit(f"fight compile failed: {issues}")
    return written[0]


def render_fight(shot_json: Path) -> Path:
    frames = HERE / "render" / "fight-frames"
    cam = HERE / "render" / "fight-cam"
    raw = HERE / "render" / "fight-raw.mp4"
    frames.mkdir(parents=True, exist_ok=True)
    render_shot_keep_frames(shot_json, raw, frames, placeholder=False)
    apply_camera_to_frames(
        frames, cam, "hold", FPS, 4.0,
        subjects=None, canvas=[1280, 720],
    )
    return cam


def _label(draw: ImageDraw.ImageDraw, text: str) -> None:
    draw.rectangle((16, 16, 520, 52), fill=(20, 28, 48))
    draw.text((24, 24), text, fill=(255, 220, 120))


def chase_frames(dest: Path, seconds: float = 8.0) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    n = int(seconds * FPS)
    radius = 18
    impact_t = 5.0
    for i in range(n):
        t = i / FPS
        # Lead travels left to right. Camera lags 0.3s.
        lead_x = 180 + t * 90
        chase_x = 40 + t * 90
        cam = 180 + max(0.0, t - 0.3) * 90
        shake = 0.0
        if 0.0 <= t - impact_t <= 0.18:
            shake = 10 * (1.0 - (t - impact_t) / 0.18)
        img = Image.new("RGB", (W, H), (126, 184, 214))
        draw = ImageDraw.Draw(img)
        # Parallax layers at house rates.
        for rate, color, y, h in (
            (0.15, (90, 140, 170), 80, 180),
            (0.50, (70, 120, 150), 260, 80),
            (1.00, (92, 78, 58), 520, 140),
            (1.55, (60, 90, 50), 640, 80),
        ):
            offset = -((cam * rate) % 160)
            x = offset
            while x < W:
                draw.rectangle((x, y, x + 70, y + h), fill=color)
                x += 160
        def car(x, body, detached=False):
            sx = x - cam + 420 + shake
            draw.rectangle((sx, 470, sx + 150, 530), fill=body, outline=(20, 28, 48), width=3)
            for wx in (sx + 28, sx + 118):
                ang = math.radians(wheel_degrees(x, radius))
                draw.ellipse((wx - radius, 520, wx + radius, 520 + radius * 2), outline=(20, 28, 48), width=3)
                draw.line((wx, 520 + radius, wx + radius * math.cos(ang), 520 + radius + radius * math.sin(ang)), fill=(20, 28, 48), width=3)
            if detached:
                dx = sx + 170 + (t - 3.0) * 40
                draw.rectangle((dx, 500, dx + 50, 545), fill=(180, 140, 70), outline=(20, 28, 48), width=3)
        car(chase_x, (176, 64, 64))
        car(lead_x, (48, 92, 168), detached=t >= 3.0)
        _label(draw, "TEST STAND-IN chase — not canon")
        img.save(dest / f"frame_{i:05d}.png")


def encode(fight_dir: Path, chase_dir: Path) -> None:
    lst = HERE / "render" / "concat.txt"
    fight_mp4 = HERE / "render" / "fight.mp4"
    chase_mp4 = HERE / "render" / "chase.mp4"
    for src, dest in ((fight_dir, fight_mp4), (chase_dir, chase_mp4)):
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
            "-i", str(src / "frame_%05d.png"),
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(dest),
        ], check=True)
    lst.write_text(f"file '{fight_mp4}'\nfile '{chase_mp4}'\n", encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(lst), "-c", "copy", str(OUT),
    ], check=True)


def main() -> None:
    shot = write_fight_shot()
    fight = render_fight(shot)
    chase = HERE / "render" / "chase-frames"
    chase_frames(chase)
    encode(fight, chase)
    print(OUT)


if __name__ == "__main__":
    main()
