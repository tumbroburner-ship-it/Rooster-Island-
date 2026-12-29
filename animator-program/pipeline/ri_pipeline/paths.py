"""Project paths. Everything the pipeline needs lives under animator-program/.

Default studio layout (relative, clone-and-go):

    animator-program/studio/rigs/
    animator-program/studio/props/
    animator-program/studio/backgrounds/
    animator-program/studio/poses/
    animator-program/studio/cast.yaml
    animator-program/studio/locations.yaml
    animator-program/studio/productions/<name>/
"""

from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent.parent
ANIMATOR_DIR = PIPELINE_DIR.parent
GODOT_RIGS = ANIMATOR_DIR / "godot-rigs"
STUDIO_DIR = ANIMATOR_DIR / "studio"
RIGS_DIR = STUDIO_DIR / "rigs"
PROPS_DIR = STUDIO_DIR / "props"
BACKGROUNDS_DIR = STUDIO_DIR / "backgrounds"
POSES_DIR = STUDIO_DIR / "poses"
CAST_PATH = STUDIO_DIR / "cast.yaml"
LOCATIONS_PATH = STUDIO_DIR / "locations.yaml"
PRODUCTIONS_DIR = STUDIO_DIR / "productions"
CAMERA_KIT = GODOT_RIGS / "camera-kit.json"
BIBLE_DIR = STUDIO_DIR / "bible"
FORMATIONS_PATH = STUDIO_DIR / "formations.yaml"
CAMERA_MOVES_PATH = STUDIO_DIR / "camera-moves.yaml"
VARIANTS_PATH = STUDIO_DIR / "color-variants.yaml"
AUDIT_GATE = STUDIO_DIR / "audit" / "gpu-layout.yaml"
SPLIT_LAYOUTS_PATH = STUDIO_DIR / "split-layouts.yaml"

# Back-compat alias used by the library seeder.
LIBRARY_DIR = POSES_DIR


def production_dir(name: str) -> Path:
    return PRODUCTIONS_DIR / name


def find_screenplay(production: Path) -> Path | None:
    for candidate in (
        production / "screenplay.fountain",
        production / "screenplay.fountain.txt",
    ):
        if candidate.exists():
            return candidate
    found = sorted(production.glob("*.fountain"))
    return found[0] if found else None
