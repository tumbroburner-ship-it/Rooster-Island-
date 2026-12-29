# Solid Still Maker — Runbook

*From zero to the first job. The package (workflow, runner, QC gate) is
built and validated locally; the only missing ingredient is GPU hours.
Prices are the design's late-Dec 2026 market notes — re-check before
spending.*

---

## Step 0 — What runs where

- **This repo** holds the code: `workflows/`, `run_still.py`, `qc_gate.py`.
- **The Muse VM orchestrates**: assembles jobs, ships them to the GPU,
  pulls candidates back, runs QC, files approved/quarantine. It has no
  GPU and never generates.
- **The GPU is a rented appliance** (Step 1). If Ryan's own card enters
  the picture later, only `COMFYUI_URL` changes.

## Step 1 — Provision the GPU (RunPod-class, RTX 4090 24 GB)

1. Create a pod with an **RTX 4090 (24 GB)**:
   - Community cloud ≈ **$0.34/hr**; secure cloud ≈ **$0.89/hr**.
   - A Phase 1 session needs ~1–2 hours → a few dollars. Stop the pod
     when idle; GPU time is the only meter running.
2. Image: a **ComfyUI template** if offered (fastest); otherwise a
   PyTorch/CUDA image and install ComfyUI manually in Step 2.
3. Attach a **network volume** (a few GB, cents/hr) mounted at the
   ComfyUI directory so models survive pod restarts.

## Step 2 — Install ComfyUI + custom nodes (skip if template used)

```bash
git clone https://github.com/comfyanonymous/ComfyUI
cd ComfyUI && pip install -r requirements.txt
cd custom_nodes
git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus
git clone https://github.com/Fannovel16/comfyui_controlnet_aux
cd ../.. && python main.py --listen 0.0.0.0 --port 8188
```

## Step 3 — Download the models (exact files the workflow names)

| File | Goes in | Source |
|---|---|---|
| `sd_xl_base_1.0.safetensors` | `models/checkpoints/` | Stability AI SDXL base (HF `stabilityai/stable-diffusion-xl-base-1.0`) |
| `ip-adapter-plus_sdxl_vit-h.safetensors` | `models/ipadapter/` | HF `h94/IP-Adapter` → `sdxl_models/` |
| `clip_vision_h.safetensors` | `models/clip_vision/` | HF `h94/IP-Adapter` → `models/image_encoder/model.safetensors`, renamed |
| `sai_xl_canny_256lora.safetensors` | `models/controlnet/` | HF `lllyasviel/sd_control_collection` |

Licenses per the design: SDXL is Open RAIL++-M (commercial OK),
IP-Adapter code is Apache 2.0. **No FLUX.1 dev anywhere in this
pipeline** — its non-commercial terms would poison production stills.
FLUX.1 schnell (Apache 2.0) is the Phase 4 swap, not a Phase 1 job.

## Step 4 — Prepare the orchestrating machine (this VM or any box)

```bash
pip install Pillow pytesseract
# plus the tesseract binary itself:
#   Debian/Ubuntu: apt-get install tesseract-ocr   (on the GPU pod image or a box with working repos)
#   macOS: brew install tesseract
```

Without an OCR engine, `qc_gate.py` **fails closed** — it quarantines
candidates as `ocr-unavailable` rather than passing them unswept. That
is deliberate; don't work around it, install tesseract.

## Step 5 — Point the runner at the server

```bash
export COMFYUI_URL=http://<pod-host>:8188
```

> **RETIRED PATH (audit B12, 2026-12-28):** `run_still.py` and its
> `sdxl-ipadapter-controlnet` workflow are RETIRED — the empty-latent
> denoise-1.0 path let the GPU invent the character, failed its
> proof, and breaks the rig-first rule. The runner now refuses
> unconditionally. The supported runner is `run_integrate.py`:
> a rig-built layout composite + an audit-issued approval record
> (`--approval approvals.json`), integrated at denoise ≤ 0.35.
> Steps 5–6 below are kept as the historical record of Phase 1.

Smoke-test the wiring with no GPU work at all (validates inputs and
prints the exact workflow that would be submitted):

```bash
cd ~/workspace/rooster-island/still-maker
python3 run_still.py \
  --cards ../art/zero-cockatoo.jpg \
  --plate ../bible/backgrounds/hut-x-change-interior-v1.webp \
  --prompt "Zero at the counter, crossword in wing, eyes narrowing at the framed picture on the wall" \
  --out ~/workspace/rooster-island/still-maker/candidates/proof.png --dry-run
```

## Step 6 — THE PHASE 1 PROOF JOB (historical — path retired, see above)

**Job definition:** reproduce one already-approved still from its card
alone, and compare against the still of record.

- **Target still:** `scenes/padding-stills/T1-01-zero-counter.webp`
  (Tie-In 1, beat 1: *Zero at the counter, crossword in wing, eyes
  narrowing at the USS Conch picture on the wall* — approved, single
  character, card and plate both on file.)
- **Card:** `art/zero-cockatoo.jpg`
- **Plate:** `bible/backgrounds/hut-x-change-interior-v1.webp`
- **Prompt (action only — no style words):**
  `Zero at the counter, crossword in wing, eyes narrowing at the framed picture on the wall`

```bash
python3 run_still.py \
  --cards ../art/zero-cockatoo.jpg \
  --plate ../bible/backgrounds/hut-x-change-interior-v1.webp \
  --prompt "Zero at the counter, crossword in wing, eyes narrowing at the framed picture on the wall" \
  --out ./candidates/T1-01-proof.png --seed 4217
```

Run 3–4 seeds. Every candidate goes through Step 7. Keep the seed and
the exact prompt with each candidate — the batch must be auditable.

## Step 7 — QC every candidate

Mechanical gate first:

```bash
python3 qc_gate.py candidates/T1-01-proof*.png --expect Zero
```

- Anything quarantined carries its defect in the filename
  (`-REJECTED-readable-text`, `-REJECTED-unreadable-image`, …). It does
  not get argued with; it gets read for what the graph needs.
- Survivors land in `scenes/mech-pass/` as `-MECHPASS` (folder
  renamed from `approved/` 2026-12-28, audit NOTE 13). **That is not
  approval.** Then the vision pass — by eyes (Muse, as today), never
  by this script:
  - **Identity/style:** does he read as Zero from the card, in the house
    ink style — not painterly, not another show's bird?
  - **Sidedness & locks:** crest/beak/eye per card; Zero is the one at
    the counter; scale vs. the room (birds counter-high).
  - **Composition:** the beat reads — counter, crossword in wing, eyes
    on the picture.
  - **Drift budget:** ~2% minor drift is acceptable (Ryan, 2026-12-28);
    identity breaks fail outright.
- Only a still that passes vision QC gets renamed to a production
  filename and treated as approved. The proof candidates themselves are
  never used in a cut — T1-01 already exists; this job grades the
  *program*.

## Step 8 — The pass/fail bar for declaring the program WORK-READY

**PASS** (declare work-ready, move to Phase 2 batch work) when, across
the proof seeds:
- at least one candidate is mechanically clean **and** Ryan's eye can't
  tell it apart from the house style at still distance, with Zero's
  locks intact; and
- no candidate required a text description of the style anywhere in
  the pipeline to get there (the card did the work).

**FAIL** (iterate on the graph, do not touch production) if:
- identity drifts (wrong bird, wrong crest/beak), style goes painterly
  or off-model, or the anchor visibly isn't conditioning — the fixes,
  in order: raise IP-Adapter weight (0.85 → 0.95), switch weight_type
  to `strong style transfer`, lower ControlNet strength if the plate
  is fighting the card, then re-run the same job definition. Change
  one variable per run and log it in BUILD-STATUS.md.

Either way, record the outcome in BUILD-STATUS.md and stop the pod.
