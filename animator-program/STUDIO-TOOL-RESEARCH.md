# Studio Tool Research — gaps in the Rooster Island pipeline

*Researched 2026-12-29 (HST) for Ryan. Scope: open-source tools that fill a real studio gap the current stack does not already cover. Nothing was installed and the repo was not changed.*

## What the stack already covers

| Stage | Already in hand |
|---|---|
| Stills from approved art | Still Maker design: ComfyUI + SDXL / FLUX.1 schnell, IP-Adapter anchors, QC gate |
| Cutout rigs | Cutout program, 30 rig manifests, layer manifests |
| Rig animation | Godot 4 rig animator (`animator-program/godot-rigs/`), MIT |
| Screenplay to animatic | Pipeline being built under `animator-program/studio/`: Fountain screenplay → editable beat sheet → keyframes from an authored pose library → rendered animatic |
| Clip slicing | `animator-program/slicer_v0.py`, FFmpeg assembly, librosa beat grid |
| Voices | Voice Cloner (Chatterbox, MIT), transition-filter recipe, −16 LUFS |
| Music | Music Regeneration scoped on ACE-Step 1.5 (MIT) |
| Human drawing desk | Open-source survey already names OpenToonz (BSD-3) as the authoring/QC desk |

License rule used here, from `STUDIO-STACK.md`: production components are MIT, Apache, BSD, or otherwise commercially clean at this scale. Non-commercial weights stay out. A GPL application may be *run* as a separate tool, the same way the still-maker design treats ComfyUI; its code is not copied into studio code. AGPL services were skipped as dependencies, matching the survey.

## Ranked picks

### 1. Rhubarb Lip Sync — lip sync / mouth timing
- URL: https://github.com/DanielSWolf/rhubarb-lip-sync
- Gap: the voice cloner delivers line wavs, and the cutout program lists a lower-beak split for dialogue as not built. Nothing turns a recorded line into timed mouth shapes.
- What it does: command-line tool. Reads a voice recording and writes mouth cues (shapes A–H and X) as JSON, TSV, XML, or a Moho/OpenToonz `.dat` switch file. Integrates with OpenToonz.
- License: MIT, including its third-party dependencies, per its LICENSE.md. Output cue data belongs to the user. Commercial use allowed.
- Maintenance: latest release 1.14.0, 2025-04-03. No newer release found. Usable, not actively changing.
- GPU: no. CPU command-line tool.
- Fit: it supplies timing only. The mouth and beak drawings must be authored art, swapped in as drawing substitutions. It must not invent mouth art. Bird beaks are not human mouths, so the shape map is a studio decision for Ryan.

### 2. BiRefNet — background and foreground extraction
- URL: https://github.com/ZhengPeng7/BiRefNet
- Gap: pulling a character, prop, or background apart from an approved plate is still manual. The cutout program cuts parts along anatomy; it does not extract a subject from a finished plate.
- License: code MIT. The Hugging Face model card `ZhengPeng7/BiRefNet` is tagged MIT (last modified 2026-12-19). The README says the released weights may be used commercially under MIT, and notes that this is the author's assessment, not legal advice.
- Maintenance: latest commit 2026-12-23. Active.
- GPU: yes for practical use. README cites inference from about 6.5 GB of GPU memory at a reduced setting. CPU is possible but slow; not measured here.
- Fit: extraction only, from approved art. It does not draw missing areas. Hidden-area completion stays with the cutout rules.

### 3. DeepFilterNet — dialogue cleanup
- URL: https://github.com/Rikorose/DeepFilterNet
- Gap: the cloner protocol rejects hum takes and asks for a re-record. There is no cleanup tool for noise that is mild enough to keep. Cleanup must not replace the standing transition filter, and Ryan ruled out compression.
- License: code and model weights dual MIT / Apache-2.0, per the README.
- Maintenance: last tagged release v0.5.6, 2023-08-31. Latest commit 2026-11-06. Still touched, slowly.
- GPU: no. CPU wheels are documented; GPU is optional.
- Fit: optional denoise before the transition filter. Ryan's ear stays the QC. Do not add compression.

### 4. Ardour — sound effects, foley, and the mix
- URL: https://github.com/Ardour/ardour (site: https://ardour.org/)
- Gap: dialogue, song, and DJ breaks exist as tracks, but there is no sound-effects or foley desk and no multitrack mix for picture, voice, music, and effects together. Slicer v0 does not mix audio.
- License: GPL-2.0. Run it as a separate application. Do not vendor its code.
- Maintenance: release 9.12 on 2026-12-21. Latest commit 2026-12-28. Active.
- GPU: no.
- Fit: place authored or recorded effects, mix stems, export. It does not generate effects. Generative sound models checked below are not recommended.

### 5. Kdenlive — picture edit, conform, and delivery
- URL: https://kdenlive.org/ (source: https://github.com/KDE/kdenlive)
- Gap: FFmpeg assembles declared cuts, but Ryan still needs a timeline to review, trim, and deliver an episode: picture, voice, music, and effects, then a delivery file.
- License: GPL-3.0. Run as a separate application.
- Maintenance: v26.12.0 released 2026-12-10. Latest commit 2026-12-29. Active.
- GPU: no requirement for ordinary editing.
- Fit: the human edit and delivery desk. Keep the declarative FFmpeg block map as the automated assembler. Shotcut (GPL, active) is a similar alternative; one editor is enough.

### 6. Krita — storyboard drawing
- URL: https://krita.org/ (source: https://github.com/KDE/krita)
- Gap: the cutout doctrine is screenplay → storyboard → beats → keyframe rigging. The pipeline being built goes from screenplay to beats and does not include a board-drawing tool. Boards are Ryan's drawings.
- License: GPL-3.0. Run as a separate application.
- Maintenance: v6.0.5.1 released 2026-11-25. Latest commit 2026-12-29. Active.
- GPU: no.
- Fit: draw boards and save them inside the production folder. OpenToonz can also hold boards; Krita is the simpler drawing desk if boards are sketches rather than cutout scenes. Do not generate boards from text.

### 7. Real-ESRGAN — upscaling for delivery
- URL: https://github.com/xinntao/Real-ESRGAN
- Gap: delivered clips in recent jobs were 848×480. A delivery master may need a larger frame. Nothing in the stack upscales.
- License: code BSD-3-Clause. Anime weights (`RealESRGAN_x4plus_anime_6B`, anime-video models) are published on that repo's releases. A separate weight-license file was not found; treat the weights as distributed under the repo license, and mark that as not independently confirmed.
- Maintenance: last release 2022-09-20. Latest commit 2024-04-02. Stable, not actively developed.
- GPU: recommended. An ncnn/Vulkan build exists and does not require CUDA. CPU is possible and slow.
- Fit: delivery only, after the cut is approved. Upscaling can soften ink lines, so compare against the approved frame. It does not create detail that counts as new art without QC.

### 8. Practical-RIFE — frame interpolation, optional
- URL: https://github.com/hzwer/Practical-RIFE
- Gap: some library clips may be choppy. The Godot animator already interpolates between authored keys, so this is not the animation engine.
- License: MIT. The README says model downloads use the project's MIT license.
- Maintenance: latest commit 2026-12-27. Active.
- GPU: PyTorch inference. A CPU benchmark path is documented; production speed on CPU was not measured.
- Fit: optional, and only on existing approved clips, never as a way to invent in-betweens for a performance Ryan did not key. Interpolation can smear ink lines and warp shapes. Lowest priority.

## Optional GPU video lane: Wan 2.2

- URL: https://github.com/Wan-Video/Wan2.2
- License: code and weights Apache-2.0.
- Hardware: TI2V-5B is documented to run on a 24 GB card; the A14B notes cite 80 GB.
- Fit: animates an approved still on the rented GPU. Generated motion can drift off model, so it sits beside the rig pipeline. Any test needs Ryan's approval and QC against approved art.

## Considered and not recommended

| Tool | URL | Why not |
|---|---|---|
| LTX-Video / LTX-2.5 | https://github.com/Lightricks/LTX-Video | Code is Apache-2.0, but the weights use Lightricks' own license, not Apache. LTX-2.5 is under the LTX-2.x Community License (amended 2026-11-11), with a paid license required at $10M annual revenue. Not as clean as Wan, with the same drift risk. |
| Stable Audio Open | https://huggingface.co/stabilityai/stable-audio-open-1.0 | Model card license is the Stability community license, gated, not MIT/Apache. The music survey already parked it as a possible later SFX tool.  |
| AudioLDM 2 | https://huggingface.co/cvssp/audioldm2-music | Weights CC BY-NC-SA 4.0. Non-commercial. Out. |
| Storyboarder | https://github.com/wonderunit/storyboarder | Last commit 2022-06-30. The downloadable app ships a Wonder Unit EULA, and the README points to a note on its license rather than a standard open-source license. Not a clean studio dependency. |
| Kitsu | https://github.com/cgwire/kitsu | AGPL-3.0, active (v1.1.1, 2026-12-24). Real production tracking, but it is a server with its own database. A shared board file in the repo is enough for this studio, and AGPL was already avoided as a dependency. |
| Olive | https://github.com/olive-editor/olive | Last commit 2024-12-05, nightly only. Kdenlive is the maintained editor. |
| rembg | https://github.com/danielgatis/rembg | MIT wrapper, active (v2.0.98, 2026-12-24). It downloads several segmentation models whose licenses differ. BiRefNet is the cleaner single choice. Model-by-model licenses inside rembg were not checked. |

## Suggested order

1. Rhubarb, once authored mouth or beak shapes exist.
2. BiRefNet, for plate extraction, on the GPU only with approval.
3. DeepFilterNet and Ardour, for dialogue cleanup, effects, and the mix.
4. Kdenlive, for the episode edit and delivery.
5. Krita, for storyboards Ryan draws.
6. Real-ESRGAN, only if a delivery size larger than the approved frames is required.
7. Practical-RIFE, only if a specific approved clip is choppy.

GPU tools (BiRefNet, Real-ESRGAN, Practical-RIFE, and any video model) stay behind Ryan's approval and the audit gate. The rig-layer audit verdict was NOT CLEARED, and the cutout program says the GPU integration pass does not run on unaudited code.
