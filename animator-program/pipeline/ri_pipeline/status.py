"""Report where each production stands."""

from __future__ import annotations

from pathlib import Path

from .paths import BIBLE_DIR, PRODUCTIONS_DIR
from .score import find_track, load_grid
from .voice import current_take_path, iter_lines, load_manifest
from .yamlio import load_yaml


STAGES = ("screenplay", "beats", "score", "animate", "voice", "assemble")


def _has_screenplay(production: Path) -> bool:
    return (production / "screenplay.fountain").exists() or any(production.glob("*.fountain"))


def _has_beats(production: Path) -> bool:
    beats = production / "beats"
    return beats.exists() and any(beats.glob("scene-*.yaml"))


def _score_state(production: Path) -> str:
    track = find_track(production)
    grid = load_grid(production)
    if track and grid:
        return "done"
    if track or (production / "score").exists():
        return "partial"
    return "waiting"


def _animate_state(production: Path) -> str:
    if (production / "render" / "picture.mp4").exists():
        return "done"
    if (production / "render" / "shots").exists() and any((production / "render" / "shots").glob("*.json")):
        return "partial"
    if (production / "render" / "animatic-final.mp4").exists():
        return "animatic"
    return "waiting"


def _voice_state(production: Path) -> str:
    try:
        lines = iter_lines(production)
    except Exception:
        lines = []
    if not lines:
        if (production / "audio" / "voice").exists():
            return "partial"
        return "waiting"
    have = sum(1 for line in lines if current_take_path(production, str(line.get("id"))))
    if have == 0:
        return "waiting"
    if have < len(lines):
        return f"partial {have}/{len(lines)}"
    if (production / "audio" / "mix" / "voice.wav").exists():
        return "done"
    return "takes"


def _assemble_state(production: Path) -> str:
    if (production / "render" / "final.mp4").exists():
        return "done"
    return "waiting"


def production_status(production: Path) -> dict:
    return {
        "name": production.name,
        "screenplay": "done" if _has_screenplay(production) else "waiting",
        "beats": "done" if _has_beats(production) else "waiting",
        "score": _score_state(production),
        "animate": _animate_state(production),
        "voice": _voice_state(production),
        "assemble": _assemble_state(production),
    }


def bible_status() -> str:
    if (BIBLE_DIR / "codex.yaml").exists():
        return "filed"
    if BIBLE_DIR.exists():
        return "waiting (folder ready, no codex.yaml yet)"
    return "missing"


def run_status(production: Path | None = None) -> int:
    print(f"Bible/codex: {bible_status()}")
    print("")
    rows = []
    if production is not None:
        rows = [production_status(production)]
    elif PRODUCTIONS_DIR.exists():
        for path in sorted(PRODUCTIONS_DIR.iterdir()):
            if path.is_dir() and not path.name.startswith("_"):
                rows.append(production_status(path))
    if not rows:
        print("No productions yet.")
        return 0
    header = f"{'production':<28} {'screenplay':<12} {'beats':<10} {'score':<10} {'animate':<10} {'voice':<14} {'assemble':<10}"
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row['name']:<28} {row['screenplay']:<12} {row['beats']:<10} "
            f"{row['score']:<10} {row['animate']:<10} {row['voice']:<14} {row['assemble']:<10}"
        )
    return 0
