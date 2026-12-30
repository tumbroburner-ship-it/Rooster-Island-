#!/usr/bin/env python3
"""EP01 scene pass: V3 beats -> beats@1 -> keyframe-script@1.

Keep beside keyframe_engine.py. Timing and pose inference are the engine's own.
  python3 build_ep01_keyframes.py ep01-claude-beats.json ep01-beats.json
Accepts the bare beat list or an already-wrapped beats@1 file as the first input.
"""
import copy, json, re, sys
import keyframe_engine as ke

PAN = dict.fromkeys("1.1 1.11 1.14 1.21 3.1 3.8 3.15 3.18 3.19 3.22 3.25 4.1 4.16 4.21 4.27 6.1 7.1".split(), "pan_right")
PAN.update(dict.fromkeys("2.7 3.27 4.22 5.2 6.4 6.7".split(), "pan_left"))

CUES = {
 0: "Cold open: Medium Rare over night plates. Seam blends into the pier groove.",
 1: "Lazy ska groove; string sting at the music change; Mango's Tension under Paka. Errand bridge blends out into evening.",
 2: "Mango's Tension, low, from the door bell; slow gear for She Leaves the Picture.",
 3: "Con Men Swagger into Chase The Diamond. Drop to tires on gravel at the coast.",
 4: "Cat Snitch into Flotilla Nights. THE ONE HARD CUT at the plant; Mango's Tension low.",
 5: "Tension, low. Record-stop silence at the scratch. Blend into dawn, no cut.",
 6: "Dawn: wordless first, then the laugh, then the void.",
 7: "Theme instrumental under; the hook is the last word.",
}
# scene -> (break_type, seconds, justification). 1-4 and 7 carry the house text;
# 5 and 6 are redrafted because the house text describes material V3 lacks.
HOUSE_SEAM = {1: 1, 2: 3, 3: 7, 4: 8, 7: 12}
DRAFT_SEAM = {
 5: ("MIC", 4.0, "DRAFT for audit. Foretelling: the fake has gone ahead by water and the rocks are waiting."),
 6: ("VINYL", 3.0, "DRAFT for audit. To be continued: the scratch is showing and the dawn is still pending."),
}

# Authored poses from the staging: beat -> [(roster id, pose)].
POSES = {
 "1.2": [("BRINE","sit")], "1.8": [("BRINE","freeze")], "1.14": [("BRINE","step-forward")],
 "2.7": [("PAKA","step-forward")], "2.6": [("DIG","turn-away")], "2.20": [("ZERO","think")],
 "2.21": [("ZERO","offer")], "2.23": [("PAKA","lean-in")], "3.1": [("KEONE","crouch")],
 "4.12": [("PAKA","offer")], "4.15": [("PAKA","lean-in")], "4.30": [("ZERO","offer")],
 "5.3": [("RON RICO","arms-wide")], "5.7": [("ZERO","point")], "5.10": [("ZERO","recoil")],
 "5.12": [("RON RICO","freeze")], "5.16": [("RON RICO","sit")], "5.17": [("ZERO","think")],
 "6.4": [("ENSEMBLE","laugh"), ("MONA","laugh")], "6.6": [("KU","shrug")], "6.8": [("PAKA","turn-away")],
}
# Keyword hits that are about something else ("just sitting there", "sitting in a curio shop").
STRIKE = {"1.3", "1.18"}

def camera(b):
    out = []
    for c in b["cameras"]:
        if c == "push": c = "push_in"
        elif c == "pan":
            if b["beat"] not in PAN: raise SystemExit(f"no pan direction for {b['beat']}")
            c = PAN[b["beat"]]
        out.append(c)
    return out

def wrap(source, house):
    rows = copy.deepcopy(source["beats"] if isinstance(source, dict) else source)
    for b in rows:
        b["cameras"] = camera(b)
        # A long beat needs a second move so the engine can split it once it has a still.
        t = house["timing"]
        if len(b["cameras"]) == 1 and ke.beat_duration(b["dialogue"], b["action"], t)[0] > t["pass_cap_sec"]:
            b["cameras"].append("push_in" if b["cameras"][0] == "hold" else "hold")
        if not b["still"] and b["kind"] != "gap":
            text = re.sub(r"\[[^\]]*\]\s*", "", b["note"]).strip() or f"{b['speaker'] or 'Picture'}: {b['unit']}"
            b["intent_kind"] = b["kind"]
            b["kind"] = "gap"
            b["gap"] = f"{b['beat']} — {text.split('. ')[0].rstrip('.')}"
    by_scene = {s["scene"]: s for s in house["skeleton"]["seams"]}
    seams = []
    for scene in range(1, 8):
        if scene in HOUSE_SEAM:
            s = dict(by_scene[HOUSE_SEAM[scene]]); s["scene"] = scene
        else:
            kind, sec, why = DRAFT_SEAM[scene]
            s = {"scene": scene, "break_type": kind, "duration": sec, "justification": why}
        seams.append(s)
    roster = copy.deepcopy(house["characters"])
    for c in roster:
        if c["id"] == "PAKA":
            c["note"] = "Flower over her LEFT eye. Ron Rico's sister. Lei: confirm lock before dawn art."
    music = dict(house["music"])
    music["why"] = "V3 cues per scene; see cue_notes."
    skel = {"title": house["skeleton"]["title"], "signon": None, "signoff": None,
            "seams": seams, "seam_slate": house["skeleton"]["seam_slate"]}
    return {
        "format": "rooster-island/beats@1", "episode": house["episode"],
        "run_label": "EP1 V3 beats (Claude) — open items flagged, not resolved",
        "script": "EP01-Pakas-Gambit-Screenplay-V3.docx",
        "sources": ["EP01-Pakas-Gambit-Screenplay-V3.docx", "beats audit 2026-12-29"],
        "presentation": house["presentation"], "timing": house["timing"], "music": music,
        "cue_notes": {str(k): v for k, v in CUES.items()},
        "skeleton": skel, "characters": roster, "beats": rows,
    }

def build(beats):
    doc = ke.build(beats)
    blocks = doc["blocks"]
    src = {b["beat"]: b for b in beats["beats"]}
    # Title goes after Scene 1's pier, ahead of the errand bridge (house placement note).
    title = blocks.pop(0)
    at = next(i for i, x in enumerate(blocks)
              if x.get("beat") and src[x["beat"]]["unit"].startswith("Bridge — Tie-In 2"))
    blocks.insert(at, title)
    for x in blocks:
        b = src.get(x.get("beat"))
        if not b: continue
        if x["beat"] in STRIKE: x["pose_track"] = []
        if x["beat"] in POSES:
            rig = {c["id"]: c["rig"] for c in beats["characters"]}
            x["pose_track"] = [{"character": who, "rig": rig[who], "keys": ke.pose_keys(pose, x["duration"]),
                                "matched": pose, "source_field": "note", "source_text": b["note"] or b["dialogue"],
                                "confidence": "authored"} for who, pose in POSES[x["beat"]]]
        posed = bool(x["pose_track"])
        if posed: x.pop("pose_fallback", None)
        else: x["pose_fallback"] = "no pose applies" + (" and no still yet" if x["type"] == "gap" else "; still+camera")
        if x["type"] == "gap":
            x.pop("gap_renderable_by_rig", None)
            if posed: x["gap_renderable_by_rig"] = True
        if x["type"] == "gap":   # engine drops camera intent on gaps; keep it
            x["camera_intent"] = b["cameras"]
            if b["scene"] in (5, 6) and ("Dawn ART" in b["note"] or b["scene"] == 6):
                x["art_blocked_by"] = "Paka lei lock (dawn art)"
    return doc

if __name__ == "__main__":
    load = lambda p: json.load(open(p, encoding="utf-8"))
    beats = wrap(load(sys.argv[1]), load(sys.argv[2]))
    for name, data in (("ep01-claude-beats-full.json", beats),
                       ("ep01-keyframe-script.json", build(beats))):
        json.dump(data, open(name, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    doc = load("ep01-keyframe-script.json")
    total = lambda t: round(sum(x["duration"] for x in doc["blocks"] if t is None or x["type"] == t), 1)
    print("blocks", len(doc["blocks"]), "total", total(None), "slates", total("break_slate"),
          "title", total("title"), "gaps", total("gap"), "stills", total("still"))
    for x in doc["blocks"]:
        for p in x.get("pose_track", []):
            print(x["beat"], p["character"], p["keys"][1]["pose"], "|", p["matched"], "|", p["source_text"][:80])
