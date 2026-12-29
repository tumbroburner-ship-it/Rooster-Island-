"""Load formations, color variants, and the prop catalog."""

from __future__ import annotations

from pathlib import Path

from .paths import PROPS_DIR, STUDIO_DIR
from .yamlio import load_yaml

FORMATIONS_PATH = STUDIO_DIR / "formations.yaml"
VARIANTS_PATH = STUDIO_DIR / "color-variants.yaml"
PROPS_CATALOG = PROPS_DIR / "catalog.yaml"
SPLIT_LAYOUTS_PATH = STUDIO_DIR / "split-layouts.yaml"


def load_formations(path: Path = FORMATIONS_PATH) -> dict:
    data = load_yaml(path) if path.exists() else {}
    return data.get("formations") or {}


def load_variants(path: Path = VARIANTS_PATH) -> dict:
    data = load_yaml(path) if path.exists() else {}
    return data.get("variants") or {}


def load_prop_catalog(path: Path = PROPS_CATALOG) -> dict:
    data = load_yaml(path) if path.exists() else {}
    return data.get("props") or {}


def formation_slots(name: str, formations: dict | None = None) -> dict:
    formations = formations if formations is not None else load_formations()
    if name not in formations:
        raise SystemExit(
            f"unknown formation '{name}'. Known: {', '.join(sorted(formations)) or '(none)'}"
        )
    return formations[name]
