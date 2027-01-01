# LoRA Manifest — which file to USE per character

Ryan's rule (2026-12-31): a run's FINAL is not automatically its best LoRA.
Samples are compared across checkpoints; the best checkpoint is canonical.
**Load the file in the USE column. Files marked REGRESSED are kept for the
record only — do not load them.**

| Character | USE this file | What it is | sha256 (prefix) |
|---|---|---|---|
| Paka | `rooster_paka_lora.safetensors` | **Checkpoint 499** — the final (step ~2000) regressed (duplicated figure, beak/flower drift); 499 was the cleanest of the run. Canonical name repointed 2026-12-31, hash-verified. | 573fa599600132c3… |
| Kimo | `rooster_kimo_lora.safetensors` | **Checkpoint 1499** — the final (step ~2080) regressed (washed out, duplicated); 1499 was saturated and clean. Canonical name repointed 2026-12-31, hash-verified. | 26243f556048855c… |
| Zero | `rooster_zero_lora.safetensors` | Final — samples improved across the run; final is the best. | 44222d04… |
| Keone | `rooster_keone_lora.safetensors` | Final — samples improved across the run; final is the best. | b343da86… |
| Alton | — none yet — | v1 (`rooster_alton_lora.safetensors`) is effectively UNTRAINED (167 steps, ~2 unique images, no usable samples). DO NOT USE. The retrain (alton2, 21-image dataset) is queued after Dig; its canonical file will be recorded here after its checkpoint comparison, which includes held-out prompts outside the training poses. | — |
| Ku | `rooster_ku_lora.safetensors` | **BEST AVAILABLE — NOT PRODUCTION-READY (dataset suspect, Ryan 2026-12-31).** Ryan's ruling: treat Ku as a dataset problem until shown otherwise; ckpt 999 stays the best available but is not production-ready, and no retrain spend is authorized. Diagnosis: `training/KU-DATASET-AUDIT.md`. **Checkpoint 999** — comparison done 2027-01-01. Step-500 samples duplicated with wrong (yellow) shirts on both prompts; the step-1000 prompt-0 sample is the run's only clean single figure with Ku's green on; by 1500 duplication returned and faces/clothing degraded on both prompts. The final (1969) has no samples past 1500 and the trajectory is downward — NOT kept (same regression pattern as Paka/Kimo). Canonical name is a byte-identical copy of `rooster_ku_lora_ckpt999.safetensors`, hash-verified. Whole run is weak (identity bleed even at its best) — a Ku retrain/top-up is Ryan's separate call. | da04e14932d2d8ad… |
| Kai | — pending — | Queued; corrected config (239 epochs, ~2,500 realized steps). Comparison required. | — |
| Dig | — pending — | Queued; corrected config (239 epochs). Comparison required. | — |

## Preserved, do not load
- `rooster_paka_lora_REGRESSED-final.safetensors` — Paka's regressed final (sha 0d7bcc354c5735c2…), preserved for the record.
- Kimo's regressed final was never downloaded; it remains on the pod in
  `/workspace/OneTrainer/models/` until the session wrap. The kept 1499
  checkpoint is safe locally and canonical.
- `rooster_paka_lora_ckpt499.safetensors` and
  `rooster_kimo_lora_ckpt1499.safetensors` are the original checkpoint
  downloads; the canonical files above are byte-identical copies of them.
- Ku's final (step 1969, pod sha256 db6d9c4176049b83…) was NOT downloaded;
  it remains on the pod in `/workspace/OneTrainer/models/`, and Ku's
  `save/` checkpoints (499/999/1499) are untouched on the pod. The kept
  999 checkpoint is safe locally and canonical.

## Standing rule for every future run
Compare samples across checkpoints (saves every 500 steps), keep the best,
download and hash-verify it, name it here — and delete nothing from a run
until that is done. More steps is a ceiling, not a quality guarantee.
