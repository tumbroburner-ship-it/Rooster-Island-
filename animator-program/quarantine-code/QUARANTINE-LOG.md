# QUARANTINE LOG — Muse-authored production code

Opened 2026-12-31 on Ryan's order: "Run this protocol — quarantine your code."
Protocol: read the code against the record; establish what it ACTUALLY does
versus what it claims; catch where its checks verify metrics instead of
results — before anything runs it again.

Quarantine is a MOVE, not a delete. Every file below sits under
`animator-program/quarantine-code/` at its original relative path and comes
back on Ryan's word alone. Nothing else was touched: Ryan's data (beats,
formations, palettes), the rigs, the plates, the MP4s, and the pod are
exactly where they were.

TRUSTED — audited, NOT quarantined:
- `animator-program/godot-rigs/` (repo Godot engine; 577 passing tests;
  Ryan traced its pose math himself). Not present in this local tree —
  nothing to move, nothing found against it.
- `productions/half-conch-hustle/code/half_conch_beats.py` (Ryan's reviewed
  generator of record). Audited 2026-12-31: no defect found. Note for the
  record — WPM and SUNG_WPM are both 150.0 in this file; that equality is a
  calibration artifact (both constants reproduce Ryan's hand-set sheet,
  verified by parsed-JSON diff), NOT the nullified sung rule found in the
  relayed script Ryan rejected the same day, where no calibration existed
  and the embedded screenplay itself was wrong.

---

## QUARANTINED — Half-Conch Hustle

| Original path | Evidence (one line) | Replaced by |
|---|---|---|
| `productions/half-conch-hustle/draft1-payload/run_all.sh` | The ALLDONE sin in its original form: logs each beat's rc and never checks it; prints ALLDONE unconditionally — Draft 1's stale-segment failure shipped under it. | NOTHING |
| `productions/half-conch-hustle/draft1-payload/assemble.py` | Identical twin of the Draft-2 assembler (below): hardcoded 68.9s runtime and fade times instead of data; success = a WROTE print on ffmpeg rc; manufactures zoompan "camera moves" over frozen poses. | NOTHING |
| `productions/half-conch-hustle/draft2-payload/assemble.py` | Same file as Draft-1's: hardcodes `-t 68.9` and fade points, stream-copies segments together, verifies nothing about content — the shipped film's 15% characterless runtime passed straight through it. | NOTHING |
| `productions/half-conch-hustle/draft2-payload/scripts/author_shots.py` | Authored Draft 2's broken staging FROM the Draft-1 shot JSONs (stale-input chain): single frame-wide ground-line constants (ZERO_DOOR=545, SEAT=509…) put Zero's and Paka's feet on the bar-stool row (sweep D1), and respace_booth() placed the Guyz by content width with no reference to the booth — the booth beats play to an empty booth (sweep D2). Poses held single-key per beat (sweep C1). Never frame-verified. | NOTHING — staging must be authored against the plate and the beat sheet, then frame-gated |
| `productions/half-conch-hustle/draft2-payload/scripts/guard.py` | The "camera guard" PASSed every Draft-2 beat while checking only bounding-box-in-window arithmetic from a math replica — never floor contact, never furniture, never cast presence vs the beat sheet — and it seeded its windows from Draft-1's camera.json (stale input). Seven of its PASS verdicts are contradicted by named frames in DRAFT-2-DEFECT-SWEEP.md. | NOTHING — the Godot camera-kit framings are the engine path; any future guard must inspect rendered frames |
| `productions/half-conch-hustle/draft2-payload/scripts/build_assets.py` | Bakes the bottle, map and painted contact shadows INTO the plate composites (the Draft-1 fault Ryan named: props baked, not placed by the shot), and cuts props by white-keying (min-channel) — the fringe method the defringe work superseded. Also built the first, mirrored beat-17 plate. | NOTHING |
| `productions/half-conch-hustle/draft2-payload/engine-main.gd` | A Muse fork of the trusted engine: the Draft-2 shadow patch lives only in this payload copy, never ported to or reviewed in godot-rigs; the run log's shadow-placement PASS is contradicted by the sweep's claim-vs-frame table. Forked copies of trusted code drift — this is where. | The repo godot-rigs engine, unpatched; the shadow feature returns only as a reviewed change inside godot-rigs |
| `productions/half-conch-hustle/draft1-payload/engine-main.gd`, `engine-rig.gd`, `engine-anim.gd`, `engine-shot.gd`, `engine-render.sh` | Stale snapshots of the trusted engine kept in a payload folder. The Draft-1 diagnostic proved this exact hazard: the shipped Draft-1 segment had been rendered from an earlier beat02.json than the one sitting beside these copies — payload copies and the record diverged silently. | The repo godot-rigs engine — always consumed from the repo, never from a payload copy |
| `productions/half-conch-hustle/code/stage.gd` | Unverified scaffold presenting a stage capability that does not exist: never executed, references per-character `rigs/*.tscn` scenes that were never built, hand-parses YAML with regexes, and types JSON/YAML exports as Resource. No render ever consumed it. | NOTHING — the engine's shot JSONs are the stage format |

## QUARANTINED — A Love Note

| Original path | Evidence (one line) | Replaced by |
|---|---|---|
| `love-note-rebuild/godot/gen_lovenote_godot.py` | Its own gen-report.json prints stage PASSes while its notes carry unresolved "WARNING heads still out after guard" for S04, S06, S10, S12, S13, S14 — the guard widens once (×1.12 cap), still fails, and the stage reports PASS anyway. The Draft-2 signature, verbatim. Its performance logic is mirrored from render_lovenote.py, never frame-verified. | NOTHING — the Godot port must be re-authored with a guard that fails the stage when a head is out |
| `love-note-rebuild/godot/assemble.py` | The SHOTS timing table is hardcoded as literal tuples in the code (the comment says "from shots.json"; the code does not read shots.json for them) — edit the data and the assembler silently cuts on stale timings. | NOTHING |
| `love-note-rebuild/render_lovenote.py` | The Python renderer Ryan superseded with the Godot ruling. Its loader's fixed 720×720 canvas silently dropped every part below y=720 — the full-res Guyz rendered legless — and its camera code implements only hold/pan_open while shots.json names windows it never codes. Produced no accepted render. | NOTHING (the Godot engine is the path; the port's authoring is quarantined above) |
| `love-note-rebuild/work/pod-bundle/render_lovenote.py` | Byte-copy of the above kept in a pod bundle — a stale duplicate of a superseded renderer, waiting to be run by mistake. | NOTHING |
| `love-note-rebuild/work/pod-bundle/rigs/render_rig_v2.py` | The core Python puppet renderer of the v3/vec era: rotates every part on a fixed 720×720 canvas — the canvas assumption behind the legless-puppet class of bug. | NOTHING |
| `love-note-rebuild/work/pod-bundle/rigs/layer_manifest.py` | Loader half of the same pod-bundle rig stack; kept only so the quarantined renderer above could run. | NOTHING |

## QUARANTINED — Episode 1 keyframe-engine chain (`animator-program/keyframe-engine/`)

This chain produced EP01-RENDER-v1 (121 defects), the v3 rough (rejected as
junk), and EP01-VEC-CUT (rejected: bad art, terrible Python) — every Episode 1
render Ryan has been shown from it. The traced-art approach it embodies is
dead unless Ryan revives it.

| Original path | Evidence (one line) | Replaced by |
|---|---|---|
| `render_ep01_vec.py` | The vec-cut renderer: consumed a vector library the source audit proved was traced from 720px canvas cuts (VTracer, 18-color cap) — its "fails loud" discipline was real, and it still shipped a cut Ryan rejected on sight. | NOTHING |
| `render_ep01_vec-pre-pass2.py` | A pre-edit backup of the above left sitting beside the live file under a near-identical name — the stale-input hazard as a filename. Its render was already dead by Ryan's order. | NOTHING |
| `render_ep01.py` | The v1 renderer: still blocks rendered as 2× cover-cropped plates with zoompan moves — the stills-with-fake-camera path behind RENDER-v1's 121 defects. | NOTHING |
| `render_ep01_cartoon.py` | The v3 renderer core: blocks without a pose track fall through to "the proven stills path" — a silent still fallback inside a performance renderer. | NOTHING |
| `render_ep01_v3.py` (+ `frag_swap.py`, `frag_fastpose.py`, `frag_vehicle.py`, `frag_orchestrate.py`, `patch_v3.py`) | The v3 build and its fragments. frag_swap documents conforming a character's track to half speed by desk ruling; frag_vehicle's render_held_block ships HELD stills for vehicle blocks — held pictures past the sync draft, against the Master's main rule. The v3 rough was rejected and its cache deleted on Ryan's order. | NOTHING |
| `render_ep01_resume.py` | Resume wrapper for the v1 renderer — exists to restart a rejected render path without re-auditing it. | NOTHING |
| `keyframe_engine.py`, `build_ep01_keyframes.py`, `build_posed3.py` | The authoring engine: infers timings and poses from beats; its inferred pose tracks were never frame-verified and fed every rejected cut above. POSED3's output was the direct input to the vec cut. | NOTHING — beats come from Ryan's generator of record; staging is authored and frame-gated |
| `coverage_author.py` | "Data-only edits" to POSED3 and vec_chain_data.json that authored pose tracks and placements for the fail-loud blocks — unverified staging authorship in the same chain. | NOTHING |
| `stockpile_build.py` | Assigns approved stills into gap blocks — a still-substitution path, barred past the sync draft by the Master's main rule. | NOTHING |
| `camera_guard.py` | Subject-safe camera tracks computed blind for the Python renderers (its own docstring: the renderers' cameras "never look at where the subjects actually are"); its consumers are all quarantined and its method — bbox arithmetic, no rendered-frame inspection — is the one that kept passing broken framing. | The Godot camera-kit; any future guard must inspect rendered frames |
| `seam_pass.py`, `finish_pass.py`, `finish_parallel.py` | Post-passes built to finish roughs — finish-on-final-only is the doctrine, and finish_parallel writes its CHUNKS-DONE marker when the output file merely exists. Their only inputs were this chain's rejected renders. | NOTHING |
| `final_chain.sh` | Header claims it "logs FINAL-DONE when EP01-PAKAS-GAMBIT-ROUGH.mp4 probes clean" — the "probe" is an ffprobe duration print. A metadata check wearing a QC claim. | NOTHING |
| `prep_vehicle_layers.py`, `prep_vehicle_layers_r.py` | Layer prep for the held-vehicle blocks quarantined with frag_vehicle. | NOTHING |

## QUARANTINED — Episode 2 / vehicle prototypes (`animator-program/`)

| Original path | Evidence (one line) | Replaced by |
|---|---|---|
| `render_ep02_animatic.py`, `render_ep02_fullset.py` (+ `build_ep02_commands.py`, `build_ep02_fullset_commands.py`) | Stills renderers: zoompan over cover-cropped plates, GAP blocks rendered as slates. Honest as animatic tests in their day; as render drivers their method is barred past the sync draft, and the fullset's command builders exist only to feed them. | NOTHING |
| `seq_launch.py`, `seq_proto.py` | Vehicle sequencer prototypes (cream-keyed plate art, spring-lag camera): produced chase test clips, never validated as production, and keying is the fringe method superseded by the defringe protocol. | NOTHING — chase craft lives in the Master (C1–C11) and the Godot path |

---

## CLEARED — audited, left standing, with the basis stated

- `productions/half-conch-hustle/draft2-payload/run_all.sh` — CLEARED as a
  process driver only: its claims are the ones it keeps (clear stale outputs,
  sha256-verify the rigs folder, validate-then-render, fail-fast with the
  beat named, ALLDONE only after every rc=0 and the file exists — all verified
  in the code). LIMITATION, stated plainly: its ALLDONE certifies process
  success, never picture quality; it contains no visual check and must never
  be read as one. It is also inert in practice — the assemble.py it calls is
  quarantined above.
- `productions/half-conch-hustle/draft2-payload/scripts/replica.py` and
  `draft1-payload/fix2/replica.py` — CLEARED: diagnostic replicas of the
  engine transform math; the beat-2 diagnostic frame-verified this math
  against the engine to 1px, and the Draft-1 replica is the tool that PROVED
  the stale-segment mismatch. They render nothing. (replica.py hardcodes the
  draft1-payload rigs path — noted; diagnostic use only.)
- `love-note-rebuild/godot/run_all.sh` — CLEARED as a process driver with the
  same limitation as the Draft-2 driver: checksum gate, stale-frame clearing,
  per-shot frame-count checks (a real, if partial, content check), fail-fast.
  Inert in practice — the generator and assembler it drives are quarantined
  above.
- `love-note-rebuild/godot/gen_s01.py` — CLEARED: a plate-only pan for the
  performer-less intro; asserts its plate's size, makes no staging or quality
  claim, and its math matches its docstring. Inert within the quarantined
  port pipeline.
- `animator-program/keyframe-engine/assembly/assemble_ep01.py` and
  `assembly/build_manifest.py` — CLEARED: the assembler faithfully implements
  Ryan's assemble-only-the-rendered-blocks ruling (the delivered vec cut's
  143-of-176 block accounting matches it), and the manifest builder reads
  what it says it reads. Both are inert — their only renderer is quarantined.
- `animator-program/keyframe-engine/framecheck.py`, `guard_compare.py` —
  CLEARED: extraction/comparison diagnostics; they report, they do not
  certify.
- `animator-program/keyframe-engine/check_hut_calibration.py` — CLEARED with
  limitation: a calibration harness whose motion checks are pixel-delta
  metrics; useful as a signal, never as a verdict.
- `animator-program/keyframe-engine/prep_vehicle_geom.py` — CLEARED: a
  ring-scan measurement tool; produces data, not pictures.
- `animator-program/build_v2.py` — CLEARED: assembles existing chase clips in
  Ryan's own explicit block order; claims nothing more.
- `animator-program/slicer.py` — CLEARED: beat-grid analysis only; its one
  fallback (a style-map BPM estimate) prints a loud warning when used — the
  honest pattern the quarantined code should have followed.

Out of scope for this pass (not render/picture code): `keyframe-engine/
dub-work/` (voice/audio), the `camera-guard-proofs/` and `seam-proofs/`
harnesses, `draft2-payload/work/` (pod transfer helpers),
`extract_ep02_beats.py` / `validate_ep02.py` / `test_fastpose.py` (data and
test utilities), and the full-res/vector tooling (audited under their own
gates — magenta, palettes, mouth variants).

---

## What render capability remains standing — the honest statement

- **The repo Godot engine (godot-rigs) is the only render path standing.**
  It is trusted, tested, and it is the engine both Half-Conch drafts and the
  Love Note port were supposed to be feeding. It consumes shot JSONs and
  rig.v2 packages. Nothing in this quarantine touches it.
- **No Muse-authored authoring, staging, guard, assembly, or driver code
  remains in service.** The two hardened shell drivers that survived audit
  are process orchestrators whose key inputs (assemblers, generators) are
  quarantined — they cannot produce a film as they stand, and their
  completion lines must never again be read as quality verdicts.
- **The in-flight Love Note Godot render is affected**: its shot generator
  and assembler were quarantined mid-flight by this action (the pod's own
  payload copies were not touched, per orders — but the local code of record
  for that render now lives here, and the render's output, if it completes,
  was authored by a generator whose own report prints PASS over unresolved
  out-of-frame-head warnings; it must be frame-gated beat by beat before
  anyone calls it a delivery).
- Beats generation (Ryan's generator), the rigs, the palettes, the magenta
  gate, and the mouth/eye variant work are untouched and standing — they
  were audited under their own protocols and are not render drivers.
- Any future render therefore needs, before it runs: staging authored
  against the plate and Ryan's beat sheet (not derived from a previous
  draft's JSONs), and a delivery gate that watches the assembled film —
  every beat, every character the sheet calls for, present and grounded on
  screen. Code that cannot pass that gate does not get written back into
  service from this folder without Ryan's word.
