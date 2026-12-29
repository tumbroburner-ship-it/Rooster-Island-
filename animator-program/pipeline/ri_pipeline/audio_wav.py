"""Deterministic WAV helpers. Stdlib only; never writes to /tmp."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


def write_wav(path: Path, samples: list[float], sample_rate: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = [max(-1.0, min(1.0, float(s))) for s in samples]
    frames = b"".join(struct.pack("<h", int(s * 32767.0)) for s in clipped)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)


def read_wav_mono(path: Path) -> tuple[list[float], int]:
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        width = wf.getsampwidth()
        rate = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if width != 2:
        raise ValueError(f"{path}: only 16-bit WAV is supported by the stdlib reader")
    count = n * channels
    ints = struct.unpack("<" + "h" * count, raw)
    if channels == 1:
        samples = [v / 32768.0 for v in ints]
    else:
        samples = []
        for i in range(n):
            acc = 0.0
            for c in range(channels):
                acc += ints[i * channels + c]
            samples.append((acc / channels) / 32768.0)
    return samples, rate


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        rate = wf.getframerate()
        if rate <= 0:
            return 0.0
        return wf.getnframes() / float(rate)


def synth_click_track(
    path: Path,
    bpm: float = 120.0,
    bars: int = 4,
    beats_per_bar: int = 4,
    sample_rate: int = 22050,
    first_beat: float = 0.0,
) -> Path:
    """Write a click track with a louder downbeat. SAMPLE media, not canon."""
    beat = 60.0 / float(bpm)
    total_beats = int(bars) * int(beats_per_bar)
    duration = first_beat + total_beats * beat + 0.25
    n = int(round(duration * sample_rate))
    samples = [0.0] * n
    click_len = int(0.012 * sample_rate)
    for i in range(total_beats):
        t = first_beat + i * beat
        start = int(round(t * sample_rate))
        amp = 0.95 if i % beats_per_bar == 0 else 0.55
        freq = 1200.0 if i % beats_per_bar == 0 else 880.0
        for k in range(click_len):
            idx = start + k
            if idx >= n:
                break
            env = 1.0 - (k / click_len)
            samples[idx] += amp * env * math.sin(2.0 * math.pi * freq * (k / sample_rate))
    write_wav(path, samples, sample_rate)
    return path


def synth_placeholder_line(
    path: Path,
    freq: float,
    duration: float = 0.7,
    sample_rate: int = 22050,
) -> Path:
    """Short tone standing in for a spoken line. SAMPLE media, not canon."""
    n = int(round(duration * sample_rate))
    samples = []
    attack = int(0.02 * sample_rate)
    release = int(0.05 * sample_rate)
    for i in range(n):
        env = 1.0
        if i < attack:
            env = i / max(attack, 1)
        elif i > n - release:
            env = max(0.0, (n - i) / max(release, 1))
        samples.append(0.35 * env * math.sin(2.0 * math.pi * freq * (i / sample_rate)))
    write_wav(path, samples, sample_rate)
    return path
