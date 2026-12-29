"""YAML helpers. Beat sheets are written so a writer can edit them by hand."""

from __future__ import annotations

from pathlib import Path

import yaml


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if data is not None else {}


def dump_yaml(path: Path, data, header: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(
        data,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=88,
    )
    with path.open("w", encoding="utf-8") as f:
        if header:
            for line in header.strip().splitlines():
                f.write(f"# {line}\n" if not line.startswith("#") else line + "\n")
            f.write("\n")
        f.write(text)
