# Audit 5 — REPO COMPLETENESS (2026-12-30)

Scope: local `animator-program/` tree vs GitHub main
(tumbroburner-ship-it/Rooster-Island-), checked against the live repo
tree (GitHub API tree listing, read as text) with byte-size matching
for the headline files, using `animator-program/repo-push-staging/`
and `REPO-PUSH-MANIFEST.md` as the push references. Read-only.

## Verdict: FAIL — the chain is current on main; the newest finished work is not

Everything the episode renders from today is on main and current.
Everything built in the last few hours — the seven new vector packages,
their build tool and report, the pose-coverage report, the proof-fix
evidence and the new proof frames — is local only.

## Confirmed ON main, byte-size-identical to local

- `animator-program/ANIMATION-MASTER.md` — 23,178 (incl. P1–P4)
- `animator-program/keyframe-engine/render_ep01_vec.py` — 36,785
- `animator-program/keyframe-engine/vec_chain_data.json` — 10,112
  (the plate-mapped version: 159 block plates)
- `animator-program/keyframe-engine/PLATE-MAPPING-REPORT.md` — 8,019
- `animator-program/keyframe-engine/BEATS-AUDIT-MOUTH-FACE-TONE.md` — 20,386
- `animator-program/keyframe-engine/FLAP-TRACK.json` — 12,572
- `animator-program/keyframe-engine/ep01-keyframe-script-POSED3.json` — 284,411
- Also present on main: the rest of the chain set (keyframe_engine.py,
  build_posed3.py, build_ep01_keyframes.py, seam_pass.py,
  EP01-VECTOR-CHAIN-REPORT.md, vector-chain-verify-report.json), the
  original 8 vector packages, Zero's proof-fix files (rig JSON, parts,
  palette, re-traced SVGs, inpaint_underlap.py), the 24 v2 backdrop
  plates + street-day-v2 + the plate swap, the portal (jobs, ledger,
  scripts, workflows), and the studio rigs in the repo's flat layout
  (`studio/rigs/<char>.rig.v2.json` + `<char>-parts-v2/`).

## NOT on main — finished local work, by file/group

1. **The seven new vector packages — 244 files.** Tree searches for
   `vector-library/ika`, `vector-library/mona`, `vector-library/yni-green`
   return nothing on main.
   - `animator-program/vector-library/ika/` — 26 files
   - `animator-program/vector-library/mona/` — 24 files
   - `animator-program/vector-library/town/` — 23 files
   - `animator-program/vector-library/keone/` — 66 files (the package
     pre-existed as a turnaround library; the 33 rig-parts SVGs +
     refreshed stats/palette from today's build are the new work)
   - `animator-program/vector-library/yni-green/` — 35 files
   - `animator-program/vector-library/yni-red/` — 35 files
   - `animator-program/vector-library/yni-yellow/` — 35 files
2. **The package build tool + report — 2 files.**
   - `animator-program/vector-library/_tools/build_missing_packages.py` (10,011 bytes)
   - `animator-program/vector-library/_tools/PACKAGE-BUILD-REPORT.md`
3. **Pose coverage report — 1 file.**
   - `animator-program/keyframe-engine/POSE-COVERAGE-REPORT.md` (21,055 bytes)
4. **Proof-fix evidence — 58 files, 5.2 MB.**
   - `animator-program/keyframe-engine/proof-fix/` (PUSH-MANIFEST.md,
     paint-result.json, diag/, backup-parts/, oldset/)
5. **New proof frames — 21 files.**
   - `animator-program/keyframe-engine/proof-block/` (the re-render
     session's frame-*.png / shoulder-*.png / wing-*.png / zero-*.png
     set; no `proof-block/` path exists on main at all)
6. **This audit set** — `animator-program/audits/2026-12-30/` (6 files,
   written by this audit; push with the rest).

## Standing backlog (from REPO-PUSH-MANIFEST.md — unchanged by today)

- Tranches 2–5 of the full inventory push remain open (~6,059 files
  inventoried; only tranche 1 + today's targeted pushes have landed).
- 17 files are size-blocked over GitHub's 25 MB web-upload limit
  (largest: OPENER-MASTER-FINAL.mp4, 94.7 MB) — route (LFS vs git
  client) is still Ryan's open call.
- The deleted `scenes/` inventory (1.6 GB, recoverable trash, expires
  2027-01-29) still has to be pushed from the trash copy before expiry;
  the Ep2 / tie-in / motion / polish stills exist only there.
- Layout note: the repo stores studio rigs flat
  (`studio/rigs/<char>.rig.v2.json`); the local tree and the renderer
  use per-character folders (`studio/rigs/<char>/<char>.rig.v2.json`).
  Content for the pushed rigs matches; the folder restructure is a
  pod-side step each session until the repo layout is settled.

## Fix queue implied (push list for the parent, ≤40 files per batch)

1. Seven packages (244 files, ~7.3 MB total) — batches by character.
2. `_tools/build_missing_packages.py` + `PACKAGE-BUILD-REPORT.md`.
3. `POSE-COVERAGE-REPORT.md`.
4. `proof-fix/` (58 files) and `proof-block/` (21 files).
5. This audit folder.
6. Then the standing tranches 2–5 and the size-blocked route, per
   Ryan's calls.
