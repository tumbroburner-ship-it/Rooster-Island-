"""Known locations. Unknown ones are reported, never invented."""

from __future__ import annotations

import re
from pathlib import Path

from .cast import normalize_name
from .paths import BACKGROUNDS_DIR, LOCATIONS_PATH
from .yamlio import load_yaml


def slug_heading(heading: str) -> str:
    s = heading.upper()
    s = re.sub(r"^(INT|EXT|EST|INT\.?/EXT|INT/EXT|I/E)\.?\s*", "", s)
    s = re.split(r"\s+-\s+", s)[0]
    s = s.lower().replace("_", " ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", "-", s.strip())


class LocationMap:
    def __init__(self, data: dict):
        self.locations = data.get("locations") or {}
        self._by_alias = {}
        for key, raw in self.locations.items():
            raw = raw or {}
            names = [key, raw.get("label", "")] + list(raw.get("aliases") or [])
            for n in names:
                if n:
                    self._by_alias[normalize_name(str(n))] = key
                    self._by_alias[normalize_name(slug_heading(str(n)))] = key

    def lookup(self, name: str) -> str | None:
        if not name:
            return None
        n = normalize_name(name)
        if n in self._by_alias:
            return self._by_alias[n]
        slug = slug_heading(name)
        if slug in self.locations:
            return slug
        return self._by_alias.get(normalize_name(slug))

    def info(self, key: str) -> dict:
        return dict(self.locations.get(key) or {})

    def foreground_path(self, key: str) -> Path | None:
        info = self.info(key)
        fg = info.get("foreground")
        if not fg:
            return None
        p = Path(fg)
        if not p.is_absolute():
            cand = BACKGROUNDS_DIR / fg
            if cand.exists():
                return cand
            if p.exists():
                return p
            return None
        return p if p.exists() else None

    def background_path(self, key: str) -> Path | None:
        info = self.info(key)
        bg = info.get("background")
        if bg:
            p = Path(bg)
            if not p.is_absolute():
                cand = BACKGROUNDS_DIR / bg
                if cand.exists():
                    return cand
                if p.exists():
                    return p
            elif p.exists():
                return p
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            cand = BACKGROUNDS_DIR / f"{key}{ext}"
            if cand.exists():
                return cand
        return None


def load_locations(path: Path = LOCATIONS_PATH) -> LocationMap:
    return LocationMap(load_yaml(path) if path.exists() else {})
