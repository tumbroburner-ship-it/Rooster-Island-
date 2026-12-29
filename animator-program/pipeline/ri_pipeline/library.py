"""Authored pose/action library, one YAML file per rig."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .paths import POSES_DIR
from .yamlio import load_yaml


class ActionLibrary:
    def __init__(self, library_dir: Path = POSES_DIR):
        self.library_dir = library_dir
        self._rigs = {}

    def rig(self, rig_name: str) -> dict:
        if rig_name not in self._rigs:
            path = self.library_dir / f"{rig_name}.yaml"
            if not path.exists():
                self._rigs[rig_name] = {"rig": rig_name, "actions": {}, "layer_states": {}}
            else:
                self._rigs[rig_name] = load_yaml(path)
        return self._rigs[rig_name]

    def action(self, rig_name: str, action_name: str) -> Optional[dict]:
        actions = self.rig(rig_name).get("actions") or {}
        if action_name in actions:
            return actions[action_name]
        # case-insensitive
        lower = {k.lower(): k for k in actions}
        key = lower.get(action_name.lower())
        return actions[key] if key else None

    def action_names(self, rig_name: str) -> list[str]:
        return sorted((self.rig(rig_name).get("actions") or {}).keys())

    def layer_states(self, rig_name: str) -> dict:
        return dict(self.rig(rig_name).get("layer_states") or {})
