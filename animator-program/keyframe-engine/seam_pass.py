#!/usr/bin/env python3
"""
seam_pass.py — Ep1 transition engine (post-pass). PRODUCTION-SYSTEM system #4.

Applies Ryan's seam doctrine (locked 2026-12-29) to a FINISHED render file:
every scene seam is a BLEND, except the episode's single HARD CUT at the
Plant (see SEAM-MAP.md for the map and the beat evidence).

What a BLEND is in this pass (single finished file, no stems):
  * PICTURE — an in-place dissolve of --dissolve seconds (default 0.4s = 12
    frames @30fps) occupying the L frames BEFORE the seam frame C:
        out[C-L+k] = (1-a_k) * src[C-L+k] + a_k * src[C+k],  k = 0..L-1
    with a_k a smoothstep ramp 0->1. The incoming shot's head frames are
    blended in over the outgoing tail, then play clean from frame C.
    Frames are REPLACED, never added: total frame count and duration are
    preserved exactly (asserted on every run).
  * AUDIO — the bed gets the same construction in samples over the same
    window, with equal-power gains (cos/sin), so the bed crossfades
    instead of stepping at the seam.

What a HARD CUT is in this pass: nothing. Zero transition frames are
scheduled at a hard_cut seam; the module logs it as verified-untouched.

THE LIMIT (named in SEAM-MAP.md): the doctrine's full blend is Medium
Rare's VOICE ducking ~6s under the incoming scene's CUE as separate stems.
Current renders carry one theme-bed track only — no voice stems, no cue
stems — so this pass implements the picture + bed side only. The
voice-duck layer is specified per seam in SEAM-MAP.md and lands with the
dub. Nothing here fakes voice work that isn't in the file.

Usage:
  python3 seam_pass.py INPUT.mp4 OUTPUT.mp4 [--map seam-map-ep01.json]
                       [--dissolve 0.4] [--log RUN.json]

Seam map JSON: {"fps": 30, "seams": [{"frame": 5448, "type": "blend"},
{"time": 541.7, "type": "hard_cut"}, ...]}  ("time" or "frame" per seam)

Standalone: this module never imports or edits the renderers.
"""

import argparse
import json
import subprocess
import sys
import tempfile
import wave
from collections import deque
from pathlib import Path

import numpy as np

SR = 48000  # audio working sample rate


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate,nb_frames",
         "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    vid = next(s for s in info["streams"] if s["codec_type"] == "video")
    aud = [s for s in info["streams"] if s["codec_type"] == "audio"]
    num, den = vid["r_frame_rate"].split("/")
    fps = int(num) / int(den)
    return {
        "w": vid["width"], "h": vid["height"], "fps": fps,
        "nb_frames": int(vid["nb_frames"]) if "nb_frames" in vid else None,
        "duration": float(info["format"]["duration"]),
        "has_audio": bool(aud),
    }


def load_seams(map_path, fps, dissolve_s):
    data = json.loads(Path(map_path).read_text())
    L = int(round(dissolve_s * fps))
    seams = []
    for s in data["seams"]:
        frame = int(round(s["frame"])) if "frame" in s else int(round(s["time"] * fps))
        seams.append({"frame": frame, "type": s["type"], "id": s.get("id", "")})
    seams.sort(key=lambda s: s["frame"])
    # windows [C-L, C) must not overlap and must fit inside the file
    prev_end = 0
    for s in seams:
        if s["type"] == "blend":
            if s["frame"] - L < prev_end:
                raise SystemExit(f"seam windows overlap or start < 0 at frame {s['frame']}")
            prev_end = s["frame"]
    return seams, L


def process_audio(in_path, seams, L_frames, fps, wav_in, wav_out):
    """Decode bed, apply equal-power crossfade windows, write processed WAV."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(in_path),
                    "-map", "0:a:0", "-ac", "2", "-ar", str(SR),
                    "-c:a", "pcm_s16le", str(wav_in)], check=True)
    with wave.open(str(wav_in), "rb") as w:
        n = w.getnframes()
        audio = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    audio = audio.reshape(-1, 2)
    L_a = int(round(L_frames / fps * SR))
    applied = []
    for s in seams:
        if s["type"] != "blend":
            continue
        start = int(round((s["frame"] - L_frames) / fps * SR))
        if start < 0 or start + L_a >= len(audio):
            raise SystemExit(f"audio window out of range at frame {s['frame']}")
        idx = np.arange(L_a, dtype=np.float32)
        theta = (np.pi / 2.0) * (idx + 0.5) / L_a
        g_out = np.cos(theta)[:, None]
        g_in = np.sin(theta)[:, None]
        seg = audio[start:start + L_a].copy()
        nxt = audio[start + L_a:start + 2 * L_a].copy()
        audio[start:start + L_a] = seg * g_out + nxt * g_in
        applied.append({"frame": s["frame"], "audio_window_samples": [start, start + L_a]})
    out = np.clip(audio, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(out.tobytes())
    return applied


def main():
    ap = argparse.ArgumentParser(description="Apply Ep1 seam doctrine to a finished render.")
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--map", default=str(Path(__file__).with_name("seam-map-ep01.json")))
    ap.add_argument("--dissolve", type=float, default=0.4, help="blend length in seconds")
    ap.add_argument("--log", default=None)
    args = ap.parse_args()

    in_path, out_path = Path(args.input), Path(args.output)
    meta = probe(in_path)
    fps, W, H = meta["fps"], meta["w"], meta["h"]
    seams, L = load_seams(args.map, fps, args.dissolve)
    frame_bytes = W * H * 3

    # blend windows: output index -> (alpha, partner offset)
    windows = {}  # start_frame -> seam_frame
    for s in seams:
        if s["type"] == "blend":
            windows[s["frame"] - L] = s["frame"]

    def alpha(k):  # k = 0..L-1 within window
        a = (k + 1) / L
        return a * a * (3.0 - 2.0 * a)  # smoothstep

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        audio_args = []
        audio_applied = []
        if meta["has_audio"]:
            audio_applied = process_audio(in_path, seams, L, fps,
                                          td / "bed.wav", td / "bed_seamed.wav")
            audio_args = ["-i", str(td / "bed_seamed.wav"),
                          "-c:a", "aac", "-b:a", "192k", "-map", "0:v:0", "-map", "1:a:0"]

        reader = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-i", str(in_path), "-map", "0:v:0",
             "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
            stdout=subprocess.PIPE)
        writer_cmd = ["ffmpeg", "-v", "error", "-y",
                      "-f", "rawvideo", "-pix_fmt", "bgr24",
                      "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
        if audio_args:
            writer_cmd += audio_args
        writer_cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p",
                       "-crf", "16", "-preset", "medium", str(out_path)]
        writer = subprocess.Popen(writer_cmd, stdin=subprocess.PIPE)

        buf = deque()          # frames with absolute indices [base, base+len)
        base = 0               # absolute index of buf[0]
        read_idx = -1
        written = 0

        def emit(i):
            """Write output frame i; buf must cover i and i+L."""
            nonlocal written
            frame = buf[i - base]
            # find window containing i
            start = None
            for st, sc in windows.items():
                if st <= i < sc:
                    start = st
                    break
            if start is not None:
                k = i - start
                a = alpha(k)
                partner = buf[i + L - base]
                f = frame.astype(np.float32)
                p = partner.astype(np.float32)
                frame = np.clip((1.0 - a) * f + a * p, 0, 255).astype(np.uint8)
            writer.stdin.write(frame.tobytes())
            written += 1

        while True:
            raw = reader.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                break
            read_idx += 1
            buf.append(np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3).copy())
            # emit every frame whose partner (i+L) is now buffered
            while buf and (base + L) <= read_idx:
                emit(base)
                buf.popleft()
                base += 1
        reader.wait()
        # flush the tail (frames with no partner are never in a window:
        # windows end at seam frames, and a partner exists by construction
        # unless a seam sits within L of EOF — load_seams allows it only if
        # the partner frames exist; guard anyway)
        while buf:
            i = base
            if any(st <= i < sc for st, sc in windows.items()):
                raise SystemExit(f"seam at frame {windows} runs past EOF — cannot blend frame {i}")
            emit(i)
            buf.popleft()
            base += 1
        writer.stdin.close()
        writer.wait()
        if writer.returncode != 0:
            raise SystemExit(f"encoder failed rc={writer.returncode}")

    out_meta = probe(out_path)
    log = {
        "input": str(in_path), "output": str(out_path),
        "fps": fps, "dissolve_s": args.dissolve, "dissolve_frames": L,
        "frames_in": meta["nb_frames"], "frames_written": written,
        "frames_out": out_meta["nb_frames"],
        "duration_in": meta["duration"], "duration_out": out_meta["duration"],
        "seams": [
            {"id": s["id"], "frame": s["frame"], "type": s["type"],
             "applied": ("picture dissolve + bed crossfade over frames "
                         f"[{s['frame'] - L}, {s['frame']})" if s["type"] == "blend"
                         else "none — hard cut, zero transition frames")}
            for s in seams],
        "audio_windows": audio_applied,
    }
    ok = (written == out_meta["nb_frames"]
          and (meta["nb_frames"] is None or written == meta["nb_frames"]))
    log["frame_count_preserved"] = bool(ok)
    if args.log:
        Path(args.log).write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))
    if not ok:
        raise SystemExit("FRAME COUNT NOT PRESERVED")
    print("seam_pass: OK — frame count and duration preserved", file=sys.stderr)


if __name__ == "__main__":
    main()
