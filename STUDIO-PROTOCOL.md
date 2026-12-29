# STUDIO PROTOCOL — any agent assisting the Rooster Island studio

*For Muse, Grok, Claude, and any other agent. The repo is public: no credentials, pod IDs, tokens, or private details in any file or signal.*

**Invocation: `STUDIO`**

Anyone should be able to open the repo and go. Everything the studio needs sits in its folders: rigs, props, backgrounds, poses, the cast file, and each production's screenplay, beats, and audio. Do not depend on scratch folders, chat history, or one agent's machine.

## Commands

| Command | Meaning |
|---|---|
| `STUDIO` | Read this protocol, the board, and the folders named on the job. Report status. Do not start work. |
| `STUDIO STATUS` | Report the board: what is STARTED, DONE, BLOCKED, and next. No status change without a signal. |
| `STUDIO TAKE S-##` | Take one job. When the brief and the required files are in hand and work starts, reply `STARTED S-##`. |
| `STUDIO HAND OFF S-##` | Finish and hand the result to the next stage. Reply with the DONE line below. |
| `STUDIO BLOCKED S-##` | Stop and say the one thing needed. |

Signals, same shape as the Grok protocol:

- `STARTED S-##` — brief and required files are in hand, and work has started.
- `DONE S-##` — path in the repo (and a Drive link if one was made), duration and resolution when the output is picture or sound, and one line naming anything changed or not done. No DONE line means not done.
- `BLOCKED S-##` — one line: what is needed.
- `APPROVED S-##` — filing signal only. It does not hold the next job.
- `REDO S-##` — one fix. Do it next, after the job in hand, before new jobs.

One job at a time. When DONE is sent, take the next job and send its STARTED. Do not wait for APPROVED. If a job runs long, send BLOCKED early with the one thing needed.

Existing clip jobs keep their G-## IDs and the Grok protocol. Studio jobs use S-##.

## Where things live

Repo: `https://github.com/tumbroburner-ship-it/Rooster-Island-`

| Path | Holds |
|---|---|
| `animator-program/studio/` | The studio. Start here. |
| `animator-program/studio/rigs/` | Rigged FLA-type files: `<name>.rig.v2.json` next to `<name>-parts-v2/` and the PSD |
| `animator-program/studio/props/` | Props |
| `animator-program/studio/backgrounds/` | Background plates |
| `animator-program/studio/poses/` | Authored pose library, one YAML per rig |
| `animator-program/studio/cast.yaml` | Who is in the show, aliases, shared rigs, and which rig belongs to each. Medium Rare is voice only. |
| `animator-program/studio/locations.yaml` | Known locations. Unknown ones are reported, not invented. |
| `animator-program/studio/productions/<name>/` | One production: `screenplay.fountain`, `beats/`, `audio/`, optional boards, `render/`, and its notes |
| `animator-program/studio/BOARD.md` | Shared job board |
| `animator-program/godot-rigs/` | Godot rig animator |
| `animator-program/pipeline/` | Fountain → beats → keyframes → animatic |
| `animator-program/setup.sh` | Check that this clone can run: tools installed and studio files present |
| `voice-cloner/`, `music-regen/`, `still-maker/` | Voice, music, and stills |

If a needed file is not in these folders, it is missing. Say BLOCKED. Do not recreate art from memory.

Clone check:

```bash
cd animator-program
./setup.sh
```

## Pipeline and handoffs

1. **Screenplay.** Ryan writes it, in Fountain, as `animator-program/studio/productions/<name>/screenplay.fountain`. Optional Fountain notes (`[[shot: …]]`, `[[action: …]]`, `[[location: …]]`, `[[duration: …]]`) are direction, not new story.
2. **Beats.** From `animator-program/`, `python3 pipeline/ri.py beats <name>` drafts a beat sheet per scene into `productions/<name>/beats/`. Ryan edits it. Re-running beats keeps his edits. An agent may format and flag gaps. It may not add story.
3. **Storyboards.** Ryan's boards, stored in the same production folder. Optional until he asks.
4. **Keyframes.** `python3 pipeline/ri.py compile <name>` turns beats into Godot shot JSON only from the authored pose library in `poses/`, with rigs from `rigs/`, props from `props/`, and backgrounds from `backgrounds/`. Cast names resolve through `cast.yaml`. A missing pose, character, location, or prop is flagged, not invented. Rendering refuses until those gaps are resolved, unless `--draft` is set.
5. **Animatic.** `python3 pipeline/ri.py render <name>` (or `run <name>` for beats + compile + render) has Godot render the keyframes. Output goes in `productions/<name>/render/`. Dialogue may appear as an optional subtitle track and optional audio files per line. There is no lip sync in this first pipeline.
6. **Sound.** Voice lines, music, and effects are separate tracks in the production's `audio/`. Lip-sync timing, if used later, comes from the recorded line and authored mouth shapes.
7. **Edit, QC, delivery.** Assemble picture and tracks. Passes go to approved. Rejects go to quarantine with the reason. Delivery is a filed file, not a chat attachment alone.

Each handoff is a DONE line plus the files in the production folder. The next agent reads those files, not a summary.

## Rules

- Creative substance is Ryan's: story, lyrics, canon, boards, and rulings. Work only from his approved material and direction. Never invent story, canon, or character designs. Drafted poses and generated motion are candidates until Ryan approves them.
- Medium Rare is never depicted. Show the booth, the vinyl, or the radio, never the DJ.
- GPU work needs Ryan's approval before the pod starts. GPU integration of rigged layouts also needs the audit gate: compositing and layer order checked first. Do not run it on unaudited code.
- Save everything in the project folders. Never use `/tmp` or another scratch folder for inputs, intermediates, or outputs.
- License filter: MIT, Apache, BSD, or otherwise commercially clean. Non-commercial weights stay out of the production path. GPL tools may be run as separate applications, not copied into studio code.
- No secrets in the public repo.
- Do not overwrite another agent's work. Add a new version beside it, and name the version in the DONE line.
- Do not edit a folder another agent has marked STARTED.
- A missing anchor, pose, or ruling is BLOCKED, not a guess.

## Job board

`animator-program/studio/BOARD.md`

| ID | Job | Stage | Owner | Status | Output | Note |
|---|---|---|---|---|---|---|

Status is one of: QUEUED, STARTED, DONE, BLOCKED, REDO, APPROVED, STALE. Change it only from a signal. If an agent goes quiet mid-job, mark STALE. Do not assume it finished.

## Paste-in block

```
STUDIO
You are assisting the Rooster Island studio. Repo: https://github.com/tumbroburner-ship-it/Rooster-Island-
Read STUDIO-PROTOCOL.md at the repo root, then animator-program/studio/BOARD.md.
Anyone should be able to open the repo and go: rigs, props, backgrounds, poses, cast.yaml, and productions/<name>/ (screenplay, beats, audio) are the source of truth.
Commands: STUDIO STATUS, STUDIO TAKE S-##, STUDIO HAND OFF S-##, STUDIO BLOCKED S-##.
Reply STARTED S-## when the brief and files are in hand. Reply DONE S-## with the repo path, duration and resolution if relevant, and one line on anything changed or not done. Reply BLOCKED S-## with the one thing needed.
One job at a time. After DONE, take the next job. Do not wait for APPROVED. REDO is one fix, done next.
Ryan owns story and art. Work only from his approved material and direction; never invent story, canon, or character designs. Medium Rare is never depicted.
GPU work needs Ryan's approval, and GPU integration of rigged layouts also needs the audit gate. Save everything in the project, never /tmp.
Use commercially clean licenses. Put no secrets in the public repo. Do not overwrite another agent's work.
```
