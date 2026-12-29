"""QC sequenced keyframes before a render.

Reads beat sheets and compiled shot JSON. Writes a readable report.
Does not render and does not invent missing actions.
"""

from __future__ import annotations

import json
from pathlib import Path

from .beats import load_beat_sheets
from .camera import load_moves, resolve_move, window_at
from .layer_qc import check_production_layers
from .motion import IDLE_ACTIONS, character_box
from .score import load_grid

FREEZE_LIMIT_S = 1.25
SMALL_HEIGHT_FRAC = 0.42
CAMERA_ZOOM_DELTA = 0.18
CAMERA_PAN_DELTA = 0.08
PANEL_FILL = 0.62


def _pose_changed(a: dict, b: dict) -> bool:
    keys = set(a) | set(b)
    for key in keys:
        if abs(float(a.get(key) or 0) - float(b.get(key) or 0)) > 0.4:
            return True
    return False


def _frozen_span(keys: list[dict], duration: float) -> float:
    if not keys:
        return duration
    longest = 0.0
    start = float(keys[0].get("t") or 0)
    prev = keys[0].get("pose") or {}
    for key in keys[1:]:
        pose = key.get("pose") or {}
        t = float(key.get("t") or 0)
        if _pose_changed(prev, pose):
            longest = max(longest, t - start)
            start = t
            prev = pose
    longest = max(longest, duration - start)
    return longest


def _window_box(win: dict, canvas: list[int]) -> tuple[float, float, float, float]:
    w, h = float(canvas[0]), float(canvas[1])
    zoom = max(float(win["zoom"]), 1e-6)
    cw, ch = w / zoom, h / zoom
    cx, cy = float(win["x"]) * w, float(win["y"]) * h
    left = min(max(cx - cw / 2.0, 0.0), max(0.0, w - cw))
    top = min(max(cy - ch / 2.0, 0.0), max(0.0, h - ch))
    return (left, top, left + cw, top + ch)


def qc_sequence(production: Path, shots_dir: Path | None = None) -> dict:
    shots_dir = shots_dir or (production / "render" / "shots")
    sheets = load_beat_sheets(production)
    beat_shots = {}
    for sheet in sheets:
        for shot in sheet.get("shots") or []:
            beat_shots[str(shot.get("id"))] = shot

    findings = []
    shot_files = sorted(shots_dir.glob("scene-*-shot-*.json")) if shots_dir.exists() else []
    framings = []
    heights = []
    grid = load_grid(production)
    moves = load_moves()

    if not shot_files:
        findings.append({"kind": "missing", "shot": "", "detail": "no compiled shots; run animate compile or qc after compile"})

    for path in shot_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        sid = str(doc.get("shot_id") or path.stem)
        beat = beat_shots.get(sid) or {}
        duration = float(doc.get("duration") or 0)
        canvas = list(doc.get("size") or [1280, 720])
        if doc.get("formation") and not doc.get("split_screen"):
            from .library_ext import load_formations
            formation = load_formations().get(doc.get("formation")) or {}
            if formation.get("size"):
                canvas = list(formation["size"])
        characters = list(doc.get("characters") or [])
        expected = list(beat.get("characters") or [])
        if expected and len(characters) != len(expected):
            findings.append({
                "kind": "cast-count",
                "shot": sid,
                "detail": f"beat lists {len(expected)} characters, sequence has {len(characters)}",
            })
        for ch in characters:
            name = ch.get("name") or ch.get("id")
            if str(name).lower().replace(" ", "-") in {"medium-rare", "mediumrare"}:
                findings.append({"kind": "cast-count", "shot": sid, "detail": "Medium Rare must never be depicted"})

        beat_actions = {str(c.get("name")): (c.get("action") or "") for c in expected}
        group_boxes = []
        if not doc.get("split_screen"):
            for ch in characters:
                if ch.get("placement"):
                    group_boxes.append(character_box(ch["placement"]))
        for ch in characters:
            who = str(ch.get("name") or ch.get("id"))
            intended = beat_actions.get(who) or ch.get("intended_action") or ""
            sequenced = ch.get("action") or ""
            if intended and intended not in IDLE_ACTIONS and sequenced in IDLE_ACTIONS:
                findings.append({
                    "kind": "dropped-action",
                    "shot": sid,
                    "detail": f"{who} was meant to '{intended}' but the sequence has '{sequenced or 'none'}'",
                })
            if intended and ch.get("action_unsupported"):
                findings.append({
                    "kind": "unsupported-action",
                    "shot": sid,
                    "detail": f"{who} action '{intended}' is not in the pose library",
                })
            exempt = bool(doc.get("freeze")) or bool(ch.get("hold")) or str(sequenced) in {"freeze", "hold"}
            span = _frozen_span(ch.get("keys") or [], duration)
            if not exempt and span > FREEZE_LIMIT_S:
                findings.append({
                    "kind": "frozen",
                    "shot": sid,
                    "detail": f"{who} holds one pose for {span:.2f}s",
                })

            placement = ch.get("placement") or {}
            if placement and not doc.get("split_screen"):
                box = character_box(placement)
                cam = doc.get("camera") or "hold"
                move = resolve_move(cam, moves)
                for label, u in (("start", 0.0), ("end", 1.0)):
                    from .camera import contain_subjects
                    fitted = contain_subjects(window_at(move, u), canvas, group_boxes)
                    win = _window_box(fitted, canvas)
                    # Head cut off or body fully outside the camera window.
                    if box[1] < win[1] - 2 or box[0] < win[0] - 8 or box[2] > win[2] + 8:
                        findings.append({
                            "kind": "off-frame",
                            "shot": sid,
                            "detail": f"{who} is cut off or outside the frame at camera {label}",
                        })
                        break
                heights.append((box[3] - box[1]) / float(canvas[1]))

        framing = doc.get("framing") or doc.get("formation") or "wide"
        framings.append(str(framing))

        cam = doc.get("camera") or "hold"
        move_name = cam if isinstance(cam, str) else (cam.get("move") or "hold")
        if move_name not in {"hold", ""}:
            move = resolve_move(cam, moves)
            from .camera import contain_subjects
            start = contain_subjects(window_at(move, 0.0), canvas, group_boxes)
            end = contain_subjects(window_at(move, 1.0), canvas, group_boxes)
            zoom_delta = abs(end["zoom"] - start["zoom"])
            pan_delta = abs(end["x"] - start["x"])
            if zoom_delta < CAMERA_ZOOM_DELTA and pan_delta < CAMERA_PAN_DELTA:
                findings.append({
                    "kind": "camera",
                    "shot": sid,
                    "detail": f"camera '{move_name}' barely reads (zoom delta {zoom_delta:.2f}, pan delta {pan_delta:.2f})",
                })

        split = doc.get("split_screen") if isinstance(doc.get("split_screen"), dict) else None
        if split:
            for i, panel in enumerate(split.get("panels") or []):
                chars = panel.get("characters") or []
                if len(chars) != 1:
                    findings.append({
                        "kind": "split",
                        "shot": sid,
                        "detail": f"panel {i+1} has {len(chars)} performers; each panel should frame one",
                    })
                    continue
                placement = chars[0].get("placement") or {}
                box = character_box(placement)
                ph = float((panel.get("size") or [0, 1])[1] or 1)
                fill = (box[3] - box[1]) / ph
                if fill < PANEL_FILL:
                    findings.append({
                        "kind": "split",
                        "shot": sid,
                        "detail": f"panel {i+1} shows the stage around a small performer (fill {fill:.2f})",
                    })
                if panel.get("background") and panel.get("background") == doc.get("background") and fill < 0.8:
                    findings.append({
                        "kind": "split",
                        "shot": sid,
                        "detail": f"panel {i+1} still uses the full stage plate",
                    })

        if beat.get("duration") and abs(float(beat["duration"]) - duration) > 0.08:
            findings.append({
                "kind": "timing",
                "shot": sid,
                "detail": f"sequence duration {duration:.2f}s drifts from beat {float(beat['duration']):.2f}s",
            })

    if framings and heights:
        wide_share = sum(1 for f in framings if f in {"wide", "showband-4", "line-4"}) / len(framings)
        median_h = sorted(heights)[len(heights) // 2]
        if wide_share >= 0.8 and median_h < SMALL_HEIGHT_FRAC:
            findings.append({
                "kind": "framing",
                "shot": "",
                "detail": (
                    f"{wide_share:.0%} of shots use the same wide framing and the median "
                    f"character height is {median_h:.0%} of the frame"
                ),
            })

    if grid and shot_files:
        total = 0.0
        for path in shot_files:
            total += float(json.loads(path.read_text(encoding="utf-8")).get("duration") or 0)
        grid_dur = float(grid.get("duration") or 0)
        if grid_dur and abs(total - grid_dur) > 0.15:
            findings.append({
                "kind": "timing",
                "shot": "",
                "detail": f"sequenced duration {total:.2f}s drifts from the score grid {grid_dur:.2f}s",
            })

    # Screen direction: a travel sign that flips without an authored turn.
    prev_dir = None
    for sheet in sheets:
        for shot in sheet.get("shots") or []:
            direction = shot.get("travel") or shot.get("screen_direction")
            if not direction:
                continue
            if prev_dir and direction != prev_dir and not shot.get("turn") and shot.get("camera") not in {"neutral", "front"}:
                findings.append({
                    "kind": "screen-direction",
                    "shot": str(shot.get("id")),
                    "detail": f"travel flips from {prev_dir} to {direction} without an on-screen turn",
                })
            prev_dir = direction

    findings.extend(check_production_layers(shots_dir))

    report = {
        "production": production.name,
        "shots": len(shot_files),
        "findings": findings,
        "counts": {},
    }
    for item in findings:
        report["counts"][item["kind"]] = report["counts"].get(item["kind"], 0) + 1
    return report


def write_report(production: Path, report: dict) -> Path:
    dest = production / "render" / "qc"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "sequence-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        f"# Sequence QC — {report['production']}",
        "",
        f"Shots checked: {report['shots']}",
        f"Findings: {len(report['findings'])}",
        "",
    ]
    if not report["findings"]:
        lines.append("No sequence problems found.")
    else:
        lines.append("| Kind | Shot | Detail |")
        lines.append("|---|---|---|")
        for item in report["findings"]:
            lines.append(f"| {item['kind']} | {item['shot'] or '—'} | {item['detail']} |")
    path = dest / "sequence-report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run_qc(production: Path) -> dict:
    report = qc_sequence(production)
    path = write_report(production, report)
    report["report"] = str(path)
    return report
