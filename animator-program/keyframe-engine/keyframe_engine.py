#!/usr/bin/env python3
"""
KEYFRAME ENGINE v1 — screenplay beats -> keyframe script.

Generalizes the Ep2 fullset builder (build_ep02_fullset_commands.py) into
an episode-agnostic engine. Input is a beats file (rooster-island/beats@1:
episode header, presentation, timing model, music, skeleton, cue notes,
character roster, and the beat list — scene / beat / kind / still-or-gap /
cameras / dialogue / speaker / action / note). Output is a keyframe
script (rooster-island/keyframe-script@1) that reproduces the proven
command-list structure — title, typed Medium Rare breaks at every seam,
per-beat blocks with durations derived from the beat, GAP blocks naming
missing shots — and ADDS a pose track: per-character keyframes over the
vector-puppet rigs, called by pose name from the vocabulary below.

Pose inference is keyword-based and deliberately conservative (verb
forms, production-note text). It is a first draft for the rig pass, not
a performance: every entry records the text that matched, and every
picture block with no pose says so in `pose_fallback` and falls back to
the proven still+camera path. See KEYFRAME-SCRIPT-FORMAT.md for the
schema, the rig part contract, and the honest limits.

Usage:
  python3 keyframe_engine.py ep02-beats.json -o ep02-keyframe-script.json
"""
import argparse
import json
import re
from pathlib import Path

ENGINE_ID = "keyframe-engine/1.0"

# ------------------------------------------------------------------ rig
# Part contract (see KEYFRAME-SCRIPT-FORMAT.md): a pose is a sparse set of
# per-part transforms FROM NEUTRAL. rot = degrees, clockwise positive in
# screen space (y down); dx/dy = pixels at the rig's native canvas.
# Parts a pose never mentions stay neutral. "arm" = the forelimb (a wing
# on bird characters — the rig maps arm.* to its wing segments).
PARTS = ["root", "torso", "head", "tail",
         "arm.l.upper", "arm.l.fore", "arm.l.tip",
         "arm.r.upper", "arm.r.fore", "arm.r.tip",
         "leg.l.thigh", "leg.l.shin", "leg.l.foot",
         "leg.r.thigh", "leg.r.shin", "leg.r.foot"]

POSE_VOCABULARY = {
    "neutral": {
        "desc": "Reference pose — every part at rest. Poses are deltas from here.",
        "parts": {},
    },
    "freeze": {
        "desc": "Locked stillness (Brine going very still). All parts held; the renderer cuts to it and does not drift.",
        "parts": {}, "lock": True,
    },
    "point": {
        "desc": "Right forelimb raised and extended toward a target; head tips toward it.",
        "parts": {"arm.r.upper": {"rot": -72}, "arm.r.fore": {"rot": -10},
                  "head": {"rot": -5}, "torso": {"rot": 3}},
    },
    "lean-in": {
        "desc": "Torso and head tip toward the subject — interest, menace, or a confidence shared.",
        "parts": {"torso": {"rot": 11}, "head": {"rot": 7}, "root": {"dy": 5},
                  "arm.l.upper": {"rot": 8}, "arm.r.upper": {"rot": 8}},
    },
    "crouch": {
        "desc": "Whole body drops: legs bent, torso pitched forward, arms low.",
        "parts": {"root": {"dy": 26}, "torso": {"rot": 17}, "head": {"rot": 9},
                  "leg.l.thigh": {"rot": -38}, "leg.l.shin": {"rot": 50},
                  "leg.r.thigh": {"rot": -30}, "leg.r.shin": {"rot": 44},
                  "arm.l.upper": {"rot": 16}, "arm.r.upper": {"rot": 16}},
    },
    "wave": {
        "desc": "Right forelimb high, forearm oscillating (wave-alt) — greeting or hailing.",
        "parts": {"arm.r.upper": {"rot": -158}, "arm.r.fore": {"rot": -18}},
        "oscillate": {"alt_pose": "wave-alt", "period": 0.45},
    },
    "wave-alt": {
        "desc": "Wave, forearm swung to the other side of the oscillation.",
        "parts": {"arm.r.upper": {"rot": -158}, "arm.r.fore": {"rot": -58}},
    },
    "carry": {
        "desc": "Both forelimbs forward and cupped under a load; slight forward pitch.",
        "parts": {"arm.l.upper": {"rot": -46}, "arm.l.fore": {"rot": -40},
                  "arm.r.upper": {"rot": -46}, "arm.r.fore": {"rot": -40},
                  "torso": {"rot": 5}, "root": {"dy": 3}},
    },
    "turn-away": {
        "desc": "Head and torso rotate off the subject; body starts to leave.",
        "parts": {"head": {"rot": 34}, "torso": {"rot": 10}, "root": {"dx": -8},
                  "arm.l.upper": {"rot": 10}, "arm.r.upper": {"rot": 10}},
    },
    "arms-wide": {
        "desc": "Both forelimbs thrown wide, chest open — proclaiming, preaching, bellowing.",
        "parts": {"arm.l.upper": {"rot": 78}, "arm.l.fore": {"rot": 6},
                  "arm.r.upper": {"rot": -78}, "arm.r.fore": {"rot": -6},
                  "head": {"rot": -7}, "torso": {"rot": -2}},
    },
    "bow-head": {
        "desc": "Head and torso dipped — reverence, prayer, or a congregation going under.",
        "parts": {"head": {"rot": 27}, "torso": {"rot": 14},
                  "arm.l.upper": {"rot": 5}, "arm.r.upper": {"rot": 5}},
    },
    "recoil": {
        "desc": "Torso and head snap back, arms half-raised — startled.",
        "parts": {"torso": {"rot": -13}, "head": {"rot": -10}, "root": {"dy": -4},
                  "arm.l.upper": {"rot": -18}, "arm.r.upper": {"rot": 18}},
    },
    "think": {
        "desc": "Head tilted, left fore-tip brought to the chin/beak — the deduction pose.",
        "parts": {"head": {"rot": 8}, "arm.l.upper": {"rot": -28},
                  "arm.l.fore": {"rot": -112}, "torso": {"rot": 3}},
    },
    "offer": {
        "desc": "Right forelimb extended, presenting or handing something over.",
        "parts": {"arm.r.upper": {"rot": -56}, "arm.r.fore": {"rot": -8},
                  "torso": {"rot": 5}, "head": {"rot": 4}},
    },
    "sing": {
        "desc": "Head lifted, chest open, one arm loose — mid-song. Sways to sing-alt.",
        "parts": {"head": {"rot": -13}, "torso": {"rot": -3},
                  "arm.r.upper": {"rot": -26}, "arm.r.fore": {"rot": -30}},
        "oscillate": {"alt_pose": "sing-alt", "period": 0.8},
    },
    "sing-alt": {
        "desc": "Sing, sway caught the other way.",
        "parts": {"head": {"rot": -10}, "torso": {"rot": 2},
                  "arm.r.upper": {"rot": -26}, "arm.r.fore": {"rot": -30}},
    },
    "laugh": {
        "desc": "Head back, torso loose; bounces to laugh-alt.",
        "parts": {"head": {"rot": -11}, "torso": {"rot": -5}},
        "oscillate": {"alt_pose": "laugh-alt", "period": 0.4},
    },
    "laugh-alt": {
        "desc": "Laugh, bounce landed.",
        "parts": {"head": {"rot": -11}, "torso": {"rot": -2}, "root": {"dy": 3}},
    },
    "shrug": {
        "desc": "Both forelimbs half-raised, tips up, head tipped — no idea, brah.",
        "parts": {"arm.l.upper": {"rot": 26}, "arm.l.fore": {"rot": -52},
                  "arm.r.upper": {"rot": -26}, "arm.r.fore": {"rot": 52},
                  "head": {"rot": 6}},
    },
    "sit": {
        "desc": "Seated: legs folded, root dropped to seat height.",
        "parts": {"root": {"dy": 34},
                  "leg.l.thigh": {"rot": -84}, "leg.l.shin": {"rot": 82},
                  "leg.r.thigh": {"rot": -84}, "leg.r.shin": {"rot": 82},
                  "torso": {"rot": 4}},
    },
    "step-forward": {
        "desc": "Root travels forward with a stride split — entering, confronting, taking the floor.",
        "parts": {"root": {"dx": 44}, "torso": {"rot": 4},
                  "leg.l.thigh": {"rot": -24}, "leg.l.shin": {"rot": 10},
                  "leg.r.thigh": {"rot": 20}, "leg.r.shin": {"rot": -6}},
    },
}

# ------------------------------------------------------- pose inference
# Ordered (regex, pose). Verb forms only, matched against the beat's
# action-bearing text (gap description, then note, then dialogue). First
# rules win; at most one pose per character and two per block.
ACTION_RULES = [
    (r"arms wide|arms spread|bellowing|mid-sermon|\bpreaching\b", "arms-wide"),
    (r"\bbowing\b|bowed heads|heads bow", "bow-head"),
    (r"\bsinging\b|\bsings\b", "sing"),
    (r"\blaughs\b|\blaughing\b", "laugh"),
    (r"\bpoints\b|\bpointing\b", "point"),
    (r"\bwaves\b|\bwaving\b", "wave"),
    (r"\bcarrying\b", "carry"),
    (r"\bcrouch", "crouch"),
    (r"\bleans?\s+(in|forward|over)\b|\bleaning in\b", "lean-in"),
    (r"turns away|turn away|turned away|turns his back|turns her back", "turn-away"),
    (r"\bhanding\b|\bhands\s+.{0,30}?\s+to\b|\breturns the\b|\bgives\s+.{0,30}?\s+to\b|\boffering\b", "offer"),
    (r"\bthinking\b|\bthinks\b", "think"),
    (r"\bshrug", "shrug"),
    (r"\bsitting\b|\bseated\b", "sit"),
    (r"steps into|steps forward|steps up|steps out", "step-forward"),
    (r"very still|goes still|\bfreezes\b|\bfrozen\b", "freeze"),
    (r"\bstartled\b|\brecoils\b|\bflinches\b|\bflinched\b", "recoil"),
]

EASINGS = ["linear", "hold", "cut", "ease-in", "ease-out", "ease-in-out"]


def pose_keys(pose_name, dur):
    """Keyframes for one pose inside a block of `dur` seconds:
    neutral at 0, pose entered early, held, released to neutral at the
    end of the block (blocks are independent in v1). Oscillating poses
    expand to alternating keys. Freeze cuts in and never releases."""
    spec = POSE_VOCABULARY[pose_name]
    enter = round(min(0.6, dur * 0.2), 2)
    keys = [{"t": 0.0, "pose": "neutral", "easing": "hold"}]
    if pose_name == "freeze":
        keys.append({"t": enter, "pose": "freeze", "easing": "cut"})
        keys.append({"t": dur, "pose": "freeze", "easing": "hold"})
        return keys
    keys.append({"t": enter, "pose": pose_name, "easing": "ease-out"})
    exit_t = round(max(enter + 0.1, dur - min(0.5, dur * 0.15)), 2)
    osc = spec.get("oscillate")
    if osc:
        t, flip = enter + osc["period"], False
        while t < exit_t:
            keys.append({"t": round(t, 2),
                         "pose": osc["alt_pose"] if not flip else pose_name,
                         "easing": "ease-in-out"})
            flip, t = not flip, t + osc["period"]
    keys.append({"t": exit_t, "pose": pose_name, "easing": "hold"})
    keys.append({"t": dur, "pose": "neutral", "easing": "ease-in-out"})
    return keys


def _alias_positions(text, roster):
    """All (position, character) alias mentions in text, word-bounded."""
    low = text.lower()
    hits = []
    for ch in roster:
        if not ch.get("depicted", True):
            continue  # voice-only characters are never posed (canon)
        for alias in ch["aliases"]:
            for m in re.finditer(r"\b" + re.escape(alias.lower()) + r"\b", low):
                hits.append((m.start(), ch))
    return hits


def _speaker_character(speaker, roster):
    if not speaker:
        return None
    first = speaker.split("/")[0].strip()
    first = re.sub(r"\s*\(.*?\)\s*$", "", first).strip().lower()
    for ch in roster:
        if ch["id"].lower() == first or first in [a.lower() for a in ch["aliases"]]:
            return ch if ch.get("depicted", True) else None
    return None


def infer_poses(beat, dur, roster):
    """Keyword pose inference for one beat. Returns a pose_track list.
    Attribution: the character whose alias mention most closely PRECEDES
    the matched action in the same text field; if none precedes, the
    beat's speaker. Fields are searched in action order: gap description,
    note, dialogue."""
    fields = []
    if beat.get("gap"):
        fields.append(("gap", beat["gap"]))
    if beat.get("note"):
        fields.append(("note", beat["note"]))
    if beat.get("dialogue"):
        fields.append(("dialogue", beat["dialogue"]))
    track, posed = [], set()
    for pattern, pose_name in ACTION_RULES:
        if len(track) >= 2:
            break
        rx = re.compile(pattern, re.IGNORECASE)
        for field_name, text in fields:
            m = rx.search(text)
            if not m:
                continue
            preceding = [h for h in _alias_positions(text, roster)
                         if h[0] <= m.start()]
            ch = (max(preceding, key=lambda h: h[0])[1] if preceding
                  else _speaker_character(beat.get("speaker", ""), roster))
            if ch is None or ch["id"] in posed:
                break
            posed.add(ch["id"])
            track.append({
                "character": ch["id"],
                "rig": ch.get("rig"),
                "keys": pose_keys(pose_name, dur),
                "matched": m.group(0),
                "source_field": field_name,
                "source_text": text,
                "confidence": "keyword-match",
            })
            break
    return track


# ---------------------------------------------------------------- timing
def _words(text, wps):
    return len(text.replace("—", " ").replace("…", " ").split())


def beat_duration(dialogue, action, timing):
    """Duration from dialogue words + action time, floored — the v2 rule
    carried over from the Ep2 fullset builder, unchanged."""
    wps, floor = timing["words_per_sec"], timing["floor_sec"]
    w = _words(dialogue or "", wps)
    d = max(floor, w / wps + (action or 0.0))
    basis = f"{w} words @ {wps} w/s"
    if action:
        basis += f" + {action:.1f}s action"
    basis += f" -> {d:.1f}s"
    return round(d, 1), basis


# ----------------------------------------------------------------- build
def build(beats):
    pres, timing, skel = beats["presentation"], beats["timing"], beats["skeleton"]
    stills_dir = pres["stills_dir"].rstrip("/")
    cap = timing["pass_cap_sec"]
    roster = beats.get("characters", [])

    def slate(scene, seconds, lines, font_size, note, **extra):
        b = {"type": "break_slate", "scene": scene, "duration": seconds,
             "break_before": True, "slate_lines": lines,
             "font_size": font_size, "note": note}
        b.update(extra)
        return b

    blocks = []
    t = skel["title"]
    blocks.append({
        "type": "title", "still": f"{stills_dir}/{t['still']}",
        "scene": 0, "duration": t["duration"], "camera": {"move": t["camera"]},
        "title_lines": t["title_lines"], "note": t["note"],
        "visual_mode": "title_card",
    })

    # Null signon/signoff = the piece has no Medium Rare breaks (e.g. a
    # performance piece like the Showstopper): skip the slate entirely.
    sg = skel.get("signon")
    if sg is not None:
        sg_d, sg_basis = beat_duration(sg["voice_line"], 0.0, timing)
        blocks.append(slate(
            1, sg_d, sg["slate_lines"], sg["font_size"], sg["note"],
            break_type=sg["break_type"], voice_line=sg["voice_line"],
            duration_basis=sg_basis, type_justification=sg["type_justification"],
            visual_mode="break_slate"))

    seams = {s["scene"]: s for s in skel.get("seams", [])}
    seam_slate = skel["seam_slate"]
    seen_stills, current_scene = {}, None

    for b in beats["beats"]:
        sc = b["scene"]
        if sc != current_scene and sc in seams:
            s = seams[sc]
            blocks.append(slate(
                sc, s["duration"], seam_slate["slate_lines"],
                seam_slate["font_size"],
                seam_slate["note_template"].format(scene=sc),
                break_type=s["break_type"],
                type_justification=f"{s['break_type']} — {s['justification']}",
                visual_mode="break_slate"))
        current_scene = sc

        d, basis = beat_duration(b.get("dialogue", ""), b.get("action", 0.0), timing)
        poses = infer_poses(b, d, roster)

        if b["kind"] == "gap":
            blk = {
                "type": "gap", "scene": sc, "beat": b["beat"],
                "duration": d, "duration_basis": basis,
                "missing_shot": b["gap"],
                "slate_lines": ["MISSING SHOT", b["gap"]],
                "font_size": 40,
                "dialogue": b.get("dialogue", ""), "speaker": b.get("speaker", ""),
                "note": b["note"],
                "visual_mode": "gap_slate",
                "pose_track": poses,
            }
            if poses:
                blk["gap_renderable_by_rig"] = True
            else:
                blk["pose_fallback"] = ("no pose applies and no still exists — "
                                        "MISSING SHOT slate carries this beat; "
                                        "the stills program owes this shot")
            blocks.append(blk)
            continue

        fname, moves = b["still"], b["cameras"]
        if d > cap and len(moves) > 1:
            first = round(d / 2, 1)
            spans = [(moves[0], first), (moves[1], round(d - first, 1))]
        else:
            spans = [(moves[0], d)]
        for i, (move, span) in enumerate(spans):
            blk = {
                "type": "still", "still": f"{stills_dir}/{fname}",
                "scene": sc, "beat": b["beat"], "duration": span,
                "camera": {"move": move}, "break_before": False,
                "dialogue": b.get("dialogue", "") if i == 0 else "",
                "speaker": b.get("speaker", "") if i == 0 else "",
                "note": b["note"] if i == 0 else
                        f"Continuation pass of beat {b['beat']} (long beat split across two camera passes).",
                "visual_mode": "still_camera",
                "pose_track": poses if i == 0 else [],
            }
            if i > 0:
                blk["pose_fallback"] = ("continuation pass — poses ride the "
                                        "first pass of the beat")
            elif not poses:
                blk["pose_fallback"] = ("no pose applies — still+camera "
                                        "carries this beat (proven path)")
            if fname in seen_stills:
                blk["repeat_of"] = seen_stills[fname]
            else:
                seen_stills[fname] = f"scene {sc} beat {b['beat']}"
            if len(spans) > 1:
                blk["split_pass"] = f"{i + 1}/{len(spans)}"
            if i == 0:
                blk["duration_basis"] = basis
            blocks.append(blk)

    so = skel.get("signoff")
    if so is not None:
        so_d, so_basis = beat_duration(so["voice_line"], 0.0, timing)
        blocks.append(slate(
            so["scene"], so_d, so["slate_lines"], so["font_size"], so["note"],
            break_type=so["break_type"], voice_line=so["voice_line"],
            duration_basis=so_basis, type_justification=so["type_justification"],
            visual_mode="break_slate"))

    gaps = [b for b in blocks if b["type"] == "gap"]
    cue_notes = {str(k): v for k, v in beats.get("cue_notes", {}).items()}
    music = dict(beats["music"])
    music["cue_notes"] = cue_notes
    doc = {
        "format": "rooster-island/keyframe-script@1",
        "engine": ENGINE_ID,
        "episode": beats["episode"],
        "run": beats["run_label"],
        "script": beats["script"],
        "output": {"width": pres["width"], "height": pres["height"],
                   "fps": pres["fps"]},
        "font": pres["font"],
        "font_color": pres["font_color"],
        "outline_color": pres["outline_color"],
        "slate_bg": pres["slate_bg"],
        "timing_model": {
            "words_per_sec": timing["words_per_sec"],
            "floor_sec": timing["floor_sec"],
            "pass_cap_sec": timing["pass_cap_sec"],
            "note": timing["note"],
        },
        "music": music,
        "pose_track_role": ("Additive: where a beat names an action the pose "
                            "vocabulary covers, the pose track is the keyframe "
                            "script for the rig pass — a rig puppet performs "
                            "the pose over the block's plate. Blocks without "
                            "a pose track state their fallback in pose_fallback "
                            "and are carried by the proven still+camera path."),
        "pose_vocabulary": POSE_VOCABULARY,
        "gap_summary": {
            "gap_blocks": len(gaps),
            "gap_seconds": round(sum(b["duration"] for b in gaps), 1),
            "missing_shots": sorted({b["missing_shot"] for b in gaps}),
        },
        "blocks": blocks,
    }
    noted = set()
    for b in blocks:
        sc = b.get("scene")
        if b["type"] in ("still", "gap") and str(sc) in cue_notes and sc not in noted:
            b["cue_note"] = cue_notes[str(sc)]
            noted.add(sc)
    return doc


def main():
    ap = argparse.ArgumentParser(description="Beats file -> keyframe script.")
    ap.add_argument("beats", help="rooster-island/beats@1 JSON file")
    ap.add_argument("-o", "--out", help="output keyframe script JSON")
    args = ap.parse_args()
    beats = json.loads(Path(args.beats).read_text())
    if beats.get("format") != "rooster-island/beats@1":
        raise SystemExit(f"not a beats@1 file: {args.beats}")
    doc = build(beats)
    out = Path(args.out) if args.out else Path(args.beats).with_suffix(".keyframe.json")
    out.write_text(json.dumps(doc, indent=2))
    total = sum(b["duration"] for b in doc["blocks"])
    posed = sum(1 for b in doc["blocks"] if b.get("pose_track"))
    print(f"wrote {out}")
    print(f"{len(doc['blocks'])} blocks | total {total:.1f}s "
          f"({total / 60:.2f} min) | gaps {doc['gap_summary']['gap_blocks']} | "
          f"blocks with pose tracks: {posed}")


if __name__ == "__main__":
    main()
