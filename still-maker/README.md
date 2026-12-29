# The Solid Still Maker

The Style Anchor Rule as software: stills generated from literal
approved art (character cards, plates) as model inputs — never from
text descriptions of the style — with the production QC gate
(approved/ vs. quarantine/) built into the pipeline.

Status: **scoped 2026-12-28** — design done, phased plan set, nothing
built yet. Runs on a rented (or home) GPU; the Muse VM has no GPU and
orchestrates/QCs only.

- **Design + stack + phased plan:** [STILL-MAKER-DESIGN.md](STILL-MAKER-DESIGN.md)
  — host: ComfyUI; bases: SDXL first, FLUX.1 schnell (Apache 2.0) as
  the quality path; endgame: one LoRA per character, trained only on
  approved art.
- Suite map: [../STUDIO-STACK.md](../STUDIO-STACK.md)
- GPU integration kit (reference only, not run from this filing):
  [still-maker-gpu/](still-maker-gpu/)
