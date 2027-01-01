# Half-Conch Hustle — DRAFT 2 Sync Run Log

**Deliverable:** `DRAFT-2-SYNC.mp4` — 1280×720, 24 fps, H.264 + AAC, **68.900 s exactly**
**Pod copy sha256:** `87486803053dc2e5cfb2ec2ff1256d1194fe4df589b596af2f0118bb3fbadf0b`
**Local copy sha256:** `87486803053dc2e5cfb2ec2ff1256d1194fe4df589b596af2f0118bb3fbadf0b` — **MATCHES the pod copy.**
**Run:** RunPod pod `ohemxi7ijecq1v` (training pod), CPU only, `nice -n 15`, RunPod API exec only.
**LoRA training undisturbed:** train.py confirmed alive before the run, during, and after
(the queue advanced characters on its own schedule throughout; no draft process touched the GPU).

Payload of record: `draft2-payload/` (shots, scripts, engine patch, driver, camera files).
Driver: `draft2-payload/run_all.sh` — checksum-verified the rigs folder before rendering,
cleared `out/`, validated all 16 engine shots before rendering any, fail-fast per beat with
rc checks, ALLDONE printed only after every beat rc=0 and the assembled file existed.
Header comment records that beats 1 and 18 are plate holds by design (rigs [] on Ryan's sheet).

## The ten mandated fixes

1. **ART — PASS.** Render consumed ONLY `draft2-payload/rigs-fullres/` — the post-magenta-gate
   adapter set, manifest-only adapters over the full-res packages. The driver verified the
   folder against `rigs-fullres.sha256` (134 files) before rendering; all OK.
   Checksum sample (sha256, identical to the full-res package parts):
   `checksum-verification.json` (127/127 PNGs byte-identical) in MAGENTA-GATE-REPORT.md stands
   as the verification record; sample lines from this run's driver output:
   kainoa-parts/brow_L.png OK, kainoa-parts/brow_R.png OK, kainoa-parts/eye_L.png OK …
   (full 134-line OK list in the pod render log). The retired downscaled set in
   `draft1-payload/rigs/` was not read by the render (it carries RETIRED.md).
2. **MAGENTA GATE — PASS (as ordered).** Gate stood open per MAGENTA-GATE-REPORT.md; no
   settled cut question was re-opened. Paka's torso patch is the betting book; board grain
   is the boards' own and was left as-is.
3. **PLATES — PASS.** bg_int.jpg / beat01.jpg (exterior) / bg_int_flip.jpg / beat18.jpg rebuilt
   from the source plates with the white border cropped out before scaling. Edge-column check
   on the shipped plate files: white fraction **0.0** in the outer columns and top rows of all
   four (builder: `draft2-payload/scripts/build_assets.py`, edge report in its output).
   Book (map) and bottle sit ON the booth table's surface plane with painted contact shadows —
   implemented as part of the foreground table composite (see 4), verified in the beat-2 frame.
4. **BOOTH — PASS with staging deltas (below).** The booth table is a `foreground_layers`
   cutout from the interior plate (polygon over the table slab + pedestal, magenta-checked);
   the seated Guyz render BEHIND it. The four Guyz were respaced by real body width at bench
   depth — content spans (frame px, no overlaps): beats 2/3/4 keone 84–367, ku 377–642,
   kimo 652–889, kainoa 899–1177. Seated scale measured from the seat line (frame y 509),
   not from feet.
5. **SHADOWS — PASS.** `main.gd` patched: per-character shadow sprites layered between the
   background and the bodies (z −3000 band), floor-locked at the shot's ground line following
   the soles' centre-x; tight dark core + wider soft ellipse; Multiply blend; floor-tinted
   (soft tint (0.52, 0.40, 0.33), core (0.36, 0.26, 0.19) — never pure black); scaled by the
   character's depth scale; when `__dy` lifts a character the floor shadow stays at the floor
   line and shrinks/fades with lift height. Seated characters additionally get a soft seat
   shadow at the seat line under the hips. Patched file saved as
   `draft2-payload/engine-main.gd` (original preserved alongside as the pre-patch copy in the
   payload's engine set). **FLAGGED: the patched main.gd is owed back to the repo
   godot-rigs project** (it currently lives in the pod clone at
   `/workspace/repo/animator-program/godot-rigs/src/main.gd`, backup
   `main.gd.draft2-backup` beside it).
6. **DRAW ORDER — PASS.** Every shot JSON authored farthest → nearest (engine draws in list
   order); eyeball-verified in the booth and standoff frames (see Verification).
7. **PACKAGE — PASS.** The wrapped package's parent bbox in Zero's `carry` layer state was
   corrected from [330,545,520,811] (Draft-1 adapter values) — it now sits at his hand/side;
   in the beat-15 and beat-17 frames it reads at his hip/hand, NOT across his leg.
   prop-offsets.yaml remains Ryan's record; the delta is this bbox correction, logged here.
   Beat-15 reach re-solved with the Master's two-link IK at authoring (baked as FK keys):
   Paka `__dx` +5.4 on keys t≥0.8; her hand pivot lands at frame (468.1, 424.1), inside the
   package stage rect [442.0, 366.4, 546.5, 512.7] — a valid grip (y 15 px above rect centre).
8. **DRIVER — PASS.** Hardened `run_all.sh` in the payload (see header above). One launch
   failure occurred and was caught by the log: the first launch hit "Permission denied"
   (tar had stripped the exec bit); relaunched via `bash run_all.sh` — no beat had rendered
   under the failed launch, and the driver's own clear-out + validation ran before beat 1.
9. **CAMERA — PASS.** Guard re-run on the new staging (`draft2-payload/scripts/guard.py` →
   `camera.json` + `guard-report.json`): all 16 engine beats PASS, window-only adjustments —
   beat 3: end_scale 0.84→0.88, centre (541,336)→(631,391); beat 9: centre →(525,295)
   (effective window unchanged after assemble clamping); beat 11: end_scale 0.70→0.733,
   centre →(469,295); beat 16: centre →(538,338). All other beats unadjusted.
10. **ASSEMBLY — PASS.** Draft-1 recipe with the NEW renders: per-beat camera filters from
    camera.json, Mango's Tension at 0.85 with 2 s fade-out, beat 18 dimmed interior hold,
    fade to black over the last 1.0 s, total exactly 68.900 s.

## Amendment 1 — __dy per Guy (recomputed against the new staging)

Seat line (frame) 509; booth ground 610; scale ≈0.52–0.53. Values are master units in the
shot JSONs' `__dy` channel, set per character in every booth beat:

| beat(s) | keone | ku | kimo | kainoa | notes |
|---|---|---|---|---|---|
| 2/3/4 (seated) | +66.3 | +110.0 | +129.1 | +36.0 | hips → seat 509 |
| 7 (seated) | +133.6 | +176.0 | +199.1 | +85.0 | hips → seat 509 at beat-7 offsets; paka +58.8 (soles → 615) |
| 12 | +58.0 standing | +110.0 | +129.1 | +36.0 | keone soles → ground 610; others seated |
| 13/14 | +58.0 | −1.9 | +107.1 | +36.0 | keone/ku/kimo standing (soles → 610); kainoa seated |

Standing beats: paka +21.0 (beats 5/6/10, soles → 595); zero +21.6 (beats 8/9/11, soles → 545);
beat 15: zero +99.8, paka +7.8 (soles → standoff 588), keone +67.6, kimo +67.1, ku −39.7
(soles → 565), kainoa +41.9 (hips → stool seat 487); beats 16/17: zero +99.8, paka +7.8 (→ 588).
Verified in the rendered beat-2 frame: hips meet the seat line — the table occludes the leg
geometry but the hip line was set numerically from the measured hip pivots, and the visible
thigh roots meet the table edge at the seat line; no hover is being hidden.

## Verification (delivery gate — frames inspected)

- **Beat-2 frame — PASS.** Guyz behind the foreground table; no body overlap; book (map) and
  bottle seated on the table surface with contact shadows; no white pockets at the arm bays
  (magenta-gate repairs hold at render); plate art fills the frame edges. Ku's tail tip hangs
  below the table's left edge (root occluded by the table) — identified numerically as ku's
  tail part; it is his own rest-pose tail, noted here rather than hidden.
- **Standing beats — PASS.** Beat 15 frame: Paka's reach lands on the package; Paka and Zero
  feet on the floor with shadows under the soles; Guyz depth order reads correctly.
  Beat 17 frame (final film, t=59.5): Paka/Zero grounded, package at Zero's side.
  Beat 14 frame (final film, t=47): standing Guyz soles on the floor line, Kainoa seated at
  his table with bottle + map.
- **Amendment 2 (draw-order eyeball) — PASS.** Booth frames: each body sits behind/in front
  of its neighbours per bench depth (list order farthest → nearest confirmed visually in
  beats 2, 14, 15). No re-render for order was needed.
- **Amendment 3 (shadow placement) — PASS.** Floor shadows sit under the soles at the floor
  contact point only. No shadow is painted across the table or the seats: seated figures'
  seat shadows fall at the seat line behind the table (occluded by it), and their floor
  shadows fall at the floor line under their feet. On the dark floorboards the multiply
  shadows read subtle — present and correctly placed, deliberately not theatrical.
- **Edge-column check, final MP4 — PASS.** Sampled t=8.0 (beat 3), t=47.0 (beat 14),
  t=59.5 (beat 17): white fraction 0.0 in left/right edge columns (and top rows at 8.0/47.0).
- **Duration/format — PASS.** 68.900 s, 1280×720, 24 fps, H.264 + AAC (ffprobe).
- **sha256 pod vs local — PASS.** Both `87486803053dc2e5cfb2ec2ff1256d1194fe4df589b596af2f0118bb3fbadf0b`;
  the delivered local file is byte-identical to the pod's assembled film. A beat-2 frame
  extracted from the LOCAL file was inspected as the last check and matches the pod frames.
- **Training undisturbed — PASS.** train.py alive before, during and after; by the final
  check the queue had advanced to Kai (last in the queue) on its own schedule.

## Corrections made during this run (gate repairs, not just item repairs)

- **Beat-17 plate orientation:** the first Draft-2 build mirrored the whole interior plate
  for beat 17 (booth/bar swapped sides for one beat). Audit against Draft 1 showed its
  "bg_int_flip" is NOT mirrored — it is bg_int with the map drawn upside-down (diff confined
  to the map patch, x 544–735, y 417–562). The plate was rebuilt to the Draft-1 construction
  (corrected diff: x 545–734, y 421–548), beat 17 re-rendered, film re-assembled; the
  re-check frame (t=59.5) confirms the room matches every other interior beat.
  `build_assets.py` carries a comment recording the correction.

## Staging deltas vs formations.yaml (Ryan's record stands; deltas logged here)

- The booth row is respaced across the full frame width (see fix 4 spans). At full-res body
  widths the four Guyz cannot physically fit the plate's corner booth without overlap;
  fix 4's no-overlap rule governed. Keone lands on the booth bench itself; Ku/Kimo/Kainoa
  read seated along the bar-side stools/bench line at the same seat height (509). Their
  foreground table is centred on the group (beats 2/3/4 centre (545,488); beat 7 (770,488);
  beat 12 (620,488); beats 13/14 (945,488), where Kainoa is the seated one).
- Beat 15: Kainoa seated on a bar stool (seat 487) per the standoff formation's
  "Kainoa seated-watch"; the other Guyz step forward at the back line (565).

## Known gaps (honest, unchanged from Draft 1 unless noted)

- No dialogue voices, no mouth flap, no blink — adapter manifests carry no state variants;
  Medium Rare's beat-18 line remains silent under the music; Alton's sung vocal absent
  (Suno quota to 2027-01-25). The music mix is the Draft-1 recipe.
- Guyz' arms stay at rest in most beats (degenerate arm geometry in Kimo/Ku/Kainoa rigs —
  magenta-gate advisory); entrances are slides, not walk cycles. Engine remains FK-only;
  IK is applied at authoring (beat-15 reach).
- Board paper grain remains in the fills (the boards' own; paper-doll rule — not denoised).

---
**QUARANTINE NOTICE (2026-12-31):** this run's assembler (`draft2-payload/assemble.py`), shot authoring (`scripts/author_shots.py`), camera guard (`scripts/guard.py`), asset builder (`scripts/build_assets.py`), and the patched engine copy (`engine-main.gd`) were QUARANTINED under Ryan's code-audit protocol. Do not run them. `run_all.sh` survived audit as a process driver only — its ALLDONE certifies process success, never picture quality. See `animator-program/quarantine-code/QUARANTINE-LOG.md`.
