#!/usr/bin/env python3
"""
Layer manifest — the contract reader (Claude audit fixes, 2026-12-28).

The layer_manifest in every rig JSON is the single source of truth
for stacking order. Compositors (render_rig_v2, rigbuild, the PSD
exporters, the layout builders) MUST take their order from here —
never re-derive it from numeric z fields or dict order (blocker B1).
Numeric z survives only as a redundant index OF the manifest order
(z == position in rest_z_order_back_to_front), kept so legacy
z-sorting code happens to agree; nothing may treat it as primary.

Manifest schema (v2):
  layer_manifest.rest_z_order_back_to_front : [part, ...]
  layer_manifest.pose_overrides : {pose_name: {
      "kind": "z_order_override",
      "z_order_back_to_front": [part | "prop:<name>", ...],
      "crossing": {"on_top_chain": "R"|"L", "detail": str} | None,
      ...}}
  layer_manifest.layout_stacks : {layout_name: {...}}  (Zero, T1-01)
Entries named "prop:<name>" are prop layers (not rig parts); they
occupy a declared slot in the stack and are composited as extras.
"""
import os

PROP_PREFIX = "prop:"


def is_prop(entry):
    return isinstance(entry, str) and entry.startswith(PROP_PREFIX)


def rest_order(rig):
    """The rig's rest stack, back -> front, from the manifest."""
    return list(rig["layer_manifest"]["rest_z_order_back_to_front"])


def pose_order(rig, pose_name):
    """The declared stack for a pose state, back -> front. Falls
    back to the rest stack for undeclared poses. Entries may include
    'prop:<name>' prop layers."""
    ov = rig["layer_manifest"].get("pose_overrides", {}).get(pose_name)
    if ov is None:
        return rest_order(rig)
    if isinstance(ov, str):
        raise ValueError(
            f"pose override {pose_name!r} is prose, not data — the "
            "manifest is a contract (audit B7); re-emit it structured")
    return list(ov["z_order_back_to_front"])


def part_order(rig, pose_name=None):
    """pose_order with prop entries removed (rig parts only)."""
    order = pose_order(rig, pose_name) if pose_name else rest_order(rig)
    return [e for e in order if not is_prop(e)]


def prop_slots(rig, pose_name):
    """[(prop_name, after_part)] for each prop in a pose stack: the
    prop composites immediately after `after_part` (or at the back
    when after_part is None)."""
    order = pose_order(rig, pose_name)
    out, prev = [], None
    for e in order:
        if is_prop(e):
            out.append((e[len(PROP_PREFIX):], prev))
        else:
            prev = e
    return out


def validate_rig(rig, check_files_in=None):
    """Raise ValueError on any contract violation. Returns a small
    report dict on success."""
    parts = rig["parts"]
    man = rig["layer_manifest"]
    rest = man["rest_z_order_back_to_front"]
    if set(rest) != set(parts):
        raise ValueError(f"rest order != parts set: "
                         f"{set(rest) ^ set(parts)}")
    if len(rest) != len(set(rest)):
        raise ValueError("rest order has duplicates")
    for name, p in parts.items():
        if p["z"] != rest.index(name):
            raise ValueError(f"{name}: z {p['z']} != manifest index "
                             f"{rest.index(name)} (z is an index OF "
                             "the manifest, nothing else)")
    for pose, ov in man.get("pose_overrides", {}).items():
        if isinstance(ov, str) or "z_order_back_to_front" not in ov:
            raise ValueError(f"pose override {pose!r} is not "
                             "structured data (audit B7)")
        entries = ov["z_order_back_to_front"]
        part_entries = [e for e in entries if not is_prop(e)]
        if set(part_entries) != set(parts):
            raise ValueError(f"pose {pose!r}: stack != parts set: "
                             f"{set(part_entries) ^ set(parts)}")
    if check_files_in:
        for name, p in parts.items():
            if not os.path.isfile(os.path.join(check_files_in,
                                               p["file"])):
                raise ValueError(f"{name}: part file missing: "
                                 f"{p['file']}")
    return {"parts": len(parts), "rest_order_ok": True,
            "pose_overrides": len(man.get("pose_overrides", {}))}
