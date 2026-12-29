"""Cast map: screenplay names to rigs. Medium Rare is voice only."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .paths import CAST_PATH
from .yamlio import load_yaml


def normalize_name(name: str) -> str:
    s = name.upper().replace("-", " ").replace("_", " ")
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@dataclass
class CastEntry:
    key: str
    display: str
    rig: Optional[str]
    aliases: list
    voice_only: bool = False
    no_rig: bool = False
    shared: bool = False
    notes: str = ""


class CastMap:
    def __init__(self, entries: list[CastEntry]):
        self.entries = entries
        self._by_alias = {}
        for e in entries:
            names = [e.display, e.key] + list(e.aliases)
            for n in names:
                self._by_alias[normalize_name(n)] = e

    def lookup(self, name: str) -> Optional[CastEntry]:
        return self._by_alias.get(normalize_name(name))

    def aliases_longest_first(self) -> list[tuple[str, CastEntry]]:
        pairs = []
        for alias, entry in self._by_alias.items():
            pairs.append((alias, entry))
        pairs.sort(key=lambda p: len(p[0]), reverse=True)
        return pairs

    def find_in_text(self, text: str) -> list[CastEntry]:
        """Return cast entries whose names appear as whole words in text."""
        hay = normalize_name(text)
        found = []
        seen = set()
        for alias, entry in self.aliases_longest_first():
            if entry.key in seen:
                continue
            if re.search(r"(?:^| )" + re.escape(alias) + r"(?: |$)", hay):
                found.append(entry)
                seen.add(entry.key)
        return found


def load_cast(path: Path = CAST_PATH) -> CastMap:
    data = load_yaml(path) if path.exists() else {}
    entries = []
    for key, raw in (data.get("characters") or {}).items():
        raw = raw or {}
        entries.append(
            CastEntry(
                key=key,
                display=raw.get("display", key),
                rig=raw.get("rig"),
                aliases=list(raw.get("aliases") or []),
                voice_only=bool(raw.get("voice_only", False)),
                no_rig=bool(raw.get("no_rig", False)),
                shared=bool(raw.get("shared", False)),
                notes=raw.get("notes", "") or "",
            )
        )
    return CastMap(entries)


def load_cast_for(production: Path | None = None) -> CastMap:
    """Studio cast, plus an optional production-local cast.yaml overlay."""
    base = load_cast()
    if production is None:
        return base
    local = production / "cast.yaml"
    if not local.exists():
        return base
    extra = load_cast(local)
    return CastMap(base.entries + extra.entries)
