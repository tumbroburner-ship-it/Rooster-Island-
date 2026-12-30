"""Report what is installed and what studio files are present or missing."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .paths import (
    ANIMATOR_DIR,
    BACKGROUNDS_DIR,
    CAMERA_KIT,
    CAST_PATH,
    GODOT_RIGS,
    LOCATIONS_PATH,
    POSES_DIR,
    PRODUCTIONS_DIR,
    PROPS_DIR,
    RIGS_DIR,
    STUDIO_DIR,
)
from .render import godot_bin


def _ok(label: str, detail: str = "") -> str:
    return f"OK    {label}" + (f" — {detail}" if detail else "")


def _miss(label: str, detail: str = "") -> str:
    return f"MISS  {label}" + (f" — {detail}" if detail else "")


def _note(label: str, detail: str = "") -> str:
    return f"NOTE  {label}" + (f" — {detail}" if detail else "")


def run_check() -> int:
    lines = []
    missing = 0

    lines.append(f"Studio: {STUDIO_DIR}")
    lines.append(f"Animator: {GODOT_RIGS}")
    lines.append("")

    # tools
    py = sys.version.split()[0]
    lines.append(_ok("Python", py))

    try:
        import yaml  # noqa: F401
        lines.append(_ok("PyYAML"))
    except ImportError:
        lines.append(_miss("PyYAML", "pip install -r pipeline/requirements.txt"))
        missing += 1

    try:
        import numpy  # noqa: F401
        lines.append(_ok("numpy"))
    except ImportError:
        lines.append(_miss("numpy", "pip install -r pipeline/requirements.txt"))
        missing += 1

    try:
        from PIL import Image  # noqa: F401
        lines.append(_ok("Pillow"))
    except ImportError:
        lines.append(_miss("Pillow", "needed for camera moves and split-screen"))
        missing += 1

    try:
        import librosa  # noqa: F401
        lines.append(_ok("librosa", "beat grid"))
    except ImportError:
        lines.append(_note("librosa", "optional — manual --bpm still works"))

    if shutil.which("rhubarb"):
        lines.append(_ok("rhubarb", "lip-sync timing hook"))
    else:
        lines.append(_note("rhubarb", "optional lip-sync hook; not installed"))

    ffmpeg = shutil.which(os.environ.get("FFMPEG", "ffmpeg"))
    if ffmpeg:
        lines.append(_ok("ffmpeg", ffmpeg))
    else:
        lines.append(_miss("ffmpeg", "needed to assemble MP4s"))
        missing += 1

    ffprobe = shutil.which(os.environ.get("FFPROBE", "ffprobe"))
    if ffprobe:
        lines.append(_ok("ffprobe", ffprobe))
    else:
        lines.append(_miss("ffprobe"))
        missing += 1

    godot = godot_bin()
    godot_path = shutil.which(godot) or (godot if Path(godot).exists() else None)
    if godot_path:
        try:
            ver = subprocess.run([godot_path, "--version"], capture_output=True, text=True, timeout=20)
            detail = (ver.stdout or ver.stderr).strip().splitlines()[0] if (ver.stdout or ver.stderr) else godot_path
        except Exception as exc:
            detail = f"{godot_path} ({exc})"
        lines.append(_ok("Godot", detail))
    else:
        lines.append(_miss("Godot", "install Godot 4.x and set GODOT=/path/to/godot"))
        missing += 1

    if shutil.which("xvfb-run") or os.environ.get("DISPLAY"):
        lines.append(_ok("display / xvfb", "xvfb-run" if shutil.which("xvfb-run") else "DISPLAY"))
    else:
        lines.append(_miss("xvfb-run", "needed to render when there is no display"))
        missing += 1

    lines.append("")

    # studio layout
    for path, label in (
        (RIGS_DIR, "studio/rigs"),
        (PROPS_DIR, "studio/props"),
        (BACKGROUNDS_DIR, "studio/backgrounds"),
        (POSES_DIR, "studio/poses"),
        (PRODUCTIONS_DIR, "studio/productions"),
        (CAST_PATH, "studio/cast.yaml"),
        (LOCATIONS_PATH, "studio/locations.yaml"),
        (CAMERA_KIT, "godot-rigs/camera-kit.json"),
        (STUDIO_DIR / "bible", "studio/bible"),
        (STUDIO_DIR / "formations.yaml", "studio/formations.yaml"),
        (STUDIO_DIR / "camera-moves.yaml", "studio/camera-moves.yaml"),
        (STUDIO_DIR / "split-layouts.yaml", "studio/split-layouts.yaml"),
        (STUDIO_DIR / "color-variants.yaml", "studio/color-variants.yaml"),
        (STUDIO_DIR / "audit" / "gpu-layout.yaml", "studio/audit/gpu-layout.yaml"),
    ):
        if path.exists():
            lines.append(_ok(label))
        else:
            lines.append(_miss(label))
            missing += 1

    manifests = sorted(RIGS_DIR.glob("*.rig.v2.json")) if RIGS_DIR.exists() else []
    if len(manifests) == 34:
        lines.append(_ok("rig manifests", "34"))
    elif manifests:
        lines.append(_note("rig manifests", f"{len(manifests)} found (expected 34)"))
    else:
        lines.append(_miss("rig manifests", "copy <name>.rig.v2.json into studio/rigs/"))
        missing += 1

    part_dirs = sorted(RIGS_DIR.glob("*-parts-v2")) if RIGS_DIR.exists() else []
    psds = sorted(RIGS_DIR.glob("*.psd")) if RIGS_DIR.exists() else []
    if part_dirs:
        lines.append(_ok("part PNG folders", f"{len(part_dirs)}"))
    else:
        lines.append(_note("part PNG folders", "none yet — placeholder mode covers demos"))
    if psds:
        lines.append(_ok("PSD files", f"{len(psds)}"))
    else:
        lines.append(_note("PSD files", "none yet — not required to render"))

    poses = sorted(POSES_DIR.glob("*.yaml")) if POSES_DIR.exists() else []
    pose_rigs = {p.stem for p in poses if p.name != "README.md"}
    if len(pose_rigs) >= 34:
        lines.append(_ok("pose libraries", f"{len(pose_rigs)}"))
    elif pose_rigs:
        lines.append(_note("pose libraries", f"{len(pose_rigs)} of 34"))
    else:
        lines.append(_miss("pose libraries", "run pipeline/tools/seed_library.py"))
        missing += 1

    productions = [p for p in PRODUCTIONS_DIR.iterdir() if p.is_dir()] if PRODUCTIONS_DIR.exists() else []
    if productions:
        lines.append(_ok("productions", ", ".join(p.name for p in sorted(productions))))
    else:
        lines.append(_note("productions", "none yet — add studio/productions/<name>/screenplay.fountain"))

    lines.append("")
    if missing:
        lines.append(f"{missing} required item(s) missing.")
    else:
        lines.append("Ready. Placeholder mode covers demos until part art is copied in.")
    print("\n".join(lines))
    return 1 if missing else 0
