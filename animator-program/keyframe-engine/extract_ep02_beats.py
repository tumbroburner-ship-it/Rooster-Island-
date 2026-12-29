#!/usr/bin/env python3
"""
Extract the Ep2 beats file (rooster-island/beats@1) from the Ep2 fullset
builder. The builder (build_ep02_fullset_commands.py) consumed its beats
as Python literals embedded in code; this extractor lifts that exact data
— beats, seams, cue notes, timing constants, asset paths — into the JSON
beats format the keyframe engine eats, so the engine's Ep2 run is a true
regression against the hand-built fullset command list, not a re-typing.

The skeleton literals that lived inside the builder's main() (sign-on /
sign-off slate lines, font sizes, notes, justifications) are copied here
verbatim from that source.

Run once (or again if the builder's beats ever change):
  python3 extract_ep02_beats.py
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDER = HERE.parent / "build_ep02_fullset_commands.py"

spec = importlib.util.spec_from_file_location("ep02_builder", BUILDER)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)  # builds B, SEAMS, CUE_NOTES, SIGNON, SIGNOFF

SIGNON_SLATE_LINES = ["RADIO FREE ROOSTER", "This is Radio Free Rooster -",
                      "Medium Rare, bringing you", "just the fat."]
SIGNOFF_SLATE_LINES = ["RADIO FREE ROOSTER", "Miracles daily. Refunds never."]

doc = {
    "format": "rooster-island/beats@1",
    "episode": "EP02 — The Witch Doctor Wore a Muumuu",
    "run_label": "FULL SET v2 — every script beat mapped; durations estimated from dialogue + action; gaps rendered as MISSING SHOT slates",
    "script": str(mod.ROOT / "scenes" / "ep02-witch-doctor-muumuu.md"),
    "presentation": {
        "width": 1280, "height": 720, "fps": 30,
        "stills_dir": str(mod.STILLS),
        "font": str(mod.FONT),
        "font_color": mod.GOLD,
        "outline_color": mod.NAVY,
        "slate_bg": mod.NAVY,
    },
    "timing": {
        "words_per_sec": mod.WPS,
        "floor_sec": mod.FLOOR,
        "pass_cap_sec": mod.PASS_CAP,
        "note": "Dialogue at ~2.5 words/sec + scripted action time, floor 3s; beats over the pass cap split into two camera passes on the same still.",
    },
    "music": {
        "file": str(mod.MUSIC),
        "pick": "Rooster Island theme instrumental (theme-instrumental-suno.mp3)",
        "why": "Same bed as the animatic test. The file runs 131s; the full-set picture runs longer, so the renderer LOOPS the bed (stream_loop) and fades the tail. Scene-level shifts the script implies are recorded as cue_note data on the first block of each scene; the render itself keeps one bed.",
        "loop": True,
        "target_mean_db": -19.0,
    },
    "cue_notes": {str(k): v for k, v in mod.CUE_NOTES.items()},
    "skeleton": {
        "title": {
            "still": "W01-tent-plate.webp", "duration": 4.0, "camera": "push_in",
            "title_lines": ["THE WITCH DOCTOR", "WORE A MUUMUU"],
            "note": "Episode title card over the Ep2 tent plate (text is an overlay, never a render).",
        },
        "signon": {
            "voice_line": mod.SIGNON,
            "slate_lines": SIGNON_SLATE_LINES,
            "font_size": 44,
            "break_type": "MIC",
            "note": "Opening break: Medium Rare sign-on slate (silent stand-in for the voiced sign-on; Ryan's clone voices it in the voice pass).",
            "type_justification": "MIC — the sign-on explains who is talking and foretells the episode (three miracles before breakfast).",
        },
        "seams": [
            {"scene": sc, "break_type": t, "duration": sec, "justification": why}
            for sc, t, sec, why in mod.SEAMS
        ],
        "seam_slate": {
            "slate_lines": ["RADIO FREE ROOSTER"],
            "font_size": 84,
            "note_template": "Medium Rare break slate — seam into Scene {scene} (silent test slate, no voice).",
        },
        "signoff": {
            "scene": 7,
            "voice_line": mod.SIGNOFF,
            "slate_lines": SIGNOFF_SLATE_LINES,
            "font_size": 48,
            "break_type": "MIC",
            "note": "Closing tag slate: Medium Rare's sign-off stands here (silent stand-in; voiced in the voice pass).",
            "type_justification": "MIC — the sign-off explains the terms (miracles daily, refunds never) and closes the episode.",
        },
    },
    "characters": [
        {"id": "MEDIUM RARE", "aliases": ["Medium Rare"], "depicted": False, "rig": None,
         "note": "Voice only — never depicted (Ryan's ruling). The engine never attributes a pose to him."},
        {"id": "ZERO", "aliases": ["Zero"], "depicted": True, "rig": None},
        {"id": "DIG", "aliases": ["Dig"], "depicted": True, "rig": None},
        {"id": "BRINE", "aliases": ["Brine"], "depicted": True, "rig": None},
        {"id": "MANX", "aliases": ["Manx", "The Great Manx", "Reverend"], "depicted": True, "rig": None},
        {"id": "HARMONY", "aliases": ["Harmony"], "depicted": True, "rig": None},
        {"id": "ERV", "aliases": ["Erv"], "depicted": True, "rig": None},
        {"id": "IAU", "aliases": ["Iau"], "depicted": True, "rig": None},
        {"id": "LULU", "aliases": ["Lulu"], "depicted": True, "rig": None},
        {"id": "RON RICO", "aliases": ["Ron Rico", "Ron"], "depicted": True, "rig": None},
        {"id": "BLOCK & TACKLE", "aliases": ["Block", "Tackle"], "depicted": True, "rig": None},
        {"id": "ENSEMBLE", "aliases": ["congregation", "crowd", "every head"], "depicted": True, "rig": None,
         "note": "Pseudo-character for crowd/congregation action; a rig pass would pose the group, not an individual."},
    ],
    "beats": mod.B,
}

out = HERE / "ep02-beats.json"
out.write_text(json.dumps(doc, indent=2))
print(f"wrote {out} — {len(doc['beats'])} beats, "
      f"{len(doc['skeleton']['seams'])} seams, {len(doc['characters'])} characters")
