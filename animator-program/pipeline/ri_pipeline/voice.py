"""Voice punch-ins: per-line takes, single-line replace, mix over score.

Working:
  - store takes per dialogue line
  - replace one line without touching the others
  - placeholder tones for samples
  - mix current takes onto a voice stem

Optional hooks (interface / run-if-present):
  - Chatterbox via voice-cloner/clone_speak.py
  - Rhubarb lip-sync timing if the `rhubarb` binary is on PATH
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .audio_wav import synth_placeholder_line, wav_duration
from .beats import load_beat_sheets
from .paths import ANIMATOR_DIR
from .render import ffmpeg_bin
from .score import find_track, load_grid
from .yamlio import dump_yaml, load_yaml

CLONE_SCRIPT = ANIMATOR_DIR.parent / "voice-cloner" / "clone_speak.py"


def voice_root(production: Path) -> Path:
    return production / "audio" / "voice"


def line_dir(production: Path, line_id: str) -> Path:
    return voice_root(production) / line_id


def manifest_path(production: Path) -> Path:
    return voice_root(production) / "manifest.yaml"


def load_manifest(production: Path) -> dict:
    path = manifest_path(production)
    if path.exists():
        return load_yaml(path)
    return {"lines": {}}


def save_manifest(production: Path, manifest: dict) -> None:
    dump_yaml(manifest_path(production), manifest, header="Voice takes. current names the take in use.")


def iter_lines(production: Path) -> list[dict]:
    lines = []
    for sheet in load_beat_sheets(production):
        for shot in sheet.get("shots") or []:
            for line in shot.get("dialogue") or []:
                item = dict(line)
                item["shot_id"] = shot.get("id")
                item["scene"] = sheet.get("scene")
                lines.append(item)
    return lines


def current_take_path(production: Path, line_id: str) -> Path | None:
    manifest = load_manifest(production)
    info = (manifest.get("lines") or {}).get(line_id) or {}
    current = info.get("current")
    folder = line_dir(production, line_id)
    if current:
        cand = folder / current
        if cand.exists():
            return cand
    for ext in (".wav", ".mp3", ".ogg"):
        cand = folder / f"current{ext}"
        if cand.exists():
            return cand
        cand = production / "audio" / f"{line_id}{ext}"
        if cand.exists():
            return cand
    return None


def add_take(production: Path, line_id: str, src: Path, label: str | None = None) -> Path:
    if not src.exists():
        raise SystemExit(f"take not found: {src}")
    folder = line_dir(production, line_id)
    takes = folder / "takes"
    takes.mkdir(parents=True, exist_ok=True)
    existing = sorted(takes.glob("take-*"))
    n = len(existing) + 1
    dest = takes / f"take-{n:03d}{src.suffix.lower() or '.wav'}"
    shutil.copy2(src, dest)
    current = folder / f"current{dest.suffix}"
    shutil.copy2(dest, current)
    manifest = load_manifest(production)
    lines = manifest.setdefault("lines", {})
    entry = lines.setdefault(line_id, {"takes": []})
    entry.setdefault("takes", []).append(dest.name)
    entry["current"] = current.name
    if label:
        entry["label"] = label
    save_manifest(production, manifest)
    return current


def replace_line(production: Path, line_id: str, src: Path) -> Path:
    """Punch in a new take for one line. Other lines stay as they are."""
    known = {str(line.get("id")) for line in iter_lines(production)}
    if line_id not in known:
        raise SystemExit(f"unknown line id '{line_id}'. Known: {', '.join(sorted(known)) or '(none)'}")
    before = {
        lid: current_take_path(production, lid)
        for lid in known
        if lid != line_id
    }
    current = add_take(production, line_id, src, label="punch-in")
    for lid, path in before.items():
        now = current_take_path(production, lid)
        if path is None and now is None:
            continue
        if path is not None and now is not None and path.resolve() == now.resolve():
            continue
        if path != now:
            raise SystemExit(f"replace_line mutated another line ({lid}); aborting")
    return current


def write_placeholder_takes(production: Path) -> list[Path]:
    written = []
    work = production / "audio" / "voice" / "_placeholders"
    work.mkdir(parents=True, exist_ok=True)
    for i, line in enumerate(iter_lines(production)):
        lid = str(line.get("id"))
        if current_take_path(production, lid):
            continue
        freq = 330.0 + (i * 40.0)
        src = work / f"{lid}.wav"
        synth_placeholder_line(src, freq=freq, duration=0.65)
        written.append(add_take(production, lid, src, label="placeholder"))
    return written


def clone_line(production: Path, line_id: str, ref: Path, device: str = "cpu") -> Path:
    """Optional Chatterbox hook. Requires the existing cloner script and model."""
    if not CLONE_SCRIPT.exists():
        raise SystemExit(f"voice cloner script missing: {CLONE_SCRIPT}")
    lines = {str(l.get("id")): l for l in iter_lines(production)}
    if line_id not in lines:
        raise SystemExit(f"unknown line id '{line_id}'")
    text = lines[line_id].get("line") or ""
    if not text:
        raise SystemExit(f"line {line_id} has no text")
    out = line_dir(production, line_id) / "clone-out.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "python3", str(CLONE_SCRIPT),
        "--ref", str(ref),
        "--text", text,
        "--out", str(out),
        "--device", device,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(
            "Chatterbox hook failed (model or deps missing). "
            f"The hook is wired; this environment did not run a clone.\n{proc.stderr}"
        )
    return add_take(production, line_id, out, label="chatterbox")


def rhubarb_line(production: Path, line_id: str) -> Path | None:
    """Optional lip-sync timing. Runs only if the rhubarb binary is present."""
    binary = shutil.which(os.environ.get("RHUBARB", "rhubarb"))
    take = current_take_path(production, line_id)
    if take is None:
        return None
    dest = line_dir(production, line_id) / "rhubarb.json"
    if not binary:
        note = {
            "status": "skipped",
            "reason": "rhubarb binary not installed",
            "line": line_id,
            "note": "Timing only. Mouth art must be authored; this hook does not invent shapes.",
        }
        dest.write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")
        return dest
    proc = subprocess.run(
        [binary, "-f", "json", "-o", str(dest), str(take)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"rhubarb failed for {line_id}:\n{proc.stderr}")
    return dest


def _timeline(production: Path) -> list[dict]:
    path = production / "render" / "timeline.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        return list(data.get("shots") or [])
    # Fall back to beat-sheet durations in play order.
    shots = []
    t = 0.0
    for sheet in load_beat_sheets(production):
        for shot in sheet.get("shots") or []:
            dur = float(shot.get("duration") or 0)
            shots.append({
                "shot_id": shot.get("id"),
                "start": t,
                "duration": dur,
                "dialogue": shot.get("dialogue") or [],
            })
            t += dur
    return shots


def mix_voice_stem(production: Path) -> Path:
    events = []
    for shot in _timeline(production):
        dialogue = shot.get("dialogue") or []
        if not dialogue:
            continue
        start = float(shot.get("start") or 0)
        dur = float(shot.get("duration") or 0)
        slot = dur / max(len(dialogue), 1)
        for i, line in enumerate(dialogue):
            lid = str(line.get("id"))
            take = current_take_path(production, lid)
            if take:
                events.append((start + i * slot, take, lid))
    dest = production / "audio" / "mix" / "voice.wav"
    dest.parent.mkdir(parents=True, exist_ok=True)
    timeline = _timeline(production)
    total = 0.0
    if timeline:
        last = timeline[-1]
        total = float(last.get("start") or 0) + float(last.get("duration") or 0)
    if total <= 0:
        total = 1.0
    if not events:
        from .audio_wav import write_wav
        write_wav(dest, [0.0] * int(22050 * total), 22050)
        return dest

    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error"]
    filters = []
    labels = []
    for i, (start, path, _lid) in enumerate(events):
        cmd.extend(["-i", str(path)])
        delay_ms = int(round(start * 1000))
        # apad without a length never ends; pad only to the picture duration.
        filters.append(
            f"[{i}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total:.4f}[a{i}]"
        )
        labels.append(f"[a{i}]")
    mix = "".join(labels) + f"amix=inputs={len(events)}:normalize=0:dropout_transition=0[aout]"
    cmd.extend([
        "-filter_complex", ";".join(filters) + ";" + mix,
        "-map", "[aout]",
        "-t", f"{total:.4f}",
        str(dest),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"voice mix failed:\n{proc.stdout}\n{proc.stderr}")
    return dest


def mix_voice_over_score(production: Path) -> Path:
    voice = production / "audio" / "mix" / "voice.wav"
    if not voice.exists():
        voice = mix_voice_stem(production)
    score = find_track(production)
    dest = production / "audio" / "mix" / "voice-over-score.wav"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if score is None:
        shutil.copy2(voice, dest)
        return dest
    timeline = _timeline(production)
    total = 0.0
    if timeline:
        last = timeline[-1]
        total = float(last.get("start") or 0) + float(last.get("duration") or 0)
    if total <= 0:
        try:
            total = wav_duration(voice)
        except Exception:
            total = 1.0
    cmd = [
        ffmpeg_bin(), "-y", "-loglevel", "error",
        "-i", str(score), "-i", str(voice),
        "-filter_complex",
        "[0:a]aformat=sample_fmts=fltp:channel_layouts=mono,volume=0.7,apad=whole_dur={dur}[s];"
        "[1:a]aformat=sample_fmts=fltp:channel_layouts=mono,volume=1.0,apad=whole_dur={dur}[v];"
        "[s][v]amix=inputs=2:normalize=0:dropout_transition=0[aout]".format(dur=f"{total:.4f}"),
        "-map", "[aout]",
        "-t", f"{total:.4f}",
        str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"score mix failed:\n{proc.stdout}\n{proc.stderr}")
    return dest


def run_voice(
    production: Path,
    placeholder: bool = False,
    replace: str | None = None,
    take: Path | None = None,
    clone: str | None = None,
    ref: Path | None = None,
    lipsync: bool = False,
    mix: bool = True,
) -> dict:
    voice_root(production).mkdir(parents=True, exist_ok=True)
    result = {"takes": [], "replaced": None, "cloned": None, "lipsync": []}
    if placeholder:
        result["takes"] = [str(p) for p in write_placeholder_takes(production)]
    if replace:
        if take is None:
            raise SystemExit("--replace needs --take FILE")
        result["replaced"] = str(replace_line(production, replace, take))
    if clone:
        if ref is None:
            raise SystemExit("--clone needs --ref WAV")
        result["cloned"] = str(clone_line(production, clone, ref))
    if lipsync:
        for line in iter_lines(production):
            path = rhubarb_line(production, str(line.get("id")))
            if path:
                result["lipsync"].append(str(path))
    if mix:
        result["voice_stem"] = str(mix_voice_stem(production))
        result["mix"] = str(mix_voice_over_score(production))
    return result
