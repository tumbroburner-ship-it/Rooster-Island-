# The Animator Program — Open-Source Survey

*Surveyed 2026-12-28 (HST). Purpose: find the strongest open-source building blocks for Ryan's animator program — library + camera kit + vehicle keyframe sequencer + expert slicer — and name honestly what doesn't exist yet and is ours to write.*

**Ryan's spec (design of record):** a LIBRARY of existing assets; a CAMERA KIT of authored "lenses and angles available" that the engine runs sprites/clips through (never freelancing camera); a KEYFRAME SEQUENCER that makes vehicle travel read at genuine high speed (vehicle traverses, world moves past); and an EXPERT SLICER that reads a one-line direction — subject + vehicle + terrain + recurring action on a beat interval + duration — and produces the sequence in 3-second increments.

---

## A. Programmatic video assembly / editing (the slicer's hands)

| Tool | License | Maturity | Fit for us |
|---|---|---|---|
| **FFmpeg** | LGPL-2.1+ (some optional components GPL) | The bedrock; decades old, everywhere | **The assembly engine.** Trim/scale/concat/setpts/xfade cover the whole slicer v0 and most of v1. In an independent 2026 benchmark it rendered a 30s test in 7.5s — fastest of everything tested. No timeline model of its own; we supply the block map. |
| **MoviePy** | MIT | v2.2.1 (May 2025), ~15k GitHub stars; v2 broke the v1 API | Python-native clip objects on top of FFmpeg; frames are numpy arrays, so any per-pixel effect is writable. Much slower than raw FFmpeg (~86s for the same 30s benchmark render). Use selectively, where frame-level work is needed — not as the main assembler. |
| **Editly** | MIT | ~5.6k stars; last npm release Dec 2022, release candidate Jan 2025; maintenance slow, native deps (`gl`, `canvas`) can fail to install | Its *idea* is exactly right for us: an edit declared as a JSON spec, rendered by FFmpeg. But the project itself is a risky dependency. **Borrow the pattern (declarative block-map JSON), not the package.** |
| **Remotion** | Source-available "Remotion License" — free for individuals/companies up to 3 people, paid Company License above that | Very active (v4.0.54x, Nov 2026), 60–72k stars, huge ecosystem | React components rendered to video; excellent for designed motion graphics and data-driven variants. **License is the catch** for a commercial show that grows, and it's a renderer, not a library slicer. Not recommended as the core. |
| **MLT / melt** | LGPL-2.1 | Mature (Shotcut's engine), fast (~10s in the same benchmark) | A real NLE engine under the hood; XML edit specs. Viable FFmpeg alternative if we ever outgrow concat-style assembly; no advantage for v0. |
| **Manim** | MIT | v0.22.1 (Oct 2026), ~42k stars | Math-explainer renderer, but architecturally interesting: scenes and timelines written as Python code, deterministic renders. A model for "direction as code," not a tool we'd ship footage through. |

**Verdict A:** Python + FFmpeg directly, with our own declarative block-map (JSON) as the intermediate format — the Editly pattern without the Editly dependency.

## B. 2D sprite / keyframe animation engines (the camera kit + sequencer layer)

| Tool | License | Maturity | Fit for us |
|---|---|---|---|
| **Godot** | MIT | 4.x, very active, huge community | **Strongest pick for phase 2.** `AnimatedSprite2D` for sprite cycles, `AnimationPlayer` timelines driving any property, `Skeleton2D` for cutout rigs — and it runs headless and can render a scene to frames/video. The camera kit maps naturally onto authored Godot scenes: one scene per lens/angle, sprites swapped in, camera never freelanced because the scene *is* the shot. |
| **OpenToonz** | Modified BSD | v1.8 (Jun 2026); studio-grade (ex-Ghibli tool) | Cutout IK, plastic-mesh deform, function-curve editor. Best as the human authoring/QC companion — where keyframes and camera-kit plates get made and checked — not as the automated engine. |
| **Synfig Studio** | GPL (v3 per 2026 license checks) | v1.5.5 (Mar 2026), steady | Vector bones + tweening, exports video and Lottie. Capable, but GPL and its rig/export model doesn't match a sprite-through-camera pipeline as cleanly as Godot. |
| **Rive** | Editor: proprietary (free tier watermarks exports). Runtimes: MIT | Very active | State-machine animation graphs are genuinely good design — but the *editor* isn't open, and our assets are raster cartoon sprites/clips, not Rive vector rigs. Not the core; its state-machine idea is worth stealing for the sequencer. |
| **PixiJS** | MIT | Mature, WebGL 2D renderer | Rendering only — no authoring, no timeline. A lightweight alternative engine core if Godot proves too heavy: we'd write the camera kit and sequencer ourselves on top of it. |
| **Phaser** | MIT | Mature game framework | Sprites, tweens, timelines in the browser. Same trade as PixiJS with more game machinery we don't need. |
| **Lottie / dotLottie + Glaxnimate** | Players MIT; Glaxnimate GPL-3.0 | Active | Vector-animation playback stack. Our library is raster clips and ink-line sprites; Lottie is a side channel (web badges, UI), not the film pipeline. |
| **Spine** (commercial benchmark) | Proprietary runtime license | Industry standard for 2D skeletal game animation | Named for completeness: it's what a paid sprite-rig pipeline looks like. Not open source; not needed while Godot covers rigs. |

**Verdict B:** Godot (MIT), headless, as the phase-2 engine: camera kit = authored scenes, sprites run through them, render out to FFmpeg. OpenToonz alongside as the human authoring desk.

## C. Beat / timeline grids (the "every 9th beat" layer)

| Tool | License | Maturity | Fit for us |
|---|---|---|---|
| **librosa** | ISC (permissive) | v0.11, actively maintained, ~8.5k stars | **The pick.** `librosa.beat.beat_track` gives tempo + beat frames from any audio — e.g. a Medium Rare break or a Suno master — so "every 9th beat" can land on the *actual music grid*, not just a metronome assumption. Python-native, same stack as the slicer. |
| **Beat This!** | MIT | 2024, state-of-the-art neural beat tracking | The upgrade path when librosa's classical DSP struggles with rubato or sparse tracks. MIT keeps it shippable. |
| **aubio** | GPL-3.0 | Mature, real-time C library | Technically excellent, **license is contagious** — keep out of anything we might ever close-source or ship. |
| **madmom** | BSD code, but model weights non-commercial; aging on new Pythons | Reference-grade historically | Skip: weight licensing + bit-rot. |
| **Essentia** | AGPL-3.0, pretrained models CC BY-NC-SA (non-commercial) | Comprehensive | Skip on licensing alone. |

**Verdict C:** librosa now, Beat This! later. v0 of the slicer runs on a declared BPM assumption (see below); wiring the real grid in is a small, well-understood step.

## D. Text-direction → shot sequence (the slicer's brain — does it already exist?)

| Project | License | What it actually does | Fit |
|---|---|---|---|
| **OpenMontage** | AGPL-3.0 | Agentic prompt-to-video production system (appeared Dec 2026): plain-language prompt → script, asset generation, edit, render via FFmpeg-wrapping tools | Closest *concept* in the wild — but it generates/aggregates new content. It has no notion of a locked canon library, an authored camera kit, or a beat-grid slicer. Brand new and unproven; AGPL. Study it, don't build on it. |
| **V-Frames** | MIT | Local-first AI video editor: natural-language control of a real timeline over your own footage, via MCP | Right instinct (works on *your* footage), but very early — single-digit stars, unfinished by its own README. Watch, don't depend. |
| **Write-A-Video** (Wang et al., ACM Trans. Graph. 2019) | Research prototype | Text segments → semantic shot retrieval from a video repository → assembly optimized against cinematographic rules | The academic proof that our architecture works: direction → retrieval → rule-based assembly. Not a maintained product; validates the design, provides no code we'd ship. |
| **LLM→FFmpeg agents** (e.g. ai-video-editor and many clones) | Various (mostly MIT) | Natural language → single-clip FFmpeg operations (trim, resize, caption, speed) | Editing *operations*, not shot *sequencing* on a beat grid. A commodity layer; our parser can be this simple and still be ahead of them, because ours speaks beats and blocks. |

**Verdict D:** Nobody ships what Ryan specified. The pieces exist separately — declarative edit specs (Editly pattern), shot retrieval (Write-A-Video), beat grids (librosa), agent planners (OpenMontage) — but a **canon-locked library slicer that parses a one-line beat direction and assembles 3-second increments from an authored camera kit** does not exist as open source. That is the part that is ours to write — which is fine: it's also the part that *is* the show's taste, and it isn't large. v0 (below) is ~200 lines.

---

## Recommended stack

1. **Slicer core: Python 3 + FFmpeg** (system LGPL build), driven by our own **block-map JSON** — the declarative spec is the product; renderers are replaceable.
2. **Beat grid: librosa** (ISC) to read real BPM/beat positions from masters; **Beat This!** (MIT) as the accuracy upgrade.
3. **Camera kit + vehicle sequencer (phase 2): Godot** (MIT), headless — authored lens/angle scenes, sprites run through them, rendered to frames → FFmpeg. **OpenToonz** (BSD) as the human authoring/QC desk.
4. **Library index: machine-readable catalog** — the BURIED-MATERIAL inventory and the props/character plates become a tagged index (subject / vehicle / terrain / action / camera / duration) the slicer retrieves from. Retrieval quality is index quality.
5. **Deliberately avoided:** Remotion (license ceiling), aubio + Essentia (GPL/AGPL + non-commercial weights), Editly and OpenMontage as dependencies (maintenance / AGPL) — patterns borrowed, code not taken.

## Honest gaps — what is ours to write

- **The direction parser.** Ryan's grammar (subject + vehicle + terrain + event + beat interval + duration) needs a real parser: today a regex demo, tomorrow a small grammar with the show's vocabulary. No open-source tool parses *this* language, because the vocabulary is Rooster Island's.
- **The camera-kit data model.** "Lenses and angles available" as data — named shots with framing, allowed subjects, and pairing rules — exists nowhere; it's an authored asset of the show, like the character cards.
- **The vehicle keyframe sequencer.** Speed re-timing, keyframe spacing that sells velocity, world-moves-past parallax: Godot gives us the stage, but the *sequencing rules* (the anti-treadmill lock as code) are ours.
- **Canon/QC integration.** Sidedness, counts, the front-spare lock, the 2% tolerance with named exceptions — the slicer must check its own block map against the locks before rendering. No library does this; it's the difference between a slicer and *the expert* slicer.
- **Library metadata.** Most clips on disk have no machine-readable tags yet. Indexing the library (the buried-material sweep, done by hand once) has to become a maintained catalog or retrieval stays guesswork.

## What slicer v0 proves — and what it doesn't

**Proves:** the full loop works end to end today, with tools already on this machine — a structured direction (or Ryan's own sentence) → beat math → library retrieval by terrain/action tags → assembly in exact 3-second increments → a clean-decoding 1280×720 file with a printed block map. The architecture in section D is real, not a slide.

**Doesn't prove (yet):** no new rendering (v0 only re-sequences existing library clips — the camera kit and sprite engine are phase 2); no speed re-timing (travel blocks play at source speed; the keyframe sequencer's velocity work is unwritten); the beat grid runs on a declared 60 BPM assumption, not librosa analysis of a master; travel material is thin (two jungle sources), so segments repeat — an indexing/coverage problem, not an architecture problem; audio is not mixed in v0.
