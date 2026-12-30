"""Writer-facing commands: one command per stage, plus status."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .animate import run_animate
from .assemble import assemble_production
from .beats import collect_unresolved, generate_all, load_beat_sheets, write_beats
from .cast import load_cast_for
from .check import run_check
from .compile import compile_production
from .fountain import parse_fountain
from .library import ActionLibrary
from .locations import load_locations
from .paths import PRODUCTIONS_DIR, find_screenplay, production_dir
from .render import render_production
from .runpod import run_job
from .score import run_score
from .status import run_status
from .voice import run_voice
from .yamlio import load_yaml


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


def _locations_for(production: Path):
    locations = load_locations()
    local = production / "locations.yaml"
    if not local.exists():
        return locations
    from .locations import LocationMap
    from .paths import LOCATIONS_PATH
    base = load_yaml(LOCATIONS_PATH) if LOCATIONS_PATH.exists() else {}
    extra = load_yaml(local)
    merged = {"locations": {**(base.get("locations") or {}), **(extra.get("locations") or {})}}
    return LocationMap(merged)


def cmd_beats(production: Path) -> int:
    screenplay_path = find_screenplay(production)
    if screenplay_path is None:
        raise SystemExit(f"No Fountain screenplay in {production}")
    text = screenplay_path.read_text(encoding="utf-8")
    play = parse_fountain(text, source_name=screenplay_path.name)
    if not play.scenes:
        raise SystemExit("No scenes found in the screenplay.")
    sheets, issues = generate_all(
        play,
        cast=load_cast_for(production),
        locations=_locations_for(production),
        library=ActionLibrary(),
    )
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


def cmd_score(production: Path, attach: str | None, bpm: float | None,
              beats_per_bar: int, first_beat: float, generate: bool,
              sections_file: str | None = None) -> int:
    sections = None
    if sections_file:
        data = load_yaml(Path(sections_file))
        sections = data if isinstance(data, list) else list(data.get("sections") or [])
    result = run_score(
        production,
        attach=Path(attach) if attach else None,
        bpm=bpm,
        beats_per_bar=beats_per_bar,
        first_beat=first_beat,
        generate=generate,
        sections=sections,
    )
    grid = result["grid"]
    print(f"Track: {result['track']}")
    bpm_txt = grid.get("bpm") if grid.get("bpm") is not None else "varies"
    print(f"Grid: {grid['source']}  bpm={bpm_txt}  beats={len(grid['beats'])}  bars={len(grid['bars'])}")
    for sec in grid.get("sections") or []:
        print(f"  section {sec.get('id')}: {sec.get('start')}–{sec.get('end')}s  bpm={sec.get('bpm')}")
    for note in result["snapped"]:
        print(" ", note)
    return 0


def cmd_animate(production: Path, placeholder: bool, draft: bool) -> int:
    run_animate(production, placeholder=placeholder, draft=draft)
    return 0


def cmd_voice(production: Path, args) -> int:
    result = run_voice(
        production,
        placeholder=args.placeholder,
        replace=args.replace,
        take=Path(args.take) if args.take else None,
        clone=args.clone,
        ref=Path(args.ref) if args.ref else None,
        lipsync=args.lipsync,
        mix=not args.no_mix,
    )
    if result.get("replaced"):
        print(f"Replaced line {args.replace}: {result['replaced']}")
    if result.get("voice_stem"):
        print(f"Voice stem: {result['voice_stem']}")
    if result.get("mix"):
        print(f"Mix: {result['mix']}")
    return 0


def cmd_assemble(production: Path) -> int:
    final = assemble_production(production)
    print(f"Wrote {final}")
    return 0


def cmd_pipeline(production: Path, placeholder: bool, draft: bool, bpm: float | None) -> int:
    rc = cmd_beats(production)
    if rc != 0 and not draft:
        print("Beats reported unresolved items. Fix the beat sheets or re-run with --draft.")
        return rc
    attach = None
    score_dir = production / "score"
    if not (score_dir / "beat-grid.yaml").exists():
        for cand in (
            score_dir / "track.wav",
            production / "audio" / "score.wav",
            production / "audio" / "click.wav",
        ):
            if cand.exists():
                attach = str(cand)
                break
        cmd_score(production, attach, bpm, 4, 0.0, False)
    cmd_animate(production, placeholder=placeholder, draft=draft)
    run_voice(production, placeholder=True, mix=True)
    cmd_assemble(production)
    return 0


def cmd_runpod(production: Path, args) -> int:
    dry = not args.execute
    if args.dry_run:
        dry = True
    plan = run_job(
        production,
        args.job,
        dry_run=dry,
        approve=args.approve,
        backend_name=args.backend,
        max_minutes=args.max_minutes,
        max_usd=args.max_usd,
        usd_per_hour=args.usd_per_hour,
    )
    print(f"Runpod {plan.get('status')}: job={plan.get('job')} backend={plan.get('backend')}")
    print(f"  estimate ${plan.get('estimated_usd')}  cap ${plan.get('max_usd')}  max {plan.get('max_minutes')} min")
    if plan.get("note"):
        print(" ", plan["note"])
    if plan.get("reason"):
        print(" ", plan["reason"])
    return 0 if plan.get("status") in {"dry-run", "done", "interface_only"} else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Rooster Island studio pipeline: screenplay → beats → score → animate → voice → assemble",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="report installed tools and studio files")

    p_status = sub.add_parser("status", help="show where each production stands")
    p_status.add_argument("production", nargs="?", default=None)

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

    p_run = sub.add_parser("run", help="beats + compile + render (animatic path)")
    p_run.add_argument("production")
    p_run.add_argument("--placeholder", action="store_true", default=True)
    p_run.add_argument("--no-placeholder", action="store_true")
    p_run.add_argument("--subtitles", action="store_true", default=True)
    p_run.add_argument("--no-subtitles", action="store_true")
    p_run.add_argument("--draft", action="store_true")

    p_score = sub.add_parser("score", help="attach a track and derive a beat grid")
    p_score.add_argument("production")
    p_score.add_argument("--attach", help="music track to copy into the production")
    p_score.add_argument("--bpm", type=float, help="manual BPM fallback / lock")
    p_score.add_argument("--beats-per-bar", type=int, default=4)
    p_score.add_argument("--first-beat", type=float, default=0.0)
    p_score.add_argument("--generate", action="store_true", help="write the ACE-Step hook (interface only)")
    p_score.add_argument("--sections", help="YAML of section boundaries and per-section BPM")

    p_qc = sub.add_parser("qc", help="QC sequenced keyframes before a render")
    p_qc.add_argument("production")

    p_anim = sub.add_parser("animate", help="compile and render picture with camera, formations, variants")
    p_anim.add_argument("production")
    p_anim.add_argument("--placeholder", action="store_true", default=False)
    p_anim.add_argument("--no-placeholder", action="store_true")
    p_anim.add_argument("--draft", action="store_true")

    p_voice = sub.add_parser("voice", help="per-line takes, punch-in replace, mix over score")
    p_voice.add_argument("production")
    p_voice.add_argument("--placeholder", action="store_true", help="fill missing lines with SAMPLE tones")
    p_voice.add_argument("--replace", help="line id to punch in")
    p_voice.add_argument("--take", help="wav/mp3 for --replace")
    p_voice.add_argument("--clone", help="line id to send through the Chatterbox hook")
    p_voice.add_argument("--ref", help="reference wav for --clone")
    p_voice.add_argument("--lipsync", action="store_true", help="optional Rhubarb timing hook")
    p_voice.add_argument("--no-mix", action="store_true")

    p_asm = sub.add_parser("assemble", help="mux picture, score, and voice")
    p_asm.add_argument("production")

    p_pipe = sub.add_parser("pipeline", help="beats + score + animate + voice + assemble")
    p_pipe.add_argument("production")
    p_pipe.add_argument("--placeholder", action="store_true", default=True)
    p_pipe.add_argument("--draft", action="store_true")
    p_pipe.add_argument("--bpm", type=float, default=None)

    p_rp = sub.add_parser("runpod", help="package and optionally run a job; dry-run by default")
    p_rp.add_argument("production")
    p_rp.add_argument("--job", default="animate",
                      help="score, animate, voice, assemble, pipeline, wan")
    p_rp.add_argument("--dry-run", action="store_true", default=False)
    p_rp.add_argument("--execute", action="store_true", help="leave dry-run; still needs --approve")
    p_rp.add_argument("--approve", action="store_true", help="explicit approval for this run")
    p_rp.add_argument("--backend", default="mock", choices=["mock", "local", "runpod"])
    p_rp.add_argument("--max-minutes", type=float, default=30.0)
    p_rp.add_argument("--max-usd", type=float, default=1.0)
    p_rp.add_argument("--usd-per-hour", type=float, default=0.4)

    args = parser.parse_args(argv)
    if args.cmd == "check":
        return run_check()
    if args.cmd == "status":
        prod = resolve_production(args.production) if args.production else None
        return run_status(prod)

    production = resolve_production(args.production)
    if args.cmd == "beats":
        return cmd_beats(production)
    if args.cmd == "compile":
        return cmd_compile(production, draft=args.draft)
    if args.cmd in {"render", "run"}:
        placeholder = not getattr(args, "no_placeholder", False)
    else:
        placeholder = bool(getattr(args, "placeholder", False)) and not getattr(args, "no_placeholder", False)
    subtitles = not getattr(args, "no_subtitles", False)
    if args.cmd == "render":
        return cmd_render(production, placeholder, subtitles, args.draft)
    if args.cmd == "run":
        return cmd_run(production, placeholder, subtitles, args.draft)
    if args.cmd == "score":
        return cmd_score(
            production, args.attach, args.bpm, args.beats_per_bar, args.first_beat, args.generate,
            sections_file=args.sections,
        )
    if args.cmd == "qc":
        from .animate import compile_animate
        from .sequence_qc import run_qc
        compile_animate(production)
        report = run_qc(production)
        print(f"Sequence QC: {len(report['findings'])} finding(s)")
        print(report["report"])
        return 0
    if args.cmd == "animate":
        return cmd_animate(production, placeholder, args.draft)
    if args.cmd == "voice":
        return cmd_voice(production, args)
    if args.cmd == "assemble":
        return cmd_assemble(production)
    if args.cmd == "pipeline":
        return cmd_pipeline(production, placeholder=True, draft=args.draft, bpm=args.bpm)
    if args.cmd == "runpod":
        return cmd_runpod(production, args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
