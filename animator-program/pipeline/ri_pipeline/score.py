"""Score stage: attach a track, derive a beat grid, snap beats/bars.

Working:
  - copy an approved track into the production
  - derive a beat grid with librosa when installed
  - manual BPM fallback
  - snap shot timing expressed in beats or bars onto the grid

Interface only:
  - ACE-Step generation hook (writes a job spec; does not run the model)
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .audio_wav import wav_duration
from .beats import load_beat_sheets
from .paths import production_dir
from .yamlio import dump_yaml, load_yaml

AUDIO_EXTS = (".wav", ".mp3", ".ogg", ".flac", ".m4a")


class ScoreError(SystemExit):
    pass


def score_dir(production: Path) -> Path:
    return production / "score"


def score_yaml_path(production: Path) -> Path:
    return score_dir(production) / "score.yaml"


def grid_path(production: Path) -> Path:
    return score_dir(production) / "beat-grid.yaml"


def load_score(production: Path) -> dict:
    path = score_yaml_path(production)
    return load_yaml(path) if path.exists() else {}


def load_grid(production: Path) -> dict:
    path = grid_path(production)
    return load_yaml(path) if path.exists() else {}


def find_track(production: Path, explicit: Path | None = None) -> Path | None:
    if explicit is not None:
        return explicit if explicit.exists() else None
    score = load_score(production)
    named = score.get("track")
    if named:
        cand = Path(named)
        if not cand.is_absolute():
            cand = production / named
        if cand.exists():
            return cand
    folder = score_dir(production)
    if folder.exists():
        for ext in AUDIO_EXTS:
            hits = sorted(folder.glob(f"*{ext}"))
            if hits:
                return hits[0]
    audio = production / "audio"
    for name in ("score.wav", "score.mp3", "track.wav", "track.mp3"):
        cand = audio / name
        if cand.exists():
            return cand
    return None


def _probe_duration(path: Path) -> float:
    if path.suffix.lower() == ".wav":
        try:
            return wav_duration(path)
        except Exception:
            pass
    try:
        import librosa
        return float(librosa.get_duration(path=str(path)))
    except Exception:
        return 0.0


def manual_grid(
    bpm: float,
    duration: float,
    beats_per_bar: int = 4,
    first_beat: float = 0.0,
) -> dict:
    if bpm <= 0:
        raise ScoreError("BPM must be > 0")
    beat = 60.0 / float(bpm)
    times = []
    t = float(first_beat)
    # Include every beat whose time is still inside the track, plus one
    # tail beat so a section that ends on the last bar line can snap.
    while t <= duration + 1e-6:
        times.append(round(t, 6))
        t += beat
    if not times:
        times = [round(float(first_beat), 6)]
    bars = []
    for i, bt in enumerate(times):
        if i % beats_per_bar == 0:
            bars.append({"bar": len(bars) + 1, "beat_index": i, "t": bt})
    return {
        "source": "manual",
        "bpm": round(float(bpm), 4),
        "beats_per_bar": int(beats_per_bar),
        "first_beat": round(float(first_beat), 6),
        "duration": round(float(duration), 6),
        "beats": times,
        "bars": bars,
    }


def librosa_grid(path: Path, beats_per_bar: int = 4, bpm_hint: float | None = None) -> dict:
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    duration = float(len(y) / sr) if sr else 0.0
    tempo, beat_frames = librosa.beat.beat_track(
        y=y, sr=sr, start_bpm=float(bpm_hint) if bpm_hint else 120.0
    )
    if isinstance(tempo, (list, tuple, np.ndarray)):
        tempo = float(np.atleast_1d(tempo)[0])
    else:
        tempo = float(tempo)
    times = [round(float(t), 6) for t in librosa.frames_to_time(beat_frames, sr=sr)]
    if not times:
        raise ScoreError("librosa found no beats; pass --bpm for a manual grid")
    first = times[0]
    bars = []
    for i, bt in enumerate(times):
        if i % beats_per_bar == 0:
            bars.append({"bar": len(bars) + 1, "beat_index": i, "t": bt})
    return {
        "source": "librosa",
        "bpm": round(tempo, 4),
        "beats_per_bar": int(beats_per_bar),
        "first_beat": first,
        "duration": round(duration, 6),
        "beats": times,
        "bars": bars,
    }


def beat_to_time(grid: dict, beat_number: float) -> float:
    """beat_number is 1-based (beat 1 = first grid beat). Fractions allowed."""
    beats = list(grid.get("beats") or [])
    if not beats:
        bpm = float(grid.get("bpm") or 120.0)
        first = float(grid.get("first_beat") or 0.0)
        return first + (float(beat_number) - 1.0) * (60.0 / bpm)
    idx = float(beat_number) - 1.0
    if idx <= 0:
        return float(beats[0]) + idx * _beat_len(grid)
    last = len(beats) - 1
    if idx >= last:
        return float(beats[-1]) + (idx - last) * _beat_len(grid)
    lo = int(idx)
    frac = idx - lo
    return float(beats[lo]) + frac * (float(beats[lo + 1]) - float(beats[lo]))


def bar_beat_to_time(grid: dict, bar: int, beat: float = 1.0) -> float:
    bpb = int(grid.get("beats_per_bar") or 4)
    beat_number = (int(bar) - 1) * bpb + float(beat)
    return beat_to_time(grid, beat_number)


def _beat_len(grid: dict) -> float:
    beats = list(grid.get("beats") or [])
    if len(beats) >= 2:
        return float(beats[1]) - float(beats[0])
    bpm = float(grid.get("bpm") or 120.0)
    return 60.0 / bpm


def sections_path(production: Path) -> Path:
    return score_dir(production) / "sections.yaml"


def load_sections(production: Path) -> list[dict]:
    path = sections_path(production)
    if not path.exists():
        score = load_score(production)
        raw = score.get("sections") or []
        return list(raw) if isinstance(raw, list) else []
    data = load_yaml(path)
    if isinstance(data, list):
        return data
    return list(data.get("sections") or [])


def section_by_id(grid: dict, section_id: str | None) -> dict | None:
    if not section_id:
        return None
    for sec in grid.get("sections") or []:
        if str(sec.get("id")) == str(section_id):
            return sec
    return None


def grid_for_shot(grid: dict, shot: dict) -> dict:
    """Use the shot's section grid when present; otherwise the whole-track grid."""
    sec = section_by_id(grid, shot.get("section"))
    if not sec:
        return grid
    # Section-local beat numbers: beat 1 is the first beat of the section.
    local = dict(sec)
    local.setdefault("bpm", sec.get("bpm") or grid.get("bpm"))
    local.setdefault("beats_per_bar", sec.get("beats_per_bar") or grid.get("beats_per_bar") or 4)
    local.setdefault("first_beat", (sec.get("beats") or [sec.get("start") or 0.0])[0])
    return local


def librosa_section_grid(
    path: Path,
    start: float,
    end: float,
    beats_per_bar: int = 4,
    bpm_hint: float | None = None,
) -> dict:
    import librosa
    import numpy as np

    duration = max(0.0, float(end) - float(start))
    y, sr = librosa.load(str(path), sr=22050, mono=True, offset=float(start), duration=duration)
    tempo, beat_frames = librosa.beat.beat_track(
        y=y, sr=sr, start_bpm=float(bpm_hint) if bpm_hint else 120.0
    )
    if isinstance(tempo, (list, tuple, np.ndarray)):
        tempo = float(np.atleast_1d(tempo)[0])
    else:
        tempo = float(tempo)
    times = [round(float(start) + float(t), 6) for t in librosa.frames_to_time(beat_frames, sr=sr)]
    if not times:
        if bpm_hint:
            return manual_grid(bpm_hint, duration, beats_per_bar, first_beat=float(start))
        raise ScoreError("librosa found no beats in a section; set bpm on that section")
    bars = []
    for i, bt in enumerate(times):
        if i % beats_per_bar == 0:
            bars.append({"bar": len(bars) + 1, "beat_index": i, "t": bt})
    return {
        "source": "librosa",
        "bpm": round(tempo, 4),
        "beats_per_bar": int(beats_per_bar),
        "first_beat": times[0],
        "duration": round(duration, 6),
        "start": round(float(start), 6),
        "end": round(float(end), 6),
        "beats": times,
        "bars": bars,
    }


def build_section_grid(
    track: Path,
    sections: list[dict],
    duration: float,
    default_bpm: float | None = None,
    default_beats_per_bar: int = 4,
) -> dict:
    """Build a grid whose tempo and boundaries may change per section."""
    if not sections:
        raise ScoreError("no sections given")
    built = []
    all_beats: list[float] = []
    all_bars: list[dict] = []
    for i, raw in enumerate(sections):
        sec = dict(raw)
        sid = str(sec.get("id") or f"s{i}")
        start = float(sec.get("start") if sec.get("start") is not None else (built[-1]["end"] if built else 0.0))
        if sec.get("end") is not None:
            end = float(sec["end"])
        elif i + 1 < len(sections) and sections[i + 1].get("start") is not None:
            end = float(sections[i + 1]["start"])
        else:
            end = float(duration)
        if end < start:
            raise ScoreError(f"section '{sid}' ends before it starts")
        bpb = int(sec.get("beats_per_bar") or default_beats_per_bar)
        bpm = sec.get("bpm")
        if bpm is None:
            bpm = default_bpm
        first = float(sec.get("first_beat") if sec.get("first_beat") is not None else start)
        if bpm is not None:
            # manual_grid treats duration as an absolute end time on the track.
            local = manual_grid(float(bpm), float(end), bpb, first_beat=first)
            times = [t for t in local["beats"] if start - 1e-6 <= t < end - 1e-9 or abs(t - start) < 1e-6]
            if not times:
                times = [round(first, 6)]
            source = "manual"
            bpm_val = float(bpm)
        else:
            local = librosa_section_grid(track, start, end, bpb, bpm_hint=default_bpm)
            times = list(local["beats"])
            source = "librosa"
            bpm_val = float(local["bpm"])
        bars = []
        for j, bt in enumerate(times):
            if j % bpb == 0:
                bars.append({"bar": len(bars) + 1, "beat_index": j, "t": bt})
        entry = {
            "id": sid,
            "label": sec.get("label") or sid,
            "start": round(start, 6),
            "end": round(end, 6),
            "bpm": round(bpm_val, 4),
            "beats_per_bar": bpb,
            "first_beat": times[0],
            "source": source,
            "beats": times,
            "bars": bars,
        }
        built.append(entry)
        all_beats.extend(times)
        for bar in bars:
            all_bars.append({**bar, "section": sid, "bar": len(all_bars) + 1})
    bpms = [s["bpm"] for s in built]
    return {
        "source": "sections",
        "bpm": bpms[0] if len(set(bpms)) == 1 else None,
        "bpm_varies": len(set(bpms)) > 1,
        "beats_per_bar": default_beats_per_bar,
        "first_beat": all_beats[0] if all_beats else 0.0,
        "duration": round(float(duration), 6),
        "beats": all_beats,
        "bars": all_bars,
        "sections": built,
    }


def duration_from_timing(shot: dict, grid: dict | None) -> float | None:
    """Return seconds for a shot whose timing is in beats or bars."""
    if not grid:
        return None
    local = grid_for_shot(grid, shot)
    if shot.get("duration_beats") is not None:
        n = float(shot["duration_beats"])
        start = 1.0
        if shot.get("start_beat") is not None:
            start = float(shot["start_beat"])
        elif shot.get("start_bar") is not None:
            bpb = int(local.get("beats_per_bar") or 4)
            start = (float(shot["start_bar"]) - 1.0) * bpb + 1.0
        t0 = beat_to_time(local, start)
        t1 = beat_to_time(local, start + n)
        # Section-local grids already store absolute times.
        return max(0.0, t1 - t0)
    if shot.get("duration_bars") is not None:
        bpb = int(local.get("beats_per_bar") or 4)
        return duration_from_timing(
            {**shot, "duration_beats": float(shot["duration_bars"]) * bpb},
            grid,
        )
    return None


def snap_time(grid: dict, seconds: float) -> float:
    beats = list(grid.get("beats") or [])
    if not beats:
        return seconds
    best = min(beats, key=lambda t: abs(float(t) - seconds))
    return float(best)


def attach_track(production: Path, src: Path) -> Path:
    if not src.exists():
        raise ScoreError(f"track not found: {src}")
    dest_dir = score_dir(production)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"track{src.suffix.lower() or '.wav'}"
    if src.resolve() != dest.resolve():
        shutil.copy2(src, dest)
    return dest


def write_ace_step_hook(production: Path, prompt_file: Path | None = None) -> Path:
    """Interface only. Does not run ACE-Step or start a GPU."""
    hook_dir = score_dir(production) / "ace-step-hook"
    hook_dir.mkdir(parents=True, exist_ok=True)
    spec = {
        "engine": "ACE-Step 1.5",
        "license": "MIT",
        "status": "interface_only",
        "note": (
            "This hook records the request. It does not download weights, "
            "start a pod, or invent lyrics. Ryan supplies lyrics and approved "
            "reference audio. GPU generation needs approval, the audit gate, "
            "and a Runpod dry-run first."
        ),
        "prompt_file": str(prompt_file) if prompt_file else None,
        "output": "score/ace-step-hook/generated.wav",
    }
    path = hook_dir / "job.json"
    path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    return path


def snap_beat_sheets(production: Path, grid: dict) -> list[str]:
    notes = []
    beats_dir = production / "beats"
    if not beats_dir.exists():
        return notes
    for path in sorted(beats_dir.glob("scene-*.yaml")):
        sheet = load_yaml(path)
        changed = False
        for shot in sheet.get("shots") or []:
            local = grid_for_shot(grid, shot)
            seconds = duration_from_timing(shot, grid)
            if seconds is None:
                continue
            shot["duration"] = round(seconds, 4)
            shot["duration_snapped"] = True
            changed = True
            notes.append(
                f"scene {sheet.get('scene')} shot {shot.get('id')}: "
                f"snapped duration to {shot['duration']}s"
            )
            for key in ("camera",):
                moves = shot.get(key)
                if isinstance(moves, dict):
                    moves = [moves]
                    shot[key] = moves
                if isinstance(moves, list):
                    for mv in moves:
                        if not isinstance(mv, dict):
                            continue
                        if mv.get("start_beat") is not None:
                            mv["start"] = round(beat_to_time(local, float(mv["start_beat"])), 4)
                        if mv.get("end_beat") is not None:
                            mv["end"] = round(beat_to_time(local, float(mv["end_beat"])), 4)
                        if mv.get("duration_beats") is not None and mv.get("start_beat") is not None:
                            mv["end"] = round(
                                beat_to_time(
                                    local,
                                    float(mv["start_beat"]) + float(mv["duration_beats"]),
                                ),
                                4,
                            )
            freeze = shot.get("freeze")
            if isinstance(freeze, dict) and freeze.get("at_beat") is not None:
                start_beat = float(shot.get("start_beat") or 1.0)
                t0 = beat_to_time(local, start_beat)
                freeze["at"] = round(beat_to_time(local, float(freeze["at_beat"])) - t0, 4)
            fade = shot.get("fade")
            if isinstance(fade, dict) and fade.get("duration_beats") is not None:
                fade["duration"] = round(
                    float(fade["duration_beats"]) * _beat_len(local), 4
                )
        if changed:
            dump_yaml(path, sheet, header=f"Beat sheet for scene {sheet.get('scene')}: {sheet.get('heading', '')}")
    return notes


def run_score(
    production: Path,
    attach: Path | None = None,
    bpm: float | None = None,
    beats_per_bar: int = 4,
    first_beat: float = 0.0,
    generate: bool = False,
    sections: list[dict] | None = None,
) -> dict:
    score_dir(production).mkdir(parents=True, exist_ok=True)
    if generate:
        hook = write_ace_step_hook(production)
        print(f"ACE-Step hook written (interface only): {hook}")

    track = None
    if attach is not None:
        track = attach_track(production, attach)
    else:
        track = find_track(production)
    if track is None:
        raise ScoreError(
            f"No score track in {production}. "
            "Attach one with: ri.py score <name> --attach TRACK"
        )

    duration = _probe_duration(track)
    section_list = sections if sections is not None else load_sections(production)
    grid = None
    method = "manual" if bpm else "librosa"
    if section_list:
        grid = build_section_grid(
            track,
            section_list,
            duration or 0.0,
            default_bpm=bpm,
            default_beats_per_bar=beats_per_bar,
        )
        method = "sections"
    elif bpm is None:
        try:
            grid = librosa_grid(track, beats_per_bar=beats_per_bar)
        except Exception as exc:
            raise ScoreError(
                f"Could not derive a beat grid ({exc}). Pass --bpm for a manual grid."
            ) from exc
    else:
        grid = manual_grid(bpm, duration or 0.0, beats_per_bar, first_beat)
        # If librosa is present, record its estimate beside the manual lock.
        try:
            detected = librosa_grid(track, beats_per_bar=beats_per_bar, bpm_hint=bpm)
            grid["librosa_bpm_estimate"] = detected.get("bpm")
        except Exception:
            grid["librosa_bpm_estimate"] = None

    rel_track = str(track.relative_to(production)) if track.is_relative_to(production) else str(track)
    score_doc = {
        "track": rel_track,
        "duration": grid["duration"],
        "bpm": grid.get("bpm"),
        "bpm_varies": bool(grid.get("bpm_varies")),
        "beats_per_bar": beats_per_bar,
        "grid_source": grid["source"] if method != "manual" else "manual",
        "method_requested": method,
        "sections": [
            {"id": s.get("id"), "start": s.get("start"), "end": s.get("end"), "bpm": s.get("bpm")}
            for s in (grid.get("sections") or [])
        ],
    }
    if section_list and not sections_path(production).exists():
        dump_yaml(
            sections_path(production),
            {"sections": section_list},
            header="Section boundaries and per-section tempo. Edit and re-run score.",
        )
    dump_yaml(score_yaml_path(production), score_doc, header="Score attached to this production.")
    dump_yaml(grid_path(production), grid, header="Beat grid. Times are seconds from the start of the track.")
    snapped = snap_beat_sheets(production, grid)
    return {"score": score_doc, "grid": grid, "snapped": snapped, "track": track}


def require_grid(production: Path) -> dict:
    grid = load_grid(production)
    if not grid:
        raise ScoreError(f"No beat grid in {production / 'score'}. Run the score stage first.")
    return grid
