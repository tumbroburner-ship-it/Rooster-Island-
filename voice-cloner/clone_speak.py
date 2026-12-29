#!/usr/bin/env python3
"""clone_speak.py — Rooster Island voice-clone prototype (Chatterbox, CPU).

Usage:
  Single line:
    clone_speak.py --ref REFERENCE.wav --text "line to speak" --out OUTPUT.wav

  Script mode (one line per row -> numbered wavs in an output folder):
    clone_speak.py --ref REFERENCE.wav --script LINES.txt --outdir OUTPUT_DIR

The reference wav is a short clean recording of the voice to clone
(Chatterbox works from a few seconds; 10-30s is a good target).
Model loads on CPU (device="cpu") so the same script runs unchanged
on a rented GPU box by flipping DEVICE below or passing --device.
"""
import argparse
import os
import sys
import time
from pathlib import Path

# httpx (used by huggingface_hub for the one-time model download) crashes
# parsing bracketed IPv6 entries like [::1] in NO_PROXY. Strip brackets
# before anything imports httpx. Harmless elsewhere.
for _var in ("NO_PROXY", "no_proxy"):
    if _var in os.environ:
        os.environ[_var] = os.environ[_var].replace("[", "").replace("]", "")


def load_model(device: str):
    import torch

    # Memory trim for small machines: mmap the checkpoint files so the OS
    # can evict weight pages instead of duplicating them in RAM at load.
    _orig_load = torch.load

    def _mmap_load(*a, **kw):
        kw.setdefault("mmap", True)
        try:
            return _orig_load(*a, **kw)
        except TypeError:
            kw.pop("mmap", None)
            return _orig_load(*a, **kw)

    torch.load = _mmap_load
    try:
        from chatterbox.tts import ChatterboxTTS

        t0 = time.time()
        model = ChatterboxTTS.from_pretrained(device=device)
    finally:
        torch.load = _orig_load
    print(f"[clone_speak] model loaded in {time.time() - t0:.1f}s on {device}",
          file=sys.stderr)
    return model


def render(model, text: str, ref_wav: str, out_path: Path):
    import torchaudio as ta

    t0 = time.time()
    wav = model.generate(text, audio_prompt_path=ref_wav)
    elapsed = time.time() - t0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ta.save(str(out_path), wav, model.sr)
    dur = wav.shape[-1] / model.sr
    rtf = elapsed / dur if dur > 0 else float("inf")
    print(f"[clone_speak] {out_path}  audio={dur:.2f}s  render={elapsed:.1f}s  "
          f"RTF={rtf:.1f}x", file=sys.stderr)
    return elapsed, dur


def main():
    ap = argparse.ArgumentParser(description="Chatterbox voice-clone speaker")
    ap.add_argument("--ref", required=True, help="reference voice wav")
    ap.add_argument("--text", help="single line to speak")
    ap.add_argument("--out", help="output wav (single-line mode)")
    ap.add_argument("--script", help="text file, one line per row (script mode)")
    ap.add_argument("--outdir", help="output folder (script mode)")
    ap.add_argument("--device", default="cpu", help="cpu (default) or cuda")
    args = ap.parse_args()

    if not Path(args.ref).exists():
        sys.exit(f"reference wav not found: {args.ref}")
    if bool(args.text) == bool(args.script):
        sys.exit("give exactly one of --text or --script")
    if args.text and not args.out:
        sys.exit("--text mode needs --out")
    if args.script and not args.outdir:
        sys.exit("--script mode needs --outdir")

    model = load_model(args.device)
    total_t0 = time.time()

    if args.text:
        render(model, args.text, args.ref, Path(args.out))
    else:
        lines = [ln.strip() for ln in Path(args.script).read_text().splitlines()
                 if ln.strip()]
        outdir = Path(args.outdir)
        for i, line in enumerate(lines, 1):
            render(model, line, args.ref, outdir / f"line-{i:03d}.wav")

    print(f"[clone_speak] total wall clock {time.time() - total_t0:.1f}s",
          file=sys.stderr)


if __name__ == "__main__":
    main()
