"""Parse a Fountain screenplay into scenes, action, characters, dialogue.

Supports the Fountain features a writer actually uses here: title page,
scene headings, action, character cues, parentheticals, dialogue,
transitions, and [[notes]]. Notes are how the writer adds inline
direction for shots, actions, placement, location, and timing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional


SCENE_RE = re.compile(
    r"^(INT|EXT|EST|INT\.?/EXT|INT/EXT|I/E)[\. ].+",
    re.IGNORECASE,
)
TITLE_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 ]+):\s*(.*)$")
NOTE_RE = re.compile(r"\[\[(.*?)\]\]", re.DOTALL)
CHAR_EXT_RE = re.compile(r"\s*\(.*\)\s*$")
TRANSITION_RE = re.compile(r"^(FADE IN:|FADE OUT\.|CUT TO:|.+ TO:)$")


@dataclass
class Note:
    text: str
    directives: dict = field(default_factory=dict)


@dataclass
class Dialogue:
    character: str
    parenthetical: Optional[str]
    text: str
    notes: List[Note] = field(default_factory=list)
    extension: Optional[str] = None  # V.O., O.S., CONT'D, ...


@dataclass
class Action:
    text: str
    notes: List[Note] = field(default_factory=list)


@dataclass
class Scene:
    number: int
    heading: str
    elements: list = field(default_factory=list)  # Action | Dialogue | Note
    notes: List[Note] = field(default_factory=list)


@dataclass
class Screenplay:
    title_page: dict
    scenes: List[Scene]
    source_name: str = ""


def parse_directives(note_text: str) -> dict:
    """Read `key: value` pairs from a Fountain note.

    Several directives may share a note, separated by `;` or newlines.
    Unknown keys are kept so the beat generator can report them.
    """
    out = {}
    chunks = re.split(r"[;\n]", note_text)
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" not in chunk:
            out.setdefault("_bare", []).append(chunk)
            continue
        key, value = chunk.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        if key in out:
            prev = out[key]
            if not isinstance(prev, list):
                out[key] = [prev]
            out[key].append(value)
        else:
            out[key] = value
    return out


def _strip_boneyard(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def _notes_in(line: str) -> List[Note]:
    notes = []
    for m in NOTE_RE.finditer(line):
        raw = m.group(1).strip()
        notes.append(Note(text=raw, directives=parse_directives(raw)))
    return notes


def _without_notes(line: str) -> str:
    return NOTE_RE.sub("", line).strip()


def _is_scene_heading(line: str) -> bool:
    if line.startswith(".") and not line.startswith(".."):
        return True
    return bool(SCENE_RE.match(line))


def _is_character_cue(line: str, next_line: Optional[str]) -> bool:
    if not line or next_line is None or next_line.strip() == "":
        return False
    core = CHAR_EXT_RE.sub("", line).strip()
    if core.endswith("^"):
        core = core[:-1].strip()
    if not core:
        return False
    # Fountain: a character cue is uppercase. Allow digits and common punctuation.
    letters = [c for c in core if c.isalpha()]
    if not letters or any(c.islower() for c in letters):
        return False
    if SCENE_RE.match(core):
        return False
    return True


def _character_name(line: str) -> tuple[str, Optional[str]]:
    extension = None
    m = re.search(r"\(([^)]*)\)\s*$", line)
    core = line
    if m:
        extension = m.group(1).strip()
        core = line[: m.start()].strip()
    if core.endswith("^"):
        core = core[:-1].strip()
    return core, extension


def parse_fountain(text: str, source_name: str = "") -> Screenplay:
    text = _strip_boneyard(text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = text.split("\n")

    title_page = {}
    i = 0
    # Title page: Key: Value lines at the top, ended by a blank line.
    if lines and TITLE_RE.match(lines[0]) and not _is_scene_heading(lines[0]):
        while i < len(lines):
            if lines[i].strip() == "":
                i += 1
                break
            m = TITLE_RE.match(lines[i])
            if not m:
                break
            title_page[m.group(1).strip()] = m.group(2).strip()
            i += 1

    scenes: List[Scene] = []
    current: Optional[Scene] = None
    scene_no = 0

    def ensure_scene(heading: str = "UNTITLED") -> Scene:
        nonlocal current, scene_no
        if current is None:
            scene_no += 1
            current = Scene(number=scene_no, heading=heading)
            scenes.append(current)
        return current

    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if stripped == "":
            i += 1
            continue

        # standalone notes
        if stripped.startswith("[[") and stripped.endswith("]]") and stripped.count("[[") == 1:
            notes = _notes_in(stripped)
            sc = ensure_scene()
            for n in notes:
                sc.elements.append(n)
                sc.notes.append(n)
            i += 1
            continue

        if stripped.startswith("#") or stripped.startswith("=") or stripped.startswith("==="):
            i += 1
            continue

        if _is_scene_heading(stripped):
            heading = stripped[1:].strip() if stripped.startswith(".") else stripped
            scene_no += 1
            current = Scene(number=scene_no, heading=heading)
            scenes.append(current)
            i += 1
            continue

        # look ahead for character cue
        nxt = None
        j = i + 1
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        if j < len(lines):
            nxt = lines[j].strip()

        cue_line = _without_notes(stripped)
        if cue_line and _is_character_cue(cue_line, nxt if nxt else ""):
            name, extension = _character_name(cue_line)
            cue_notes = _notes_in(stripped)
            i += 1
            parenthetical = None
            dialogue_lines = []
            dialogue_notes = list(cue_notes)
            while i < len(lines):
                d = lines[i].rstrip()
                ds = d.strip()
                if ds == "":
                    break
                if ds.startswith("(") and ds.endswith(")"):
                    parenthetical = ds[1:-1].strip()
                    i += 1
                    continue
                dialogue_notes.extend(_notes_in(ds))
                spoken = _without_notes(ds)
                if spoken:
                    dialogue_lines.append(spoken)
                i += 1
            sc = ensure_scene()
            sc.elements.append(
                Dialogue(
                    character=name,
                    parenthetical=parenthetical,
                    text=" ".join(dialogue_lines).strip(),
                    notes=dialogue_notes,
                    extension=extension,
                )
            )
            continue

        if TRANSITION_RE.match(stripped) or (stripped.startswith(">") and not stripped.endswith("<")):
            i += 1
            continue

        # action (may carry inline notes)
        notes = _notes_in(stripped)
        action_text = _without_notes(stripped)
        sc = ensure_scene()
        if action_text:
            sc.elements.append(Action(text=action_text, notes=notes))
        elif notes:
            for n in notes:
                sc.elements.append(n)
                sc.notes.append(n)
        for n in notes:
            if n not in sc.notes:
                sc.notes.append(n)
        i += 1

    return Screenplay(title_page=title_page, scenes=scenes, source_name=source_name)
