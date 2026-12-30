#!/usr/bin/env python3
"""Vocal-energy mouth track for Showstopper.
Cheap vocal estimate (no separator installed): center channel (L+R)/2, FFT band-pass
300-3000 Hz, plus a center-dominance weight (mid vs side) so hard-panned instruments
count less. Frame-rate RMS envelope -> syllable onsets -> open/closed track with a
2-frame minimum hold. Output: inputs/mouth-track.json (one bool per 12 fps frame)."""
import json, subprocess, sys
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 12
SR = 22050

def decode(audio):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def band_env(sig, hop, win, lo=300.0, hi=3000.0):
    n = 1 + max(0, (len(sig) - win) // hop)
    w = np.hanning(win)
    freqs = np.fft.rfftfreq(win, 1.0 / SR)
    # smooth band edges
    bp = np.clip((freqs - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.3 - freqs) / (hi * 0.3), 0, 1)
    out = np.empty(n)
    for i in range(n):
        seg = sig[i * hop:i * hop + win] * w
        sp = np.abs(np.fft.rfft(seg)) * bp
        out[i] = np.sqrt(np.sum(sp ** 2))
    return out

def smooth(a, k):
    if k <= 1: return a
    ker = np.ones(k) / k
    return np.convolve(a, ker, mode="same")

def build(audio, out_path):
    x = decode(audio)
    mid = (x[:, 0] + x[:, 1]) * 0.5
    side = (x[:, 0] - x[:, 1]) * 0.5
    hop = SR // 100          # 10 ms
    win = 1024
    em = band_env(mid, hop, win)
    es = band_env(side, hop, win)
    dom = em / (em + es + 1e-9)          # 1 = fully centered
    voc = em * np.clip((dom - 0.35) / 0.4, 0.15, 1.0)
    voc = smooth(voc, 5)
    t = (np.arange(len(voc)) * hop + win / 2) / SR
    ref = np.percentile(voc, 95) + 1e-12
    db = 20 * np.log10(voc / ref + 1e-6)
    # resample to video frames (average over each frame)
    nfr = int(np.ceil(len(x) / SR * FPS)) + 2
    fdb = np.empty(nfr)
    for f in range(nfr):
        a, b = f / FPS, (f + 1) / FPS
        m = (t >= a) & (t < b)
        fdb[f] = db[m].mean() if m.any() else db[-1]
    fdb = smooth(fdb, 2)
    # phrase gate: the v3 vocal windows (where the band sings), with vocal energy deciding inside them
    VOCAL = [(3.80, 4.70), (6.40, 14.45), (18.30, 31.20), (32.10, 36.40), (37.60, 50.50),
             (52.90, 72.50), (73.40, 85.40), (88.00, 113.50)]
    ft = (np.arange(nfr) + 0.5) / FPS
    active = np.array([any(a <= t <= b for a, b in VOCAL) for t in ft])
    # syllable envelope: level relative to the local median (+-0.5 s), so slow loudness changes drop out
    k = 6
    det = np.array([fdb[i] - np.median(fdb[max(0, i - k):i + k + 1]) for i in range(nfr)])
    rise = np.zeros(nfr)
    for f in range(1, nfr):
        rise[f] = det[f] - det[max(0, f - 3):f].min()
    OPEN_LVL, CLOSE_LVL, ONSET = 0.4, -1.6, 2.2
    state = []
    op = False
    held = 99
    for f in range(nfr):
        if not active[f]:
            op, held = False, 99
            state.append(False)
            continue
        if not op:
            want = det[f] >= OPEN_LVL or (rise[f] >= ONSET and det[f] > -0.5)
        else:
            want = not (det[f] <= CLOSE_LVL)
            # new syllable onset after a dip: close so the next frame re-opens on it
        if want != op and held >= 2:
            op = want
            held = 0
        held += 1
        state.append(bool(op))
    # phrase edges can cut a run short: absorb any run under 2 frames into its neighbour
    for _ in range(3):
        i = 0
        while i < nfr:
            j = i
            while j < nfr and state[j] == state[i]:
                j += 1
            if j - i < 2 and i > 0:
                for q in range(i, j):
                    state[q] = state[i - 1]
            i = j
    res = {"fps": FPS, "method": "center (L+R)/2, FFT band-pass 300-3000 Hz, mid/side dominance weight, frame RMS dB, onset/dip state machine, min hold 2 frames",
           "open": state,
           "db": [round(float(v), 2) for v in fdb]}
    Path(out_path).write_text(json.dumps(res))
    return res

if __name__ == "__main__":
    audio = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else HERE / "inputs/mouth-track.json"
    r = build(audio, out)
    s = r["open"]
    print("frames", len(s), "open frac", round(sum(s) / len(s), 3))
    # per-second summary
    for sec in range(0, int(len(s) / FPS) + 1, 2):
        seg = s[sec * FPS:(sec + 2) * FPS]
        d = r["db"][sec * FPS:(sec + 2) * FPS]
        print(f"{sec:3d}s db {np.mean(d):6.1f} " + "".join("#" if v else "." for v in seg))
