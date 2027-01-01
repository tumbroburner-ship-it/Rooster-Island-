#!/usr/bin/env python3
"""Half-Conch Hustle — fountain-to-beats generator.
Parses screenplay.fountain and emits beats/half-conch-beats.yaml + .json.
Pipeline role: screenplay -> beats -> keyframe rigging (Animation Master).
Durations are estimates at island-noir dialogue pace; they are scaffolding
for the sync draft, not the product.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "screenplay.fountain"
OUT_YAML = HERE / "beats" / "half-conch-beats.yaml"
OUT_JSON = HERE / "beats" / "half-conch-beats.json"

WPM = 150.0          # spoken pace, words per minute
ACTION_SEC = 2.5     # a described action beat
REACTION_SEC = 1.5   # a look / freeze / smile

SCENE_META = {
    "EXT. MANGO'S BAR - DUSK": dict(location="mangos-bar-exterior", plate="mangos-bar-ext-dusk",
        music="gold-stars-ska-on-stage-leaks-outside", light="dusk, pier lights flickering on"),
    "INT. MANGO'S BAR - CONTINUOUS": dict(location="mangos-bar-interior", plate="mangos-bar-int-booth",
        music="MANGOS-TENSION (Paka leitmotif) under; Gold Stars live on stage",
        light="bar practicals, stage spill"),
    "RADIO FREE ROOSTER BREAK (VOICE ONLY)": dict(location="voice-only", plate=None,
        music="MANGOS-TENSION tail, vinyl break", light=None),
}

def est_seconds(kind, text):
    if kind == "dialogue":
        return max(1.2, len(text.split()) / WPM * 60.0)
    if kind == "action":
        return ACTION_SEC
    return REACTION_SEC

def parse(text):
    lines = text.splitlines()
    beats, scene, current = [], None, None
    i = 0
    while i < len(lines):
        raw = lines[i].rstrip()
        line = raw.strip()
        i += 1
        if not line or line.startswith("Title:") or line in ("FADE IN:", "CUT TO:"):
            continue
        if re.match(r"^(EXT\.|INT\.|RADIO FREE ROOSTER)", line):
            scene = line
            beats.append(dict(kind="scene", heading=line, **SCENE_META.get(line, {})))
            continue
        if re.match(r"^[A-Z][A-Z0-9 .()'’-]+$", line) and len(line) <= 42 and not line.endswith("."):
            # character cue; optional parenthetical + dialogue follow
            char = line
            paren, dialogue = None, []
            while i < len(lines):
                nxt = lines[i].strip()
                if nxt.startswith("(") and nxt.endswith(")") and not dialogue:
                    paren = nxt.strip("()"); i += 1; continue
                if nxt and not re.match(r"^[A-Z][A-Z0-9 .()'’-]+$", nxt):
                    dialogue.append(nxt); i += 1; continue
                break
            if dialogue:
                beats.append(dict(kind="dialogue", scene=scene, character=char,
                                  parenthetical=paren, line=" ".join(dialogue)))
                continue
        beats.append(dict(kind="action", scene=scene, text=line))
    return beats

def main():
    beats = parse(SRC.read_text(encoding="utf-8"))
    t, out = 0.0, []
    n = 0
    for b in beats:
        if b["kind"] == "scene":
            out.append(b); continue
        n += 1
        d = round(est_seconds(b["kind"], b.get("line") or b.get("text", "")), 1)
        b = dict(b); b.update(beat=n, start=round(t, 1), duration=d,
                              end=round(t + d, 1)); t += d
        # pipeline fields the keyframe engine consumes
        b["rigs"] = sorted({w for w in re.findall(r"\b(ZERO|PAKA|KEONE|KU|KIMO|KAINOA|KAI|ALTON)\b",
                             (b.get("text") or "") + " " + (b.get("character") or ""))})
        b["music"] = "MANGOS-TENSION" if b.get("scene", "").startswith("INT.") else None
        out.append(b)
    doc = dict(production="half-conch-hustle", title="Mango's Bar - The Half-Conch Hustle",
               source="screenplay.fountain", total_seconds=round(t, 1), beats=out)
    OUT_JSON.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    y = ["production: half-conch-hustle", "title: \"Mango's Bar - The Half-Conch Hustle\"",
         f"total_seconds: {round(t,1)}", "beats:"]
    for b in out:
        if b["kind"] == "scene":
            y.append(f"  - scene: \"{b['heading']}\""); y.append(f"    location: {b.get('location')}")
            continue
        y.append(f"  - beat: {b['beat']}")
        y.append(f"    kind: {b['kind']}")
        if b["kind"] == "dialogue":
            y.append(f"    character: {b['character']}")
            if b.get("parenthetical"): y.append(f"    parenthetical: \"{b['parenthetical']}\"")
            y.append(f"    line: \"{b['line']}\"")
        else:
            y.append(f"    text: \"{b['text']}\"")
        y.append(f"    start: {b['start']}"); y.append(f"    duration: {b['duration']}")
        y.append(f"    rigs: [{', '.join(b['rigs'])}]")
        if b.get("music"): y.append(f"    music: {b['music']}")
    OUT_YAML.write_text("\n".join(y) + "\n", encoding="utf-8")
    print(f"beats: {n} | total {round(t,1)}s | wrote {OUT_YAML.name}, {OUT_JSON.name}")

if __name__ == "__main__":
    sys.exit(main())
