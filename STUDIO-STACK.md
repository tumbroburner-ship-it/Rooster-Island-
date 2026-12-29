# The Rooster Island Studio Stack

*Our own open-source production suite — built in the open, in this repo, because we're doing open-source work anyway. Mapped 2026-12-28 (HST).*

Ryan's framing: *"We have a voice cloner, we just need the music regeneration program in our GitHub then we would be stylin', maybe a solid still maker to make your life easier."* Four tools, one per stage of making the show, each replacing a rented dependency with something we own. The standard across all of it (Ryan, 2026-12-28): **first class in everything.**

| # | Tool | Job | Status | Lives at |
|---|---|---|---|---|
| 1 | **Voice Cloner** | Clone a consented voice from a short reference recording; speak script lines as wav files on their own track (Chatterbox, MIT) | ✅ **Prototype working** — smoke test passed 2026-12-27; Ryan's Medium Rare clone passed his ear; protocol of record in its folder | `voice-cloner/` |
| 2 | **Animator Program** | Library + camera kit + vehicle keyframe sequencer + expert slicer: reads a one-line direction and produces the sequence in 3-second increments | 🔨 **Building** — slicer v0 POC rendered Ryan's jungle-chase sentence end-to-end; v1 (real beat grid, full library index, QC locks in code) dispatched 2026-12-28, first deliverable a proper chase | `animator-program/` |
| 3 | **Music Regeneration** | Sing Ryan's lyrics, cover/restyle our own takes, hold the house sound in a LoRA trained on the show's masters — Suno's job, on our own rig | 📐 **Scoped** 2026-12-28 — engine of record **ACE-Step 1.5 (MIT)**; first project: house-style LoRA from the existing masters | `music-regen/` |
| 4 | **Solid Still Maker** | The Style Anchor Rule as software: stills generated from literal approved art as model inputs, QC gate (approved/ vs. quarantine/) built in | 📐 **Scoped** 2026-12-28 — ComfyUI + SDXL/IP-Adapter design, FLUX.1 schnell quality path, character LoRAs as the endgame; runs on a rented/home GPU | `still-maker/` |

## How the suite fits together

- **Still Maker** produces the anchored stills (cards, plates, scene stills) →
- **Animator Program** slices library clips and stills into sequences on the beat grid →
- **Music Regeneration** performs the songs and regenerates takes in the house style →
- **Voice Cloner** voices the characters and the DJ, each line on its own track →
- The edit assembles picture, song, and voice tracks — with the QC gate (approved/ only, rejects quarantined with reasons) applying at every hand-off.

## Studio protocol and tool research

- **[STUDIO-PROTOCOL.md](STUDIO-PROTOCOL.md)** — how any agent works the studio: commands, folder map, pipeline handoffs, and rules. Job board: `animator-program/studio/BOARD.md`. Clone check: `animator-program/setup.sh`.
- **[animator-program/STUDIO-TOOL-RESEARCH.md](animator-program/STUDIO-TOOL-RESEARCH.md)** — open-source tools that fill remaining studio gaps. Research only; those tools are not installed.

## Shared rules across the stack

- **Creative substance is Ryan's** — lyrics, story, canon, rulings. The tools do production; they don't invent.
- **Licenses are a hard filter.** Every component above is MIT/Apache or commercially clean at our scale; non-commercial models (MusicGen weights, YuE2 weights, FLUX dev self-hosted) are documented in the surveys and kept out of the production path.
- **Nothing trains on unapproved material.** LoRA datasets — voice, music, or character — come only from approved art and consented recordings.
- **First class in everything** — the cheap version is not the version we ship.

*Push status (2026-12-28): `voice-cloner/` and `animator-program/` exist in the production workspace; `music-regen/`, `still-maker/`, and this file were added 2026-12-28. All four folders plus this map are staged locally and ready to push to the repo root together.*
