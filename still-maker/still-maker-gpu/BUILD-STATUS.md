*Public-repo filing note (2026-12-29): Runpod pod IDs, network-volume IDs, proxy URLs, and account-balance figures were redacted. No API keys or passwords were present in the kit copy of this file.*

# Solid Still Maker — Build Status

*Updated 2026-12-28 (HST). State: Phase 1 proof RUN on a rented RTX 4090
(2026-12-28 evening HST) — verdict **FAIL** per the RUNBOOK Step 8 bar.
The pipeline runs end-to-end (pod → ComfyUI → anchored workflow → QC),
but the graph does not yet produce a usable still: no candidate carried
a coherent Zero. The program is NOT work-ready; the next fixes on the
Step 8 ladder are queued below. Details in the Phase 1 section.*

*ITERATION 2 (rig-first, same evening): the LAYOUT half was built —
posed rig composited into the plate, saved as
`candidates/T1-01-layout-composite.png` — and initially read as a
pass by eye, but the DIRECTOR'S CORRECTION (Ryan, ~19:37 HST)
overrules that read: the composite is a scissor-paste, not an
articulated rig pose (hands/newspaper junction pasted, arms not
rotated at shoulder/elbow) — LAYOUT DEFECT, layout stage FAILED at
the director's gate. The GPU half was BLOCKED: pod
`[redacted-pod]`'s start was refused twice ("not enough free GPUs on
the host machine"). No replacement pod was created (Ryan's call, per
the iteration brief). The integration workflow + runner are built
and dry-run-validated. Details in the Iteration 2 section. Verdict
for Iteration 2: **INCOMPLETE and NOT a PASS — the layout failed the
director's eye; the integration stage, when it runs, grades only the
GPU step and cannot change that.***

*ITERATION 2 — GPU STAGE COMPLETED (same evening, replacement pod
approved by Ryan ~19:34 HST): pod `[redacted-pod]` created in EU-RO-1
on the same volume; old pod `[redacted-pod]` TERMINATED; integration
ran at denoise 0.30, seeds 4217–4220. **Integration step, graded on
its own: PASS** — the character survives img2img intact (ink unmelted,
palette unified, no Phase 1 fragmentation); 3 of 4 candidates
mech-passed, s4218 gate-quarantined for OCR text fragments.
**Iteration 2 verdict remains NOT A PASS** — the director's layout
defect stands underneath every candidate. New pod STOPPED at the end
of the run. Details in the Iteration 2 completion subsection.*

*CUTOUT PROGRAM — THE LAYOUT DEFECT IS FIXED AT THE SOURCE
(2026-12-28, later same evening; Ryan's redirect ~19:39 HST: "go
back and figure out how to make riggable Fla. Type files cleanly").
The root cause was the rig itself: v1's wing parts were horizontal
slices, unposeable by construction. Zero's wing chain has been
rebuilt the clean way — axis cuts at the anatomical joints, ball
overlap at elbow/wrist, hidden-area completion in the torso, an edge
skirt at the neck — and the T1-01 grip struck for real: page solved
FROM the hands' grip points (parented, not pasted), arms articulated
at shoulder + elbow, no scissor seams. Corrected layout:
`candidates/T1-01-layout-RIGGED.png`, same placement as the rejected
composite. Full method, gate results, and the honest not-built list:
`animator-program/CUTOUT-PROGRAM.md`. GPU spend: $0.00 (Ryan's
19:55 HST GPU authorization for rig work stands, specced for the
jobs that need it; the local method closed this proof). Ready for
Ryan's eye.*

## Built and validated locally

| Piece | File | Validation |
|---|---|---|
| ComfyUI workflow (SDXL + IP-Adapter + ControlNet) | `workflows/sdxl-ipadapter-controlnet.json` | JSON-parsed: 15 nodes. Node 2 = card LoadImage, wired into IPAdapterAdvanced (node 6) — the card input is structural, with no unanchored variant |
| Runner | `run_still.py` | `--dry-run` with the real Zero card + Hut X Change plate assembles and prints the full workflow (inputs validated, prompt substituted, seed set). Multi-card dry run also passes (cards tile into one contact sheet for the single IP-Adapter input in live mode) |
| The refusal (the product) | `run_still.py` | No `--cards` → argparse refusal, exit 2. Nonexistent card file → `REFUSED — character card file not found`, exit 2. The runner also self-checks the assembled workflow: if the card node is ever unwired from IP-Adapter, it refuses rather than generate unanchored |
| QC gate (mechanical pre-filters) | `qc_gate.py` | Full behavior demonstrated in temp dirs: corrupt file → `quarantine/…-REJECTED-unreadable-image`; a synthetic text-bearing image → OCR caught the words → `quarantine/…-REJECTED-readable-text`; the clean T1-01 still of record → `approved/…-MECHPASS`. Also demonstrated **fail closed**: before tesseract was installed on this VM, the same valid still was HELD as `-REJECTED-ocr-unavailable` — never passed by silence. (tesseract-ocr 5.3.4 is now installed on the VM; RUNBOOK Step 4 covers other machines.) |

## Deliberately NOT in code

- **Vision QC** — sidedness, character/object counts, scale, style
  match, contact staging. `qc_gate.py` records the job's `--expect`
  character list for the vision pass and files mechanical survivors as
  `-MECHPASS`, which is explicitly *not* production approval. Faking
  these checks in code would be worse than not having them.
- **Character/object count pre-filter** from the design (YNI = 4, Cats
  = 4, Blazer spare) — needs detectors that don't exist yet; the design
  already slates it for Phase 4. Counts stay a vision-QC item until then.

## Stubbed / later phases (per the design, not omissions)

- **FLUX.1 schnell workflow** — the design's quality path is a **Phase 4
  swap**, so no FLUX workflow ships in this package; the SDXL graph is
  the Phase 1/2 core. (FLUX.1 dev is excluded permanently on license
  grounds — non-commercial.)
- **Queue-file batch mode** (Phase 2): the runner takes one job per
  invocation today; the batch runner wraps it once Phase 1 passes.
- **Character LoRAs** (Phase 3): training is a GPU-session job on
  approved art only; nothing to build before the pod exists.
- **img2img repair mode**: the design's repair path (lei swaps, spare
  fixes) is a second workflow variant — *with the card input wired in
  the same way* — to be added when the first repair job is scheduled.

## Phase 1 proof run — 2026-12-28 (HST) — VERDICT: FAIL

**Infrastructure (all verified by reads):**

- **Pod:** `[redacted-pod]` ("still-maker-phase1"), Runpod **Secure
  Cloud, EU-RO-1**, 1× RTX 4090 24GB at **$0.89/hr** (catalog read:
  secure $0.89 / community $0.34; POD stock LOW in EU-RO-1, EUR-IS-2,
  US-IL-1, US-NC-1 — EU-RO-1 was the only one of the four whose
  data-center read offers network volumes). Host CUDA 13.2 (the only
  CUDA line with 4090 capacity in the availability read).
- **Image:** `runpod/comfyui:4.2.1-comfyuiv0.48.0-cuda13.2` — official
  template **"ComfyUI 0.48.0 - CUDA 13.2 - Template 4.2.1"**
  (template id `g6myiqh683`, from the official templates catalog read;
  its `allowedCudaVersions` [13.2–13.4] matches the capacity read).
  Container disk 25GB; ports 8188/http + 22/tcp only; `startSsh: true`
  with the Muse VM's ed25519 key registered on the account first.
- **Network volume:** `[redacted-volume]` ("still-maker-models"), 20GB
  STANDARD in EU-RO-1 at $0.09/GB/mo = **$1.80/mo**, mounted at
  `/workspace`. ComfyUI lives at `/workspace/runpod-slim/ComfyUI` on
  the volume; all four models are on the volume with it.
- **Session cost:** account balance [redacted] → [redacted] (balance read after
  ~25 min of pod time) ≈ **$0.33** for the whole proof session.
- **Setup notes:** the template's ComfyUI binds 127.0.0.1:18188 behind
  its auth proxy on 8188 (Bearer = the pod's COMFYUI_PASSWORD env);
  the VM reached it via the Runpod proxy URL
  `[redacted-proxy-url]` through a local
  header-adding forwarder (the proxy 1010s on a Python User-Agent —
  a browser UA is required). Direct SSH from the VM is blocked by the
  VM's egress gateway, so pod commands ran over the REST exec API.
  HF downloads were per-connection throttled (~2.3MB/s); 8-way parallel
  range downloads fixed it (SDXL assembled byte-exact in ~90s).
- **Models (all byte-exact vs. HF content-length):**
  `sd_xl_base_1.0.safetensors` 6,938,078,334 ·
  `clip_vision_h.safetensors` 2,528,373,448 (renamed per runbook) ·
  `ip-adapter-plus_sdxl_vit-h.safetensors` 847,517,512 ·
  `sai_xl_canny_256lora.safetensors` 774,423,040. Custom nodes
  ComfyUI_IPAdapter_plus + comfyui_controlnet_aux cloned and imported
  cleanly; all four models visible in their loaders' object_info.

**The job (RUNBOOK Step 6, unmodified):** card
`art/zero-cockatoo.jpg`, plate
`bible/backgrounds/hut-x-change-interior-v1.webp`, prompt "Zero at the
counter, crossword in wing, eyes narrowing at the framed picture on
the wall", seeds **4217, 4218, 4219, 4220**. Candidates in
`still-maker/candidates/`; full gate report in
`still-maker/proof-qc-report.json`.

**QC (Step 7):**
- *Mechanical gate* (qc_gate.py, tesseract 5.3.4 — installed on the VM
  for this run): 7 of 8 mech-passed; `T1-01-proof-w095-s4217` was
  quarantined for readable text (OCR fragments "aed"/"rele"). (The
  first gate attempt failed closed as designed — no OCR engine was
  present — and was re-run for real once tesseract was installed.)
- *Vision pass (decisive):* **all 8 candidates FAIL.** No candidate
  contains a coherent Zero. The card's elements recur only as
  disembodied fragments — crest fan, beak, eye circles, red shirt
  mass — scattered through a washed-out beige outline-echo of the
  room. The beat does not read in any frame; the palette is the
  card's beige, not the plate's flat color. w095-s4220 additionally
  hallucinated the word "ZERO" as lettering on a bucket.

**Iteration (one authorized, per Step 8 order):** IP-Adapter weight
0.85 → **0.95** (workflow JSON node 6; left in place as the ladder's
first rung). Re-ran all four seeds (`T1-01-proof-w095-*`). Result: no
material improvement — same-seed outputs are near-identical to the
0.85 set. FAIL stands.

**Diagnosis (most likely cause):** the anchor *is* conditioning —
card fragments and the plate's layout both visibly drive the output —
but nothing assembles a subject: the prompt's only subject word is a
proper name SDXL base cannot ground, IP-Adapter's
`style and composition` mode contributes style/composition tokens
rather than a placed character, and the plate's very dense canny
field at 0.65 strength fills the frame with edge-following texture.

**Next rungs (Step 8 ladder, for the next authorized session):**
(2) switch IP-Adapter `weight_type` to `strong style transfer`;
(3) lower ControlNet strength (0.65 → ~0.4) if the plate still
fights the card. Change one variable per run, same job definition.

**Pod state at the end of the run:** STOPPED (not terminated) —
volume `[redacted-volume]` and its models persist; resume with a pod start.

## Iteration 2 — RIG-FIRST — 2026-12-28 (HST) — INCOMPLETE (pod blocked)

**Directive (Ryan, 2026-12-28 ~19:24 HST):** "let's try it again and
again until it's right." Architecture changed per Ryan's diagnosis:
Phase 1 referenced the character; Iteration 2 RIGS him into the scene.
Cards/plates/rigs do layout; the GPU only integrates (blend, light,
palette). Same job definition (RUNBOOK Step 6), same Step 8 bar.

**Pod: BLOCKED.** `runpod pod start [redacted-pod]` was refused twice
(~19:30 and ~20:05 HST) with the exact error: *"There are not enough
free GPUs on the host machine to start this pod."* A stopped pod
resumes on its original host; that host's 4090 is currently taken by
another renter. Per the iteration brief, NO replacement pod was
created — that decision is Ryan's. Final state verified by read: pod
not running ($0.00/hr spend), balance [redacted] (the $0.04 drift from
[redacted-balance] is the network volume's $1.80/mo accrual; zero pod time ran).
**Session cost of Iteration 2: $0.00 of GPU time.**

**DIRECTOR'S CORRECTION (Ryan, 2026-12-28 ~19:37 HST) — LAYOUT
DEFECT, overrules the layout "passes" read below.** Ryan, verbatim:
*"If you look at his hands and the newspaper I can tell that this cut
with a scissor and never rig at elbow, shoulder."* The composite
reads as a scissor cutout pasted in — the hands/newspaper junction is
a paste, not a grip, and the arms are not articulated at the shoulder
and elbow pivots. **Defect class: layout (paste instead of
articulation).** The earlier vision-QC read in this section ("the
beat READS… no layer seams at still distance") is OVERRULED by the
director's eye: the layout does NOT pass. **Fix on record:** pose via
true pivot rotations (shoulder / elbow / wrist) with the paper
parented to the hands — plus the forward/raised-attitude forearm
variant part already logged as missing below. **Consequence for the
verdict:** the GPU integration run proceeds (it still grades the
integration step on its own), but even a technically clean
integration does NOT make Iteration 2 a PASS, because the layout it
integrates failed the director's eye.

**Layout (built on this VM, QC'd by eye — PASSES the layout read):**

- **Method:** `animator-program/rigs/render_bend_test.py`'s chain
  renderer driven with a static pose (script: `/tmp/layout/pose_zero.py`,
  pose 5). Pose (PIL degrees): upperarm_R +34 / forearm_R +6 /
  hand_R −18; upperarm_L −34 / forearm_L −6 / hand_L +18; head +4,
  crest −6, beak −2, torso +2.
- **What the rig honestly cannot strike (the missing parts, named):**
  four pose rounds established the wing parts' readable attitudes are
  exactly three — hang, raise-out (wave/shrug), and cross-down at the
  belly. T1-01's actual grip (page held UP at chest height, both
  wingtips gripping its side edges, forearms angled down to the
  counter) needs a **forward/raised-attitude forearm+hand variant
  part** that does not exist in the rig. Also missing: any **profile
  parts** (T1-01's Zero is near-profile; the rig is front-¾ only) and
  **eyelid/pupil parts** ("eyes narrowing" is carried by the card's
  painted glare, not by a poseable feature). These are rig-program
  work items, not workarounds.
- **Closest honest pose (composited):** both wingtips brought to
  center-front at belly height, fans overlapping — the cross-down
  attitude — with the crossword page placed so both fans drape over
  its top edge: he holds the page in front of him at the counter.
- **Composite recipe** (script `/tmp/layout/build_composite.py`,
  output `candidates/T1-01-layout-composite.png`, 1792×1344):
  posed character **mirrored** (the card faces viewer-right; T1-01's
  Zero faces viewer-left — mirroring also turns his painted gaze
  viewer-left, toward the wall picture; Zero has no sidedness lock
  the mirror can break — no eyepatch/monitor-class asymmetry),
  scaled ×0.57 (head height 194px vs 208 in T1-01, −7%), placed at
  (1196, 380) behind the counter; crossword page = the approved
  CROSSWORD-SHEET prop perspective-warped flat, grid portion, 165×111
  plate px at his front; his posed hand layers re-pasted OVER the
  page; the plate's own counter cutout (polygon along the glass-top
  back edge) pasted back over everything below it, so he stands
  BEHIND the counter with feet occluded, not floating.
- **Layout QC (vision, vs T1-01 of record):** the beat READS — Zero
  unmistakably at the counter, page in his wingtips, glare aimed into
  the room toward the picture wall, counter occlusion clean, no layer
  seams at still distance. Known deltas vs T1-01, all from the named
  missing parts above: front-¾ instead of near-profile; page held
  lower (at the counter, not raised to chest); page narrower than
  T1-01's big sheet (sized to the grip the rig can actually make).

**Integration stage (built, dry-run-validated, NOT yet run):**

- `workflows/sdxl-img2img-integrate.json` — img2img over the
  composite: composite → VAEEncode → KSampler (denoise token, start
  0.30) with the card on IP-Adapter (0.95, style and composition).
  **No ControlNet** — the composite IS the layout; the Phase 1 canny
  field was part of the failure. If 0.30 melts the rig's ink, drop to
  0.20 and rerun (log it).
- `run_integrate.py` — runner with the same refusal discipline as
  `run_still.py` (no card → refuse; no composite → refuse; structural
  self-checks on both wirings). Dry run assembles and validates.
- `comfy_forward.py` — the local header-adding forwarder (browser UA
  + Bearer) the template pod's auth proxy requires.
- **The exact next run, the moment the pod starts:** start
  `comfy_forward.py` with the pod's COMFYUI_PASSWORD, then
  `COMFYUI_URL=http://127.0.0.1:8189 python3 run_integrate.py
  --cards ../art/zero-cockatoo.jpg --composite
  ./candidates/T1-01-layout-composite.png --prompt "Zero at the
  counter, crossword in wing, eyes narrowing at the framed picture on
  the wall" --denoise 0.30 --seed {4217..4220}`, QC per Step 7, judge
  per Step 8, stop the pod.

**Iteration 2 verdict: INCOMPLETE — and, per the DIRECTOR'S
CORRECTION above, the layout stage does NOT pass.** The layout
composite is Ryan's approved art posed and placed (the thing Phase 1
could not produce at any weight), but it is posed by paste, not by
articulation: hands pasted onto the paper, arms not rotated at
shoulder/elbow. The director's eye caught it; the layout is
defective and the fix (true pivot posing, paper parented to hands,
forward forearm variant part) is rig-program work. Integration
stage: untested, blocked on one host GPU — and when it runs, it
grades ONLY the GPU integration step; a clean integration cannot
rescue the iteration's verdict. **The single next fix is not a graph
variable — it is pod availability:** retry the start of
`[redacted-pod]` (host GPUs free up as other renters stop), or Ryan
approves a replacement pod in a data center with 4090 stock (EU-RO-1
was LOW at Phase 1; a new pod can re-attach volume `[redacted-volume]` only
in EU-RO-1 — a pod elsewhere needs the models re-downloaded to a new
volume, ~15 min of pod time). **[Superseded: Ryan approved the
replacement pod ~19:34 HST; the run completed — see the completion
subsection below. The verdict logic stated here is exactly how it
was judged.]**

### Iteration 2 — GPU integration run (replacement pod) — COMPLETED

**Authorization:** Ryan, 2026-12-28 ~19:34 HST — "Spin a replacement
pod in EU-RO-1 on the same volume."

**Stock read (fresh, this run):** RTX 4090 POD availability —
EU-RO-1 **LOW** (also LOW: EUR-IS-1, EUR-IS-2, EUR-NO-1, US-IL-1);
CUDA 13.2 the only available CUDA line (matches the template);
secure price $0.89/hr confirmed. Create was NOT refused.

**Replacement pod:** `[redacted-pod]` ("still-maker-phase1-b") —
Secure Cloud EU-RO-1, 1× RTX 4090, $0.89/hr, image
`runpod/comfyui:4.2.1-comfyuiv0.48.0-cuda13.2` (template
`g6myiqh683`, same as the original), container disk 25GB, ports
8188/http + 22/tcp, volume `[redacted-volume]` mounted at `/workspace`.
Verified on the pod via the exec API before any generation: all four
models and both custom nodes (ComfyUI_IPAdapter_plus,
comfyui_controlnet_aux) present on the volume; ComfyUI 0.48.0 up on
127.0.0.1:18188 behind the template auth proxy; IPAdapterAdvanced
visible in object_info; checkpoint loader lists
`sd_xl_base_1.0.safetensors`.

**Infra fix (keeper note):** the repo's `comfy_forward.py` fails on
this VM — its direct `http.client` TLS to the pod proxy dies with
`SSL: WRONG_VERSION_NUMBER` because the VM's egress gateway
intercepts direct TLS; `requests` (which honors the https_proxy env)
connects fine (verified side by side: requests 200, http.client
SSLError). The run used a requests-based relay variant
(`/tmp/comfy_forward2.py`, same Bearer + browser-UA discipline) on
127.0.0.1:8189. Fold this into `comfy_forward.py` proper in a later
cleanup.

**The run (exactly as logged above):** `run_integrate.py` — card
`art/zero-cockatoo.jpg`, composite
`candidates/T1-01-layout-composite.png`, the Step 6 prompt, IP-Adapter
0.95, **denoise 0.30**, seeds **4217–4220** → outputs
`candidates/T1-01-iter2-d030-s{4217..4220}.png` (1792×1344).
Denoise 0.30 did NOT melt the rig's ink lines in any seed, so the
authorized 0.20 rerun was not triggered.

**Mechanical gate (qc_gate.py, tesseract):**
- s4217 — mech-pass (filed `-MECHPASS` copy in `scenes/approved/`)
- s4218 — **QUARANTINED, readable-text** (OCR fragments "COL",
  "Coit", "mala", "mpe", "oor" — gibberish letterforms in the
  map/basket textures; filed `-REJECTED-readable-text` in
  `scenes/quarantine/`)
- s4219 — mech-pass (`-MECHPASS` filed)
- s4220 — mech-pass (`-MECHPASS` filed)

`-MECHPASS` is the gate's mechanical label only — it is NOT
production approval, and under the director's ruling none of these
candidates may be treated as approved stills.

**Vision pass (vs the card and T1-01 of record):** the three
mech-passed seeds are near-identical (seed variance is small at
denoise 0.30 over a fixed composite). Per seed:
- **s4217 — integration CLEAN.** Zero is unmistakably himself: crest,
  black beak, red shirt, shell necklace, painted glare all intact;
  ink lines crisp, zero melt; palette unified with the plate (no
  Phase 1 beige wash-out, no fragmentation anywhere); the beat reads
  at still distance — Zero at the counter, page in front of him,
  glare into the room.
- **s4218 — integration clean on the character, but gate-quarantined**
  for the OCR text fragments above; vision concurs with the gate's
  filing (rejected).
- **s4219 — integration CLEAN.** Same read as s4217.
- **s4220 — integration CLEAN.** Same read as s4217.

**What integration did NOT fix (all layout-stage, as the director
ruled):** in every seed the wingtip fans still *drape* over the
page's top edge — a paste softened by blending, not a grip; the arms
remain unarticulated at shoulder/elbow because the composite
underneath is. Against T1-01 of record the standing deltas also
remain: front-¾ instead of near-profile; page low at the counter and
narrow instead of raised to chest height at full width; the plate's
daytime window and wall map instead of the record's dusk light and
framed yacht picture. Every one of these traces to the layout stage
and the missing rig parts — none is an integration-step failure.

**Step 8 call:**
- **GPU integration step, graded on its own: PASS.** Low-denoise
  img2img over a rig-first layout preserves the character's identity,
  ink, and locks while unifying palette and light — the exact job
  the studio model assigns the GPU. This is the first PASS any part
  of the still maker has earned, and it validates the rig-first
  split: layout by rig, integration by GPU.
- **Iteration 2 as a whole: NOT A PASS.** Per the DIRECTOR'S
  CORRECTION, the layout it integrates failed the director's eye
  (scissor paste, not articulation), and Step 8's bar includes the
  director's eye — which has already ruled. A technically clean
  integration does not rescue the iteration.
- **Next fix (unchanged, on record):** rebuild the layout with true
  pivot rotations (shoulder/elbow/wrist) and the paper parented to
  the hands, plus the forward/raised-attitude forearm variant part —
  then re-run this same integration, which is now a proven step.

**Pod end states (verified by read-back):** volume attachment to the
new pod verified (mounts: `[redacted-volume]` at `/workspace`) BEFORE the
old pod was touched; old pod `[redacted-pod]` **TERMINATED**
(read-back: gone; account pod list shows only the new pod); new pod
`[redacted-pod]` **STOPPED** (read-back: status EXITED, runtime
null). The volume and everything on it persist untouched.

**Session cost:** balance [redacted] (Iteration 2 start) → **[redacted-balance]**
(read after the stop): observed delta ≈ **$0.01** over ~35 minutes
of pod time at $0.89/hr (nominal ≈ $0.52) — Runpod's clientBalance
appears to settle on a lag for this session; the observed reads are
what's recorded here.

## Open question (unchanged from the design)

Whether Ryan has or wants a home GPU. The pipeline doesn't care —
`COMFYUI_URL` is the only difference between a rented pod and a home
card — but the answer decides where the GPU session lives.

## Cutout program - ROSTER ROLLOUT complete (2026-12-28 evening)
The clean cutout method (CUTOUT-PROGRAM.md) was generalized into
animator-program/rigs/rigbuild.py + specs.py and rolled across the
whole roster: 29 rigs built (Dig through Jackson, RIG-PLAN order),
each shipping PNG parts + JSON rig with an explicit LAYER MANIFEST
+ layered PSD, all gated (partition/rest recomposite measured;
bend + articulation poses rendered per rig in rigs/qc/). The pau
list and per-character record: animator-program/RIG-ROSTER.md.
Headline: 21 characters fully proven + Alton and the 6 Gold Stars
proven on CANDIDATE cards (Ryan's approval ruling pending); Brine
and Jackson are proven above their cropped cards (legs do not
exist in the art - not invented); Uncle Punako and Mina Cowrie are
NO ANCHOR. GPU spend $0.00 - the pod was never started; procedural
completion passed every gate. The GPU integration re-run over
rigged layouts remains gated on a Claude audit of the compositing
code + layer manifests before the pod starts (director's rule,
recorded in CUTOUT-PROGRAM.md).

## CLAUDE AUDIT of compositing code + layer manifests (2026-12-28) - NOT CLEARED
The director's audit gate (CUTOUT-PROGRAM.md amendment) was run
before any integration re-run over the rigged T1-01 layout. Full
report: animator-program/AUDIT-2026-12-28.md. Verdict: NOT CLEARED
- the pod does NOT start for this pass. Blockers: (B1) no code
reads layer_manifest - renderers re-derive order from numeric z or
hardcode it; (B2) Zero's T1-01 grip pose override is prose,
incomplete (omits the hand_L and shirt/necklace moves), and its
"forearms above the page" clause is backwards vs the code (page
sits above forearms, hands above page); (B3) the final frame is a
two-pass stack (counter restored from a boundary measured off the
rejected Iteration-2 composite, then forearms/page/hands
re-composited ABOVE the counter) declared in no manifest; (B4)
per-frame layer changes are not expressible in the data model
(pose_overrides are free text; the keyframe format carries
transforms only); (B5) run_integrate.py accepts any readable
composite - the rejected scissored layout passes all its checks.
Verified good: all 30 manifests match their parts/files exactly;
Zero's PSD read-back matches its manifest layer-for-layer; the
T1-01 frame's pixels stack as the layout scripts intend. Notes:
PSD equal-z tie pairs read back reversed vs manifests in 28/30
PSDs; unmanifested leg PNGs in gsdrums-parts-v2/ and hat.png in
yni-parts-v2/; the requests relay (/tmp/comfy_forward2.py) was
never committed and no longer exists, and comfy_forward.py still
defaults to the terminated pod. Clearance conditions are in the
audit report.

---

## AUDIT FIXES COMPLETE — AWAITING CLAUDE'S RE-AUDIT (2026-12-28, late)

All 12 blockers from Claude's external audit (NOT CLEARED) plus
NOTE 13 have been addressed in code and data. The change record is
`animator-program/AUDIT-FIXES-2026-12-28.md` (per blocker: what
changed, file+line). In short: the layer manifest is now the
contract (new `rigs/layer_manifest.py`; render_rig_v2 / rigbuild /
both PSD exporters read it; z is an index of the manifest order);
pose stacks are structured data everywhere, including Zero's grip
stack and the declared three-pass T1-01 layout stack; the counter
boundary is derived from the plate only and the overpass is masked
to the counter region; crossings are declared (R chain on top) with
no equal-z ties left; instruments are parented to the hands their
notes name (trombone slide is its own part, `prop_slide`, on
hand_L; the drum kit is declared scenery); torso accessories sit
below the head by declared rule; run_integrate.py requires an
approval record (file name + SHA-256, `approvals.json`) and caps
denoise at 0.35; run_still.py and its workflow are RETIRED;
qc_gate.py files passes into `scenes/mech-pass/`, never `approved/`.

The rigged T1-01 layout was rebuilt with the fixed code
(`still-maker/candidates/T1-01-layout-RIGGED.png`, sha256
c57c07eb…) and verified by `rigs/verify_layers.py`: 30/30 rig
contracts validate; the grip tint probe matches the declared stack
at all 149,015 opaque covered pixels (0 mismatches); 0 pixels
above the plate-derived counter boundary differ from the pass-1
composite; 30/30 PSD layer orders match their manifests.

**State: fixes complete, awaiting Claude's re-audit. The GPU gate
stays shut — no pod started, no GPU pass run.** Re-audit packet:
`animator-program/claude-audit-packet-v2/` (zip:
`claude-audit-packet-v2.zip`, 37.7 MB, 510 files — now including
part PNGs, PSDs and the plate; no internal-audit material).
Known limitation, stated in the fix log: rigbuild cannot re-run
for the 29 spec rigs until the cards are re-normalized
(`/tmp/roster/norm` was lost with /tmp); Zero's full rebuild ran
end-to-end and his parts are byte-identical.
**UPDATE (2026-12-29): limitation lifted.** Sprites regenerated
into `animator-program/rigs/norm/` by the reconstructed
`rigs/normalize.py`; all 29 spec rigs rebuilt in
`rigs/rebuild-check/` — 27 clean (11 pixel-identical), mona/ika
divergent for named reasons, shipped rigs untouched. See
`animator-program/rigs/REBUILD-RESTORE.md`.
