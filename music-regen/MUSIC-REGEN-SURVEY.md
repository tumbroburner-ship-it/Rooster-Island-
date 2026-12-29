# Music Regeneration — Open-Source Survey

*Surveyed 2026-12-28 (HST). Purpose: find what open source can actually do for the Rooster Island music pipeline today — honestly, including where it can't touch Suno yet — and pick the engine for our own music regeneration program.*

**What "regeneration" means for this show.** Ryan's song workflow is: get a music take first, then rewrite/fit his lyrics over the take. The songs are Ryan's verbatim words, performed in two house sounds — the YNI Guyz (Filipino male vocal group, Waikiki showband, tight four-part harmonies) and Toaster Alton & the Gold Stars (ska). So the program needs four things, in order of importance:

1. **Sing supplied lyrics** — full songs, Ryan's exact words, in a prompted style. (This is Suno's core job today.)
2. **Cover / restyle (audio-to-audio)** — take an existing take and re-perform it in the house style. This is "regeneration" in the literal sense: our material, re-sung by our own rig.
3. **Repaint / extend / edit** — fix a section of a take without regenerating the whole song.
4. **A house-style adapter** — a LoRA trained on the show's own masters, so "the YNI Guyz sound" is a weight we own, not a prompt we pray over.

Licensing is a hard filter, not a footnote: the show is commercial. Half this field is non-commercial under the hood, and the survey calls that out per model.

---

## The models

| Model | License | Sings lyrics? | Cover / restyle | Hardware | Verdict |
|---|---|---|---|---|---|
| **ACE-Step 1.5** (ACE Studio + StepFun, Jan 2026) | **MIT** (code + weights) | **Yes** — 50+ languages, 10 s–10 min, 48 kHz stereo | **Yes** — cover generation, repaint, stem extraction, vocal-to-accompaniment | 2B turbo runs <4 GB VRAM with offload; XL (4B) 12 GB w/ INT8+offload, ~20 GB comfortable; full song <2 s on A100, <10 s on RTX 3090 | **The engine. See recommendation.** |
| ACE-Step v1 3.5B (May 2025) | Apache 2.0 | Yes | Cover + repaint (subset of 1.5) | 12–16 GB comfortable, ~8 GB floor with CPU offload | Superseded by 1.5; same family |
| **DiffRhythm v1.2** (ASLP-lab, Mar–May 2025) | Apache 2.0 code + DiT weights — **but** its VAE decoder is fine-tuned from Stable Audio Open, so the Stability Community License rides along (commercial free under $1M/yr revenue + registration) | **Yes** — from LRC-timestamped lyrics, up to 4:45, very fast (~10 s for a full song on a high-end GPU) | Reference-audio style prompting; v1.2 adds editing/continuation | Base needs ≥8 GB VRAM | **Fast second engine** for drafts; mind the decoder license cap |
| DiffRhythm 2 (Oct 2025, with Xiaomi) | Code + weights Apache 2.0, **but** the required MuQ-MuLan style encoder is CC-BY-NC → **non-commercial as run** | Yes, better lyric alignment | Style-encoder based | Similar class | Skip for production until the encoder licensing clears |
| **YuE** (M-A-P / HKUST, Jan 2025) | **Apache 2.0** (code + weights; authors explicitly encourage monetizing outputs, credit "YuE by HKUST/M-A-P") | **Yes** — the original open lyrics-to-song model | Dual-track in-context learning (style reference) | Heavy and slow: ~360 s for 30 s of audio on an RTX 4090; ≤2 sessions on 24 GB; full-song batches want 80 GB | Apache-clean fallback; a generation behind on quality and speed |
| YuE2 (Sep 2026) | Code Apache 2.0, **weights CC-BY-NC 4.0** (individual creators later granted output-monetization permission; companies need a license) | Yes — writes an editable ABC score first, then sings it | Covers from transcription | 24 GB GPU recommended (11–14 GiB peak measured) | The score-first workflow is genuinely interesting for Ryan's rewrite-over-the-take method — but the weights license keeps it out of the commercial pipeline for now |
| HeartMuLa-oss-3B | Apache 2.0 | Yes — full songs with vocals | Limited | Consumer-GPU class | New and less battle-tested; watch it |
| **MusicGen / AudioCraft** (Meta) | Code MIT, **weights CC-BY-NC 4.0 → non-commercial** | **No** — instrumental only | Melody conditioning (chromagram) + MusicGen-Style style conditioning — but only 30 s context, mono 32 kHz | Melody-large ~16 GB | **Dead end for the show.** The NC weights disqualify it from production, and it can't sing. Historical interest only |
| **Stable Audio Open 1.0** (Stability AI) | Stability Community License — commercial free under $1M/yr revenue, registration required | **No** — the model card says it cannot generate realistic vocals | n/a | ~6 GB VRAM rise, 47 s max at 44.1 kHz stereo | Sound design and instrumental beds only — stings, ambience, loops. Never songs |
| Riffusion (2022 lineage) | Original open artifact: SD fine-tune over spectrograms | **No** | n/a | Small | Museum piece. Short instrumental loops; the name went commercial and closed. Everything above supersedes it |

---

## The honest Suno gap

**What open source can do today — really:**

- Sing Ryan's supplied lyrics end-to-end in a prompted style, locally, in seconds (ACE-Step 1.5). No queue, no per-song credits, no download quota — the "Out of Downloads until Jan 25" wall that bit us on 2026-12-28 cannot happen on our own rig.
- **Cover/restyle our own takes** (ACE-Step cover mode). This is the capability Suno charges for and rations; locally it's just another run.
- **Train a house-style LoRA on the show's existing masters.** ACE-Step LoRA training takes as few as 8 songs, ~1 hour on an RTX 3090. We already own the training set: the theme, "A Love Note," "Shipwreck'd," "Haole Tourist," "What Is Time," "The Rooster's Crow," "Swashbuckler," the Showstopper Medley. The YNI Guyz sound becomes an artifact in our repo, not a prompt string in Suno's box.
- Iterate faster than Suno's web queue once the rig is up — takes are seconds, and Ryan's method (take first, rewrite over it) is built for cheap iteration.

**Where Suno still wins — no sugar-coating:**

- **Vocal quality and arrangement polish.** Suno's current models are roughly a generation ahead on singing realism, phrasing, and mix finish. Open models produce more takes per keeper and need more cleanup.
- **Harmony tightness.** The YNI Guyz are a four-part-harmony showband act; Suno's group vocals are currently more convincing than anything open. Expect the LoRA + many-takes workflow to close some, not all, of that gap.
- **Lyric fidelity.** Open models drop, garble, or re-order lines more often than Suno. Ryan's rule — his words verbatim, full lyrics laid out and ruled on before anything is sent — means every local take gets the same re-transcription QC we already run on voice-clone renders. Budget for it; it's a step, not a blocker.
- **Zero setup.** Suno is a tab. Our rig is a GPU (rented or owned), a model download, and a wrapper to write. That's the whole reason this is a program and not an afternoon.

**Licensing minefield, stated plainly:** MusicGen weights, YuE2 weights, and DiffRhythm 2's style encoder are all non-commercial. The clean commercial lane is narrow — **ACE-Step (MIT), ACE-Step v1 / YuE v1 / HeartMuLa (Apache 2.0)** — plus DiffRhythm v1.2 with its Stability-capped decoder. The recommendation below stays inside that lane.

**Hardware reality:** nothing in this survey runs on the Muse VM (no GPU, ~1.5 shared CPUs, ~6 GB RAM). ACE-Step's low tier (<4 GB VRAM with offload) is deliberately consumer-grade, though: a rented RTX 3090/4090 (roughly $0.34–$0.89/hr on RunPod-class marketplaces) or any modest gaming GPU Ryan has access to runs it at full speed. CPU-only generation exists on paper and is not practical for production.

---

## Recommendation

**Build music-regen on ACE-Step 1.5 (MIT).** It is the only open model that does all four jobs — sings lyrics, covers/restyles audio-to-audio, repaints sections, and trains style LoRAs — under a license with no commercial strings, on hardware we can rent for pocket change.

**First project (the one that makes us "stylin'"):** a **house-style LoRA trained on the show's own Suno masters**, so the rig can regenerate any of Ryan's songs — and draft new ones — in the YNI Guyz / Gold Stars sound without Suno in the loop. Second project: a `regen.py` wrapper in this folder mirroring the voice cloner's shape (lyrics file + style/LoRA + reference take in → takes out, each take re-transcribed for the verbatim check).

**Supporting cast:** DiffRhythm v1.2 as the fast draft engine (LRC-timestamped lyrics suit Ryan's timed rewrites; respect the decoder's $1M cap — a non-issue at our scale, but register). YuE v1 kept as the Apache-clean fallback. Stable Audio Open only if we ever want a local SFX/beds tool — different program, different folder.

**What we do NOT do:** cancel Suno or throw away its masters. Suno stays the quality benchmark and the fallback while the local rig proves itself take-by-take — the same posture as the voice cloner vs. platform voices. The masters Suno already made are also the LoRA's training data; the two pipelines feed each other.

*Prices, VRAM figures, and license terms are as published by the projects and vendors in late December 2026; licenses in this field change (YuE relicensed within a week of launch), so re-check the ACE-Step repo's LICENSE file before the first commercial release off the local rig.*
