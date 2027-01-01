# LORA AUDIT PACKAGE — for Grok's audit (2026-12-31)

Contents:
- configs/ — the exported OneTrainer .json for each LoRA (paka, zero, alton, keone, kimo, ku, kai, dig).
- captions-samples/ — caption .txt files, 5 per character, named <character>__<image>.txt.
- sample-images/ — the matching training images for those captions.
- comfyui-workflow.json — the ComfyUI workflow used to test each finished LoRA (SDXL + LoRA at 0.7).
- TRAINING-LOG.md — dataset counts, settings, trigger words, pod session history, and what is
  still missing. Sample generation outputs will be added here as training produces them.
Excluded by instruction: .safetensors files, API keys.

Check: dataset quality (crop-only from Ryan's original art, no redraws), settings vs
TRAINING-SETTINGS.md, trigger-word consistency between configs and captions, and whether
each character's samples stay on-design.
