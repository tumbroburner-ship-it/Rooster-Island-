"""Idle motion, hit timing, and chase helpers.

These rules add motion. They do not invent story, cast, or blocking.
Frame counts for hits assume the shot fps; the craft book states them at 24 fps.
"""

from __future__ import annotations

import math

IDLE_ACTIONS = {"", "rest", "idle", "none"}
IDLE_KINDS = ("breathe", "shift", "react")

# YNI and the shared cutout rigs use a 720 master canvas.
RIG_CANVAS = 720.0
HEAD_TOP = 90.0
FEET_BOTTOM = 690.0


def idle_kind(index: int) -> str:
    return IDLE_KINDS[index % len(IDLE_KINDS)]


def idle_keys(duration: float, index: int, fps: float = 12.0) -> list[dict]:
    """Varied, offset idle: breathing, weight shift, or a small reaction."""
    kind = idle_kind(index)
    phase = index * 0.37
    step = max(1.0 / float(fps), 0.08)
    keys = []
    t = 0.0
    while t <= duration + 1e-6:
        u = t + phase
        if kind == "breathe":
            pose = {
                "torso": round(1.6 * math.sin(u * 2.1), 3),
                "head": round(1.2 * math.sin(u * 2.1 + 0.4), 3),
                "__dy": round(2.2 * math.sin(u * 2.1), 3),
            }
        elif kind == "shift":
            pose = {
                "torso": round(2.4 * math.sin(u * 1.3), 3),
                "__dx": round(5.0 * math.sin(u * 1.3), 3),
                "thigh_L": round(2.0 * math.sin(u * 1.3), 3),
                "thigh_R": round(-2.0 * math.sin(u * 1.3), 3),
            }
        else:
            pose = {
                "head": round(3.0 * math.sin(u * 1.7 + 0.8), 3),
                "upperarm_R": round(4.0 * math.sin(u * 1.7), 3),
                "tail": round(5.0 * math.sin(u * 1.5), 3),
            }
        keys.append({"t": round(t, 4), "pose": pose, "ease": "smooth", "idle": kind})
        t += step
    if keys[-1]["t"] < duration:
        keys.append({"t": round(duration, 4), "pose": dict(keys[-1]["pose"]), "ease": "hold", "idle": kind})
    return keys


def hit_keys(fps: float = 24.0, heavy: bool = False) -> list[dict]:
    """Wind-up, 1-2 frame strike, impact hold, slower overshooting recovery."""
    frame = 1.0 / float(fps)
    wind = (7 if heavy else 3) * frame
    strike = 2 * frame
    hold = (4 if heavy else 3) * frame
    recover = (10 if heavy else 7) * frame
    t_strike = wind
    t_hold = wind + strike
    t_recover = t_hold + hold
    t_end = t_recover + recover
    return [
        {"t": 0.0, "pose": {}, "ease": "smooth", "phase": "ready"},
        {"t": round(wind, 4), "pose": {"upperarm_R": 38, "forearm_R": 24, "torso": -8, "head": -4}, "ease": "smooth", "phase": "wind-up"},
        {"t": round(t_strike, 4), "pose": {"upperarm_R": -62, "forearm_R": -8, "torso": 10, "head": 6}, "ease": "linear", "phase": "strike"},
        {"t": round(t_hold, 4), "pose": {"upperarm_R": -62, "forearm_R": -8, "torso": 10, "head": 6}, "ease": "hold", "phase": "impact"},
        {"t": round(t_hold + frame, 4), "pose": {"upperarm_R": -58, "forearm_R": -6, "torso": 8}, "ease": "hold", "phase": "impact"},
        {"t": round(t_recover + recover * 0.55, 4), "pose": {"upperarm_R": 8, "forearm_R": 6, "torso": -3, "head": -2}, "ease": "smooth", "phase": "recovery"},
        {"t": round(t_end, 4), "pose": {"upperarm_R": 0, "torso": 0, "head": 0}, "ease": "smooth", "phase": "settle"},
    ]


def reaction_keys(fps: float = 24.0, contact_t: float = 0.0) -> list[dict]:
    """Head snaps first, torso follows, feet last."""
    frame = 1.0 / float(fps)
    return [
        {"t": round(contact_t, 4), "pose": {}, "ease": "linear", "phase": "contact"},
        {"t": round(contact_t + frame, 4), "pose": {"head": 16}, "ease": "linear", "phase": "head"},
        {"t": round(contact_t + 2 * frame, 4), "pose": {"head": 18, "torso": 10}, "ease": "linear", "phase": "torso"},
        {"t": round(contact_t + 4 * frame, 4), "pose": {"head": 14, "torso": 12, "thigh_L": 8, "thigh_R": -6, "__dx": 10}, "ease": "smooth", "phase": "feet"},
        {"t": round(contact_t + 10 * frame, 4), "pose": {"head": 4, "torso": 3, "__dx": 6}, "ease": "smooth", "phase": "settle"},
    ]


def wheel_degrees(distance_px: float, radius_px: float) -> float:
    """Wheel rotation that matches ground travel. One turn per circumference."""
    if radius_px <= 0:
        raise ValueError("wheel radius must be positive")
    circumference = 2.0 * math.pi * radius_px
    return (float(distance_px) / circumference) * 360.0


def character_box(placement: dict, canvas: float = RIG_CANVAS) -> tuple[float, float, float, float]:
    scale = float(placement.get("scale") or 1.0)
    off = placement.get("offset") or [0, 0]
    left = float(off[0])
    top = float(off[1]) + HEAD_TOP * scale
    right = left + canvas * scale
    bottom = float(off[1]) + FEET_BOTTOM * scale
    if placement.get("mirror"):
        # Mirrored stage is shifted by canvas*scale in Godot; box stays the same span.
        pass
    return (left, top, right, bottom)
