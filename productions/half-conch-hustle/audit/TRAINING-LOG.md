# LoRA TRAINING LOG — Rooster Island (audit copy, 2026-12-31)

Status key: PASS = verified on disk / on pod. This log states only what is verified.

## Datasets (verified in house, Block 01 extraction, 2026-12-31)
- 355 captioned image/caption pairs across 13 characters, crop-only from original pixels,
  contact-sheet verified. Full detail: rooster-island-training/EXTRACTION-QC-REPORT.md.
- Half-Conch Hustle cast coverage: Zero 34, Paka 38, Keone 32, Kimo 19, Ku 24, Kai 22 crops;
  Alton starter set 2 images from CANDIDATE cards (his approved card is still an open ruling).
- Correction (2026-12-31, Ryan's catch): Ron Rico DOES have full-body art — his 2048px
  turnaround (boards-2026-12-29/ron-rico-turnaround-v1.jpg). The extraction pass missed
  splitting it; the four views (front / three-quarter / side / back) are now filed in his
  dataset. Eyepatch on HIS left, ankle monitor on his LEFT leg, confirmed visually.
- Still genuinely missing solo full-body sheets: Kimo, Ku, Kai (group portrait only) and
  Quicksilver (group art only, figure ~150x300px). Gemini generation of those sheets was
  ordered by Ryan on 2026-12-31 and is in progress, anchored on their cards (Style Anchor Rule).

## Settings (filed, TRAINING-SETTINGS.md)
SDXL first: resolution 1024, batch 2, rank 32, bf16, ~2500 steps, checkpoints every 500.
One character per LoRA. Triggers: rooster_zero, rooster_paka, rooster_alton, rooster_keone,
rooster_kimo, rooster_ku, rooster_kai, rooster_dig, rooster_brine, rooster_ronrico.

## Pod sessions (RunPod pod 3ahudu93ovq734, RTX 4090, $0.89/hr)
- Session 1 (2026-12-31): GPU/torch PASS (torch 2.13.0+cu132), ComfyUI 0.48.0 located
  preinstalled. OneTrainer cloned. Install + repo clone blocked pending Ryan's approval. ~$0.15.
- Ryan approved in plain words 2026-12-31 11:24 HST: "Approve — run the OneTrainer install
  and clone my repo on the pod."
- Session 2 (2026-12-31): BLOCKED at start — RunPod returned "not enough free GPUs on the
  host machine": the 4090 on that host was taken by another renter while the pod sat stopped.
  The pod never ran, $0 billed, and the install/clone/config steps did NOT happen.
- Session 3 (2026-12-31, ordered by Ryan: "Keep training in LoRA Paka, Zero, Alton and
  everyone needed The Half Conch Hustle"): dispatched to retry the start and, if the pod
  comes up, verify OneTrainer, build on-pod datasets from the repo art, and train Paka then
  Zero (SDXL, filed settings), then Alton + the YNI Guyz as datasets allow. If the host GPU
  is still gone, the fallback is a fresh cheap pod with Ryan's go-ahead. Sample outputs land
  in this audit folder as they are produced.

## Exclusions (per Ryan's audit instruction)
No .safetensors model files and no API keys are included in this audit package.
