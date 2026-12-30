#!/usr/bin/env python3
"""Run the non-canon pipeline sample through all five stages."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANIMATOR = HERE.parents[1]
RI = ANIMATOR / "pipeline" / "ri.py"
NAME = "pipeline-sample-not-canon"
PROD = ANIMATOR / "studio" / "productions" / NAME
ARTIFACT = Path("/opt/cursor/artifacts/pipeline-sample-not-canon.mp4")


def run(args: list[str]) -> None:
    cmd = [sys.executable, str(RI), *args]
    print("+", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=str(ANIMATOR))
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def main() -> int:
    subprocess.run([sys.executable, str(HERE / "make_sample_media.py"), NAME], check=True, cwd=str(ANIMATOR))
    run(["beats", NAME])
    run(["score", NAME, "--attach", str(PROD / "score" / "click.wav"), "--sections", str(PROD / "score" / "sections.yaml")])
    run(["animate", NAME, "--placeholder"])
    run(["voice", NAME, "--placeholder", "--lipsync"])
    run(["voice", NAME, "--replace", "1.1.d1", "--take", str(PROD / "audio" / "punch-in-sample.wav")])
    run(["assemble", NAME])
    final = PROD / "render" / "final.mp4"
    if not final.exists():
        raise SystemExit(f"missing {final}")
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(final, ARTIFACT)
    print(f"Artifact: {ARTIFACT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
