# The Solid Still Maker — Design

*Designed 2026-12-28 (HST). Purpose: turn the Style Anchor Rule from a discipline Muse follows into software that can't forget it — a stills pipeline where every generation is anchored on literal approved art, and every output passes through the same QC gate production uses today.*

**The job, in one line:** a still request goes in with its literal anchor files (character cards, approved plates) attached as *inputs to the model* — never as a text description of the style — and a QC'd still comes out, filed to `approved/` or `quarantine/` with the reason on it. Exactly the gate in `QC-PROTOCOL.md`, mechanized.

---

## Why (the failure this prevents)

Every major stills failure so far traces to the same root: generation anchored on text or memory instead of the literal art. Soft/painterly travel stills ("not my art" — Lock 19), Ron Rico's eyepatch on the wrong eye poisoning two Grok clips because the *anchor stills themselves* were wrong, Paka's lei drifting through three designs before the smooth-cream-band lock. Text descriptions of the style are banned as anchors because they demonstrably don't hold the style. The still maker makes the ban structural: **there is no code path that generates without a reference image attached.**

---

## The pipeline

```
still request (queue file: beat, characters, anchors, locks)
        │
        ▼
┌─ ANCHOR ASSEMBLY ─────────────────────────────────────────────┐
│ Literal files pulled from art/ and scenes/approved/:         │
│ character card(s) per character in frame, approved plate     │
│ for palette/background, pose plate if the beat has one.      │
│ A request with no approved anchor STOPS here and reports —   │
│ same as the rule today.                                      │
└───────────────────────────────────────────────────────────────┘
        │
        ▼
┌─ GENERATION (ComfyUI graph) ──────────────────────────────────┐
│ Base model + IP-Adapter fed the card image (identity/style   │
│ anchor) + ControlNet fed the pose/composition plate +        │
│ character LoRA(s) when trained (Phase 3). img2img at low     │
│ denoise for repairs of existing approved stills. Text prompt │
│ carries the beat action only — never a style description.    │
└───────────────────────────────────────────────────────────────┘
        │
        ▼
┌─ MECHANICAL PRE-FILTERS (auto-quarantine on fail) ────────────┐
│ • OCR sweep → any readable text in frame = reject (text is   │
│   always a Luckiest Guy overlay, never a render)             │
│ • Character/object count check vs. the request (YNI = 4,     │
│   Cats = 4, Blazer = 1 steering wheel + front spare present) │
│ • Resolution/format sanity                                     │
└───────────────────────────────────────────────────────────────┘
        │
        ▼
┌─ VISION QC (the checks that need eyes — Muse, as today) ────┐
│ Sidedness pass vs. the card (eyepatch LEFT, flower LEFT,     │
│ monitor LEFT leg, Zero drives), scale (Dig slightly taller,  │
│ birds counter-high), style match against the anchor plate,   │
│ contact staging for action beats. ~2% minor-drift tolerance  │
│ per Ryan's 2026-12-28 ruling; identity breaks fail. The      │
│ Blazer front spare is zero-tolerance, outside the 2%.        │
└───────────────────────────────────────────────────────────────┘
        │
        ├──► scenes/approved/   (passes — cuts may be built from these)
        └──► scenes/quarantine/ (rejects — defect named in the filename)
```

Every stage writes its verdicts to the queue file, so a batch is auditable after the fact — the same STARTED/DONE discipline as the contractor protocol.

---

## Recommended stack

| Layer | Pick | License | Why |
|---|---|---|---|
| Pipeline host | **ComfyUI** | GPL-3.0 (a tool we *run*; workflows are portable JSON we own) | Node graphs are inspectable, scriptable via API, and the entire reference-conditioning ecosystem lives there first |
| Base model — Phase 1 | **SDXL** (base + community checkpoints) | CreativeML Open RAIL++-M — commercial use allowed | Biggest LoRA/ControlNet/IP-Adapter ecosystem, mature cartoon fine-tunes, runs in 8–12 GB VRAM |
| Base model — quality path | **FLUX.1 schnell** | **Apache 2.0** — model and LoRAs trained on it are commercially clean | Best open quality-per-step (1–4 steps); the license-clean FLUX |
| Base model — handle with care | FLUX.1 dev (+ Fill/Kontext/ControlNet variants) | **Non-Commercial license for running the model**; LoRAs trained on dev inherit NC terms | Higher quality, but production use needs a paid BFL license or a hosted API whose price includes commercial use. Not the self-hosted core |
| Identity anchor | **IP-Adapter / IP-Adapter-FaceID** (ComfyUI_IPAdapter_plus) | Apache 2.0 code | *This is the Style Anchor Rule as a node*: the literal card image conditions every generation. Stacked with a LoRA it reaches ~95% identity consistency in published testing |
| Composition lock | **ControlNet** (pose / depth / canny) | Apache 2.0 (lllyasviel) | Pose plates and background plates become inputs, not hopes |
| Character LoRAs (Phase 3) | **kohya sd-scripts / ai-toolkit** training | Apache 2.0 / MIT | One LoRA per major character, trained **only on approved art** (cards + approved stills, 15–30 images each) |
| Repairs | img2img / inpaint at controlled denoise | (base model's license) | Lei swaps, spare-tire fixes, eyepatch corrections — the PL-queue class of fixes, done on the still instead of around it |

**License note, plainly:** train character LoRAs on SDXL or FLUX schnell bases, never on FLUX dev — a dev LoRA is a derivative under the dev Non-Commercial License and would poison commercial use of every still it touches.

---

## Where it actually runs (hardware honesty)

**Not on this VM.** The Muse VM has ~1.5 shared CPUs, ~6 GB RAM, and no GPU. SDXL on CPU is minutes-to-tens-of-minutes per image; FLUX's 12B weights don't fit in RAM at all. Local generation here is not a production option, full stop — Muse's hosted image tool remains the stopgap until the still maker stands up elsewhere.

| Option | Cost (late-Dec 2026 market) | Fit |
|---|---|---|
| **Rented GPU — RunPod-class pod** (RTX 4090 24 GB) | ~$0.34/hr community, ~$0.89/hr secure cloud; storage a few cents/hr | **Recommended home.** Runs the full ComfyUI graph + our LoRAs. A stills batch session is a few dollars; one character LoRA trains in ~1–3 hrs ≈ $1–3 of GPU time |
| Rented GPU — serverless ComfyUI (RunPod Serverless etc.) | ≈ $0.005/image, $0 idle | Best economics at bursty volume; slightly more plumbing |
| Hosted APIs (fal.ai, Replicate, Runware) | FLUX schnell ~$0.003/MP; FLUX dev ~$0.025/image (Replicate/fal), ~$0.004–0.009 on discount hosts | Zero setup and dev's commercial use is covered by their pricing — but our exact graph (our LoRAs + IP-Adapter anchors + ControlNet plates) is only partially supported per host. A supplement, not the pipeline |
| Ryan's own hardware | A used RTX 3090 24 GB / 4070-class card covers everything above | Unknown what Ryan has — **open question for Ryan.** If a card exists or is bought, the pipeline runs at home for electricity only |

**Architecture that follows from this:** the still maker lives in the repo as *code* — ComfyUI workflow JSONs, the anchor-assembly and QC scripts, the queue format. The VM orchestrates: it assembles requests, ships them to the rented GPU, pulls candidates back, runs the pre-filters and vision QC, and files approved/quarantine. The GPU is a rented appliance that can be swapped (pod → Ryan's card → serverless) without changing the pipeline.

---

## Phased plan

- **Phase 0 — now.** This design. Stills keep being made the current way (Muse's image tool, literal anchors, manual QC gate). Nothing about production changes yet.
- **Phase 1 — prove the anchor.** Stand up ComfyUI + SDXL + IP-Adapter on a rented 4090. Test: reproduce ONE already-approved still (a tie-in still with a card on file) using only its card + plate as anchors. Pass = Ryan's eye can't tell it apart from the house style and the locks hold. Fail = we learn what the graph needs before it touches real work.
- **Phase 2 — the batch runner.** Queue file in → anchor assembly → generation → mechanical pre-filters → candidates out for vision QC → approved/quarantine filing with reasons. Wire it to the existing stills queues (tie-ins, Ep2 W-stills format) so it slots into production instead of beside it.
- **Phase 3 — character LoRAs.** Train Zero first (deepest approved-art bench), evaluate against his card, then Dig, Paka, Ron Rico, Brine, and the Chico/Chey congregant bases. Locks stop being prompts and become weights. Datasets are approved art ONLY — a quarantined render never trains anything.
- **Phase 4 — quality climb.** FLUX.1 schnell base migration if SDXL plateaus; ControlNet pose plates harvested from approved stills for the fight/contact work (the F-clip anchors are the first customers); spare-tire and sidedness checks added to the pre-filter set as detectors mature.

*Prices and license terms as published late December 2026; re-check before committing spend. The one decision this design needs from Ryan: whether a home GPU exists or is on the table — everything else can start on rented hours.*
