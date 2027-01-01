#!/usr/bin/env python3
"""Half-Conch Hustle — fountain-to-beats generator.
Parses screenplay.fountain and emits beats/half-conch-beats.yaml + .json.
Pipeline role: screenplay -> beats -> keyframe rigging (Animation Master).
Durations are estimates at island-noir dialogue pace; they are scaffolding
for the sync draft, not the product.

The generator reproduces Ryan's hand-corrected beat sheet (2026-12-31:
18 beats, 68.9s). Two rules from that correction are encoded below:

  * A dialogue beat whose parenthetical says "singing" is timed as a SONG
    (SUNG_WPM), not as speech — Alton's line is one 10.0s sung beat, not
    three split beats.
  * Rig extraction counts the characters who PERFORM in a beat, not every
    name the text mentions (see extract_rigs for the full rule).
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "screenplay.fountain"
OUT_YAML = HERE / "beats" / "half-conch-beats.yaml"
OUT_JSON = HERE / "beats" / "half-conch-beats.json"

WPM = 150.0          # spoken pace, words per minute
SUNG_WPM = 150.0     # sung pace, words per minute — calibrated to Ryan's
                     # corrected sheet, where Alton's 25-word line runs
                     # 10.0s. Sung beats take this path so a sung line is
                     # classified and timed as a song, never as speech.
ACTION_SEC = 2.5     # a described action beat

SCENE_META = {
    "EXT. MANGO'S BAR - DUSK": dict(location="mangos-bar-exterior", plate="mangos-bar-ext-dusk",
        music="gold-stars-ska-on-stage-leaks-outside", light="dusk, pier lights flickering on"),
    "INT. MANGO'S BAR - CONTINUOUS": dict(location="mangos-bar-interior", plate="mangos-bar-int-booth",
        music="MANGOS-TENSION (Paka leitmotif) under; Gold Stars live on stage",
        light="bar practicals, stage spill"),
    "RADIO FREE ROOSTER BREAK (VOICE ONLY)": dict(location="voice-only", plate=None,
        music="MANGOS-TENSION tail, vinyl break", light=None),
}

# --- cast and rig rules -----------------------------------------------------
# The YNI Guyz are always listed as one alphabetically sorted block, after
# any principals, in Ryan's sheet (bible/characters/yni.md for the roster).
YNI_GUYZ = ("KAINOA", "KEONE", "KIMO", "KU")
PRINCIPALS = ("ZERO", "PAKA", "ALTON")
ALIASES = {"KAI": "KAINOA"}        # Kai is Kainoa — one character, one rig
VOICE_ONLY = {"MEDIUM RARE"}       # never depicted (canon) -> never rigged
FEMALE = {"PAKA"}                  # antecedent pool for a subject "She"
ALL_RIGS = set(PRINCIPALS) | set(YNI_GUYZ)

NAME_RE = {name: re.compile(r"\b%s\b" % name, re.I)
           for name in PRINCIPALS + YNI_GUYZ + tuple(ALIASES)}
GROUP_RE = re.compile(r"\bYNI GUYZ\b", re.I)
SHE_RE = re.compile(r"\bShe\b")
HE_RE = re.compile(r"(?:^|[.!?]\s+)He\b")
# A name that appears only as the object of a perception verb ("he sees
# Paka") is mentioned, not staged — it earns no rig for the beat.
PERCEPTION_TAIL = re.compile(
    r"(sees|see|saw|watches|watching|hears|hear|looks at|looking at)\s+$", re.I)

def est_seconds(b):
    """Duration estimate for one beat. A dialogue beat whose parenthetical
    says "singing" is timed as a song (SUNG_WPM), not speech."""
    if b["kind"] == "dialogue":
        words = len(b["line"].split())
        if "singing" in (b.get("parenthetical") or "").lower():
            return round(words / SUNG_WPM * 60.0, 1)
        return round(max(1.2, words / WPM * 60.0), 1)
    return ACTION_SEC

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

def extract_rigs(b, state):
    """Rigs = the characters who PERFORM in the beat (Ryan's corrected sheet).

    Dialogue beats rig their speaker only; a voice-only character (Medium
    Rare, never depicted) rigs nobody. Action beats rig every character who
    acts in the text: names in subject position (any case, possessives
    included), the YNI Guyz named as a group or individually, and a
    subject-position "She"/"He" resolved to its antecedent from earlier
    beats. A name that is only mentioned — the object of a perception verb,
    "he sees Paka" — is NOT rigged, and neither is an object pronoun
    ("rise with him"). Exterior action beats rig nobody: an exterior line
    may name people who are inside or on stage (the band in beat 1), but
    nobody is staged in the exterior shot itself.

    Order follows Ryan's sheet: principals in order of first performance,
    then the Guyz present as one alphabetically sorted block.
    `state` carries the "She"/"He" antecedents from beat to beat.
    """
    if b["kind"] == "dialogue":
        base = ALIASES.get(b["character"].split(" (")[0].strip(),
                           b["character"].split(" (")[0].strip())
        if base in VOICE_ONLY or base not in ALL_RIGS:
            return []
        state["she" if base in FEMALE else "he"] = base
        return [base]

    text = b.get("text") or ""
    if b.get("scene", "").startswith("EXT."):
        return []  # exterior establishing beat: nobody is staged in the shot

    mentions = []  # (position, rig name or "GUYZ")
    for name, rx in NAME_RE.items():
        for m in rx.finditer(text):
            if PERCEPTION_TAIL.search(text[:m.start()]):
                continue  # mentioned (seen/heard about), not performing
            mentions.append((m.start(), ALIASES.get(name, name)))
    for m in GROUP_RE.finditer(text):
        mentions.append((m.start(), "GUYZ"))
    # Resolve subject pronouns against this beat's own performers first,
    # then the running antecedents from earlier beats.
    local = {name for _, name in mentions}
    she = "PAKA" if "PAKA" in local else state.get("she")
    he = next((n for _, n in mentions if n != "GUYZ" and n not in FEMALE),
              state.get("he"))
    for m in SHE_RE.finditer(text):
        if she:
            mentions.append((m.start(), she))
    for m in HE_RE.finditer(text):
        if he:
            mentions.append((m.start(), he))
    mentions.sort()

    principals, guyz = [], set()
    for _, name in mentions:
        if name == "GUYZ":
            guyz.update(YNI_GUYZ)
        elif name in YNI_GUYZ:
            guyz.add(name)
        elif name not in principals:
            principals.append(name)
    for name in principals + sorted(guyz):
        state["she" if name in FEMALE else "he"] = name
    return principals + [g for g in sorted(YNI_GUYZ) if g in guyz]

def write_yaml(doc):
    try:
        import yaml
    except ImportError:
        # YAML is a superset of JSON, so the JSON text is valid, lossless
        # YAML. (PyYAML is present in the production environment and
        # reproduces the sheet's YAML twin exactly.)
        OUT_YAML.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8")
        return
    OUT_YAML.write_text(
        yaml.safe_dump(doc, allow_unicode=True, sort_keys=False),
        encoding="utf-8")

def main():
    beats = parse(SRC.read_text(encoding="utf-8"))
    t, out = 0.0, []
    n = 0
    state = {"she": None, "he": None}
    for b in beats:
        if b["kind"] == "scene":
            out.append(b); continue
        n += 1
        d = est_seconds(b)
        b = dict(b); b.update(beat=n, start=round(t, 1), duration=d,
                              end=round(t + d, 1)); t += d
        # pipeline fields the keyframe engine consumes
        b["rigs"] = extract_rigs(b, state)
        b["music"] = "MANGOS-TENSION" if b.get("scene", "").startswith("INT.") else None
        out.append(b)
    doc = dict(production="half-conch-hustle", title="Mango's Bar - The Half-Conch Hustle",
               source="screenplay.fountain", total_seconds=round(t, 1), beats=out)
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    write_yaml(doc)
    print(f"beats: {n} | total {round(t,1)}s | wrote {OUT_YAML.name}, {OUT_JSON.name}")

if __name__ == "__main__":
    sys.exit(main())
