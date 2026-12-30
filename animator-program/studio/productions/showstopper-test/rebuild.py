#!/usr/bin/env python3
"""Rebuild the Showstopper test production from the filed inputs.

Reads the copied timing, lyrics, and medley audio. Writes the screenplay,
section map, stage plate, and simple instrument props. Does not invent
lyrics. Provisional leads are recorded in NOTES.md.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ANIMATOR = HERE.parents[2]
STUDIO = ANIMATOR / "studio"
INPUTS = HERE / "inputs"
PROPS = STUDIO / "props"
BACKGROUNDS = STUDIO / "backgrounds"
PLATE_SRC = ANIMATOR.parent / "assets" / "love-note-video" / "LN-00-stage-plate.webp"

# Measured section windows from inputs/showstopper-timing.json.
# S3 start 53.3 and S5 start 88.4 are the least certain boundaries.
SECTIONS = [
    {"id": "S0", "name": "Overture", "start": 0.0, "end": 18.3, "bpm": 68, "vocal_start": 3.9, "vocal_end": 14.4},
    {"id": "S1", "name": "A Love Note", "start": 18.3, "end": 32.1, "bpm": 69, "vocal_start": 18.3, "vocal_end": 32.1},
    {"id": "S2", "name": "Haole Tourist", "start": 32.1, "end": 53.3, "bpm": 68, "vocal_start": 32.1, "vocal_end": 53.3},
    {"id": "S3", "name": "What Is Time", "start": 53.3, "end": 74.3, "bpm": 68, "vocal_start": 53.3, "vocal_end": 74.3},
    {"id": "S4", "name": "Shipwreck'd", "start": 74.3, "end": 88.4, "bpm": 68, "vocal_start": 74.3, "vocal_end": 88.4},
    {"id": "S5", "name": "Finale", "start": 88.4, "end": 117.69, "bpm": 67, "vocal_start": 88.4, "vocal_end": 117.69},
]

# Provisional because the lead rotation is still unruled.
PROVISIONAL_LEAD = "BLUE"


def _ink_prop(path: Path, draw_fn, bbox: tuple[int, int, int, int]) -> None:
    img = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_fn(draw)
    cropped = img.crop(bbox)
    path.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(path)


def write_props() -> None:
    ink = (20, 28, 48, 255)
    wood = (196, 132, 64, 255)
    cream = (244, 228, 190, 255)
    brass = (212, 168, 64, 255)
    red = (176, 48, 48, 255)

    def guitar(d):
        d.ellipse((300, 400, 470, 545), fill=wood, outline=ink, width=6)
        d.ellipse((345, 445, 400, 500), fill=cream, outline=ink, width=4)
        d.rectangle((455, 355, 545, 385), fill=wood, outline=ink, width=5)
        d.polygon([(300, 455), (250, 430), (250, 470), (305, 490)], fill=wood, outline=ink)

    def ukulele(d):
        d.ellipse((320, 410, 455, 520), fill=wood, outline=ink, width=6)
        d.ellipse((355, 445, 400, 490), fill=cream, outline=ink, width=4)
        d.rectangle((440, 375, 510, 400), fill=wood, outline=ink, width=5)

    def bass(d):
        d.ellipse((280, 410, 455, 560), fill=red, outline=ink, width=6)
        d.rectangle((440, 320, 560, 352), fill=wood, outline=ink, width=5)
        d.polygon([(280, 470), (235, 445), (235, 500), (285, 515)], fill=red, outline=ink)

    def tambourine(d):
        d.ellipse((440, 310, 525, 395), outline=ink, width=8)
        d.ellipse((455, 325, 510, 380), fill=cream, outline=ink, width=4)
        for x, y in ((448, 340), (500, 318), (512, 360), (470, 385)):
            d.ellipse((x, y, x + 12, y + 12), fill=brass, outline=ink, width=2)

    def trumpet(d):
        d.rectangle((410, 285, 560, 315), fill=brass, outline=ink, width=5)
        d.polygon([(560, 270), (615, 250), (615, 350), (560, 330)], fill=brass, outline=ink)
        d.ellipse((400, 275, 430, 325), fill=brass, outline=ink, width=4)

    _ink_prop(PROPS / "show-guitar.png", guitar, (250, 330, 560, 560))
    _ink_prop(PROPS / "show-ukulele.png", ukulele, (290, 360, 500, 530))
    _ink_prop(PROPS / "show-bass.png", bass, (230, 300, 560, 580))
    _ink_prop(PROPS / "show-tambourine.png", tambourine, (430, 300, 530, 400))
    _ink_prop(PROPS / "show-trumpet.png", trumpet, (400, 250, 620, 340))


def write_plate() -> None:
    BACKGROUNDS.mkdir(parents=True, exist_ok=True)
    dest = BACKGROUNDS / "ln-00-stage-plate.png"
    Image.open(PLATE_SRC).convert("RGB").save(dest)


def shot(lines: list[str], duration: float, camera: str, section: str, actions: dict, props: dict, layout: str | None = None, fade: float | None = None) -> str:
    out = [
        "[[shot: wide]]",
        "[[location: love-note-stage]]",
        "[[formation: showband-4]]",
        f"[[camera: {camera}]]",
        f"[[section: {section}]]",
        f"[[duration: {duration:.2f}]]",
        "[[loop: true]]",
        "[[place: RED slot-1]]",
        "[[place: BLUE slot-2]]",
        "[[place: YELLOW slot-3]]",
        "[[place: GREEN slot-4]]",
    ]
    if layout:
        out.append(f"[[layout: {layout}]]")
    for who in ("RED", "BLUE", "YELLOW", "GREEN"):
        out.append(f"[[action: {who} {actions[who]}]]")
        if props.get(who):
            out.append(f"[[prop: {who} {props[who]}]]")
    if fade:
        out.append(f"[[fade: duration {fade:.2f}]]")
    out.append("")
    out.append("RED, BLUE, YELLOW, and GREEN are on the Love Note stage.")
    out.append("")
    return "\n".join(out)


def write_screenplay() -> None:
    timing = json.loads((INPUTS / "showstopper-timing.json").read_text(encoding="utf-8"))
    lyrics = (INPUTS / "showstopper-lyrics.txt").read_text(encoding="utf-8").strip()
    # Keep the measured windows; the constants above match the timing file.
    by_id = {s["id"]: s for s in timing["sections"]}
    for sec in SECTIONS:
        measured = by_id[sec["id"]]
        if abs(float(measured["start"]) - sec["start"]) > 0.05 or abs(float(measured["end"]) - sec["end"]) > 0.05:
            raise SystemExit(f"section {sec['id']} drifted from the timing file")

    rest = {"RED": "rest", "BLUE": "rest", "YELLOW": "rest", "GREEN": "rest"}
    sing = {"RED": "sing", "BLUE": "sing", "YELLOW": "sing", "GREEN": "sing"}
    wide = {"RED": "arms_wide", "BLUE": "arms_wide", "YELLOW": "arms_wide", "GREEN": "arms_wide"}
    sway = {"RED": "sway_left", "BLUE": "sing", "YELLOW": "sing", "GREEN": "sway_right"}
    held = {"RED": None, "BLUE": "show-bass", "YELLOW": "show-guitar", "GREEN": None}
    ballad = {"RED": None, "BLUE": "show-bass", "YELLOW": "show-ukulele", "GREEN": None}
    reggae = {"RED": "show-tambourine", "BLUE": "show-bass", "YELLOW": "show-guitar", "GREEN": None}
    build = {"RED": None, "BLUE": "show-bass", "YELLOW": "show-guitar", "GREEN": "show-trumpet"}

    parts = [
        "Title: SHOWSTOPPER TEST — NOT CANON",
        "Notes: Test production only. Uses the measured medley audio. Not a ruling on leads, wardrobe, or name-to-color mapping. Exactly four performers. Medium Rare is not depicted.",
        "",
        "INT. LOVE NOTE STAGE",
        "",
        shot([], 3.90, "hold", "S0", rest, held),
        shot([], 6.10, "push-in-soft", "S0", sing, held),
        shot([], 4.40, "hold", "S0", wide, held),
        shot([], 3.90, "hold", "S0", rest, held),
        shot([], 4.70, "hold", "S1", {
            "RED": "sing", "BLUE": "sing", "YELLOW": "play_ukulele", "GREEN": "play_rhodes",
        }, ballad),
        shot([], 5.00, "hold", "S1", sing, ballad, layout="split-2x2"),
        shot([], 4.10, "push-in-soft", "S1", {
            "RED": "sing", "BLUE": "sing", "YELLOW": "play_ukulele", "GREEN": "play_rhodes",
        }, ballad),
        shot([], 7.90, "hold", "S2", {
            "RED": "play_tambourine", "BLUE": "play_bass", "YELLOW": "play_guitar", "GREEN": "play_rhodes",
        }, reggae),
        shot([], 6.00, "hold", "S2", sway, reggae),
        shot([], 7.30, "hold", "S2", sing, reggae),
        shot([], 7.00, "push-in-soft", "S3", sing, held),
        shot([], 7.00, "hold", "S3", {
            "RED": "sing", "BLUE": "sing", "YELLOW": "play_guitar", "GREEN": "play_rhodes",
        }, held),
        shot([], 7.00, "hold", "S3", sway, held),
        shot([], 6.50, "push-in-deep", "S4", {
            "RED": "play_drums", "BLUE": "play_bass", "YELLOW": "play_guitar", "GREEN": "play_rhodes",
        }, held),
        shot([], 4.00, "hold", "S4", wide, held),
        shot([], 3.60, "hold", "S4", {
            "RED": "play_drums", "BLUE": "play_bass", "YELLOW": "play_guitar", "GREEN": "play_trumpet",
        }, build, layout="split-2x2"),
        shot([], 6.00, "hold", "S5", sing, held),
        shot([], 8.00, "hold", "S5", wide, held),
        shot([], 15.29, "hold", "S5", sing, held, fade=1.50),
    ]
    # Duration check against the measured file length.
    total = 3.90 + 6.10 + 4.40 + 3.90 + 4.70 + 5.00 + 4.10 + 7.90 + 6.00 + 7.30 + 7.00 + 7.00 + 7.00 + 6.50 + 4.00 + 3.60 + 6.00 + 8.00 + 15.29
    if abs(total - 117.69) > 0.02:
        raise SystemExit(f"shot durations sum to {total}, expected 117.69")

    (HERE / "screenplay.fountain").write_text("\n".join(parts) + "\n", encoding="utf-8")
    (HERE / "lyrics.txt").write_text(lyrics + "\n", encoding="utf-8")
    sections_yaml = ["# Measured section windows. BPM is the slower pulse from the timing file.", "sections:"]
    for sec in SECTIONS:
        sections_yaml.append(f"  - id: {sec['id']}")
        sections_yaml.append(f"    label: {sec['name']}")
        sections_yaml.append(f"    start: {sec['start']}")
        sections_yaml.append(f"    end: {sec['end']}")
        sections_yaml.append(f"    bpm: {sec['bpm']}")
        sections_yaml.append(f"    first_beat: {sec['start']}")
    score_dir = HERE / "score"
    score_dir.mkdir(parents=True, exist_ok=True)
    (score_dir / "sections.yaml").write_text("\n".join(sections_yaml) + "\n", encoding="utf-8")


def write_notes() -> None:
    text = """# Showstopper test — provisional choices

This production is a pipeline test. It is not canon and it does not rule
open Showstopper questions.

## Provisional choices

- S1 lead: BLUE, front-center in slot-2. The lead rotation is still unruled.
- Flank harmony in the S1 split-screen: RED, YELLOW, GREEN, with BLUE also singing.
- Stage: `assets/love-note-video/LN-00-stage-plate.webp`, copied to
  `studio/backgrounds/ln-00-stage-plate.png`. SHOWSTAGE plates were not used.
- Mics: the vintage stand mics already drawn on that plate.
- Instruments: YELLOW guitar, and ukulele in the ballad; BLUE bass; GREEN Rhodes,
  and trumpet on the S4 stab; RED drums on the plate, tambourine in the reggae section.
- S3 and S5 starts use the measured 53.3s and 88.4s marks, which the timing file
  flags as the least certain boundaries.
- Camera pushes use `push-in-soft` and `push-in-deep` so the four heads stay in frame.

## Known gaps

- Instrument art is a simple flat-ink stand-in, not approved prop plates.
- Rhodes and drums stay on the stage plate; the rigs do not sit at those instruments.
- Mouths open and close on the pulse. There is no lyric-timed viseme track.
- The Jan 25 master MP3 is not used. The test audio is the attached 117.7s medley.
"""
    (HERE / "NOTES.md").write_text(text, encoding="utf-8")


def main() -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)
    audio_dir = HERE / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    src_audio = INPUTS / "showstopper-medley.m4a"
    if not src_audio.exists():
        raise SystemExit(f"missing {src_audio}")
    shutil.copy2(src_audio, audio_dir / "showstopper-medley.m4a")
    write_plate()
    write_props()
    write_screenplay()
    write_notes()
    print(f"Rebuilt {HERE}")


if __name__ == "__main__":
    main()
