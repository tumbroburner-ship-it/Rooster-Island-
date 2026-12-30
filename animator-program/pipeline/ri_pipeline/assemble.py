"""Final assembly: picture + score + voice into one MP4."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .render import ffmpeg_bin
from .score import find_track
from .voice import mix_voice_over_score, mix_voice_stem


def _probe_duration(path: Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(proc.stdout.strip())
    except ValueError:
        return 0.0


def assemble_production(production: Path) -> Path:
    picture = production / "render" / "picture.mp4"
    if not picture.exists():
        # fall back to the earlier animatic path
        alt = production / "render" / "animatic-final.mp4"
        if alt.exists():
            picture = alt
        else:
            raise SystemExit(f"No picture in {production / 'render'}. Run the animate stage first.")

    voice = production / "audio" / "mix" / "voice.wav"
    if not voice.exists():
        mix_voice_stem(production)
    mix = production / "audio" / "mix" / "voice-over-score.wav"
    if not mix.exists():
        mix_voice_over_score(production)

    score = find_track(production)
    dest = production / "render" / "final.mp4"
    dest.parent.mkdir(parents=True, exist_ok=True)

    duration = _probe_duration(picture)
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-i", str(picture)]
    if mix.exists():
        cmd.extend(["-i", str(mix)])
        cmd.extend([
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest",
        ])
    elif score is not None:
        cmd.extend(["-i", str(score)])
        cmd.extend([
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest",
        ])
    else:
        cmd.extend(["-c:v", "copy", "-an"])
    cmd.append(str(dest))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"assemble failed:\n{proc.stdout}\n{proc.stderr}")

    report = {
        "picture": str(picture),
        "mix": str(mix) if mix.exists() else None,
        "score": str(score) if score else None,
        "final": str(dest),
        "duration": _probe_duration(dest) or duration,
    }
    (production / "render" / "assemble.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return dest
