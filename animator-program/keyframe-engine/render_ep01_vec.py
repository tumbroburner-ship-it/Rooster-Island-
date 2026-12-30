#!/usr/bin/env python3
"""
EP01 — VECTOR-CHAIN renderer (FIX-ALL build, 2026-12-30).

The render path Ryan ordered: Claude's beat code (the POSED3 keyframe
script + its pose vocabulary, keyframe-script@1 semantics) chained to
the VECTOR characters cut from the character cards.

    POSED3 pose tracks (Claude's keyframe script)
      -> pose evaluation (keyframe_engine semantics: vocabulary poses,
         arriving-key easings, hold/cut steps, wave oscillation)
      -> studio rig geometry (studio/rigs/<char>/*.rig.v2.json:
         parts, pivots, parents, layer manifest z-order)
      -> part IMAGES rasterized from the vector library
         (vector-library/<char>/rig-parts/*.svg — palette-locked
         VTracer traces of the rig parts, built by
         vector-library/_tools/build_rig_parts.py)
      -> composited over EMPTY plates (studio/backgrounds only)
      -> camera from the CLOSED SET (push_in / push_in_deep /
         pan_left / pan_right / hold — the beats' generic values were
         mapped in the script; anything else here fails loud)
      -> mouths gated by FLAP-TRACK.json ONLY (per-block, per-speaker
         speech windows from the dub; closed in dead air)

NO STILLS. There is no fallback-still, fallback-slate, fallback-plate,
gap-fill, or still-as-plate path in this file, by construction: a block
whose characters cannot perform as vectors over an empty plate raises
BlockFail naming the block and the reason. Characterless blocks (pure
inserts, empty plates, Medium Rare voice-only) render as plate-only —
that is their content, not a fallback.

Mouth models, detected from the rig's own parts (nothing invented):
  swap — a closed/half/open part triple (beak/beak_half/beak_open,
         mouth/mouth_half/mouth_open): the active shape replaces the
         closed shape at its z slot.
  pair — an upper/lower pair (beak_upper/beak_lower, ...): the lower
         part rotates about its pivot; the sign is derived from the
         rig's own geometry (the sign that moves the part's centroid
         down). half = 3.5 deg, open = 7 deg.
A speaking rig with neither model fails loud.

Channels NOT carried from the v3 renderer: the 8 Hz synthetic flap
envelope (banned — FLAP-TRACK only), eval_track2's velocity/squash
anticipation layer, the disk puppet cache, and every still path.
Automatic idle (breathing bob / head sway, the production doctrine's
idle mechanism) applies ONLY to depicted characters with no authored
track in the block; tracked characters ride their keys alone, so a
tracked character's feet never leave the ground the keys put them on.
Blink is not driven in this path (no eye-state track exists).

Split-pass span conformance follows the desk ruling recorded in
frag_swap.py (basis tracks span both passes; block 164 conformed at
half speed).

Run with the vector toolchain python (needs PIL + cairosvg):
  vector-proof/tools/venv/bin/python render_ep01_vec.py --only 55
  vector-proof/tools/venv/bin/python render_ep01_vec.py --verify
Outputs: vec-out/block-NNNN.mp4 + vec-out/block-NNNN.log.json
"""
import hashlib
import json
import math
import random
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ANIM = HERE.parent
STUDIO_RIGS = ANIM / "studio" / "rigs"
VLIB = ANIM / "vector-library"
BG_DIR = ANIM / "studio" / "backgrounds"
LAYER_CACHE = HERE / "vec-layer-cache"
OUT_DIR = HERE / "vec-out"

SCRIPT = HERE / "ep01-keyframe-script-POSED3.json"
FLAP = HERE / "FLAP-TRACK.json"
CHAIN_DATA = HERE / "vec_chain_data.json"

W, H, FPS = 1280, 720, 30
PW, PH = 2560, 1440                    # plate canvas (2x, house math)
SS = 2                                 # puppet supersample (master x2)

CAMERA_CLOSED = {"push_in", "push_in_deep", "pan_left", "pan_right",
                 "hold"}

# studio rig name -> vector-library character (palette / rig-parts)
RIG_TO_LIB = {"zero": "zero", "brine": "brine", "erv": "erv",
              "jackson": "jackson", "paka": "paka",
              "ronrico": "ron-rico", "dig": "dig", "cat": "country",
              "mona": "mona", "town": "town", "ika": "ika",
              "yni": "keone", "yni-green": "yni-green",
              "yni-red": "yni-red", "yni-yellow": "yni-yellow"}

SPEAKER_TO_RIG = {
    "ZERO": "zero", "DIG": "dig", "PAKA": "paka", "MONA PUKA": "mona",
    "IKA FINGER": "ika", "RON RICO": "ronrico", "BRINE": "brine",
    "COUNTRY": "cat", "KEONE": "yni", "KU": "yni-green",
    "KIMO": "yni-red", "KAINOA": "yni-yellow", "TOWN": "town",
    "CHARLEY": "charley", "QUICKSILVER": "quicksilver", "O.P.": "op",
}
VOICE_ONLY = {"MEDIUM RARE", "RADIO FREE ROOSTER DJ"}

# pose-track character -> rig, for entries that name a specific
# performer. The four YNI Guyz were authored under the one shared rig
# 'yni'; each Guy now performs on his OWN package — distinct bodies
# are canon (Keone blue, Ku tall with a light line face, Kimo shorter
# and fatter, Kai aka Kainoa). Keone's own studio rig is the one
# named 'yni' (his lib is keone), so he stays on it. Entries that
# name no individual (ENSEMBLE) are not routed here: they carry no
# rig and fail loud in resolve_block, as before — a Guy's identity
# is never guessed.
POSE_CHAR_TO_RIG = {"KEONE": "yni", "KU": "yni-green",
                    "KIMO": "yni-red", "KAINOA": "yni-yellow"}

# contract part -> rig part (anatomical alias, as the engine defines)
ALIAS = {
    "torso": "torso", "head": "head", "tail": "tail",
    "arm.l.upper": "upperarm_L", "arm.l.fore": "forearm_L",
    "arm.l.tip": "hand_L",
    "arm.r.upper": "upperarm_R", "arm.r.fore": "forearm_R",
    "arm.r.tip": "hand_R",
    "leg.l.thigh": "thigh_L", "leg.l.shin": "shin_L",
    "leg.l.foot": "foot_L",
    "leg.r.thigh": "thigh_R", "leg.r.shin": "shin_R",
    "leg.r.foot": "foot_R",
}

# split-pass span conformance (desk ruling, from frag_swap.py)
SPAN_FIRST = {155: 1.0, 160: 1.0, 166: 1.0, 164: 0.5}
SPAN_SECOND = {156: (155, 5.0, 1.0), 161: (160, 7.0, 1.0),
               167: (166, 9.0, 1.0), 165: (164, 9.0, 0.5)}

CFG = json.loads(SCRIPT.read_text())
VOCAB = CFG["pose_vocabulary"]
BLOCKS = CFG["blocks"]
FLAP_TRACK = json.loads(FLAP.read_text())
CHAIN = json.loads(CHAIN_DATA.read_text())
PLACEMENTS = {int(k): [tuple(x) for x in v]
              for k, v in CHAIN["placements"].items()}
BLOCK_PLATES = {int(k): v for k, v in CHAIN["block_plates"].items()}
GOLD = tuple(int(CFG["font_color"][i:i + 2], 16) for i in (2, 4, 6))
NAVY = tuple(int(CFG["outline_color"][i:i + 2], 16) for i in (2, 4, 6))
FONT_PATH = CFG["font"]


class BlockFail(Exception):
    """A block that cannot perform in the vector chain. Loud, named,
    and final for that block — never a fallback."""


# ---------------------------------------------------------------- poses

def pose_flat(name):
    if name not in VOCAB:
        raise BlockFail(f"unknown pose {name!r} (not in the script's "
                        f"pose vocabulary)")
    out = {}
    for part, attrs in VOCAB[name].get("parts", {}).items():
        out[part] = {"rot": attrs.get("rot", 0.0),
                     "dx": attrs.get("dx", 0.0),
                     "dy": attrs.get("dy", 0.0)}
    return out


def _ease(kind, x):
    if kind == "ease-in":
        return x * x
    if kind == "ease-out":
        return 1 - (1 - x) ** 2
    if kind == "ease-in-out":
        return x * x * (3 - 2 * x)
    return x  # linear


def _blend(pa, pb, f):
    out = {}
    for part in set(pa) | set(pb):
        va = pa.get(part, {"rot": 0.0, "dx": 0.0, "dy": 0.0})
        vb = pb.get(part, {"rot": 0.0, "dx": 0.0, "dy": 0.0})
        out[part] = {k: va[k] + (vb[k] - va[k]) * f
                     for k in ("rot", "dx", "dy")}
    return out


def eval_track(keys, t):
    """Interpolated vocabulary values at time t + the active pose name.
    The arriving key's easing governs its segment; 'hold'/'cut' arrive
    as a step at the key time. A pose whose vocabulary entry carries
    'oscillate' blends toward its alt pose on a triangle wave."""
    if t <= keys[0]["t"]:
        values, active = pose_flat(keys[0]["pose"]), keys[0]["pose"]
    else:
        values, active = None, keys[-1]["pose"]
        for a, b in zip(keys, keys[1:]):
            if a["t"] <= t < b["t"]:
                if b["easing"] in ("hold", "cut"):
                    values, active = pose_flat(a["pose"]), b["pose"]
                else:
                    x = (t - a["t"]) / (b["t"] - a["t"])
                    values = _blend(pose_flat(a["pose"]),
                                    pose_flat(b["pose"]),
                                    _ease(b["easing"], x))
                    active = b["pose"]
                break
        if values is None:
            values = pose_flat(keys[-1]["pose"])
    osc = VOCAB.get(active, {}).get("oscillate")
    if osc:
        period = osc["period"]
        ph = (t % period) / period
        tri = 2 * ph if ph < 0.5 else 2 - 2 * ph
        values = _blend(values, pose_flat(osc["alt_pose"]), tri)
    return values, active


# ---------------------------------------------------------------- rigs

_rigs = {}


def load_rig(rig_name):
    """Studio rig geometry + vector-library part layers (rasterized
    from the rig-parts SVGs at SS x master, cached on disk)."""
    if rig_name in _rigs:
        return _rigs[rig_name]
    if rig_name not in RIG_TO_LIB:
        raise BlockFail(
            f"rig {rig_name!r} has no vector-library package "
            f"(no palette-locked rig-parts exist for it)")
    lib = RIG_TO_LIB[rig_name]
    rig_dir = STUDIO_RIGS / rig_name
    rig_files = sorted(rig_dir.glob("*.rig.v2.json"))
    if not rig_files:
        raise BlockFail(f"no studio rig package for {rig_name!r}")
    rig = json.loads(rig_files[0].read_text())
    parts = rig["parts"]
    svg_dir = VLIB / lib / "rig-parts"
    missing = [p for p in parts
               if not (svg_dir / f"{p}.svg").exists()]
    if missing:
        raise BlockFail(
            f"rig {rig_name!r}: vector rig-parts missing for "
            f"{missing} (vector-library/{lib}/rig-parts/)")
    mw, mh = rig["master_canvas"]
    layers = {}
    cache_dir = LAYER_CACHE / lib
    cache_dir.mkdir(parents=True, exist_ok=True)
    for part, pdata in parts.items():
        svg = svg_dir / f"{part}.svg"
        stamp = hashlib.md5(
            f"{svg.stat().st_mtime_ns}:{SS}".encode()).hexdigest()[:10]
        cached = cache_dir / f"{part}@{SS}-{stamp}.png"
        bx0, by0, bx1, by1 = pdata["bbox_master"]
        if cached.exists():
            lay = Image.new("RGBA", (mw * SS, mh * SS), (0, 0, 0, 0))
            lay.alpha_composite(Image.open(cached), (0, 0))
            layers[part] = lay
            continue
        import cairosvg
        png = cairosvg.svg2png(
            url=str(svg),
            output_width=(bx1 - bx0) * SS, output_height=(by1 - by0) * SS)
        from io import BytesIO
        lay = Image.new("RGBA", (mw * SS, mh * SS), (0, 0, 0, 0))
        lay.alpha_composite(Image.open(BytesIO(png)),
                            (bx0 * SS, by0 * SS))
        lay.save(cached)
        layers[part] = lay
    zorder = list(rig["layer_manifest"]["rest_z_order_back_to_front"])
    # rest-pose alpha bbox (master coords), from the neutral composite
    neutral = render_pose(rig, parts, layers, zorder, {}, "closed")
    bb = neutral.split()[3].getbbox()
    bbox = tuple(v / SS for v in bb)
    R = {"rig": rig, "parts": parts, "layers": layers,
         "zorder": zorder, "bbox": bbox, "lib": lib,
         "mouth": mouth_model(parts), "pair_sign": None}
    if R["mouth"] and R["mouth"][0] == "pair":
        R["pair_sign"] = _pair_sign(R)
    _rigs[rig_name] = R
    return R


def mouth_model(parts):
    for base in ("beak", "mouth"):
        if base in parts and f"{base}_half" in parts \
                and f"{base}_open" in parts:
            return ("swap", base)
    for up, lo in (("beak_upper", "beak_lower"),
                   ("mouth_upper", "mouth_lower")):
        if up in parts and lo in parts:
            return ("pair", up, lo)
    return None


def _chain(parts, name):
    out, cur = [], name
    while cur != "root":
        out.append(cur)
        cur = parts[cur]["parent"]
    return out


def render_pose(rig, parts, layers, zorder, pil_pose, mouth_state,
                mouth=None, root_dx=0.0, root_dy=0.0):
    """Skeletal composite at SS x master canvas. pil_pose maps rig
    part -> PIL degrees (CCW+). The mouth channel: 'swap' rigs get
    their closed mouth part replaced by the active shape at the same
    z slot; 'pair' rigs are rotated by the caller through pil_pose.
    root dx/dy (master px) translate the finished puppet."""
    mw, mh = rig["master_canvas"]
    order = list(zorder)
    if mouth and mouth[0] == "swap":
        base = mouth[1]
        variant = {"closed": base, "half": f"{base}_half",
                   "open": f"{base}_open"}[mouth_state]
        order = [variant if p == base else p for p in order]
    canvas = Image.new("RGBA", (mw * SS, mh * SS), (0, 0, 0, 0))
    chains = {n: _chain(parts, n) for n in parts}
    for name in order:
        lay = layers[name]
        for anc in chains[name]:
            ang = pil_pose.get(anc, 0.0)
            if ang:
                lay = lay.rotate(
                    ang, resample=Image.BILINEAR,
                    center=tuple(v * SS
                                 for v in parts[anc]["pivot_master"]))
        canvas.alpha_composite(lay)
    if root_dx or root_dy:
        moved = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        moved.alpha_composite(
            canvas, (round(root_dx * SS), round(root_dy * SS)))
        canvas = moved
    return canvas


def _pair_sign(R):
    """Direction the lower mouth part rotates to OPEN: the sign whose
    rotation moves the part's alpha centroid DOWN (geometry-derived
    from the rig itself, per rig, once)."""
    parts, layers = R["parts"], R["layers"]
    lo = R["mouth"][2]
    lay = layers[lo]
    base = lay.split()[3].getbbox()
    cents = {}
    for sign in (1, -1):
        rot = lay.rotate(sign * 7.0, resample=Image.BILINEAR,
                         center=tuple(v * SS
                                      for v in parts[lo]["pivot_master"]))
        bb = rot.split()[3].getbbox()
        cents[sign] = (bb[1] + bb[3]) / 2 if bb else 0
    return 1 if cents[1] > cents[-1] else -1


# ---------------------------------------------------------------- idle

def _frac(seed):
    return int(hashlib.md5(seed.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


class Idle:
    """Automatic idle for an UNTRACKED depicted character: breathing
    bob on the root + slow head sway (production doctrine's idle
    mechanism, amplitudes as the house has them). Tracked characters
    never idle — their keys are the whole performance."""

    def __init__(self, char):
        self.bob_T = 3.0 + 0.9 * _frac(f"{char}|bobT")
        self.bob_ph = 2 * math.pi * _frac(f"{char}|bobP")
        self.bob_amp = 1.6 + 0.8 * _frac(f"{char}|bobA")
        self.tilt_T = 5.0 + 2.0 * _frac(f"{char}|tiltT")
        self.tilt_ph = 2 * math.pi * _frac(f"{char}|tiltP")
        self.tilt_amp = 1.4 + 0.6 * _frac(f"{char}|tiltA")

    def at(self, t):
        tq = math.floor(t * 10) / 10
        bob = self.bob_amp * math.sin(2 * math.pi * tq / self.bob_T
                                      + self.bob_ph)
        tilt = self.tilt_amp * math.sin(2 * math.pi * tq / self.tilt_T
                                        + self.tilt_ph)
        return bob, tilt


_idles = {}


def get_idle(char):
    if char not in _idles:
        _idles[char] = Idle(char)
    return _idles[char]


# ------------------------------------------------------------- flap gate

def flap_windows(idx):
    """Relative speech windows for block idx from FLAP-TRACK.json —
    the ONLY mouth authority in this renderer. Returns None if the
    dub track carries no entry for the block."""
    e = FLAP_TRACK.get(str(idx + 1))
    if e is None:
        return None
    bs = e["block_start"]
    return [(a - bs, b - bs) for a, b in e["windows"]]


def mouth_state_at(windows, t, edge=0.07):
    """open inside a tracked window; half within `edge` seconds of a
    window edge; closed in dead air."""
    for a, b in windows:
        if a <= t <= b:
            return "open"
    for a, b in windows:
        if a - edge <= t < a or b < t <= b + edge:
            return "half"
    return "closed"


# ------------------------------------------------------------- puppets

_puppet_cache = {}


def render_puppet(rig_name, values, mouth_state, bob=0.0,
                  head_extra=0.0):
    """One puppet frame on its SS x master canvas. values are
    vocabulary-space (screen-CW degrees); the rig renderer takes PIL
    degrees (CCW+) — negated here, per the engine convention."""
    R = load_rig(rig_name)
    parts = R["parts"]
    pil_pose, root_dx, root_dy = {}, 0.0, 0.0
    missing = []
    for part, attrs in values.items():
        if part == "root":
            root_dx, root_dy = attrs["dx"], attrs["dy"]
            continue
        rp = ALIAS.get(part)
        if rp is None or rp not in parts:
            if attrs["rot"]:
                missing.append(part)
            continue
        if attrs["rot"]:
            pil_pose[rp] = -round(attrs["rot"] * 4) / 4
    if "head" in parts and head_extra:
        pil_pose["head"] = pil_pose.get("head", 0.0) \
            - round(head_extra * 4) / 4
    mouth = R["mouth"]
    if mouth and mouth[0] == "pair":
        ang = {"closed": 0.0, "half": 3.5, "open": 7.0}[mouth_state]
        if ang:
            lo = mouth[2]
            pil_pose[lo] = pil_pose.get(lo, 0.0) + R["pair_sign"] * ang
    root_dy += bob
    key = (rig_name, tuple(sorted(pil_pose.items())), mouth_state,
           round(root_dx, 1), round(root_dy, 1))
    if key in _puppet_cache:
        return _puppet_cache[key], missing
    img = render_pose(R["rig"], parts, R["layers"], R["zorder"],
                      pil_pose, mouth_state, mouth,
                      root_dx=root_dx, root_dy=root_dy)
    _puppet_cache[key] = img
    return img, missing


def placed_puppet(R, img, placement):
    """Scale + position a puppet canvas onto the plate canvas.
    placement = (cx, top, height) as fractions of the finished frame,
    of the rig's REST bbox (the authored placement table)."""
    x0, y0, x1, y1 = R["bbox"]
    cx, ty, hh = placement
    k = (hh * PH) / (y1 - y0)
    resized = img.resize((round(img.width * k / SS),
                          round(img.height * k / SS)), Image.BILINEAR)
    px = round(cx * PW - (x0 + x1) / 2 * k)
    py = round(ty * PH - y0 * k)
    return resized, px, py


# ------------------------------------------------------------- speakers

def speaker_info(block):
    """(rig_name or None, offscreen, voice_only) for the block's
    speaker string, exactly as authored."""
    raw = (block.get("speaker") or "").strip()
    if not raw:
        return None, False, False
    offscreen = "(O.S.)" in raw
    name = raw.replace("(V.O.)", "").replace("(O.S.)", "").strip()
    name = name.rstrip(",").strip()
    if name in VOICE_ONLY or "MEDIUM RARE" in name:
        return None, offscreen, True
    rig = SPEAKER_TO_RIG.get(name)
    return rig, offscreen, False


# ---------------------------------------------------------- block resolve

def basis_block(idx):
    """The first-pass block a split beat's second pass rides, or
    None. POSED3 marks split beats split_pass '1/2' / '2/2' on
    consecutive blocks of the same beat."""
    block = BLOCKS[idx]
    if block.get("split_pass") == "2/2" and idx > 0:
        prev = BLOCKS[idx - 1]
        if prev.get("split_pass") == "1/2" \
                and prev.get("beat") == block.get("beat"):
            return idx - 1
    return None


def track_entries(idx):
    """Pose-track entries for block idx, with split-pass span
    conformance applied. Returns (entries, te) where te maps block
    time -> track time. The desk-ruled span blocks (155-167) keep
    their recorded conformance; every other '2/2' continuation pass
    rides its basis block's tracks at basis-duration offset (the
    script's own note: 'poses ride the first pass of the beat')."""
    block = BLOCKS[idx]
    if idx in SPAN_SECOND:
        src, t_off, t_scale = SPAN_SECOND[idx]
        entries = BLOCKS[src].get("pose_track") or []
        return entries, (lambda t, o=t_off, s=t_scale: (o + t) * s)
    if idx in SPAN_FIRST:
        s = SPAN_FIRST[idx]
        return block.get("pose_track") or [], \
            (lambda t, s=s: t * s)
    basis = basis_block(idx)
    if basis is not None:
        off = BLOCKS[basis]["duration"]
        return BLOCKS[basis].get("pose_track") or [], \
            (lambda t, o=off: t + o)
    return block.get("pose_track") or [], (lambda t: t)


def resolve_block(idx):
    """Everything the renderer needs for block idx — or BlockFail.
    This is the FIX 2 gate: every path that cannot perform raises."""
    block = BLOCKS[idx]
    basis = basis_block(idx)
    if block.get("vehicle_track") or (
            basis is not None and BLOCKS[basis].get("vehicle_track")):
        raise BlockFail(
            "vehicle-track block — performed by the vehicle "
            "sequencer, not the vector puppet chain (no still "
            "substitute taken)")
    entries, _te = track_entries(idx)
    for e in entries:
        if not e.get("rig"):
            raise BlockFail(
                f"pose-track entry for {e.get('character')!r} names "
                f"no rig (group/ensemble entry) — the cast is not "
                f"individually rigged in this chain")
    move = (block.get("camera") or {}).get("move")
    camera_note = None
    if move is None:
        move, camera_note = "hold", "no camera authored — hold"
    if move not in CAMERA_CLOSED:
        raise BlockFail(
            f"camera move {move!r} is outside the renderer's closed "
            f"set {sorted(CAMERA_CLOSED)} — the beats' generic values "
            f"were mapped in the script; nothing is re-mapped here")
    # plate
    plate_name = BLOCK_PLATES.get(idx)
    if plate_name is None and block.get("still"):
        st = Path(block["still"])
        if st.parent == BG_DIR and st.exists():
            plate_name = st.name
    if plate_name is None:
        raise BlockFail(
            "no empty plate is mapped for this block's location "
            "(studio/backgrounds) — a character still is not a plate")
    plate_path = BG_DIR / plate_name
    if not plate_path.exists():
        raise BlockFail(f"plate file missing: {plate_name}")
    # depicted characters
    depicted = {}
    for e in entries:
        rig_name = POSE_CHAR_TO_RIG.get(
            (e.get("character") or "").upper(), e["rig"])
        info = depicted.setdefault(rig_name, {"track": e["keys"],
                                              "via": "track"})
        info.setdefault("authored_rig", e["rig"])
    sp_rig, offscreen, voice_only = speaker_info(block)
    dialogue = (block.get("dialogue") or "").strip()
    if sp_rig and not offscreen and not voice_only:
        if sp_rig not in depicted:
            raise BlockFail(
                f"speaker {block.get('speaker')!r} has dialogue but "
                f"no pose track in this block — staging not authored, "
                f"and none is invented here")
    if not depicted:
        if sp_rig and not offscreen and not voice_only and dialogue:
            raise BlockFail("unreachable speaker state")
        # Characterless is a CONTENT claim, and the script makes it
        # explicitly in pose_fallback. Anything else is not assumed:
        # an insert's content is a prop/picture, not the location
        # plate, and rendering the plate alone would silently drop
        # the subject of the shot.
        fb = (block.get("pose_fallback") or "").lower()
        if "performance is the vehicle track" in fb:
            raise BlockFail(
                "vehicle-track block — performed by the vehicle "
                "sequencer, not the vector puppet chain (no still "
                "substitute taken)")
        if "insert" in fb or "prop plate" in fb \
                or "plate/prop" in fb:
            raise BlockFail(
                "insert block — its content is a prop/picture "
                "insert, not the empty location plate; no prop "
                "path exists in the vector chain yet")
        if "establishing plate" in fb or "— plate:" in fb \
                or ("voice-only" in fb and "plate" in fb) \
                or "over the hut wide plate" in fb:
            return {"block": block, "plate": plate_path, "move": move,
                    "camera_note": camera_note, "characters": {},
                    "speaker_rig": None, "windows": None,
                    "characterless": True}
        raise BlockFail(
            "no pose track and the script does not establish the "
            "block as characterless plate content — not assumed")
    # per-character chain checks (placement may be authored on the
    # basis block of a split beat)
    placements = {p[0]: p[1:] for p in PLACEMENTS.get(idx, [])}
    if basis is not None:
        for p in PLACEMENTS.get(basis, []):
            placements.setdefault(p[0], p[1:])
    windows = None
    chars = {}
    for rig_name, info in depicted.items():
        R = load_rig(rig_name)  # raises BlockFail with the reason
        placement = placements.get(rig_name)
        if placement is None:
            # A placement authored under the entry's original rig
            # string was authored for this same performer (the Guyz
            # were placed as 'yni' before each had his own rig). It
            # is claimed only when no entry performs on that rig
            # itself, so it can never be taken twice.
            auth = info.get("authored_rig")
            if auth and auth != rig_name and auth not in depicted:
                placement = placements.get(auth)
        if placement is None:
            raise BlockFail(
                f"no authored placement for rig {rig_name!r} in "
                f"block {idx} — placement is not invented")
        info = dict(info)
        info["placement"] = placement
        info["R"] = R
        chars[rig_name] = info
    if sp_rig and sp_rig in chars and dialogue:
        R = chars[sp_rig]["R"]
        if not R["mouth"]:
            raise BlockFail(
                f"speaker rig {sp_rig!r} has no mouth shapes "
                f"(no closed/half/open triple, no upper/lower pair) "
                f"— it cannot speak in this chain")
        windows = flap_windows(idx)
        if windows is None:
            raise BlockFail(
                "FLAP-TRACK.json carries no speech windows for this "
                "block — the mouth has no authority to move")
    return {"block": block, "plate": plate_path, "move": move,
            "camera_note": camera_note, "characters": chars,
            "speaker_rig": sp_rig if sp_rig in chars else None,
            "windows": windows, "characterless": False}


# ---------------------------------------------------------------- camera

def camera_window(move, on, frames):
    """The house zoompan math (as render_ep01's filter defines it),
    plate pixels. Closed set only — resolve_block has already
    rejected anything else."""
    last = max(frames - 1, 1)
    if move == "push_in":
        z = 1 + 0.15 * on / last
    elif move == "push_in_deep":
        z = 1.05 + 0.25 * on / last
    elif move in ("pan_left", "pan_right"):
        z = 1.15
    elif move == "hold":
        z = 1.05
    else:  # pragma: no cover — resolve_block gates this
        raise BlockFail(f"camera move {move!r} outside the closed set")
    w, h = PW / z, PH / z
    if move == "pan_left":
        x = (PW - w) * (1 - on / last)
    elif move == "pan_right":
        x = (PW - w) * (on / last)
    else:
        x = PW / 2 - w / 2
    y = PH / 2 - h / 2
    return (x, y, x + w, y + h)


def guard_window(win, union, margin=24):
    """CAMERA FRAMING RULE: adjust the WINDOW (never the puppet,
    never the timing) so the subjects' union sits inside it with
    headroom. Returns (window, adjusted?) — or raises BlockFail if
    the subjects cannot fit the plate at all."""
    if union is None:
        return win, False
    x0, y0, x1, y1 = win
    w, h = x1 - x0, y1 - y0
    ux0, uy0, ux1, uy1 = union
    adjusted = False
    # zoom out (about the window centre) until the union fits
    while (ux1 - ux0) + 2 * margin > w or (uy1 - uy0) + 2 * margin > h:
        if w >= PW and h >= PH:
            raise BlockFail(
                "subjects' performed union exceeds the whole plate "
                "— the block cannot be framed without cropping")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w = min(PW, w * 1.05 + 8)
        h = min(PH, h * 1.05 + 8)
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        adjusted = True
    # shift to contain, then clamp to the plate
    dx = dy = 0.0
    if ux0 - margin < x0:
        dx = ux0 - margin - x0
    elif ux1 + margin > x1:
        dx = ux1 + margin - x1
    if uy0 - margin < y0:
        dy = uy0 - margin - y0
    elif uy1 + margin > y1:
        dy = uy1 + margin - y1
    if dx or dy:
        adjusted = True
    x0 = min(max(x0 + dx, 0), PW - w)
    y0 = min(max(y0 + dy, 0), PH - h)
    return (x0, y0, x0 + w, y0 + h), adjusted


# --------------------------------------------------------------- caption

_fonts = {}


def _font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_PATH, size)
    return _fonts[size]


def draw_caption(draw, block):
    """Dialogue as a Luckiest Guy OVERLAY on the finished frame —
    text is never part of a render base."""
    dialogue = (block.get("dialogue") or "").strip()
    if not dialogue:
        return
    size = 38
    max_chars = max(12, int(1180 / (size * 0.58)))
    lines = []
    speaker = (block.get("speaker") or "").strip()
    if speaker:
        lines.append((speaker, 30))
    for ln in textwrap.wrap(dialogue, max_chars):
        lines.append((ln, size))
    placed, cursor = [], H - 26
    for text, sz in reversed(lines):
        cursor -= int(sz * 1.28)
        placed.append((text, sz, cursor))
    for text, sz, y in reversed(placed):
        f = _font(sz)
        tw = draw.textlength(text, font=f)
        draw.text(((W - tw) / 2, y), text, font=f, fill=GOLD,
                  stroke_width=4, stroke_fill=NAVY)


# ------------------------------------------------------------ block render

def cover_plate(path):
    im = Image.open(path).convert("RGB")
    s = max(PW / im.width, PH / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)),
                   Image.LANCZOS)
    x, y = (im.width - PW) // 2, (im.height - PH) // 2
    return im.crop((x, y, x + PW, y + PH))


def _frame_puppets(plan, t, te):
    """{rig: (resized_img, px, py, placed_bbox)} at block time t."""
    out = {}
    for rig_name, info in plan["characters"].items():
        R = info["R"]
        if info.get("track"):
            values, _active = eval_track(info["track"], te(t))
            bob = tilt = 0.0
        else:
            values = pose_flat("neutral")
            bob, tilt = get_idle(rig_name).at(t)
        state = "closed"
        if plan["speaker_rig"] == rig_name and plan["windows"]:
            state = mouth_state_at(plan["windows"], t)
        img, _missing = render_puppet(rig_name, values, state,
                                      bob=bob, head_extra=tilt)
        resized, px, py = placed_puppet(R, img, info["placement"])
        bb = resized.split()[3].getbbox()
        placed = None
        if bb:
            placed = (px + bb[0], py + bb[1], px + bb[2], py + bb[3])
        out[rig_name] = (resized, px, py, placed, state)
    return out


def render_block(idx, out_mp4=None, frames_at=None, frames_dir=None):
    plan = resolve_block(idx)
    block = plan["block"]
    _entries, te = track_entries(idx)
    frames = round(block["duration"] * FPS)
    plate = cover_plate(plan["plate"])
    # ---- camera guard pre-pass (subjects' real bounds per frame)
    windows, guard_adj, max_shift = [], 0, 0.0
    for on in range(frames):
        t = on / FPS
        win = camera_window(plan["move"], on, frames)
        union = None
        if plan["characters"]:
            fps_ = _frame_puppets(plan, t, te)
            boxes = [v[3] for v in fps_.values() if v[3]]
            if boxes:
                union = (min(b[0] for b in boxes),
                         min(b[1] for b in boxes),
                         max(b[2] for b in boxes),
                         max(b[3] for b in boxes))
        gwin, adj = guard_window(win, union)
        if adj:
            guard_adj += 1
            max_shift = max(max_shift, abs(gwin[0] - win[0]),
                            abs(gwin[1] - win[1]))
        windows.append(gwin)
    # ---- render loop
    proc = None
    if out_mp4:
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             str(out_mp4)], stdin=subprocess.PIPE)
    mouth_counts = {"open": 0, "half": 0, "closed": 0}
    saved = {}
    for on in range(frames):
        t = on / FPS
        frame = plate.copy()
        fps_ = _frame_puppets(plan, t, te)
        for rig_name, (resized, px, py, _bb, state) in fps_.items():
            frame.paste(resized, (round(px), round(py)), resized)
            if plan["speaker_rig"] == rig_name:
                mouth_counts[state] += 1
        win = windows[on]
        out = frame.crop(tuple(round(v) for v in win)).resize(
            (W, H), Image.BILINEAR)
        draw_caption(ImageDraw.Draw(out), block)
        if frames_at and frames_dir:
            for want in frames_at:
                if abs(t - want) < 0.5 / FPS:
                    p = Path(frames_dir) / \
                        f"block-{idx:04d}-t{want:.2f}.png"
                    out.save(p)
                    saved[want] = str(p)
        if proc:
            proc.stdin.write(out.tobytes())
    if proc:
        proc.stdin.close()
        proc.wait()
    log = {"block": idx, "beat": block.get("beat"),
           "path": "plate-only (characterless content)"
                   if plan["characterless"] else "vector performance",
           "plate": plan["plate"].name, "camera": plan["move"],
           "camera_note": plan["camera_note"],
           "characters": {
               r: {"via": i["via"], "lib": i["R"]["lib"],
                   "mouth": i["R"]["mouth"],
                   "placement": i["placement"]}
               for r, i in plan["characters"].items()},
           "speaker_rig": plan["speaker_rig"],
           "flap_windows_relative": plan["windows"],
           "mouth_frame_counts": mouth_counts,
           "guard": {"adjusted_frames": guard_adj,
                     "max_shift_px": round(max_shift, 1)},
           "frames": frames, "duration": block["duration"],
           "frames_saved": saved}
    return log


# ---------------------------------------------------------------- verify

def verify_all():
    rows, counts = [], {"perform": 0, "plate-only": 0, "vehicle": 0,
                        "fail": 0}
    for idx in range(len(BLOCKS)):
        try:
            plan = resolve_block(idx)
            kind = "plate-only" if plan["characterless"] else "perform"
            counts[kind] += 1
            rows.append({"block": idx, "beat": BLOCKS[idx].get("beat"),
                         "result": kind.upper(),
                         "characters": sorted(plan["characters"]),
                         "plate": plan["plate"].name,
                         "camera": plan["move"]})
        except BlockFail as e:
            reason = str(e)
            kind = "vehicle" if reason.startswith("vehicle-track") \
                else "fail"
            counts[kind] += 1
            rows.append({"block": idx, "beat": BLOCKS[idx].get("beat"),
                         "result": kind.upper(), "reason": reason})
        except Exception as e:  # unexpected — still reported, never hidden
            reason = f"{type(e).__name__}: {e}"
            kind = "fail"
            counts[kind] += 1
            rows.append({"block": idx, "beat": BLOCKS[idx].get("beat"),
                         "result": kind.upper(), "reason": reason})
    return counts, rows


def main(argv):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--verify" in argv:
        counts, rows = verify_all()
        rep = OUT_DIR / "verify-report.json"
        rep.write_text(json.dumps({"counts": counts, "blocks": rows},
                                  indent=1))
        print(json.dumps(counts))
        print(f"report: {rep}")
        return 0
    only = None
    for a in argv:
        if a.startswith("--only"):
            only = int(a.split("=")[1] if "=" in a else
                       argv[argv.index(a) + 1])
    if only is None:
        print("usage: render_ep01_vec.py --only N | --verify")
        return 2
    frames_at, frames_dir = None, None
    for a in argv:
        if a.startswith("--frames-at"):
            frames_at = [float(x) for x in
                         a.split("=", 1)[1].split(",")]
        if a.startswith("--frames-dir"):
            frames_dir = a.split("=", 1)[1]
    if frames_dir:
        Path(frames_dir).mkdir(parents=True, exist_ok=True)
    out_mp4 = OUT_DIR / f"block-{only:04d}.mp4"
    try:
        log = render_block(only, out_mp4=out_mp4,
                           frames_at=frames_at,
                           frames_dir=frames_dir)
    except BlockFail as e:
        log = {"block": only, "beat": BLOCKS[only].get("beat"),
               "path": "FAIL", "reason": str(e)}
        (OUT_DIR / f"block-{only:04d}.log.json").write_text(
            json.dumps(log, indent=1))
        print(f"BLOCK {only} FAIL — {e}", file=sys.stderr)
        return 3
    (OUT_DIR / f"block-{only:04d}.log.json").write_text(
        json.dumps(log, indent=1, default=str))
    print(json.dumps(log, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
