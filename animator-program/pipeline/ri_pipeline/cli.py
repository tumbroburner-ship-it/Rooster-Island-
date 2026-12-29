"""Writer-facing commands: check, beats, compile, render, run."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .beats import collect_unresolved, generate_all, load_beat_sheets, write_beats
from .check import run_check
from .compile import compile_production
from .fountain import parse_fountain
from .paths import PRODUCTIONS_DIR, find_screenplay, production_dir
from .render import render_production


def resolve_production(token: str) -> Path:
    p = Path(token)
    if p.exists():
        if p.is_file():
            return p.parent
        return p
    cand = production_dir(token)
    if cand.exists():
        return cand
    raise SystemExit(
        f"Cannot find production '{token}'. "
        f"Use a folder under {PRODUCTIONS_DIR} or a path to the screenplay."
    )


def cmd_beats(production: Path) -> int:
    screenplay_path = find_screenplay(production)
    if screenplay_path is None:
        raise SystemExit(f"No Fountain screenplay in {production}")
    text = screenplay_path.read_text(encoding="utf-8")
    play = parse_fountain(text, source_name=screenplay_path.name)
    if not play.scenes:
        raise SystemExit("No scenes found in the screenplay.")
    sheets, issues = generate_all(play)
    messages = write_beats(production, sheets, merge=True)
    print(f"Wrote {len(sheets)} beat sheet(s) to {production / 'beats'}")
    for m in messages:
        print("  edit kept:", m)
    if issues:
        print("Unresolved:")
        for i in issues:
            print(" ", i)
        return 1
    print("No unresolved characters, actions, or locations.")
    return 0


def cmd_compile(production: Path, draft: bool) -> int:
    written, issues = compile_production(production, draft=draft)
    blocking = [i for i in issues if i.kind in {"character", "action", "location", "voice_only", "framing"}]
    if blocking:
        print("Unresolved:")
        for i in blocking:
            print(" ", i)
        if not draft:
            print("Rendering refused until these are resolved. Use --draft to skip them.")
            return 1
        print("Draft mode: skipped unresolved items.")
    print(f"Compiled {len(written)} shot(s) to {production / 'render' / 'shots'}")
    return 0 if written else 1


def cmd_render(production: Path, placeholder: bool, subtitles: bool, draft: bool) -> int:
    sheets = load_beat_sheets(production)
    issues = collect_unresolved(sheets)
    blocking = [i for i in issues if i.kind in {"character", "action", "location", "voice_only", "framing"}]
    if blocking and not draft:
        print("Unresolved:")
        for i in blocking:
            print(" ", i)
        print("Rendering refused until these are resolved. Use --draft to skip them.")
        return 1
    final = render_production(production, placeholder=placeholder, subtitles=subtitles, draft=draft)
    print(f"Wrote {final}")
    srt = production / "render" / "animatic.srt"
    if srt.exists():
        print(f"Subtitles: {srt}")
    return 0


def cmd_run(production: Path, placeholder: bool, subtitles: bool, draft: bool) -> int:
    rc = cmd_beats(production)
    if rc != 0 and not draft:
        print("Beats reported unresolved items. Fix the beat sheets or re-run with --draft.")
        return rc
    rc = cmd_compile(production, draft=draft)
    if rc != 0:
        return rc
    return cmd_render(production, placeholder=placeholder, subtitles=subtitles, draft=draft)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Rooster Island screenplay → beats → keyframes → animatic",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="report installed tools and studio files")

    p_beats = sub.add_parser("beats", help="write or update beat sheets from the screenplay")
    p_beats.add_argument("production")

    p_comp = sub.add_parser("compile", help="compile beat sheets to Godot shot JSON")
    p_comp.add_argument("production")
    p_comp.add_argument("--draft", action="store_true")

    p_ren = sub.add_parser("render", help="render shots and assemble the animatic")
    p_ren.add_argument("production")
    p_ren.add_argument("--placeholder", action="store_true", default=True)
    p_ren.add_argument("--no-placeholder", action="store_true")
    p_ren.add_argument("--subtitles", action="store_true", default=True)
    p_ren.add_argument("--no-subtitles", action="store_true")
    p_ren.add_argument("--draft", action="store_true")

    p_run = sub.add_parser("run", help="beats + compile + render")
    p_run.add_argument("production")
    p_run.add_argument("--placeholder", action="store_true", default=True)
    p_run.add_argument("--no-placeholder", action="store_true")
    p_run.add_argument("--subtitles", action="store_true", default=True)
    p_run.add_argument("--no-subtitles", action="store_true")
    p_run.add_argument("--draft", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "check":
        return run_check()

    production = resolve_production(args.production)
    if args.cmd == "beats":
        return cmd_beats(production)
    if args.cmd == "compile":
        return cmd_compile(production, draft=args.draft)
    placeholder = not getattr(args, "no_placeholder", False)
    subtitles = not getattr(args, "no_subtitles", False)
    if args.cmd == "render":
        return cmd_render(production, placeholder, subtitles, args.draft)
    if args.cmd == "run":
        return cmd_run(production, placeholder, subtitles, args.draft)
    return 1


if __name__ == "__main__":
    sys.exit(main())
