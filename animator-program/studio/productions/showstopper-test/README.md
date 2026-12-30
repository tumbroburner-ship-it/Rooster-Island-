# Showstopper test

Pipeline test of the Showstopper Medley. Not canon. The PR #2 draft stays
at `studio/productions/showstopper/`.

Rebuild the screenplay, stage plate, and stand-in props:

```bash
python3 studio/productions/showstopper-test/rebuild.py
```

Then score and render locally:

```bash
python3 pipeline/ri.py beats showstopper-test
python3 pipeline/ri.py score showstopper-test --attach studio/productions/showstopper-test/audio/showstopper-medley.m4a --bpm 68
python3 pipeline/ri.py animate showstopper-test
python3 pipeline/ri.py assemble showstopper-test
```

Do not run the voice stage with placeholder tones. The medley audio already
carries the vocal. Assemble muxes the score track when no voice mix exists.

See `NOTES.md` for provisional choices and known gaps.
