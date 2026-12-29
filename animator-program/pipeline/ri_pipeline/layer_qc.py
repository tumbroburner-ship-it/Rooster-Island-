"""Layer and layout checks for compiled shots.

Order lists are back to front, matching the Godot rig. These checks read
compiled shot JSON and the rig manifests. They do not render.
"""

from __future__ import annotations

import json
from pathlib import Path

from .motion import FEET_BOTTOM, character_box
from .paths import RIGS_DIR

# Held instruments sit in front of the torso and behind the hands that hold them.
PROP_RULES = {
    "show-bass": {"in_front_of": ["torso"], "behind": ["forearm_L", "forearm_R", "head"]},
    "show-guitar": {"in_front_of": ["torso"], "behind": ["forearm_L", "forearm_R", "head"]},
    "show-ukulele": {"in_front_of": ["torso"], "behind": ["forearm_L", "forearm_R", "head"]},
    "show-tambourine": {"in_front_of": ["torso", "upperarm_R"], "behind": ["forearm_R", "head"]},
    "show-trumpet": {"in_front_of": ["torso", "upperarm_R"], "behind": ["forearm_R", "head"]},
    "head_sing": {"in_front_of": ["head"], "behind": []},
}

# Love Note plate, in plate pixels. Scaled to the shot canvas by QC.
STAGE = {
    "plate": [1920, 1088],
    "floor_y": 940,
    "floor_tol": 70,
    "drums": [0, 400, 450, 900],
    "keys": [1400, 500, 1920, 900],
}


def _finding(kind: str, shot: str, detail: str) -> dict:
    return {"kind": kind, "shot": shot, "detail": detail}


def _rig_manifest(rig: str) -> dict:
    path = RIGS_DIR / f"{rig}.rig.v2.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _body_order(manifest: dict) -> list[str]:
    return list((manifest.get("layer_manifest") or {}).get("rest_z_order_back_to_front") or [])


def _state_order(state: dict, body: list[str]) -> list[str]:
    if state.get("order"):
        return list(state["order"])
    order = list(body)
    for prop in state.get("props") or []:
        name = prop.get("name")
        after = prop.get("after")
        if not name or name in order:
            continue
        if after and after in order:
            order.insert(order.index(after) + 1, name)
        else:
            order.append(name)
    return order


def _duplicates(names: list[str]) -> list[str]:
    seen = set()
    dupes = []
    for name in names:
        if name in seen and name not in dupes:
            dupes.append(name)
        seen.add(name)
    return dupes


def check_character_layers(shot_id: str, character: dict) -> list[dict]:
    findings = []
    who = str(character.get("name") or character.get("id") or "character")
    rig = str(character.get("rig") or "")
    manifest = _rig_manifest(rig)
    body = _body_order(manifest)
    if not body:
        findings.append(_finding("layer-missing", shot_id, f"{who} rig '{rig}' has no rest order"))
        return findings

    states = character.get("layer_states") or {}
    used = []
    for key in character.get("keys") or []:
        name = key.get("layers")
        if name:
            used.append(str(name))
    if not states and used:
        findings.append(_finding("layer-missing", shot_id, f"{who} keys name layer states but none are compiled"))
        return findings

    held = []
    for state in states.values():
        for prop in state.get("props") or []:
            pname = prop.get("name")
            if pname and pname != "head_sing" and pname not in held:
                held.append(pname)

    for state_name, state in states.items():
        order = _state_order(state, body)
        declared = [p.get("name") for p in (state.get("props") or []) if p.get("name")]
        extras = [n for n in order if n not in body]
        dupes = _duplicates(order)
        if dupes:
            findings.append(_finding(
                "layer-duplicate", shot_id,
                f"{who} state '{state_name}' lists {', '.join(dupes)} more than once",
            ))
        missing_body = [n for n in body if n not in order]
        if missing_body:
            findings.append(_finding(
                "layer-missing", shot_id,
                f"{who} state '{state_name}' is missing {', '.join(missing_body)}",
            ))
        missing_props = [n for n in declared if n not in order]
        if missing_props:
            findings.append(_finding(
                "layer-missing", shot_id,
                f"{who} state '{state_name}' declares {', '.join(missing_props)} but the order omits them",
            ))
        undeclared = [n for n in extras if n not in declared]
        if undeclared:
            findings.append(_finding(
                "layer-missing", shot_id,
                f"{who} state '{state_name}' draws undeclared {', '.join(undeclared)}",
            ))

        body_seen = [n for n in order if n in body]
        if body_seen != body and not missing_body:
            findings.append(_finding(
                "layer-order", shot_id,
                f"{who} state '{state_name}' body order is {' > '.join(body_seen)}, expected {' > '.join(body)}",
            ))

        if "head_sing" in order:
            if "head" not in order or order.index("head_sing") != order.index("head") + 1:
                findings.append(_finding(
                    "layer-mouth", shot_id,
                    f"{who} state '{state_name}' does not keep head_sing directly in front of head",
                ))
        if state_name in {"rest", "hold"} and "head_sing" in order:
            findings.append(_finding(
                "layer-mouth", shot_id,
                f"{who} closed-mouth state '{state_name}' still includes head_sing",
            ))
        if state_name == "sing" and "head_sing" not in order:
            findings.append(_finding(
                "layer-mouth", shot_id,
                f"{who} sing state is missing the head_sing swap",
            ))

        for prop_name in held:
            if prop_name not in order:
                # A closed rest state may drop the instrument only when no key uses it.
                if state_name == "rest" and "hold" in states:
                    continue
                findings.append(_finding(
                    "layer-missing", shot_id,
                    f"{who} state '{state_name}' drops held prop {prop_name}",
                ))
                continue
            rule = PROP_RULES.get(prop_name)
            if not rule:
                continue
            idx = order.index(prop_name)
            for part in rule["in_front_of"]:
                if part in order and order.index(part) > idx:
                    findings.append(_finding(
                        "layer-prop", shot_id,
                        f"{who} {prop_name} is behind {part} in state '{state_name}'",
                    ))
            for part in rule["behind"]:
                if part in order and order.index(part) < idx:
                    findings.append(_finding(
                        "layer-prop", shot_id,
                        f"{who} {prop_name} covers {part} in state '{state_name}'",
                    ))

    for state_name in used:
        if state_name not in states and states:
            findings.append(_finding(
                "layer-missing", shot_id,
                f"{who} key uses unknown layer state '{state_name}'",
            ))
        if state_name == "sing" and "sing" in states and "head_sing" not in _state_order(states["sing"], body):
            findings.append(_finding(
                "layer-mouth", shot_id,
                f"{who} singing key does not swap in head_sing",
            ))
    return findings


def _feet_y(placement: dict) -> float:
    scale = float(placement.get("scale") or 1.0)
    off = placement.get("offset") or [0, 0]
    return float(off[1]) + FEET_BOTTOM * scale


def check_stage_layout(shot_id: str, doc: dict, characters: list[dict]) -> list[dict]:
    findings = []
    if doc.get("split_screen"):
        return findings
    canvas = list(doc.get("size") or STAGE["plate"])
    plate_h = float(STAGE["plate"][1])
    scale_y = float(canvas[1]) / plate_h
    scale_x = float(canvas[0]) / float(STAGE["plate"][0])
    floor_y = STAGE["floor_y"] * scale_y
    tol = STAGE["floor_tol"] * scale_y
    drums = [STAGE["drums"][0] * scale_x, STAGE["drums"][1] * scale_y, STAGE["drums"][2] * scale_x, STAGE["drums"][3] * scale_y]
    keys = [STAGE["keys"][0] * scale_x, STAGE["keys"][1] * scale_y, STAGE["keys"][2] * scale_x, STAGE["keys"][3] * scale_y]
    close = str(doc.get("framing") or "") in {"close", "show-close"}

    placed = []
    for index, ch in enumerate(characters):
        placement = ch.get("placement") or {}
        if not placement:
            continue
        who = str(ch.get("name") or ch.get("id"))
        feet = _feet_y(placement)
        box = character_box(placement)
        placed.append((index, who, feet, box, placement))
        if close:
            continue
        if feet < floor_y - tol:
            findings.append(_finding(
                "layer-ground", shot_id,
                f"{who} feet are at y={feet:.0f}, above the stage floor near y={floor_y:.0f}",
            ))
        elif feet > floor_y + tol + 40:
            findings.append(_finding(
                "layer-ground", shot_id,
                f"{who} feet are at y={feet:.0f}, below the stage floor near y={floor_y:.0f}",
            ))
        # Torso center inside a stage instrument means the performer is standing in it.
        cx = (box[0] + box[2]) / 2.0
        cy = (box[1] + box[3]) / 2.0
        for label, zone in (("drums", drums), ("keyboard", keys)):
            if zone[0] <= cx <= zone[2] and zone[1] <= cy <= zone[3]:
                if not doc.get("foreground_layers"):
                    findings.append(_finding(
                        "layer-stage", shot_id,
                        f"{who} stands in the {label} and the shot has no foreground stage layer",
                    ))

    # Later characters draw in front. A performer closer to camera (larger feet y)
    # must not be listed before a performer farther back when their boxes overlap.
    for i, left in enumerate(placed):
        for right in placed[i + 1:]:
            a, b = left[3], right[3]
            overlap = not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])
            if not overlap:
                continue
            if left[2] > right[2] + 8:
                findings.append(_finding(
                    "layer-depth", shot_id,
                    f"{left[1]} stands closer than {right[1]} but is drawn behind",
                ))

    location_bg = str(doc.get("background") or "")
    if "ln-00-stage-plate" in location_bg and not close:
        if not doc.get("foreground_layers"):
            findings.append(_finding(
                "layer-stage", shot_id,
                f"shot draws performers over the stage plate with no foreground mics or instruments",
            ))
    return findings


def check_shot_layers(doc: dict) -> list[dict]:
    shot_id = str(doc.get("shot_id") or "")
    findings = []
    split = doc.get("split_screen") if isinstance(doc.get("split_screen"), dict) else None
    if split:
        for i, panel in enumerate(split.get("panels") or []):
            panel_id = f"{shot_id}.p{i+1}"
            for ch in panel.get("characters") or []:
                findings.extend(check_character_layers(panel_id, ch))
            if not panel.get("foreground_layers"):
                # Close panels crop the plate. Mics still need to stay in front when the crop includes them.
                findings.append(_finding(
                    "layer-stage", panel_id,
                    "split panel has no foreground layer",
                ))
            for ch in panel.get("characters") or []:
                findings.extend(_check_panel_prop_visible(panel_id, panel, ch))
        return findings
    characters = list(doc.get("characters") or [])
    for ch in characters:
        findings.extend(check_character_layers(shot_id, ch))
    findings.extend(check_stage_layout(shot_id, doc, characters))
    return findings


def _check_panel_prop_visible(panel_id: str, panel: dict, character: dict) -> list[dict]:
    findings = []
    placement = character.get("placement") or {}
    if not placement:
        return findings
    held = []
    for state in (character.get("layer_states") or {}).values():
        for prop in state.get("props") or []:
            name = prop.get("name")
            if name and name != "head_sing" and name not in held:
                held.append((name, prop.get("bbox_master") or []))
    if not held:
        return findings
    scale = float(placement.get("scale") or 1.0)
    off = placement.get("offset") or [0, 0]
    size = panel.get("size") or [0, 0]
    ph = float(size[1] or 0)
    who = str(character.get("name") or character.get("id"))
    for name, box in held:
        if len(box) != 4 or ph <= 0:
            continue
        top = float(off[1]) + float(box[1]) * scale
        if top > ph - 8:
            findings.append(_finding(
                "layer-prop", panel_id,
                f"{who} holds {name}, but the panel crop leaves the instrument below the frame",
            ))
    return findings


def check_production_layers(shots_dir: Path) -> list[dict]:
    findings = []
    if not shots_dir.exists():
        return findings
    files = sorted(shots_dir.glob("scene-*-shot-*.json"))
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        findings.extend(check_shot_layers(doc))
    return findings
