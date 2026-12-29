#!/usr/bin/env python3
"""Build the 18-48s Showstopper preview beats, vocals, and trimmed audio.

Layouts stay on the corrected showband formation so the layer check can
verify every shot. This preview is a rough, not a performance pass.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "showstopper-test"
START = 18.3
END = 48.0


def vocals() -> list[dict]:
    data = json.loads((SRC / "inputs" / "transcript-small.json").read_text(encoding="utf-8"))
    sung = []
    for seg in data:
        for word in seg.get("words") or []:
            if float(word.get("p") or 0) < 0.4:
                continue
            start = float(word["start"])
            end = float(word["end"])
            if end < START or start > END:
                continue
            sung.append({"start": round(start, 3), "end": round(end, 3), "word": word["word"].strip()})
    return sung


def shot(sid, start, dur, formation, camera, chars, layout=None):
    lines = [
        f"- id: '{sid}'",
        f"  start: {start}",
        f"  duration: {dur}",
        "  location: love-note-stage",
        f"  formation: {formation}",
        f"  camera: {camera}",
        "  loop: true",
        "  characters:",
    ]
    for ch in chars:
        lines.append(f"  - name: {ch['name']}")
        lines.append(f"    rig: yni-{ch['name'].lower()}")
        lines.append(f"    placement: {ch['slot']}")
        lines.append(f"    action: {ch['action']}")
        if ch.get("prop"):
            lines.append(f"    prop: {ch['prop']}")
    if layout:
        lines.append(f"  layout: {layout}")
    return "\n".join(lines)


def main() -> None:
    (HERE / "beats").mkdir(parents=True, exist_ok=True)
    (HERE / "score").mkdir(parents=True, exist_ok=True)
    (HERE / "audio").mkdir(parents=True, exist_ok=True)
    sung = vocals()
    vocal_lines = ["sung:"]
    for item in sung:
        vocal_lines.append(f"  - start: {item['start']}")
        vocal_lines.append(f"    end: {item['end']}")
        vocal_lines.append(f"    word: {item['word']}")
    (HERE / "score" / "vocals.yaml").write_text("\n".join(vocal_lines) + "\n", encoding="utf-8")

    shots = [
        shot("1.1", 18.3, 2.7, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-ukulele"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
        shot("1.2", 21.0, 3.5, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-ukulele"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
        shot("1.3", 24.5, 3.6, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-ukulele"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ], layout="split-2x2"),
        shot("1.4", 28.1, 4.0, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-ukulele"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
        shot("1.5", 32.1, 3.9, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "play_tambourine", "prop": "show-tambourine"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-guitar"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
        shot("1.6", 36.0, 4.0, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "play_tambourine", "prop": "show-tambourine"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-guitar"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
        shot("1.7", 40.0, 4.0, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing", "prop": "show-tambourine"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ], layout="split-2x2"),
        shot("1.8", 44.0, 4.0, "showband-4", "hold", [
            {"name": "RED", "slot": "slot-1", "action": "sing", "prop": "show-tambourine"},
            {"name": "BLUE", "slot": "slot-2", "action": "sing", "prop": "show-bass"},
            {"name": "YELLOW", "slot": "slot-3", "action": "sing", "prop": "show-guitar"},
            {"name": "GREEN", "slot": "slot-4", "action": "sing"},
        ]),
    ]
    body = "scene: 1\nheading: INT. LOVE NOTE STAGE\nlocation: love-note-stage\nshots:\n" + "\n".join(shots) + "\n"
    (HERE / "beats" / "scene-01.yaml").write_text(body, encoding="utf-8")
    audio = HERE / "audio" / "preview.m4a"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", str(START), "-to", str(END),
        "-i", str(SRC / "inputs" / "showstopper-medley.m4a"),
        "-c:a", "aac", "-b:a", "160k", str(audio),
    ], check=True)
    (HERE / "score" / "score.yaml").write_text(
        f"track: audio/preview.m4a\nduration: {END - START}\npreview_start: {START}\n",
        encoding="utf-8",
    )
    print(f"preview {START}-{END}, {len(sung)} sung words")


if __name__ == "__main__":
    main()
