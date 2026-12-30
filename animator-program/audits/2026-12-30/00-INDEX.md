# Audit sweep — 2026-12-30 — SUMMARY INDEX

Five read-only audits over the Rooster Island repo state. Nothing was
changed; the only files written are these reports. Verdicts first:

| # | Audit | Verdict |
|---|---|---|
| 1 | Chain vs Master | **PASS on construction, FAIL on coverage** — renderer obeys every Master rule; 121/176 blocks fail loud by design; one wiring defect (RIG_TO_LIB) |
| 2 | Packages vs P1–P4 | **FAIL** — P1 passes all 15 packages; P2 fails every sleeved character except Zero; P3 applied only to Zero; P4 fails 6 of the original 8 on unanchored colors, passes the 7 new builds |
| 3 | Plates | **PASS** — 0 referenced-plate failures (17 plates, 159 blocks); 6 upscale softness warnings; 66 unreferenced plates on disk are stock, not defects |
| 4 | Portal state | **PASS (vacuous)** — ledger exact, no early unlocks, no DONE-without-audit; also no job has ever run |
| 5 | Repo completeness | **FAIL** — chain files current on main; 244 package files + tool/report + proof evidence are local only |

## The five things that matter most

1. **One dict unblocks 19 blocks.** `render_ep01_vec.py`'s `RIG_TO_LIB`
   still wires only 8 rigs. The mona/town/ika/YNI packages are built
   and part-complete on disk; wiring them (verified in-memory) moves
   perform 33 → 37 and clears 19 package-gate failures onto ordinary
   desk items. (Audit 1 §7, Audit 2)
2. **The cast pass is the biggest single fix.** Sleeve carry (P2) and
   underlap (P3) exist only for Zero. Ron Rico's rig notes document
   his own shoulder wedge; all four Guyz wear their sleeves in their
   shirt parts. The pod cast pass (`inpaint_underlap.py --apply
   --carry-sleeves`) closes both rules for the cast — then push the
   results. (Audit 2)
3. **Palette anchors are the recurring defect class.** Brine's cream,
   Country's and Ron Rico's and Jackson's eye yellows, Dig's head
   dark, Erv's tank tone — and even Zero's torso tone (#c5816c,
   dist² 2852, the worst flag in the census) — are unanchored. The
   seven new packages were built anchor-first and are clean; the
   original 8 need the same pass. (Audit 2)
4. **Coverage is now ordinary desk work, fully enumerated.** 121
   fails = 38 placements + 26 package-gate (19 clear via item 1) +
   22 speaker pose tracks + 14 characterless-not-established +
   10 inserts + 6 plates + 5 ensemble. Plus the FLAP-TRACK re-slice
   (409.4 s of windows clipped) before any honest full render.
   (Audit 1 §6, §4)
5. **Finished work is piling up locally again.** 244 package files,
   the build tool and its report, POSE-COVERAGE-REPORT, proof-fix
   evidence and the new proof frames are not on main. Under the
   straight-to-GitHub rule they push now, in ≤40-file batches.
   (Audit 5)

## Smaller findings worth not losing

- The underlap/palette tools can't run on this VM (vtracer missing
  from system python and the venv) — desk-side verification of P3/P4
  is impossible until that's installed. (Audit 2)
- YNI studio rig notes still say "NAMES-UNRULED" after Ryan's
  2026-12-30 name ruling; `vector-library/MANIFEST.md` lacks the
  seven new packages. (Audit 2)
- `audit_plates.py` checks aspect only — plate *emptiness* has no
  automated check. (Audit 3)
- The portal's audit gate has never been exercised by a live job;
  first end-to-end run (START → DONE → AUDIT → PASS) is the real
  test. (Audit 4)
- Repo stores studio rigs flat; local tree/renderer use per-character
  folders — a standing pod-side restructure step. (Audit 5)
