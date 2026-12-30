"""Animate stage: compile richer shots and render picture.

Working:
  - formations for four or more performers
  - color variants (tint stand-in until overlay art exists)
  - held props via layer_states (layer-manifest rules unchanged)
  - looping / beat-synced actions
  - camera moves, freeze, fade
  - split-screen layouts (several panels, each framing its own performer)

Does not invent poses, formations, colors, or layouts. Missing library
entries are reported.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .beats import Issue, collect_unresolved, load_beat_sheets
from .camera import apply_camera_to_frames, load_moves
from .cast import load_cast
from .compile import _hold_keys
from .library import ActionLibrary
from .library_ext import formation_slots, load_formations, load_prop_catalog, load_variants
from .locations import load_locations
from .paths import PROPS_DIR, RIGS_DIR

SING_ACTIONS = {"sing", "singing", "sing-alt"}


def _head_sing_states(rig: str) -> dict | None:
    """Open-mouth overlay from the rig manifest variants.head_sing."""
    path = RIGS_DIR / f"{rig}.rig.v2.json"
    if not path.exists():
        return None
    manifest = json.loads(path.read_text(encoding="utf-8"))
    variant = (manifest.get("variants") or {}).get("head_sing")
    if not variant:
        return None
    order = list((manifest.get("layer_manifest") or {}).get("rest_z_order_back_to_front") or [])
    if "head" not in order:
        return None
    sing_order = list(order)
    if "head_sing" not in sing_order:
        sing_order.insert(sing_order.index("head") + 1, "head_sing")
    part_file = variant.get("file") or f"{rig}-parts-v2/head_sing.png"
    return {
        "rest": {"order": order},
        "sing": {
            "order": sing_order,
            "props": [{
                "name": "head_sing",
                "after": "head",
                "parent": variant.get("parent") or "head",
                "file": part_file,
                "bbox_master": list(variant.get("bbox_master") or []),
            }],
        },
    }


def _wants_sing(action_name: str, action: dict | None) -> bool:
    if (action_name or "").strip().lower() in SING_ACTIONS:
        return True
    if not action:
        return False
    if str(action.get("layers") or "").lower() == "sing":
        return True
    for key in action.get("keys") or []:
        if str(key.get("layers") or "").lower() == "sing":
            return True
    return False
from .motion import IDLE_ACTIONS, character_box, hit_keys, idle_keys, reaction_keys
from .render import ffmpeg_bin, godot_bin, render_shot
from .sequence_qc import run_qc
from .score import beat_to_time, grid_for_shot, load_grid
from .split import composite_panel_frames, load_layouts, panel_boxes, resolve_layout
from .yamlio import load_yaml


def _loop_keys(action: dict, duration: float, loop: bool, beat_len: float | None) -> list:
    keys = [dict(k) for k in (action.get("keys") or [{"t": 0.0, "pose": {}}])]
    if not keys:
        keys = [{"t": 0.0, "pose": {}}]
    if not loop:
        return _hold_keys({"keys": keys}, duration)

    period = float(keys[-1].get("t") or 0.0)
    if period <= 1e-6:
        period = beat_len or 0.5
        # two-key pulse: rest, action pose, rest
        pose = dict(keys[-1].get("pose") or {})
        keys = [
            {"t": 0.0, "pose": {}, "ease": "smooth"},
            {"t": round(period * 0.5, 4), "pose": pose, "ease": "smooth"},
            {"t": round(period, 4), "pose": {}, "ease": "smooth"},
        ]
    out = []
    t0 = 0.0
    cycle = 0
    while t0 < duration - 1e-6:
        for k in keys:
            nt = t0 + float(k.get("t") or 0.0)
            if nt > duration + 1e-6:
                break
            item = dict(k)
            item["t"] = round(nt, 4)
            item["pose"] = dict(k.get("pose") or {})
            out.append(item)
        cycle += 1
        t0 = cycle * period
        if cycle > 10000:
            break
    if not out:
        out = [{"t": 0.0, "pose": {}}]
    return _hold_keys({"keys": out}, duration)


def _rig_order(rig: str) -> list:
    path = RIGS_DIR / f"{rig}.rig.v2.json"
    if not path.exists():
        return []
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return list((manifest.get("layer_manifest") or {}).get("rest_z_order_back_to_front") or [])


def _insert_prop(order: list, prop: dict) -> list:
    name = prop.get("name")
    if not name or name in order:
        return order
    after = prop.get("after")
    if after and after in order:
        order.insert(order.index(after) + 1, name)
    else:
        order.append(name)
    return order


def _prop_state(prop_name: str, catalog: dict) -> dict:
    info = catalog.get(prop_name)
    if info is None:
        raise SystemExit(f"unknown prop '{prop_name}'. Add it to studio/props/catalog.yaml.")
    file_name = info.get("file") or f"{prop_name}.png"
    file_path = PROPS_DIR / file_name
    prop = {
        "name": prop_name,
        "parent": info.get("parent") or "root",
        "bbox_master": list(info.get("bbox_master") or [0, 0, 64, 64]),
    }
    if info.get("after"):
        prop["after"] = info["after"]
    if file_path.exists():
        prop["file"] = str(file_path)
    return {
        "hold": {
            "props": [prop],
        }
    }


def compile_animate_shot(
    shot: dict,
    sheet: dict,
    library: ActionLibrary,
    locations,
    cast,
    formations: dict,
    variants: dict,
    props: dict,
    grid: dict | None,
    draft: bool = False,
    shot_start: float = 0.0,
    vocals: list | None = None,
) -> tuple[dict | None, list[Issue]]:
    issues: list[Issue] = []
    scene = int(sheet.get("scene") or 0)
    sid = str(shot.get("id"))
    duration = float(shot.get("duration") or 2.0)
    local_grid = grid_for_shot(grid, shot) if grid else None
    loc_name = shot.get("location") or sheet.get("location")
    loc_key = locations.lookup(str(loc_name)) if loc_name else None
    if loc_name and loc_key is None:
        issues.append(Issue("location", f"unknown location '{loc_name}'", scene, sid, str(loc_name)))

    formation_name = shot.get("formation") or ""
    formation = None
    size = [1280, 720]
    if formation_name:
        if formation_name not in formations:
            issues.append(Issue("formation", f"unknown formation '{formation_name}'", scene, sid, formation_name))
        else:
            formation = formations[formation_name]
            size = list(formation.get("size") or size)

    camera = shot.get("camera") or "hold"
    if isinstance(camera, list) and camera:
        camera = camera[0]
    move_name = camera if isinstance(camera, str) else (camera.get("move") or camera.get("name") or "hold")
    known_moves = (load_moves().get("moves") or {})
    if move_name not in known_moves:
        issues.append(Issue("camera", f"unknown camera move '{move_name}'", scene, sid, str(move_name)))

    beat_len = None
    bpm_src = local_grid or grid
    if bpm_src and bpm_src.get("bpm"):
        beat_len = 60.0 / float(bpm_src["bpm"])

    characters = []
    slot_names = list((formation or {}).get("slots") or {})
    for i, ch in enumerate(shot.get("characters") or []):
        name = ch.get("name") or ""
        entry = cast.lookup(name)
        if entry is None:
            issues.append(Issue("character", f"unknown character '{name}'", scene, sid, name))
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
            continue
        rig = ch.get("rig") or entry.rig
        intended = (ch.get("action") or "").strip()
        action_name = intended or "rest"
        fps = float(shot.get("fps") or 12)
        unsupported = False
        if action_name in {"hit", "hit-react"}:
            contact = float(ch.get("contact") or shot.get("contact") or 0.0)
            keys = hit_keys(fps, heavy=bool(ch.get("heavy"))) if action_name == "hit" else reaction_keys(fps, contact)
            action = {"keys": keys}
        elif action_name.lower() in IDLE_ACTIONS:
            keys = idle_keys(duration, i, fps)
            action = {"keys": keys}
            action_name = keys[0].get("idle") or "idle"
        else:
            action = library.action(rig, action_name)
            if action is None:
                unsupported = True
                issues.append(Issue(
                    "action",
                    f"unknown action '{action_name}' for {name} (rig {rig})",
                    scene, sid, action_name,
                ))
                if draft:
                    action = library.action(rig, "rest") or {"keys": [{"t": 0.0, "pose": {}}]}
                    keys = idle_keys(duration, i, fps)
                else:
                    continue
            else:
                loop = bool(ch.get("loop") or shot.get("loop"))
                keys = _loop_keys(action, duration, loop, beat_len)

        piece = {
            "id": f"{rig}-{i}" if any(c.get("rig") == rig for c in characters) or True else rig,
            "name": name,
            "rig": rig,
            "keys": keys,
            "action": action_name,
            "intended_action": intended or action_name,
            "action_unsupported": unsupported,
        }
        # unique ids
        piece["id"] = f"{rig}-{i+1}"

        slot = ch.get("placement") or ""
        if formation:
            slots = formation.get("slots") or {}
            if slot not in slots:
                # assign authored slot order; do not invent coordinates
                ordered = list(slots.keys())
                if i < len(ordered):
                    slot = ordered[i]
                else:
                    issues.append(Issue(
                        "formation",
                        f"formation '{formation_name}' has no slot for {name}",
                        scene, sid, name,
                    ))
                    continue
            piece["placement"] = dict(slots[slot])
            piece["slot"] = slot
        else:
            piece["slot"] = slot or "center"
        if ch.get("facing") in {"left", "right"}:
            if piece.get("placement"):
                placement = dict(piece["placement"])
                placement["mirror"] = ch.get("facing") == "left"
                piece["placement"] = placement
            piece["facing"] = ch.get("facing")
        if ch.get("side_lock"):
            piece["side_lock"] = ch.get("side_lock")

        color = ch.get("color") or ch.get("variant")
        if color:
            variant = variants.get(color)
            if variant is None:
                issues.append(Issue("color", f"unknown color variant '{color}'", scene, sid, color))
            else:
                if variant.get("rig") and variant["rig"] != rig:
                    issues.append(Issue(
                        "color",
                        f"variant '{color}' is for rig {variant['rig']}, not {rig}",
                        scene, sid, color,
                    ))
                if variant.get("tint"):
                    piece["tint"] = variant["tint"]
                if variant.get("overlay"):
                    piece["overlay"] = variant["overlay"]

        held = ch.get("prop") or ch.get("instrument")
        layer_states = dict(library.layer_states(rig) or {})
        singing = _wants_sing(action_name, action)
        if singing:
            sing_states = _head_sing_states(rig)
            if sing_states:
                layer_states.update(sing_states)
                mouth_step = (beat_len or 0.44) * 0.5
                closed = "hold" if held else "rest"
                for k in piece["keys"]:
                    # Mouths follow vocal windows when a transcript is filed.
                    # Otherwise they open and close through the sung passage.
                    # "rest" clears props, so a held instrument uses "hold"
                    # while the mouth is closed.
                    t = float(k.get("t") or 0)
                    if vocals:
                        open_now = _vocal_at(vocals, shot_start + t)
                        k["layers"] = "sing" if open_now and t > 0 else closed
                    elif t <= 0:
                        k["layers"] = closed
                    else:
                        k["layers"] = "sing" if int(t / mouth_step) % 2 else closed
            elif action_name.strip().lower() in SING_ACTIONS:
                issues.append(Issue(
                    "action",
                    f"{name} action '{action_name}' needs a head_sing variant on rig {rig}",
                    scene, sid, action_name,
                ))
        held_prop = None
        if held:
            try:
                held_state = _prop_state(str(held), props)
            except SystemExit as exc:
                issues.append(Issue("prop", str(exc), scene, sid, str(held)))
            else:
                held_prop = (held_state.get("hold") or {}).get("props") or []
                if held_prop:
                    # Keep the instrument on in every mouth state. A missing order
                    # lets a later sing or rest key drop the prop.
                    if not layer_states:
                        layer_states = {
                            "rest": {"order": list((_rig_order(rig)))},
                        }
                    for state_name, state in list(layer_states.items()):
                        merged = dict(state)
                        props_here = list(merged.get("props") or [])
                        for prop in held_prop:
                            if prop.get("name") not in {p.get("name") for p in props_here}:
                                props_here.append(prop)
                        order = list(merged.get("order") or _rig_order(rig))
                        for prop in held_prop:
                            _insert_prop(order, prop)
                        merged["props"] = props_here
                        merged["order"] = order
                        layer_states[state_name] = merged
                    hold = dict(layer_states.get("rest") or {})
                    hold_order = [name for name in list(hold.get("order") or _rig_order(rig)) if name != "head_sing"]
                    for prop in held_prop:
                        _insert_prop(hold_order, prop)
                    hold_props = [p for p in list(hold.get("props") or []) if p.get("name") != "head_sing"]
                    for prop in held_prop:
                        if prop.get("name") not in {p.get("name") for p in hold_props}:
                            hold_props.append(prop)
                    # Closed-mouth hold keeps the instrument and drops head_sing.
                    hold["props"] = hold_props
                    hold["order"] = hold_order
                    layer_states["hold"] = hold
                    if not singing:
                        for k in piece["keys"]:
                            k["layers"] = "hold"
                            k["name"] = k.get("name") or "hold"
        if layer_states:
            piece["layer_states"] = layer_states
        characters.append(piece)

    blocking_kinds = {
        "character", "action", "location", "voice_only", "framing",
        "formation", "camera", "color", "prop",
    }
    blocking = [i for i in issues if i.kind in blocking_kinds]
    if blocking and not draft:
        return None, issues
    if not characters:
        issues.append(Issue("character", "shot has no drawable characters", scene, sid, ""))
        return None, issues

    # Draw farther performers first. Equal foot height keeps the authored order.
    characters.sort(key=lambda ch: (
        float((ch.get("placement") or {}).get("offset", [0, 0])[1])
        + 690.0 * float((ch.get("placement") or {}).get("scale") or 1.0)
    ))

    loc_info = locations.info(loc_key) if loc_key else {}
    bg_color = loc_info.get("background_color") or "#d9c7a3"
    bg_path = locations.background_path(loc_key) if loc_key else None
    fg_path = locations.foreground_path(loc_key) if loc_key else None

    freeze = shot.get("freeze")
    fade = shot.get("fade")
    timing_grid = local_grid or grid
    if isinstance(freeze, dict) and timing_grid:
        if freeze.get("at_beat") is not None and freeze.get("at") is None:
            freeze = dict(freeze)
            start_beat = float(shot.get("start_beat") or 1.0)
            freeze["at"] = beat_to_time(timing_grid, float(freeze["at_beat"])) - beat_to_time(timing_grid, start_beat)
        if freeze.get("hold_beats") is not None and freeze.get("hold") is None:
            freeze = dict(freeze)
            freeze["hold"] = float(freeze["hold_beats"]) * (60.0 / float(timing_grid.get("bpm") or 120))
    if isinstance(fade, dict) and timing_grid:
        if fade.get("duration_beats") is not None and fade.get("duration") is None:
            fade = dict(fade)
            fade["duration"] = float(fade["duration_beats"]) * (60.0 / float(timing_grid.get("bpm") or 120))

    doc = {
        "fps": int(shot.get("fps") or 12),
        "travel": shot.get("travel") or shot.get("screen_direction"),
        "turn": bool(shot.get("turn")),
        "travel_px": shot.get("travel_px"),
        "background_layers": shot.get("background_layers"),
        "detach": shot.get("detach"),
        "duration": duration,
        "size": size,
        "background_color": bg_color,
        "placeholder": True,
        "characters": characters,
        "dialogue": shot.get("dialogue") or [],
        "shot_id": sid,
        "scene": scene,
        "camera": camera,
        "formation": formation_name or None,
        "freeze": freeze,
        "fade": fade,
        "section": shot.get("section"),
        "layout": shot.get("layout"),
        "subjects": [
            {
                "name": c.get("name"),
                "box": list(character_box(c["placement"])) if c.get("placement") else None,
            }
            for c in characters
        ],
    }
    if not formation:
        doc["framing"] = shot.get("framing") or "wide"
    if bg_path is not None:
        doc["background"] = str(bg_path)
    if fg_path is not None:
        doc["foreground_layers"] = [{"file": str(fg_path)}]

    layout_name = shot.get("layout") or ""
    split_spec = shot.get("split_screen")
    if isinstance(split_spec, dict) and split_spec.get("layout"):
        layout_name = split_spec.get("layout")
    if layout_name and str(layout_name).startswith("split"):
        layouts = load_layouts()
        if layout_name not in layouts:
            issues.append(Issue("layout", f"unknown split-screen layout '{layout_name}'", scene, sid, layout_name))
            if not draft:
                return None, issues
        else:
            layout = resolve_layout(layout_name, layouts)
            boxes = panel_boxes(layout)
            panels_spec = []
            if isinstance(split_spec, dict):
                panels_spec = list(split_spec.get("panels") or [])
            panel_docs = []
            chars = list(shot.get("characters") or [])
            n_panels = int(layout.get("panels") or len(boxes))
            if len(chars) < n_panels and not panels_spec:
                issues.append(Issue(
                    "layout",
                    f"layout '{layout_name}' needs {n_panels} performers; shot has {len(chars)}",
                    scene, sid, layout_name,
                ))
                if not draft:
                    return None, issues
            for pi in range(min(n_panels, max(len(chars), len(panels_spec) or len(chars)))):
                panel = panels_spec[pi] if pi < len(panels_spec) else {}
                who = panel.get("character")
                src = None
                if who:
                    src = next((c for c in chars if str(c.get("name")) == str(who)), None)
                    if src is None:
                        issues.append(Issue("character", f"split panel names unknown character '{who}'", scene, sid, str(who)))
                        continue
                elif pi < len(chars):
                    src = chars[pi]
                else:
                    continue
                panel_shot = {
                    **shot,
                    "characters": [{
                        **src,
                        "placement": "center",
                    }],
                    "formation": "",
                    "framing": panel.get("framing") or "close",
                    "camera": panel.get("camera") or "hold",
                    "layout": None,
                    "split_screen": None,
                    "id": f"{sid}.p{pi+1}",
                }
                # Compile the panel as a one-performer shot on the panel canvas.
                panel_doc, panel_issues = compile_animate_shot(
                    panel_shot, sheet, library, locations, cast, formations, variants, props, grid, draft=draft,
                    shot_start=shot_start, vocals=vocals,
                )
                issues.extend(panel_issues)
                if panel_doc is None:
                    continue
                pw, ph = boxes[pi][2], boxes[pi][3]
                panel_doc["size"] = [pw, ph]
                panel_doc["framing"] = panel.get("framing") or "close"
                # Place the single performer on the panel canvas. Kit offsets
                # are authored for 1280x720, so panels use an explicit placement.
                if panel_doc.get("characters"):
                    # Close frame: keep the head and any held instrument in the panel.
                    # Feet may leave the frame. A head-only crop hid the bass and guitar.
                    held_bottom = 300.0
                    held_name = src.get("prop") or src.get("instrument")
                    if held_name and held_name in props:
                        box = props[held_name].get("bbox_master") or []
                        if len(box) == 4:
                            held_bottom = max(held_bottom, float(box[3]) + 12.0)
                    # Top of the tallest head (Green's hat starts at y=30 on the
                    # master canvas); 78 cropped hats and heads in the panels.
                    top_master = 22.0
                    span = max(held_bottom - top_master, 240.0)
                    scale = (ph * 0.96) / span
                    ox = (pw - 720.0 * scale) / 2.0
                    oy = 4.0 - top_master * scale
                    tint = panel_doc["characters"][0].get("tint")
                    panel_doc["characters"][0]["placement"] = {
                        "scale": round(scale, 4),
                        "offset": [round(ox, 2), round(oy, 2)],
                        "mirror": bool(src.get("facing") == "left"),
                    }
                    cropped = _crop_panel_background(bg_path, pi, n_panels, pw, ph)
                    if cropped is not None:
                        panel_doc["background"] = str(cropped)
                    cropped_fg = _crop_panel_background(fg_path, pi, n_panels, pw, ph, alpha=True)
                    if cropped_fg is not None:
                        panel_doc["foreground_layers"] = [{"file": str(cropped_fg)}]
                    panel_doc["characters"][0].pop("slot", None)
                    if tint:
                        panel_doc["characters"][0]["tint"] = tint
                panel_docs.append(panel_doc)
            doc["split_screen"] = {
                "layout": layout_name,
                "panels": panel_docs,
            }
            doc["layout"] = layout_name
            doc["size"] = list(layout.get("size") or [1280, 720])
    return doc, issues


def compile_animate(production: Path, draft: bool = False) -> tuple[list[Path], list[Issue]]:
    sheets = load_beat_sheets(production)
    if not sheets:
        raise SystemExit(f"No beat sheets in {production / 'beats'}. Run the beats step first.")
    # production-local cast overlay
    cast = load_cast()
    local_cast = production / "cast.yaml"
    if local_cast.exists():
        from .cast import CastMap, CastEntry, load_cast as _lc
        extra = _lc(local_cast)
        cast = CastMap(cast.entries + extra.entries)
    locations = load_locations()
    local_loc = production / "locations.yaml"
    if local_loc.exists():
        from .locations import LocationMap
        base = load_yaml(locations_path())
        extra = load_yaml(local_loc)
        merged = {"locations": {**(base.get("locations") or {}), **(extra.get("locations") or {})}}
        locations = LocationMap(merged)
    library = ActionLibrary()
    formations = load_formations()
    variants = load_variants()
    props = load_prop_catalog()
    grid = load_grid(production) or None

    issues = collect_unresolved(sheets, cast, locations, library)
    # collect_unresolved flags unknown kit framings; animate may use camera moves
    # and formations instead. Drop framing issues when a formation or camera is set.
    filtered = []
    shot_by_id = {}
    for sheet in sheets:
        for shot in sheet.get("shots") or []:
            shot_by_id[str(shot.get("id"))] = shot
    for issue in issues:
        if issue.kind == "framing":
            shot = shot_by_id.get(issue.shot) or {}
            if shot.get("formation") or shot.get("camera"):
                continue
        filtered.append(issue)
    issues = filtered

    out_dir = production / "render" / "shots"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    blocking_kinds = {
        "character", "action", "location", "voice_only", "framing",
        "formation", "camera", "color", "prop", "layout",
    }
    blocking = [i for i in issues if i.kind in blocking_kinds]
    if blocking and not draft:
        return [], blocking

    vocals = load_vocals(production)
    cursor = float((grid or {}).get("preview_start") or 0.0)
    for sheet in sheets:
        for shot in sheet.get("shots") or []:
            if shot.get("start") is not None:
                cursor = float(shot["start"])
            doc, shot_issues = compile_animate_shot(
                shot, sheet, library, locations, cast, formations, variants, props, grid, draft=draft,
                shot_start=cursor, vocals=vocals,
            )
            cursor += float(shot.get("duration") or 0.0)
            issues.extend(shot_issues)
            if doc is None:
                continue
            path = out_dir / f"scene-{int(sheet['scene']):02d}-shot-{str(shot['id']).replace('.', '-')}.json"
            path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
            written.append(path)

    uniq = []
    seen = set()
    for i in issues:
        key = (i.kind, i.scene, i.shot, i.message)
        if key not in seen:
            seen.add(key)
            uniq.append(i)
    blocking = [i for i in uniq if i.kind in blocking_kinds]
    if blocking and not draft:
        return written if draft else [], uniq
    return written, uniq


def locations_path():
    from .paths import LOCATIONS_PATH
    return LOCATIONS_PATH


def _encode_frames(frames_dir: Path, dest: Path, fps: float) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin(), "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%05d.png"),
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg encode failed:\n{proc.stdout}\n{proc.stderr}")


def _concat(clips: list[Path], dest: Path) -> None:
    lst = dest.with_suffix(".concat.txt")
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in clips), encoding="utf-8")
    proc = subprocess.run(
        [ffmpeg_bin(), "-y", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c", "copy", str(dest)],
        capture_output=True, text=True,
    )
    lst.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise SystemExit(f"concat failed:\n{proc.stdout}\n{proc.stderr}")


def _vocal_at(windows: list, t: float) -> bool:
    for start, end in windows:
        if float(start) - 0.04 <= t <= float(end) + 0.06:
            return True
    return False


def load_vocals(production: Path) -> list:
    path = production / "score" / "vocals.yaml"
    if not path.exists():
        return []
    from .yamlio import load_yaml
    data = load_yaml(path) or {}
    windows = []
    for item in data.get("sung") or []:
        windows.append((float(item["start"]), float(item["end"])))
    return windows


def _crop_panel_background(
    bg_path: Path | None, index: int, count: int, pw: int, ph: int, alpha: bool = False,
) -> Path | None:
    """Crop the stage to the performer's side so a panel is not the whole set."""
    if bg_path is None or not Path(bg_path).exists():
        return None
    from PIL import Image
    dest_dir = Path(bg_path).resolve().parent / "_panel-crops"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{Path(bg_path).stem}-mic-p{index+1}-of-{count}-{pw}x{ph}.png"
    if dest.exists():
        return dest
    im = Image.open(bg_path).convert("RGBA" if alpha else "RGB")
    w, h = im.size
    # Crop around this performer's mic so the panel is not the whole set.
    mics = [567, 802, 1052, 1302]
    cx = mics[index] if index < len(mics) and w >= 1800 else w * (index + 0.5) / max(count, 1)
    crop_h = h * 0.62
    crop_w = min(w, crop_h * (pw / float(ph)))
    left = min(max(cx - crop_w / 2.0, 0.0), max(0.0, w - crop_w))
    top = h * 0.28
    if top + crop_h > h:
        top = max(0.0, h - crop_h)
    cropped = im.crop((left, top, left + crop_w, top + crop_h)).resize((pw, ph), Image.Resampling.BICUBIC)
    cropped.save(dest)
    im.close()
    return dest


def _shot_file_order(path: Path) -> tuple:
    """Sort scene-01-shot-1-2 before scene-01-shot-1-10."""
    import re
    match = re.search(r"scene-(\d+)-shot-(.+)\.json$", path.name)
    if not match:
        return (9999, path.name)
    parts = []
    for bit in match.group(2).split("-"):
        parts.append(int(bit) if bit.isdigit() else bit)
    return (int(match.group(1)), parts)


def render_animate(production: Path, placeholder: bool = True, draft: bool = False) -> Path:
    shots_dir = production / "render" / "shots"
    shot_files = sorted(shots_dir.glob("*.json"), key=_shot_file_order)
    if not shot_files:
        raise SystemExit(f"No compiled shots in {shots_dir}. Run animate compile first.")

    clips_dir = production / "render" / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    catalog = load_moves()
    clips = []
    timeline = []
    t = 0.0
    for sj in shot_files:
        doc = json.loads(sj.read_text(encoding="utf-8"))
        raw_mp4 = clips_dir / (sj.stem + "-raw.mp4")
        raw_frames = production / "render" / "frames" / (sj.stem + "-raw")
        cam_frames = production / "render" / "frames" / (sj.stem + "-cam")
        raw_frames.mkdir(parents=True, exist_ok=True)
        fps = float(doc.get("fps") or 12)
        duration = float(doc.get("duration") or 0)
        split = doc.get("split_screen") if isinstance(doc.get("split_screen"), dict) else None
        if split and split.get("panels"):
            layout = resolve_layout(split.get("layout") or doc.get("layout"))
            panel_dirs = []
            panels_root = production / "render" / "shots" / "panels"
            panels_root.mkdir(parents=True, exist_ok=True)
            for pi, panel_doc in enumerate(split["panels"]):
                panel_json = panels_root / f"{sj.stem}-panel-{pi+1}.json"
                panel_json.write_text(json.dumps(panel_doc, indent=2) + "\n", encoding="utf-8")
                panel_frames = production / "render" / "frames" / f"{sj.stem}-panel-{pi+1}"
                panel_mp4 = clips_dir / f"{sj.stem}-panel-{pi+1}.mp4"
                panel_frames.mkdir(parents=True, exist_ok=True)
                render_shot_keep_frames(panel_json, panel_mp4, panel_frames, placeholder=placeholder)
                panel_dirs.append(panel_frames)
            composite_panel_frames(panel_dirs, raw_frames, layout)
        else:
            # Render through the existing Godot path, keeping frames in the production.
            render_shot_keep_frames(sj, raw_mp4, raw_frames, placeholder=placeholder)
        count, out_dur = apply_camera_to_frames(
            raw_frames,
            cam_frames,
            doc.get("camera") or "hold",
            fps=fps,
            duration=duration,
            freeze=doc.get("freeze") if isinstance(doc.get("freeze"), dict) else None,
            fade=doc.get("fade") if isinstance(doc.get("fade"), dict) else None,
            catalog=catalog,
            subjects=None if doc.get("split_screen") else [tuple(s["box"]) for s in (doc.get("subjects") or []) if s.get("box")],
            canvas=list(doc.get("size") or [1280, 720]),
        )
        out_mp4 = clips_dir / (sj.stem + ".mp4")
        _encode_frames(cam_frames, out_mp4, fps)
        clips.append(out_mp4)
        timeline.append({
            "shot_id": doc.get("shot_id"),
            "start": round(t, 4),
            "duration": round(out_dur, 4),
            "frames": count,
            "dialogue": doc.get("dialogue") or [],
        })
        t += out_dur

    picture = production / "render" / "picture.mp4"
    if len(clips) == 1:
        shutil.copy2(clips[0], picture)
    else:
        _concat(clips, picture)
    (production / "render" / "timeline.json").write_text(
        json.dumps({"duration": round(t, 4), "shots": timeline}, indent=2) + "\n",
        encoding="utf-8",
    )
    return picture


def render_shot_keep_frames(shot_json: Path, out_mp4: Path, frames_dir: Path, placeholder: bool = True) -> None:
    from .paths import GODOT_RIGS
    render_sh = GODOT_RIGS / "render.sh"
    cmd = [
        str(render_sh),
        str(shot_json),
        str(out_mp4),
        "--rigs", str(RIGS_DIR),
        "--frames", str(frames_dir),
    ]
    if placeholder:
        cmd.append("--placeholder")
    env = os.environ.copy()
    env["GODOT"] = godot_bin()
    env["RI_FRAMES_ONLY"] = "1"
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise SystemExit(
            f"render failed for {shot_json.name}:\n{proc.stdout}\n{proc.stderr}"
        )


def run_animate(production: Path, placeholder: bool = True, draft: bool = False) -> Path:
    written, issues = compile_animate(production, draft=draft)
    blocking_kinds = {
        "character", "action", "location", "voice_only", "framing",
        "formation", "camera", "color", "prop", "layout",
    }
    blocking = [i for i in issues if i.kind in blocking_kinds]
    if blocking:
        print("Unresolved:")
        for i in blocking:
            print(" ", i)
        if not draft:
            raise SystemExit("Animate refused until these are resolved. Use --draft to skip them.")
        print("Draft mode: skipped unresolved items.")
    if not written:
        raise SystemExit("No shots compiled.")
    print(f"Compiled {len(written)} shot(s)")
    report = run_qc(production)
    print(f"Sequence QC: {len(report['findings'])} finding(s) — {report['report']}")
    picture = render_animate(production, placeholder=placeholder, draft=draft)
    print(f"Wrote {picture}")
    return picture
