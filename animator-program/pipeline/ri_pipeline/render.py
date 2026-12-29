"""Render compiled shots and assemble a scene animatic.

Dialogue may appear as an optional subtitle track and optional audio
files per line. No lip sync. Work files stay under the production
folder, never /tmp.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .paths import GODOT_RIGS, RIGS_DIR


def _which(name: str) -> str | None:
    return shutil.which(name)


def godot_bin() -> str:
    env = os.environ.get("GODOT")
    if env:
        return env
    for cand in ("godot", "godot4"):
        found = shutil.which(cand)
        if found:
            return found
    home = Path.home() / "opt" / "godot"
    if home.exists():
        return str(home)
    return "godot"


def ffmpeg_bin() -> str:
    return os.environ.get("FFMPEG", "ffmpeg")


def _run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"{proc.stdout}\n{proc.stderr}"
        )
    return proc


def render_shot(shot_json: Path, out_mp4: Path, placeholder: bool = True) -> None:
    render_sh = GODOT_RIGS / "render.sh"
    cmd = [
        str(render_sh),
        str(shot_json),
        str(out_mp4),
        "--rigs", str(RIGS_DIR),
    ]
    if placeholder:
        cmd.append("--placeholder")
    env = os.environ.copy()
    env["GODOT"] = godot_bin()
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise SystemExit(
            f"render failed for {shot_json.name}:\n{proc.stdout}\n{proc.stderr}"
        )


def _srt_time(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def write_srt(shots: list[dict], path: Path) -> None:
    """shots: list of compiled shot dicts in play order, with duration + dialogue."""
    lines = []
    t = 0.0
    idx = 1
    for shot in shots:
        dur = float(shot.get("duration") or 0)
        dialogue = shot.get("dialogue") or []
        if dialogue:
            slot = dur / len(dialogue)
            for i, line in enumerate(dialogue):
                start = t + i * slot
                end = t + (i + 1) * slot
                speaker = line.get("character") or ""
                text = line.get("line") or ""
                paren = line.get("parenthetical")
                body = f"{speaker}: {text}" if speaker else text
                if paren:
                    body = f"{speaker}: ({paren}) {text}"
                lines.append(str(idx))
                lines.append(f"{_srt_time(start)} --> {_srt_time(end)}")
                lines.append(body)
                lines.append("")
                idx += 1
        t += dur
    path.write_text("\n".join(lines), encoding="utf-8")


def _concat_mp4(clips: list[Path], dest: Path) -> None:
    lst = dest.with_suffix(".concat.txt")
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in clips), encoding="utf-8")
    _run([
        ffmpeg_bin(), "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c", "copy", str(dest),
    ])
    lst.unlink(missing_ok=True)


def _probe_duration(path: Path) -> float:
    proc = subprocess.run(
        [os.environ.get("FFPROBE", "ffprobe"), "-v", "error",
         "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        return 0.0
    try:
        return float(proc.stdout.strip())
    except ValueError:
        return 0.0


def mix_audio(video: Path, shots: list[dict], audio_dir: Path, dest: Path) -> bool:
    """Lay optional per-line audio onto the animatic. Returns True if mixed."""
    events = []
    t = 0.0
    for shot in shots:
        dur = float(shot.get("duration") or 0)
        dialogue = shot.get("dialogue") or []
        slot = dur / max(len(dialogue), 1)
        for i, line in enumerate(dialogue):
            audio = line.get("audio")
            candidates = []
            if audio:
                candidates.append(Path(audio) if Path(audio).is_absolute() else audio_dir / audio)
            lid = line.get("id")
            if lid:
                for ext in (".wav", ".mp3", ".ogg", ".m4a"):
                    candidates.append(audio_dir / f"{lid}{ext}")
            found = next((p for p in candidates if p and Path(p).exists()), None)
            if found:
                events.append((t + i * slot, Path(found)))
        t += dur
    if not events:
        shutil.copy2(video, dest)
        return False

    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-i", str(video)]
    filters = []
    labels = []
    for i, (start, path) in enumerate(events):
        cmd.extend(["-i", str(path)])
        delay_ms = int(round(start * 1000))
        filters.append(f"[{i+1}:a]adelay={delay_ms}|{delay_ms},apad[a{i}]")
        labels.append(f"[a{i}]")
    mix = "".join(labels) + f"amix=inputs={len(events)}:normalize=0[aout]"
    filter_complex = ";".join(filters) + ";" + mix
    cmd.extend([
        "-filter_complex", filter_complex,
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-shortest",
        str(dest),
    ])
    _run(cmd)
    return True


def attach_subtitles(video: Path, srt: Path, dest: Path) -> None:
    _run([
        ffmpeg_bin(), "-y", "-loglevel", "error",
        "-i", str(video), "-i", str(srt),
        "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng",
        str(dest),
    ])


def render_production(
    production: Path,
    placeholder: bool = True,
    subtitles: bool = True,
    draft: bool = False,
) -> Path:
    shots_dir = production / "render" / "shots"
    shot_files = sorted(shots_dir.glob("*.json"))
    if not shot_files:
        raise SystemExit(f"No compiled shots in {shots_dir}. Run the compile step first.")

    clips_dir = production / "render" / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    compiled = []
    clips = []
    for sj in shot_files:
        doc = json.loads(sj.read_text())
        compiled.append(doc)
        mp4 = clips_dir / (sj.stem + ".mp4")
        render_shot(sj, mp4, placeholder=placeholder)
        clips.append(mp4)

    animatic = production / "render" / "animatic.mp4"
    if len(clips) == 1:
        shutil.copy2(clips[0], animatic)
    else:
        _concat_mp4(clips, animatic)

    srt = production / "render" / "animatic.srt"
    write_srt(compiled, srt)

    audio_dir = production / "audio"
    mixed = production / "render" / "animatic-audio.mp4"
    had_audio = mix_audio(animatic, compiled, audio_dir, mixed)
    picture = mixed if had_audio else animatic

    final = production / "render" / "animatic-final.mp4"
    if subtitles and srt.stat().st_size > 0:
        try:
            attach_subtitles(picture, srt, final)
        except SystemExit:
            # mov_text can fail on some ffmpeg builds; keep the picture and sidecar
            shutil.copy2(picture, final)
    else:
        shutil.copy2(picture, final)
    return final
