"""Compile beat sheets into Godot shot JSON using the pose library."""

from __future__ import annotations

import json
from pathlib import Path

from .beats import Issue, collect_unresolved, load_beat_sheets
from .cast import load_cast
from .library import ActionLibrary
from .locations import load_locations
from .paths import CAMERA_KIT, RIGS_DIR


def _hold_keys(action: dict, duration: float) -> list:
    keys = [dict(k) for k in (action.get("keys") or [{"t": 0.0, "pose": {}}])]
    if not keys:
        keys = [{"t": 0.0, "pose": {}}]
    last = dict(keys[-1])
    last_t = float(last.get("t", 0.0))
    if duration > last_t + 1e-6:
        hold = {"t": round(duration, 3), "pose": dict(last.get("pose") or {})}
        if last.get("name"):
            hold["name"] = last["name"]
        if last.get("layers"):
            hold["layers"] = last["layers"]
        keys.append(hold)
    elif duration < last_t:
        # trim keys past the shot; keep a key at duration with the pose at that time
        trimmed = [k for k in keys if float(k.get("t", 0)) <= duration + 1e-9]
        if not trimmed:
            trimmed = [keys[0]]
        if float(trimmed[-1].get("t", 0)) < duration - 1e-9:
            end = dict(trimmed[-1])
            end["t"] = round(duration, 3)
            trimmed.append(end)
        keys = trimmed
    return keys


def compile_shot(shot: dict, sheet: dict, library: ActionLibrary, locations,
                 cast, draft: bool = False) -> tuple[dict | None, list[Issue]]:
    issues = []
    scene = int(sheet.get("scene") or 0)
    sid = str(shot.get("id"))
    duration = float(shot.get("duration") or 2.0)
    framing = shot.get("framing") or "medium"
    loc_name = shot.get("location") or sheet.get("location")
    loc_key = locations.lookup(str(loc_name)) if loc_name else None
    if loc_name and loc_key is None:
        issues.append(Issue("location", f"unknown location '{loc_name}'", scene, sid, str(loc_name)))

    characters = []
    layer_states_needed = {}
    for ch in shot.get("characters") or []:
        name = ch.get("name") or ""
        entry = cast.lookup(name)
        if entry is None:
            issues.append(Issue("character", f"unknown character '{name}'", scene, sid, name))
            if draft:
                continue
            continue
        if entry.voice_only:
            issues.append(Issue(
                "voice_only",
                f"{entry.display} is voice only and must never be depicted",
                scene, sid, name,
            ))
            continue
        if entry.no_rig or not entry.rig:
            issues.append(Issue("character", f"{entry.display} has no rig", scene, sid, name))
            if draft:
                continue
            continue
        rig = ch.get("rig") or entry.rig
        action_name = ch.get("action") or "rest"
        action = library.action(rig, action_name)
        if action is None:
            issues.append(Issue(
                "action",
                f"unknown action '{action_name}' for {name} (rig {rig})",
                scene, sid, action_name,
            ))
            if draft:
                action = library.action(rig, "rest") or {"keys": [{"t": 0.0, "pose": {}}]}
            else:
                continue
        keys = _hold_keys(action, duration)
        piece = {
            "id": rig if rig not in {c["id"] for c in characters} else f"{rig}-{len(characters)}",
            "rig": rig,
            "slot": ch.get("placement") or "center",
            "keys": keys,
        }
        if action.get("layers"):
            for k in piece["keys"]:
                if float(k.get("t", 0)) > 0:
                    k["layers"] = action["layers"]
        characters.append(piece)
        layer_states_needed[rig] = library.layer_states(rig)

    if issues and not draft:
        return None, issues
    if not characters:
        if draft:
            return None, issues
        issues.append(Issue("character", "shot has no drawable characters", scene, sid, ""))
        return None, issues

    loc_info = locations.info(loc_key) if loc_key else {}
    bg_color = loc_info.get("background_color") or "#d9c7a3"
    bg_path = locations.background_path(loc_key) if loc_key else None

    # layer_states live per character in the Godot shot file
    for piece in characters:
        states = library.layer_states(piece["rig"])
        if states:
            piece["layer_states"] = states

    doc = {
        "fps": 24,
        "duration": duration,
        "framing": framing,
        "background_color": bg_color,
        "placeholder": True,
        "characters": characters,
        "dialogue": shot.get("dialogue") or [],
        "shot_id": sid,
        "scene": scene,
    }
    if bg_path is not None:
        doc["background"] = str(bg_path)
    return doc, issues


def compile_production(production: Path, draft: bool = False) -> tuple[list[Path], list[Issue]]:
    sheets = load_beat_sheets(production)
    if not sheets:
        raise SystemExit(f"No beat sheets in {production / 'beats'}. Run the beats step first.")
    cast = load_cast()
    locations = load_locations()
    library = ActionLibrary()
    issues = collect_unresolved(sheets, cast, locations, library)
    out_dir = production / "render" / "shots"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    blocking = [i for i in issues if i.kind in {"character", "action", "location", "voice_only", "framing"}]
    if blocking and not draft:
        return [], blocking

    for sheet in sheets:
        for shot in sheet.get("shots") or []:
            doc, shot_issues = compile_shot(shot, sheet, library, locations, cast, draft=draft)
            issues.extend(shot_issues)
            if doc is None:
                continue
            path = out_dir / f"scene-{int(sheet['scene']):02d}-shot-{str(shot['id']).replace('.', '-')}.json"
            path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
            written.append(path)
    # unique issues
    uniq = []
    seen = set()
    for i in issues:
        key = (i.kind, i.scene, i.shot, i.message)
        if key not in seen:
            seen.add(key)
            uniq.append(i)
    return written, uniq
