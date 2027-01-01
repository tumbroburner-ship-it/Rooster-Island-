# A LOVE NOTE — RENDER 1 (CANDIDATE) — Godot port + render log

**STATUS: CANDIDATE FOR RYAN'S CALL — NOT A VERIFIED DELIVERY.**
The code audit quarantined the port tooling (`godot/gen_lovenote_godot.py`,
`godot/assemble.py`) while the render was running: the generator printed
stage PASSes over unresolved camera-guard warnings, and the assembler's
shot-timing table is hardcoded literals. Per the audit ruling, every PASS
those files printed is treated as NO EVIDENCE. This log therefore rests
only on (a) timing re-verified independently from `shots.json` against
ffprobe of the actual files, and (b) a FULL inspection gate — frames
viewed from the delivered file itself, every shot. The quarantined local
files were not re-copied anywhere; the pod payload copies were left
untouched on the pod. The final call on this candidate is Ryan's.

Deliverable: `love-note-rebuild/LOVE-NOTE-RENDER-1.mp4`
1280×720, 30 fps, H.264 + AAC (Cover Take 1 master), 3720 frames,
**124.000 s exactly**, 36,306,610 bytes.
sha256 (pod) `d067ef69c0f643618ce24564617c8e624d2d753bdf18645cdc873afa59740085`
= sha256 (local download) — identical.

Gate evidence frames: `love-note-rebuild/render1-gate/` (26 frames
extracted from the delivered MP4 + 5 identification zooms).

## Stage results (evidence-based)

| Stage | Result | Evidence |
|---|---|---|
| Port to Godot shot files | DONE | 13 shot JSONs (S02–S14) validated by the engine on the pod (`--validate` clean, e.g. S02: 4 characters, 88 parts, 421 keys); S01 is plate-only by design (no performers) and was panned at assembly |
| Adapters (no downscale rule) | PASS | manifest-only adapters over the four full-res Guyz packages; on-pod sha256 gate: **109/109 part PNGs byte-identical** to the full-res parts before rendering |
| Payload gate | PASS | plate, foreground clone, handheld mic, master all sha256-present in `bundle-manifest.json` |
| Close-up windows coded numerically | DONE | per-shot windows in `godot/windows.json`, grounded from the v4 grabs (Love Note exception); S04 push-in and S06 drift executed at assembly (zoompan formula pre-tested locally: subject drift ≤2 px over the full push) |
| Render (pod) | DONE | training pod `ohemxi7ijecq1v`, Godot 4.5.1, nice −n 15 alongside LoRA training; Kai's train.py (PID 90429) verified alive before and after; pod left running for training |
| Timing verification (independent) | **PASS** | expected frame counts computed from `shots.json` (cumulative rounding) vs ffprobe of the actual segments: S01 405, S02 255, S03 90, S04 338, S05 270, S06 480, S07 270, S08 300, S09 240, S10 240, S11 210, S12 240, S13 240, S14 142 — **all 14 exact**; final = 3720 frames / 124.000 s |
| Inspection gate (full) | **COMPLETE — defects found, see below** | 26 frames + 5 zooms viewed from the delivered file |
| Spend | ≈ $0.21 attributable | ~25 min of shared-pod wall time at $0.50/hr (pod is Ryan's training pod; not stopped) |

## LoRA determination

The Godot render path consumes **no LoRA output** — it is rig animation
over the plate with the song master. BUNDLE.md already stated the render
does not depend on the pending LoRAs. The render proceeded without them;
no shot was held for a LoRA-generated asset.

## Blink status

Eye_closed cuts were present in all four Guyz packages and blink/closed-eye
states are in the render. Keone's closed eyes are clean (S03, the emotivo
shot, is all closed-eye and reads correctly). **Kainoa's eye_closed is
broken — see defect D2.**

## Heads-in-frame — proven from the rendered frames

The quarantined guard's "heads still out after guard" warnings were
measured against its own ×1.15-expanded safety box. From the actual
frames: **no performer's head is cut in any sampled frame.** S03 ✓,
S04 ✓ (hairline touches the top edge at the push end, face fully in —
matches v4's own framing), S05 ✓✓, S06 ✓ (hat crown in), S07 ✓✓,
S09 ✓, S10 ✓ (all four), S12 ✓, S13 ✓, S14 ✓.

## What passed in the frames

- Dead air is respected everywhere sampled: mouths closed in S02b, S05a,
  S06b, S09a, S10a (the W3 cluster frame: all four closed).
- Singing mouths track the vocal phrases; held notes hold open
  (S07b, S11a/b, S12); the S11 re-entry reads.
- Mouth registration is correct for Keone, Ku and Kimo at wide AND
  close-up (S03/S04/S05/S06/S09 frames).
- Grounding: feet on the floor line, contact shadows under the soles in
  the wide shots; no hover; no white fringe anywhere (parts were
  magenta-gated before the port).
- Layering: foreground mic-stand clone occludes correctly in all six
  band shots; S08's Negron silhouette composites in the arch; S02's
  Negron overlay fades in/out on the specced beats; S01's title fades
  in (Luckiest Guy, gold/navy) over the pan; S14 fades to black.

## Defects found by the gate (Ryan's call on each)

- **D1 — Kainoa's mouth variants are mis-registered at close-up
  (S12, S13).** The open/singing variant lands on his cheek, not his
  muzzle; his drawn mouth line also shows, so he reads double-mouthed.
  Green contamination pixels ride the variant's right edge, and faint
  patch seams cross his face. Ryan's condition — the mouth re-cut must
  pass at close-up size — is **not met for Kainoa in the render**,
  whatever the re-cut crew's own QC reported. (Evidence:
  `render1-gate/S12-heldnote.jpg`, `S13-closeup.jpg`,
  `zoom-kainoa-mouth.png`.)
- **D2 — Kainoa's eye_closed wrecks S14.** A giant white eye blob sits
  centre-face, a black band runs under his hat, and the cover patches
  mottle his face for the whole outro shot. S14's face is not
  presentable as-is. (Evidence: `S14a-outro.jpg`, `S14b-fade.jpg`.)
- **D3 — The handheld mic never reaches the mouth.** In every solo
  (S04, S06, S09, S12, S13) the sing pose keeps hand_R at chest/waist
  height: the mic rides at the chest/shoulder or hangs at the side
  while the mouth sings wide. The shots.json performance spec ("mic
  raised to the mouth at phrase onsets") is not met; the pose angles
  inherited from the Python staging don't lift the hand far enough.
- **D4 — Keone has no hat.** His hat state was still pending in the
  full-res package, so he performs bare-headed in every shot while
  Ku/Kimo/Kainoa wear theirs — against his approved look (panama hat
  in the opener and cards).
- **D5 — Foreground-clone stray line.** A thin horizontal plate line
  carried by the mic-stand clone crosses the performers at hip height
  in the close band shots (S05, S07, S10). Invisible at wide.
  (Evidence: `zoom-bar.png`.)
- **D6 — Part-edge debris at close-up.** Kimo's left shoulder sheds
  black/red/white flecks into the background (S07, S09); small white
  flecks at Keone's sleeve seam (S03/S04); a tiny white speck at Ku's
  nose (S06). This is debris inside the source parts (the magenta gate
  documented the speckle and left it — paper-doll rule bars
  denoising Ryan's art without his say). (Evidence:
  `zoom-kimo-shoulder.png`, `zoom-keone-shoulder.png`.)
- **D7 — Kainoa's hair edge reads torn** — jagged black shards at his
  left side in S07/S12/S13.
- **D8 — Observation, not a defect claim:** S02's Negron overlay is a
  full-frame giant face at ~50% for its ~4.8 s window — exactly as the
  Python of record specced it, but heavy. Ryan may want it lighter.

## Recommendation (for Ryan's ruling, not acted on)

The candidate is structurally complete and correctly timed, with the
sync, layering and camera work reading as specced — but D1+D2 (Kainoa's
face at close-up) and D3 (mic never raised) are performance-level
failures in the piece's climax shots. A Render 2 would need: Kainoa's
mouth variants re-registered on the muzzle + his eye_closed re-cut
(supervised-cut domain), and a stronger arm raise in the solo poses so
the mic meets the mouth. D4 needs Keone's hat cut. None of that was
attempted unilaterally; the quarantined tooling also needs an
audit-cleared replacement before any re-run.
