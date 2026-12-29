#!/usr/bin/env python3
"""Generate SAMPLE click track and placeholder punch-in tones. Not canon."""

from __future__ import annotations

import math
import sys
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PIPELINE))

from ri_pipeline.audio_wav import synth_placeholder_line, write_wav  # noqa: E402
from ri_pipeline.paths import production_dir  # noqa: E402


def click_with_sections(path: Path, sample_rate: int = 22050) -> None:
    """Two SAMPLE tempos: 100 BPM until 4.8s, then 120 BPM until 12s."""
    duration = 12.0
    n = int(round(duration * sample_rate))
    samples = [0.0] * n
    sections = [(0.0, 4.8, 100.0), (4.8, 12.0, 120.0)]
    click_len = int(0.012 * sample_rate)
    for start, end, bpm in sections:
        beat = 60.0 / bpm
        t = start
        i = 0
        while t < end - 1e-9:
            idx0 = int(round(t * sample_rate))
            amp = 0.95 if i % 4 == 0 else 0.55
            freq = 1200.0 if i % 4 == 0 else 880.0
            for k in range(click_len):
                idx = idx0 + k
                if idx >= n:
                    break
                env = 1.0 - (k / click_len)
                samples[idx] += amp * env * math.sin(2.0 * math.pi * freq * (k / sample_rate))
            t += beat
            i += 1
    write_wav(path, samples, sample_rate)


def main() -> int:
    name = sys.argv[1] if len(sys.argv) > 1 else "pipeline-sample-not-canon"
    production = production_dir(name)
    production.mkdir(parents=True, exist_ok=True)
    score = production / "score"
    score.mkdir(parents=True, exist_ok=True)
    click = score / "click.wav"
    click_with_sections(click)
    punch = production / "audio" / "punch-in-sample.wav"
    synth_placeholder_line(punch, freq=520.0, duration=0.8)
    print(f"Wrote {click}")
    print(f"Wrote {punch}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
