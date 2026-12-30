"""Turn a parsed screenplay into human-editable beat sheets.

Re-generating from a revised screenplay keeps the writer's edits:
fields the writer changed since the last generation stay; fields the
writer left alone take the new generation.
"""

from __future__ import annotations

import copy
import re
from pathlib import Path

from .cast import CastMap, load_cast, normalize_name
from .fountain import Action, Dialogue, Note, Screenplay, parse_fountain
from .library import ActionLibrary
from .locations import LocationMap, load_locations, slug_heading
from .yamlio import dump_yaml, load_yaml

WORDS_PER_SEC = 2.5
MIN_LINE = 1.2
MOVE_IN = 0.4


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _directive_values(notes: list[Note], key: str) -> list[str]:
    out = []
    for n in notes:
        if key in n.directives:
            out.extend(str(v) for v in _as_list(n.directives[key]))
        # aliases
        aliases = {"shot": ["framing"], "framing": ["shot"],
                   "duration": ["timing"], "timing": ["duration"],
                   "place": ["placement"], "placement": ["place"],
                   "prop": ["instrument"], "instrument": ["prop"],
                   "color": ["variant"], "variant": ["color"],
                   "duration_beats": ["beats"], "beats": ["duration_beats"],
                   "duration_bars": ["bars"], "bars": ["duration_bars"]}
        for alt in aliases.get(key, []):
            if alt in n.directives:
                out.extend(str(v) for v in _as_list(n.directives[alt]))
    return out


def _parse_action_directive(value: str) -> tuple[str | None, str]:
    """`raise` or `DIG raise` or `DIG: raise`."""
    value = value.strip()
    if ":" in value:
        who, act = value.split(":", 1)
        return who.strip(), act.strip()
    parts = value.split()
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    return None, value


def _parse_place_directive(value: str) -> tuple[str | None, str]:
    value = value.strip()
    if ":" in value:
        who, slot = value.split(":", 1)
        return who.strip(), slot.strip()
    parts = value.split()
    if len(parts) >= 2:
        return " ".join(parts[:-1]), parts[-1]
    return None, value


def _line_duration(text: str) -> float:
    words = len(text.split()) if text else 0
    return max(MIN_LINE, words / WORDS_PER_SEC + 0.4)


def _default_framing(n_chars: int) -> str:
    if n_chars <= 1:
        return "medium"
    if n_chars == 2:
        return "two-shot"
    return "wide"


def _default_slots(n: int) -> list[str]:
    if n <= 1:
        return ["center"]
    if n == 2:
        return ["left", "right"]
    slots = ["left", "center", "right"]
    while len(slots) < n:
        slots.append("center")
    return slots[:n]


class Issue:
    def __init__(self, kind: str, message: str, scene: int, shot: str, source: str = ""):
        self.kind = kind
        self.message = message
        self.scene = scene
        self.shot = shot
        self.source = source

    def as_dict(self):
        return {
            "kind": self.kind,
            "message": self.message,
            "scene": self.scene,
            "shot": self.shot,
            "source": self.source,
        }

    def __str__(self):
        where = f"scene {self.scene} shot {self.shot}"
        extra = f" ({self.source})" if self.source else ""
        return f"{where}: {self.message}{extra}"


def generate_scene_beats(
    scene,
    screenplay: Screenplay,
    cast: CastMap,
    locations: LocationMap,
    library: ActionLibrary,
) -> tuple[dict, list[Issue]]:
    issues: list[Issue] = []
    shots = []
    current = _new_shot(scene.number, 1)
    on_stage: dict[str, dict] = {}  # key -> character dict

    def shot_id():
        return current["id"]

    def ensure_character(entry, source: str, slot_hint: str | None = None):
        if entry.voice_only:
            issues.append(Issue(
                "voice_only",
                f"{entry.display} is voice only and must never be depicted",
                scene.number, shot_id(), source,
            ))
            return None
        if entry.no_rig or not entry.rig:
            issues.append(Issue(
                "character",
                f"{entry.display} has no rig (not invented)",
                scene.number, shot_id(), source,
            ))
            return None
        if entry.key not in on_stage:
            on_stage[entry.key] = {
                "name": entry.display,
                "rig": entry.rig,
                "placement": slot_hint or "",
                "action": "rest",
            }
            current["characters"].append(on_stage[entry.key])
        elif slot_hint:
            on_stage[entry.key]["placement"] = slot_hint
        return on_stage[entry.key]

    def apply_action(who: str | None, action: str, source: str):
        action = action.strip()
        target = None
        if who:
            entry = cast.lookup(who)
            if entry is None:
                issues.append(Issue("character", f"unknown character '{who}'",
                                    scene.number, shot_id(), source))
                return
            target = ensure_character(entry, source)
        elif len(on_stage) == 1:
            target = next(iter(on_stage.values()))
        elif current.get("_last_speaker"):
            entry = cast.lookup(current["_last_speaker"])
            if entry and entry.key in on_stage:
                target = on_stage[entry.key]
        if target is None:
            issues.append(Issue(
                "action",
                f"action '{action}' needs a character name (several people are on stage)",
                scene.number, shot_id(), source,
            ))
            return
        rig = target["rig"]
        if library.action(rig, action) is None:
            issues.append(Issue(
                "action",
                f"unknown action '{action}' for {target['name']} (rig {rig}). "
                f"Known: {', '.join(library.action_names(rig)) or '(none)'}",
                scene.number, shot_id(), source,
            ))
            target["action"] = action  # keep the writer's word so they can see it
            target["action_unresolved"] = True
            return
        target["action"] = action
        target.pop("action_unresolved", None)

    def start_new_shot_if_needed():
        nonlocal current, on_stage
        if current["characters"] or current["dialogue"] or current.get("_had_content"):
            shots.append(_finish_shot(current, issues, scene.number, library))
            current = _new_shot(scene.number, len(shots) + 1)
            on_stage = {}

    # location from heading, unless a note overrides
    loc_key = locations.lookup(scene.heading) or locations.lookup(slug_heading(scene.heading))
    scene_location = loc_key or slug_heading(scene.heading)
    if loc_key is None:
        issues.append(Issue(
            "location",
            f"unknown location '{scene.heading}' (slug '{scene_location}'). "
            "Add it to studio/locations.yaml.",
            scene.number, f"{scene.number}.1", scene.heading,
        ))

    for el in scene.elements:
        notes = []
        source = ""
        if isinstance(el, Note):
            notes = [el]
            source = f"[[{el.text}]]"
        elif isinstance(el, Action):
            notes = el.notes
            source = el.text
            current["_had_content"] = True
            for entry in cast.find_in_text(el.text):
                if entry.voice_only:
                    # named in action = depicting
                    issues.append(Issue(
                        "voice_only",
                        f"{entry.display} is voice only and must never be depicted",
                        scene.number, shot_id(), el.text,
                    ))
                else:
                    ensure_character(entry, el.text)
        elif isinstance(el, Dialogue):
            notes = el.notes
            source = f"{el.character}: {el.text}"
            current["_had_content"] = True
            current["_last_speaker"] = el.character

        # shot / framing notes start a new shot when the current one has content
        shot_dirs = _directive_values(notes, "shot") + _directive_values(notes, "framing")
        # _directive_values already aliases shot/framing/camera, so unique
        shot_dirs = list(dict.fromkeys(shot_dirs))
        if shot_dirs:
            start_new_shot_if_needed()
            current["framing"] = shot_dirs[-1]
            current["_had_content"] = True

        for loc in _directive_values(notes, "location"):
            key = locations.lookup(loc)
            if key is None:
                issues.append(Issue("location", f"unknown location '{loc}'",
                                    scene.number, shot_id(), source))
                current["location"] = loc
            else:
                current["location"] = key
                scene_location = key

        for dur in list(dict.fromkeys(
            _directive_values(notes, "duration") + _directive_values(notes, "timing")
        )):
            try:
                current["duration"] = float(dur)
                current["_duration_locked"] = True
            except ValueError:
                issues.append(Issue("timing", f"could not read duration '{dur}'",
                                    scene.number, shot_id(), source))

        for beats in list(dict.fromkeys(
            _directive_values(notes, "duration_beats") + _directive_values(notes, "beats")
        )):
            try:
                current["duration_beats"] = float(beats)
            except ValueError:
                issues.append(Issue("timing", f"could not read duration_beats '{beats}'",
                                    scene.number, shot_id(), source))
        for bars in list(dict.fromkeys(
            _directive_values(notes, "duration_bars") + _directive_values(notes, "bars")
        )):
            try:
                current["duration_bars"] = float(bars)
            except ValueError:
                issues.append(Issue("timing", f"could not read duration_bars '{bars}'",
                                    scene.number, shot_id(), source))

        for cam in _directive_values(notes, "camera"):
            current["camera"] = cam
            current["_had_content"] = True
        for form in _directive_values(notes, "formation"):
            current["formation"] = form
            current["_had_content"] = True
        for layout in _directive_values(notes, "layout") + _directive_values(notes, "split_screen") + _directive_values(notes, "split-screen"):
            current["layout"] = layout
            current["_had_content"] = True
        for section in _directive_values(notes, "section"):
            current["section"] = section
            current["_had_content"] = True
        for loop in _directive_values(notes, "loop"):
            who, _rest = _parse_action_directive(loop) if " " in loop.strip() else (loop.strip(), "")
            target_name = who or loop.strip()
            entry = cast.lookup(target_name)
            if entry and entry.key in on_stage:
                on_stage[entry.key]["loop"] = True
            elif len(on_stage) == 1 and loop.strip().lower() in {"true", "yes", "1", "loop"}:
                next(iter(on_stage.values()))["loop"] = True
            else:
                current["loop"] = True
        for color in _directive_values(notes, "color") + _directive_values(notes, "variant"):
            who, variant = _parse_place_directive(color)
            if who:
                entry = cast.lookup(who)
                if entry is None:
                    issues.append(Issue("character", f"unknown character '{who}'",
                                        scene.number, shot_id(), source))
                else:
                    ch = ensure_character(entry, source)
                    if ch:
                        ch["color"] = variant
            elif len(on_stage) == 1:
                next(iter(on_stage.values()))["color"] = variant
            else:
                issues.append(Issue("color", f"color '{variant}' needs a character name",
                                    scene.number, shot_id(), source))
        for prop in _directive_values(notes, "prop") + _directive_values(notes, "instrument"):
            who, held = _parse_place_directive(prop)
            if who:
                entry = cast.lookup(who)
                if entry is None:
                    issues.append(Issue("character", f"unknown character '{who}'",
                                        scene.number, shot_id(), source))
                else:
                    ch = ensure_character(entry, source)
                    if ch:
                        ch["prop"] = held
            elif len(on_stage) == 1:
                next(iter(on_stage.values()))["prop"] = held
            else:
                issues.append(Issue("prop", f"prop '{held}' needs a character name",
                                    scene.number, shot_id(), source))
        for freeze in _directive_values(notes, "freeze"):
            current["freeze"] = _parse_freeze(freeze)
        for fade in _directive_values(notes, "fade"):
            current["fade"] = _parse_fade(fade)

        for place in _directive_values(notes, "place") + _directive_values(notes, "placement"):
            who, slot = _parse_place_directive(place)
            slot = slot.lower()
            if who:
                entry = cast.lookup(who)
                if entry is None:
                    issues.append(Issue("character", f"unknown character '{who}'",
                                        scene.number, shot_id(), source))
                else:
                    ch = ensure_character(entry, source, slot)
                    if ch:
                        ch["placement"] = slot
            elif len(on_stage) == 1:
                next(iter(on_stage.values()))["placement"] = slot
            else:
                issues.append(Issue("placement",
                                    f"placement '{slot}' needs a character name",
                                    scene.number, shot_id(), source))

        if isinstance(el, Dialogue):
            entry = cast.lookup(el.character)
            voice_only = bool(entry and entry.voice_only)
            if entry is None:
                issues.append(Issue("character", f"unknown character '{el.character}'",
                                    scene.number, shot_id(), source))
            elif not voice_only:
                ensure_character(entry, source)
            # parenthetical: if it exactly names an action, use it
            if el.parenthetical and entry and entry.rig:
                paren = el.parenthetical.strip()
                if library.action(entry.rig, paren):
                    apply_action(el.character, paren, source)
            line_id = f"{current['id']}.d{len(current['dialogue']) + 1}"
            current["dialogue"].append({
                "id": line_id,
                "character": entry.display if entry else el.character,
                "parenthetical": el.parenthetical,
                "line": el.text,
                "voice_only": voice_only,
                "audio": None,
            })

        for act in _directive_values(notes, "action"):
            who, action = _parse_action_directive(act)
            apply_action(who, action, source or act)

        # unknown bare notes / unknown keys
        for n in notes:
            for key in n.directives:
                if key in {"shot", "framing", "camera", "location", "action",
                           "place", "placement", "duration", "timing", "_bare",
                           "formation", "duration_beats", "beats", "duration_bars",
                           "bars", "loop", "color", "variant", "prop", "instrument",
                           "freeze", "fade", "start_beat", "start_bar",
                           "layout", "split_screen", "split-screen", "section"}:
                    continue
                issues.append(Issue(
                    "direction",
                    f"unknown direction '{key}' in note [[{n.text}]]",
                    scene.number, shot_id(), n.text,
                ))

    if current["characters"] or current["dialogue"] or current.get("_had_content") or not shots:
        shots.append(_finish_shot(current, issues, scene.number, library))

    # fill scene location onto shots that didn't override
    for sh in shots:
        if not sh.get("location"):
            sh["location"] = scene_location
        elif locations.lookup(str(sh["location"])) is None:
            # already reported if it came from a note; heading reported above
            pass

    sheet = {
        "scene": scene.number,
        "heading": scene.heading,
        "location": scene_location,
        "source": screenplay.source_name,
        "shots": shots,
        "unresolved": [i.as_dict() for i in issues],
    }
    return sheet, issues


def _parse_freeze(value: str) -> dict:
    """`at_beat 16 hold_beats 2` or `16 2`."""
    parts = value.replace(",", " ").split()
    out: dict = {}
    i = 0
    nums = []
    while i < len(parts):
        tok = parts[i]
        if tok in {"at_beat", "at"} and i + 1 < len(parts):
            try:
                out["at_beat"] = float(parts[i + 1])
            except ValueError:
                pass
            i += 2
            continue
        if tok in {"hold_beats", "hold"} and i + 1 < len(parts):
            try:
                out["hold_beats"] = float(parts[i + 1])
            except ValueError:
                pass
            i += 2
            continue
        try:
            nums.append(float(tok))
        except ValueError:
            pass
        i += 1
    if "at_beat" not in out and nums:
        out["at_beat"] = nums[0]
    if "hold_beats" not in out and len(nums) > 1:
        out["hold_beats"] = nums[1]
    return out


def _parse_fade(value: str) -> dict:
    parts = value.replace(",", " ").split()
    out: dict = {}
    nums = []
    i = 0
    while i < len(parts):
        tok = parts[i]
        if tok in {"duration_beats", "beats", "duration"} and i + 1 < len(parts):
            try:
                key = "duration_beats" if tok != "duration" else "duration"
                out[key] = float(parts[i + 1])
            except ValueError:
                pass
            i += 2
            continue
        try:
            nums.append(float(tok))
        except ValueError:
            pass
        i += 1
    if "duration_beats" not in out and "duration" not in out and nums:
        out["duration_beats"] = nums[0]
    return out


def _new_shot(scene_no: int, index: int) -> dict:
    return {
        "id": f"{scene_no}.{index}",
        "framing": "",
        "duration": None,
        "location": "",
        "characters": [],
        "dialogue": [],
        "_had_content": False,
        "_duration_locked": False,
        "_last_speaker": None,
    }


def _finish_shot(shot: dict, issues: list[Issue], scene_no: int, library: ActionLibrary) -> dict:
    chars = shot["characters"]
    if not shot["framing"]:
        shot["framing"] = _default_framing(len(chars))
    slots = _default_slots(len(chars))
    for i, ch in enumerate(chars):
        if not ch.get("placement"):
            ch["placement"] = slots[i] if i < len(slots) else "center"
        if ch.get("action_unresolved"):
            pass
        elif not ch.get("action"):
            ch["action"] = "rest"
        ch.pop("action_unresolved", None)
    if not shot.get("_duration_locked") or shot["duration"] is None:
        dur = 2.0
        for line in shot["dialogue"]:
            dur += _line_duration(line.get("line") or "")
        # leave room for the move into the pose
        dur = max(dur, MOVE_IN + 1.0)
        shot["duration"] = round(dur, 2)
    shot.pop("_had_content", None)
    shot.pop("_duration_locked", None)
    shot.pop("_last_speaker", None)
    return shot


def generate_all(screenplay: Screenplay, cast=None, locations=None, library=None):
    cast = cast or load_cast()
    locations = locations or load_locations()
    library = library or ActionLibrary()
    sheets = []
    all_issues = []
    for scene in screenplay.scenes:
        sheet, issues = generate_scene_beats(scene, screenplay, cast, locations, library)
        sheets.append(sheet)
        all_issues.extend(issues)
    return sheets, all_issues


# ---------------------------------------------------------------- merge
WRITER_SHOT_KEYS = (
    "framing", "duration", "location", "characters", "dialogue", "notes",
    "camera", "formation", "duration_beats", "duration_bars",
    "freeze", "fade", "loop", "start_beat", "start_bar",
    "layout", "split_screen", "section",
)


def _shot_map(sheet: dict) -> dict:
    return {str(s.get("id")): s for s in sheet.get("shots") or []}


def merge_sheet(new: dict, current: dict | None, previous: dict | None) -> tuple[dict, list[str]]:
    """Keep writer edits. `previous` is the last auto-generated sheet."""
    notes = []
    if not current:
        return new, notes
    if previous is None:
        # No baseline: keep the writer's file and report that a merge
        # could not tell edits from generation.
        notes.append(
            f"scene {new.get('scene')}: no previous generation on file; "
            "kept the existing beat sheet. Delete it to take a fresh generation."
        )
        return current, notes

    merged = copy.deepcopy(new)
    # scene-level: keep writer heading? heading comes from screenplay.
    if current.get("location") != previous.get("location") and current.get("location") != new.get("location"):
        merged["location"] = current["location"]
        notes.append(f"scene {new.get('scene')}: kept your location edit")

    new_shots = _shot_map(new)
    cur_shots = _shot_map(current)
    prev_shots = _shot_map(previous)
    out_shots = []
    seen = set()

    for shot in new.get("shots") or []:
        sid = str(shot.get("id"))
        seen.add(sid)
        cur = cur_shots.get(sid)
        prev = prev_shots.get(sid)
        if cur is None:
            out_shots.append(shot)
            continue
        if prev is not None and cur == prev:
            out_shots.append(shot)
            continue
        # writer edited this shot (or no previous shot)
        kept = copy.deepcopy(shot)
        if prev is None:
            out_shots.append(cur)
            notes.append(f"scene {new.get('scene')} shot {sid}: kept your shot (no baseline)")
            continue
        for key in WRITER_SHOT_KEYS:
            if cur.get(key) != prev.get(key):
                kept[key] = copy.deepcopy(cur.get(key))
                notes.append(f"scene {new.get('scene')} shot {sid}: kept your edit to {key}")
        # if screenplay also changed the same field, still keep writer
        out_shots.append(kept)

    # writer-added shots (ids not in the new generation)
    for sid, cur in cur_shots.items():
        if sid not in seen:
            prev = prev_shots.get(sid)
            if prev is None or cur != prev:
                out_shots.append(cur)
                notes.append(
                    f"scene {new.get('scene')} shot {sid}: kept your shot "
                    "(no longer in the screenplay generation)"
                )
            # if it was generated last time and the writer didn't edit it, drop it

    merged["shots"] = out_shots
    if current.get("notes") and current.get("notes") != previous.get("notes"):
        merged["notes"] = current["notes"]
    return merged, notes


def write_beats(production: Path, sheets: list[dict], merge: bool = True) -> list[str]:
    beats_dir = production / "beats"
    gen_dir = beats_dir / ".generated"
    beats_dir.mkdir(parents=True, exist_ok=True)
    gen_dir.mkdir(parents=True, exist_ok=True)
    messages = []
    for sheet in sheets:
        name = f"scene-{int(sheet['scene']):02d}.yaml"
        dest = beats_dir / name
        prev_path = gen_dir / name
        current = load_yaml(dest) if dest.exists() else None
        previous = load_yaml(prev_path) if prev_path.exists() else None
        to_write = sheet
        if merge and current:
            to_write, notes = merge_sheet(sheet, current, previous)
            messages.extend(notes)
        header = (
            f"Beat sheet for scene {sheet['scene']}: {sheet['heading']}\n"
            "Edit this file. Re-running beats keeps your changes.\n"
            "Shots, characters, placement, actions, dialogue, timing."
        )
        dump_yaml(dest, to_write, header=header)
        dump_yaml(prev_path, sheet)
    return messages


def load_beat_sheets(production: Path) -> list[dict]:
    beats_dir = production / "beats"
    sheets = []
    for path in sorted(beats_dir.glob("scene-*.yaml")):
        sheets.append(load_yaml(path))
    return sheets


def collect_unresolved(sheets: list[dict], cast=None, locations=None, library=None) -> list[Issue]:
    """Re-check a (possibly edited) beat sheet against cast, locations, poses."""
    cast = cast or load_cast()
    locations = locations or load_locations()
    library = library or ActionLibrary()
    issues = []
    for sheet in sheets:
        scene = int(sheet.get("scene") or 0)
        loc = sheet.get("location")
        if loc and locations.lookup(str(loc)) is None:
            issues.append(Issue("location", f"unknown location '{loc}'",
                                scene, f"{scene}.?", str(loc)))
        for shot in sheet.get("shots") or []:
            sid = str(shot.get("id"))
            sloc = shot.get("location") or loc
            if sloc and locations.lookup(str(sloc)) is None:
                issues.append(Issue("location", f"unknown location '{sloc}'",
                                    scene, sid, str(sloc)))
            framing = shot.get("framing") or ""
            if framing and framing not in {"wide", "two-shot", "medium", "close"}:
                issues.append(Issue("framing", f"unknown framing '{framing}'",
                                    scene, sid, framing))
            for ch in shot.get("characters") or []:
                name = ch.get("name") or ""
                entry = cast.lookup(name)
                if entry is None:
                    issues.append(Issue("character", f"unknown character '{name}'",
                                        scene, sid, name))
                    continue
                if entry.voice_only:
                    issues.append(Issue(
                        "voice_only",
                        f"{entry.display} is voice only and must never be depicted",
                        scene, sid, name,
                    ))
                    continue
                if entry.no_rig or not entry.rig:
                    issues.append(Issue("character", f"{entry.display} has no rig",
                                        scene, sid, name))
                    continue
                rig = ch.get("rig") or entry.rig
                action = ch.get("action") or "rest"
                if action not in {"hit", "hit-react", "idle", "rest"} and library.action(rig, action) is None:
                    issues.append(Issue(
                        "action",
                        f"unknown action '{action}' for {name} (rig {rig})",
                        scene, sid, action,
                    ))
            for line in shot.get("dialogue") or []:
                speaker = line.get("character") or ""
                entry = cast.lookup(speaker)
                if entry is None:
                    issues.append(Issue("character", f"unknown character '{speaker}'",
                                        scene, sid, speaker))
    return issues
