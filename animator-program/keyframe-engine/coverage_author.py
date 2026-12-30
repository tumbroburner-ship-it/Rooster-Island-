#!/usr/bin/env python3
"""
COVERAGE PASS (2026-12-30) — pose tracks + placements for Ep1's
fail-loud blocks. Data-only edits to:
  ep01-keyframe-script-POSED3.json  (pose tracks, matched fields,
                                     two staging corrections)
  vec_chain_data.json               (placements)
Originals backed up as *-pre-coverage.json beside them.

Conventions honored:
- Entry shape mirrors POSED3's authored entries exactly
  (character / rig / keys / matched / source_field / source_text /
  confidence). New work carries confidence
  'authored-coverage-2026-12-30' so provenance is never blurred.
- Key grammar mirrors the script's own: neutral hold at t=0, action
  key at ~0.6 ease-out, hold, return to neutral at duration.
- Every pose name is in the script's pose_vocabulary (asserted).
- matched conversions preserve the original prose verbatim in a new
  'performance_note' field. No key timing is changed by a conversion
  (fight contact frames F-01/F-02/F-04 and B06 ride their keys,
  which are untouched).
- Placements follow each scene's established staging (same values
  as the scene's already-performing blocks wherever they exist).
  Nothing is flipped; placements carry position/scale only.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "ep01-keyframe-script-POSED3.json"
CHAIN = HERE / "vec_chain_data.json"

cfg = json.loads(SCRIPT.read_text())
VOCAB = cfg["pose_vocabulary"]
blocks = cfg["blocks"]
chain = json.loads(CHAIN.read_text())
placements = chain["placements"]

log = []


def K(*keys):
    return [{"t": t, "pose": p, "easing": e} for t, p, e in keys]


def std(dur, pose, mid=None):
    """The script's standard dialogue track: neutral -> pose -> hold
    -> neutral. `mid` = optional (t, pose, easing) middle key."""
    keys = [(0.0, "neutral", "hold"), (0.6, pose, "ease-out")]
    if mid:
        keys.append(mid)
        keys.append((dur - 0.5, mid[1], "hold"))
    else:
        keys.append((dur - 0.5, pose, "hold"))
    keys.append((dur, "neutral", "ease-in-out"))
    return K(*keys)


def entry(character, rig, keys, matched, source_text, source_field="note"):
    return {"character": character, "rig": rig, "keys": keys,
            "matched": matched, "source_field": source_field,
            "source_text": source_text,
            "confidence": "authored-coverage-2026-12-30"}


def add_track(idx, ent):
    b = blocks[idx]
    b.setdefault("pose_track", []).append(ent)
    log.append(f"track + block {idx} ({b.get('beat')}): "
               f"{ent['character']}/{ent['rig']} matched={ent['matched']}")


def note_of(idx):
    b = blocks[idx]
    return (b.get("note") or b.get("dialogue") or "").strip()


# ============================================================ B1 tracks

# --- Scene 1, the pier: Mona & Ika (blocks staged as in 6/17) ---
# 10 (1.5) Ika's question — the script's fb stages her close-up;
# Ika performs alone in frame.
add_track(10, entry("IKA FINGER", "ika",
                    std(3.0, "attend"), "attend",
                    "Ika's question plays on her close-up "
                    "(pose_fallback, beat 1.5)", "pose_fallback"))
# 11 (1.6) Mona lays out the conch story to Ika (two-shot).
add_track(11, entry("MONA PUKA", "mona",
                    K((0.0, "neutral", "hold"), (0.6, "attend", "ease-out"),
                      (2.0, "lean-in", "ease-in-out"),
                      (3.5, "attend", "hold"),
                      (4.0, "neutral", "ease-in-out")),
                    "attend", note_of(11), "pose_fallback"))
add_track(11, entry("IKA FINGER", "ika",
                    std(4.0, "attend"), "attend",
                    "Ika listens (two-shot, beat 1.6)", "pose_fallback"))
# 13 (1.7) Mona's dawn line, on the two-shot (per its fb).
add_track(13, entry("MONA PUKA", "mona",
                    K((0.0, "neutral", "hold"), (0.6, "attend", "ease-out"),
                      (1.8, "look-up", "ease-in-out"),
                      (3.1, "attend", "hold"),
                      (3.6, "neutral", "ease-in-out")),
                    "attend", note_of(13), "pose_fallback"))
add_track(13, entry("IKA FINGER", "ika",
                    std(3.6, "attend"), "attend",
                    "Ika listens (two-shot, beat 1.7)", "pose_fallback"))
# 18 (1.12) Ika protests OFF-SCREEN over the walk-off: Mona's exit,
# staged in 1.11 (block 17, turn-away), continues through this block.
add_track(18, entry("MONA PUKA", "mona",
                    K((0.0, "turn-away", "hold"),
                      (0.6, "step-forward", "ease-in-out"),
                      (1.4, "stride-plant", "ease-in-out"),
                      (2.2, "stride-lift", "ease-in-out"),
                      (3.0, "stride-plant", "hold")),
                    "turn-away",
                    "the walk-off (pose_fallback, beat 1.12): the "
                    "exit posed in beat 1.11 continues; Ika's protest "
                    "is off-screen", "pose_fallback"))

# --- Scene 1, Mango's exterior: Paka & Brine ---
# 26 (1.18) Paka's close-up (per its fb); she performs alone.
add_track(26, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"), (0.6, "attend", "ease-out"),
                      (2.8, "lean-in", "ease-in-out"),
                      (4.9, "attend", "hold"),
                      (5.4, "neutral", "ease-in-out")),
                    "attend", note_of(26), "pose_fallback"))
# 28 (1.19) Paka sends Brine off; Brine receives it and turns to go
# (the continuation, block 29, already stages both).
add_track(28, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"), (0.6, "attend", "ease-out"),
                      (2.2, "point", "ease-in-out"),
                      (3.1, "attend", "hold"),
                      (3.6, "neutral", "ease-in-out")),
                    "attend", note_of(28), "pose_fallback"))
add_track(28, entry("BRINE", "brine",
                    K((0.0, "neutral", "hold"), (0.6, "attend", "ease-out"),
                      (2.6, "turn-away", "ease-in-out"),
                      (3.6, "turn-away", "hold")),
                    "turn-away",
                    "Brine is sent off (dialogue, beat 1.19)",
                    "dialogue"))

# --- Scene 2, the Hut: the Zero/Paka singles grammar (as in the
# --- scene's performing blocks 41/54/55/57), Dig in 56/62. ---
add_track(38, entry("ZERO", "zero", std(3.0, "attend"), "attend",
                    note_of(38), "dialogue"))
add_track(39, entry("PAKA", "paka", std(3.0, "lean-in"), "lean-in",
                    note_of(39), "dialogue"))
add_track(42, entry("ZERO", "zero", std(3.0, "attend"), "attend",
                    note_of(42), "dialogue"))
add_track(43, entry("PAKA", "paka",
                    std(3.0, "attend", mid=(1.5, "shrug", "ease-in-out")),
                    "shrug", note_of(43), "dialogue"))
add_track(44, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"),
                      (0.6, "step-forward", "ease-out"),
                      (1.6, "reach", "ease-in-out"),
                      (2.5, "attend", "hold"),
                      (3.0, "neutral", "ease-in-out")),
                    "reach", note_of(44)))
add_track(45, entry("ZERO", "zero",
                    K((0.0, "neutral", "hold"), (0.6, "think", "ease-out"),
                      (2.2, "attend", "ease-in-out"),
                      (3.5, "attend", "hold"),
                      (4.0, "neutral", "ease-in-out")),
                    "think", note_of(45), "dialogue"))
add_track(46, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"),
                      (0.6, "look-down", "ease-out"),
                      (2.4, "count", "ease-in-out"),
                      (4.7, "attend", "hold"),
                      (5.2, "neutral", "ease-in-out")),
                    "count", note_of(46)))
add_track(49, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"), (0.6, "reach", "ease-out"),
                      (1.8, "look-down", "ease-in-out"),
                      (3.6, "attend", "hold"),
                      (4.1, "neutral", "ease-in-out")),
                    "look-down", note_of(49)))
add_track(56, entry("DIG", "dig",
                    std(3.0, "attend", mid=(1.6, "shrug", "ease-in-out")),
                    "shrug", note_of(56), "dialogue"))
add_track(58, entry("ZERO", "zero", std(3.0, "offer"), "offer",
                    note_of(58), "dialogue"))
add_track(59, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"), (0.6, "reach", "ease-out"),
                      (2.2, "point", "ease-in-out"),
                      (3.5, "point", "hold"),
                      (4.0, "neutral", "ease-in-out")),
                    "point", note_of(59)))
add_track(60, entry("ZERO", "zero", std(3.0, "attend"), "attend",
                    note_of(60), "dialogue"))
add_track(61, entry("PAKA", "paka",
                    K((0.0, "neutral", "hold"), (0.5, "freeze", "cut"),
                      (2.5, "freeze", "hold"),
                      (3.0, "neutral", "ease-in-out")),
                    "freeze", note_of(61), "dialogue"))
add_track(62, entry("DIG", "dig",
                    K((0.0, "neutral", "hold"), (0.6, "lean-in", "ease-out"),
                      (3.9, "attend", "hold"),
                      (4.4, "neutral", "ease-in-out")),
                    "lean-in", note_of(62), "dialogue"))
add_track(62, entry("ZERO", "zero",
                    K((0.0, "neutral", "hold"), (0.8, "attend", "ease-out"),
                      (3.9, "attend", "hold"),
                      (4.4, "neutral", "ease-in-out")),
                    "attend",
                    "Zero listens (note, beat 2.28: Dig looks at Zero)"))
add_track(63, entry("ZERO", "zero",
                    std(3.0, "attend", mid=(0.6, "think", "ease-out")),
                    "attend", note_of(63), "dialogue"))
# std() with mid puts think at 0.6 then attend hold — rebuild 63's
# keys explicitly for the think->decision shape:
blocks[63]["pose_track"][-1]["keys"] = K(
    (0.0, "neutral", "hold"), (0.6, "think", "ease-out"),
    (1.8, "attend", "ease-in-out"), (2.5, "attend", "hold"),
    (3.0, "neutral", "ease-in-out"))

# --- Scene 5: Ron Rico's arrival line (142); Zero & Dig already
# --- tracked there. He performs the triumph state (as in 140/144).
add_track(142, entry("RON RICO", "ronrico", std(4.0, "arms-wide"),
                     "arms-wide", note_of(142), "dialogue"))

# ============================================================ B2 block 114
# The plant is COVERT (beats-audit tone flag): the open 'offer' is
# replaced by 'tuck-carry' — the wing folded across the body, the
# conch passing low and close. Keys re-authored; original entry
# preserved in the report and the pre-coverage backup.
b114 = blocks[114]
e114 = b114["pose_track"][0]
assert e114["character"] == "PAKA" and e114["matched"] == "offer"
e114["keys"] = K((0.0, "neutral", "hold"),
                 (0.6, "tuck-carry", "ease-out"),
                 (4.0, "tuck-carry", "hold"),
                 (4.5, "neutral", "ease-in-out"))
e114["matched"] = "tuck-carry"
e114["performance_note"] = (
    "THE PLANT (P4-1): a covert slip, not an open offer — the "
    "plated conch passes low and close, wing folded across the "
    "body. Re-authored from 'offer' per the beats-audit tone flag "
    "(2026-12-30); the hard cut covers the pass.")
log.append("block 114 (4.11): PAKA offer -> tuck-carry (covert plant)")

# ============================================================ B3 matched
# Prose 'matched' fields -> the entry's headline vocabulary pose;
# the prose is preserved verbatim in 'performance_note'.
HEADLINE = {
    (24, "PAKA"): "freeze",
    (79, "KEONE"): "stride-plant",
    (85, "KEONE"): "drive-lean",
    (86, "KIMO"): "attend",
    (88, "DIG"): "reach",
    (91, "ZERO"): "drive-lean",
    (91, "DIG"): "ride-brace",
    (93, "DIG"): "attend",
    (94, "ZERO"): "attend",
    (99, "ZERO"): "drive",
    (111, "O.P."): "bow-head",
    (124, "ZERO"): "drive",
    (124, "DIG"): "ride-brace",
    (125, "COUNTRY"): "hop-air",
    (125, "TOWN"): "hop-air",
    (125, "QUICKSILVER"): "hop-air",
    (125, "O.P."): "hop-air",
    (126, "COUNTRY"): "arms-wide",
    (127, "ZERO"): "point",
    (128, "TOWN"): "yank-back",
    (129, "QUICKSILVER"): "reach",
    (130, "CHARLEY"): "freeze",
    (133, "COUNTRY"): "look-up",
    (133, "TOWN"): "look-up",
    (133, "QUICKSILVER"): "look-up",
    (133, "O.P."): "look-up",
    (137, "TOWN"): "attend",
    (140, "RON RICO"): "arms-wide",
    (144, "RON RICO"): "arms-wide",
    (147, "RON RICO"): "tap",
    (148, "RON RICO"): "kick",
    (149, "RON RICO"): "rake",
    (152, "DIG"): "swing",
    (152, "RON RICO"): "fall-back",
    (153, "RON RICO"): "sit",
    (159, "RON RICO"): "hold-close",
    (162, "KAINOA"): "reach-face",
    (171, "ZERO"): "attend",
}
converted = 0
for (idx, char), headline in sorted(HEADLINE.items()):
    assert headline in VOCAB, headline
    for e in blocks[idx].get("pose_track") or []:
        if e.get("character") == char and e.get("matched") not in VOCAB:
            e["performance_note"] = e["matched"]
            e["matched"] = headline
            converted += 1
            log.append(f"matched ~ block {idx} ({blocks[idx].get('beat')}): "
                       f"{char} prose -> {headline!r} (prose preserved)")
assert converted == len(HEADLINE), (converted, len(HEADLINE))

# ============================================================ B4 splits
def split_ensemble(idx, members, matched):
    """Replace the rig-less ENSEMBLE entry with one entry per named
    individual, keys copied verbatim; prose preserved on each."""
    b = blocks[idx]
    src = None
    keep = []
    for e in b.get("pose_track") or []:
        if e.get("character") == "ENSEMBLE" and not e.get("rig"):
            src = e
        else:
            keep.append(e)
    assert src is not None, idx
    prose = src.get("matched")
    for char, rig in members:
        keep.append({
            "character": char, "rig": rig,
            "keys": [dict(k) for k in src["keys"]],
            "matched": matched,
            "source_field": src.get("source_field", "note"),
            "source_text": src.get("source_text", ""),
            "performance_note": prose,
            "confidence": "authored-coverage-2026-12-30",
        })
    b["pose_track"] = keep
    log.append(f"split = block {idx} ({b.get('beat')}): ENSEMBLE -> "
               f"{[c for c, _ in members]} matched={matched!r}")


split_ensemble(79, [("KU", "yni-green"), ("KIMO", "yni-red"),
                    ("KAINOA", "yni-yellow")], "stride-plant")
split_ensemble(95, [("KEONE", "yni"), ("KU", "yni-green"),
                    ("KIMO", "yni-red"), ("KAINOA", "yni-yellow")],
               "lean-in")
split_ensemble(157, [("ZERO", "zero"), ("DIG", "dig"),
                     ("RON RICO", "ronrico"), ("MONA PUKA", "mona"),
                     ("IKA FINGER", "ika"), ("BRINE", "brine")],
               "watch")
split_ensemble(160, [("IKA FINGER", "ika"), ("BRINE", "brine")],
               "laugh")
split_ensemble(168, [("ZERO", "zero"), ("DIG", "dig"),
                     ("RON RICO", "ronrico"), ("MONA PUKA", "mona"),
                     ("IKA FINGER", "ika"), ("BRINE", "brine"),
                     ("COUNTRY", "cat"), ("TOWN", "town"),
                     ("QUICKSILVER", "quicksilver"), ("O.P.", "op")],
               "watch")

# ============================================================ B5 staging
# Block 8 (1.4): the script's own fb stages an INSERT — the torn map
# scrap fills the frame and Mona speaks OVER it. Her speaker field
# is corrected to the off-screen form that staging states; the
# block still fails loud as an insert (no prop path for the scrap).
b8 = blocks[8]
assert b8["speaker"] == "MONA PUKA"
b8["speaker"] = "MONA PUKA (O.S.)"
log.append("speaker ! block 8 (1.4): 'MONA PUKA' -> 'MONA PUKA (O.S.)' "
           "(per the block's own insert staging)")

# Continuation stubs: the stub fb ('poses ride the first pass')
# fails to carry the beat's content claim, which the script states
# on the first pass. The claim is carried over verbatim in kind;
# each still resolves exactly as its content dictates.
FB_FIX = {
    4: "continuation pass — poses ride the first pass of the beat; "
       "the beat's content is the radio prop plate established on "
       "the first pass (insert) — no character is depicted in "
       "either pass",
    23: "continuation pass — poses ride the first pass of the beat; "
        "the beat's content is the radio prop plate established on "
        "the first pass (insert) — no character is depicted in "
        "either pass",
    66: "continuation pass — poses ride the first pass of the beat; "
        "the beat's content is the map insert established on the "
        "first pass — no character performance is depicted",
    170: "continuation pass — plate: the Hut in first light, as "
         "established on the first pass of the beat; no character "
         "is depicted",
    173: "continuation pass — Medium Rare's weather tag plays over "
         "the Hut morning plate, as established on the first pass "
         "of the beat; he is voice-only, never posed, and no "
         "character is depicted",
    175: "continuation pass — the beat's content is the souvenir "
         "conch insert established on the first pass (insert) — no "
         "character is depicted",
}
for idx, fb in FB_FIX.items():
    old = blocks[idx].get("pose_fallback")
    blocks[idx]["pose_fallback"] = fb
    log.append(f"fb ~ block {idx} ({blocks[idx].get('beat')}): "
               f"continuation stub completed from the beat's first "
               f"pass (was: {old!r})")

# ============================================================ C placements
NEW_PL = {
    10: [["ika", 0.50, 0.02, 1.10]],
    11: [["mona", 0.30, 0.32, 0.66], ["ika", 0.55, 0.36, 0.62]],
    13: [["mona", 0.30, 0.32, 0.66], ["ika", 0.55, 0.36, 0.62]],
    18: [["mona", 0.30, 0.32, 0.66]],
    28: [["brine", 0.66, 0.15, 0.80]],
    32: [["brine", 0.28, 0.24, 0.66], ["zero", 0.66, 0.22, 0.68]],
    37: [["paka", 0.44, 0.16, 0.74]],
    38: [["zero", 0.40, 0.20, 0.70]],
    39: [["paka", 0.44, 0.16, 0.74]],
    42: [["zero", 0.40, 0.20, 0.70]],
    43: [["paka", 0.44, 0.16, 0.74]],
    44: [["paka", 0.40, 0.16, 0.74]],
    45: [["zero", 0.40, 0.20, 0.70]],
    46: [["paka", 0.44, 0.16, 0.74]],
    48: [["zero", 0.45, 0.28, 0.64]],
    49: [["paka", 0.44, 0.16, 0.74]],
    50: [["zero", 0.45, 0.26, 0.66]],
    52: [["zero", 0.45, 0.26, 0.66]],
    56: [["dig", 0.50, 0.21, 0.60]],
    58: [["zero", 0.40, 0.20, 0.70]],
    59: [["paka", 0.44, 0.16, 0.74]],
    60: [["zero", 0.40, 0.20, 0.70]],
    61: [["paka", 0.44, 0.16, 0.74]],
    62: [["zero", 0.30, 0.20, 0.68], ["dig", 0.68, 0.22, 0.66]],
    63: [["zero", 0.40, 0.20, 0.70]],
    64: [["zero", 0.42, 0.22, 0.70]],
    67: [["zero", 0.45, 0.26, 0.66]],
    70: [["paka", 0.46, 0.18, 0.78]],
    72: [["paka", 0.40, 0.16, 0.76]],
    75: [["yni-green", 0.50, 0.32, 0.66]],
    76: [["yni-red", 0.50, 0.32, 0.66]],
    77: [["yni-yellow", 0.50, 0.32, 0.66]],
    78: [["yni-yellow", 0.50, 0.32, 0.66]],
    79: [["yni-green", 0.22, 0.34, 0.62], ["yni-red", 0.70, 0.35, 0.60],
         ["yni-yellow", 0.86, 0.33, 0.63]],
    81: [["zero", 0.34, 0.26, 0.68], ["dig", 0.64, 0.24, 0.70]],
    83: [["dig", 0.50, 0.28, 0.68]],
    84: [["zero", 0.46, 0.26, 0.70]],
    86: [["yni-red", 0.50, 0.32, 0.64]],
    87: [["yni", 0.42, 0.32, 0.62]],
    89: [["yni-green", 0.50, 0.32, 0.64]],
    90: [["yni-yellow", 0.50, 0.32, 0.64]],
    95: [["yni", 0.30, 0.30, 0.54], ["yni-green", 0.44, 0.31, 0.54],
         ["yni-red", 0.58, 0.30, 0.52], ["yni-yellow", 0.72, 0.31, 0.54]],
    106: [["cat", 0.40, 0.20, 0.72]],
    107: [["town", 0.44, 0.22, 0.68]],
    109: [["cat", 0.44, 0.22, 0.70]],
    112: [["town", 0.44, 0.22, 0.68]],
    113: [["cat", 0.40, 0.20, 0.72]],
    116: [["ronrico", 0.46, 0.14, 0.80]],
    117: [["paka", 0.42, 0.10, 0.84]],
    120: [["paka", 0.42, 0.10, 0.84]],
    121: [["dig", 0.40, 0.22, 0.70]],
    122: [["zero", 0.44, 0.26, 0.68]],
    123: [["dig", 0.42, 0.22, 0.70]],
    125: [["cat", 0.16, 0.30, 0.55], ["town", 0.38, 0.32, 0.55],
          ["quicksilver", 0.60, 0.30, 0.55], ["op", 0.82, 0.32, 0.55]],
    126: [["cat", 0.44, 0.18, 0.74]],
    127: [["zero", 0.44, 0.26, 0.68]],
    128: [["town", 0.48, 0.20, 0.72]],
    133: [["cat", 0.14, 0.42, 0.48], ["town", 0.36, 0.44, 0.48],
          ["quicksilver", 0.58, 0.42, 0.48], ["op", 0.80, 0.44, 0.48]],
    135: [["cat", 0.44, 0.20, 0.72]],
    136: [["cat", 0.34, 0.26, 0.62], ["town", 0.64, 0.28, 0.60]],
    137: [["town", 0.44, 0.22, 0.68]],
    138: [["cat", 0.44, 0.20, 0.72]],
    142: [["ronrico", 0.18, 0.20, 0.72]],
    146: [["paka", 0.78, 0.52, 0.44]],
    147: [["ronrico", 0.32, 0.18, 0.80]],
    148: [["ronrico", 0.30, 0.23, 0.75]],
    149: [["ronrico", 0.34, 0.20, 0.78]],
    150: [["ronrico", 0.36, 0.22, 0.74]],
    152: [["ronrico", 0.30, 0.23, 0.75]],
    153: [["dig", 0.66, 0.22, 0.68], ["ronrico", 0.32, 0.30, 0.66]],
    157: [["zero", 0.14, 0.36, 0.50], ["dig", 0.28, 0.35, 0.52],
          ["ronrico", 0.42, 0.36, 0.50], ["mona", 0.56, 0.37, 0.48],
          ["ika", 0.68, 0.37, 0.48], ["brine", 0.82, 0.36, 0.50]],
    160: [["ika", 0.70, 0.62, 0.30], ["brine", 0.54, 0.60, 0.31]],
    162: [["yni-yellow", 0.40, 0.52, 0.40]],
    168: [["zero", 0.08, 0.40, 0.44], ["dig", 0.17, 0.39, 0.46],
          ["ronrico", 0.26, 0.40, 0.44], ["mona", 0.35, 0.41, 0.42],
          ["ika", 0.44, 0.41, 0.42], ["brine", 0.53, 0.40, 0.44],
          ["cat", 0.62, 0.41, 0.42], ["town", 0.71, 0.40, 0.43],
          ["quicksilver", 0.80, 0.41, 0.42], ["op", 0.89, 0.40, 0.43]],
    171: [["zero", 0.45, 0.29, 0.63]],
}
added = 0
for idx, rows in sorted(NEW_PL.items()):
    cur = placements.setdefault(str(idx), [])
    have = {r[0] for r in cur}
    for row in rows:
        assert row[0] not in have, (idx, row)
        cur.append(list(row))
        have.add(row[0])
        added += 1
    log.append(f"place + block {idx} ({blocks[idx].get('beat')}): "
               f"{[r[0] for r in rows]}")

# ============================================================ validation
bad = []
for i, b in enumerate(blocks):
    for e in b.get("pose_track") or []:
        for k in e.get("keys", []):
            if k["pose"] not in VOCAB:
                bad.append((i, e.get("character"), k["pose"]))
        m = e.get("matched")
        if m is not None and m not in VOCAB:
            bad.append((i, e.get("character"), f"matched={m}"))
assert not bad, bad

cfg["coverage_pass"] = {
    "date": "2026-12-30",
    "scope": "pose tracks for speaker-no-track blocks; prose "
             "matched fields converted to the pose vocabulary "
             "(prose preserved in performance_note); ENSEMBLE "
             "entries split into named individuals; block 114 "
             "plant re-posed covert; placements authored in "
             "vec_chain_data.json",
    "backup": "ep01-keyframe-script-POSED3-pre-coverage.json",
}
SCRIPT.write_text(json.dumps(cfg, indent=1))
chain["placements"] = placements
CHAIN.write_text(json.dumps(chain, indent=1))
print(f"tracks/placements written. converted={converted} "
      f"placements_added={added}")
print("\n".join(log))
