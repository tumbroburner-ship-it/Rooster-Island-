# Audit 2 — PACKAGES vs P1–P4 (2026-12-30)

Scope: every character package in `animator-program/vector-library/`
against the Master's PUPPET CONSTRUCTION rules (ANIMATION-MASTER.md,
"P1–P4"). Read-only; nothing changed.

Packages on disk: **15 with rig-parts** — zero, dig, brine, erv,
jackson, paka, ron-rico, country, ika, mona, town, keone, yni-green,
yni-red, yni-yellow. Plus turnaround-only libraries for **boar** and
**dog** (0 rig-parts; not Ep1 chain rigs).

**Completeness (all 15): PASS.** Every part named in each studio rig
JSON exists as `vector-library/<lib>/rig-parts/<part>.svg` — 0 missing,
0 extra, verified part-for-part this audit (21/21 zero … 33/33 each
YNI package).

## Verdict summary

| Package | P1 layer | P2 sleeve | P3 underlap | P4 palette |
|---|---|---|---|---|
| zero | PASS | PASS | PASS | PARTIAL |
| dig | PASS | n/a | FAIL | FAIL |
| brine | PASS | n/a | FAIL | FAIL |
| erv | PASS | n/a (tank) | FAIL | FAIL |
| jackson | PASS | n/a (wrap) | FAIL | FAIL |
| paka | PASS | n/a | FAIL | MARGINAL |
| ron-rico | PASS | **FAIL** | FAIL | FAIL |
| country (cat) | PASS | n/a | FAIL | FAIL |
| ika | PASS | **FAIL** | FAIL | PASS* |
| mona | PASS | n/a | FAIL | PASS* |
| town | PASS | n/a | FAIL | PASS* |
| keone (yni) | PASS | **FAIL** | FAIL | PASS* |
| yni-green (Ku) | PASS | **FAIL** | FAIL | PASS* |
| yni-red (Kimo) | PASS | **FAIL** | FAIL | PASS* |
| yni-yellow (Kai) | PASS | **FAIL** | FAIL | PASS* |

\* P4 for the seven new packages is PASS by build record (anchor
enforcement inside `build_missing_packages.py`, anchors recorded in
each `palette.json`); an independent `--palette-check` re-run was not
possible on this VM (see P3 note).

## P1 — limbs ride above the body: PASS, all 15

Measured from each studio rig's `layer_manifest.rest_z_order_back_to_front`:
in every package, all six arm-chain parts (upperarm/forearm/hand, L+R)
sit above `torso` and above any garment part. Examples: zero torso z=4,
shirt z=8, arms z=10–15; ronrico torso 8, shirt 9, arms 10–15; the four
YNI rigs torso 7, shirt 8, arms 9–14.

## P2 — the sleeve belongs to the arm: FAIL for every sleeved character except Zero

- **zero: PASS.** Rig JSON notes document the carry verbatim (sleeves
  cut from the shirt along the shoulder seam into the upperarm parts —
  R 9,457 px, L 6,926 px, his own pixels relocated; armhole floored).
- **ron-rico: FAIL, self-documented.** His rig JSON carries the note
  "SHOULDER WEDGE: at raises beyond ~45 deg a small background wedge
  opens under the shirt sleeve (the sleeve is shirt art; the arm
  rotates out from under it)." The tool's carry detection measured his
  sleeves at 8,247 L / 5,424 R px — present, uncarried. Fix catalogued
  in his rig notes, not done.
- **ika: FAIL.** He has a `shirt` part (green shirt tones anchored in
  his new palette); no sleeve carry is recorded anywhere in his rig
  notes or the build report.
- **keone / yni-green / yni-red / yni-yellow: FAIL.** All four wear
  shirts; yni-red's rig notes state the shirt claim "is traced around
  the two panels and sleeves" — i.e. the sleeves live in the shirt part,
  the exact configuration P2 bans. No carry recorded for any of the four.
- n/a (no sleeves in the art): dig, brine, erv (tank top), jackson
  (wrap), paka, mona, town, country.

## P3 — every part carries its underlap: FAIL, cast-wide except Zero

- **zero: PASS.** Applied and measured: `keyframe-engine/proof-fix/
  paint-result.json` — torso +10,805 px, upperarm_R +5,384, upperarm_L
  +3,531, plus the sleeve-vacated torso floor (PUSH-MANIFEST: torso
  completion total 28,246 px). Post-fix wedge metric was 0 px at every
  angle ±70° in the fix session's verification.
- **All other 14 packages: FAIL.** No APPLIED record exists for any of
  them — no `underlap_completion_px` in any rig JSON or
  rig-parts-stats, no paint results on disk. The cast-wide
  `inpaint_underlap.py --apply --carry-sleeves` pass has not landed
  locally (it is the pod session's step 4, still owed at audit time).
- **Tooling gap found:** the census cannot be re-run on this VM —
  `inpaint_underlap.py` dies at import (`ModuleNotFoundError: vtracer`)
  under both the system python3 and `animator-program/.venv`. The only
  underlap artifact on disk, `_tools/underlap-report.json`, is
  palette-check output for the original 8 characters only; no dry-run
  census file exists for any character, and none at all for the 7 new
  packages.

## P4 — the palette carries the character's own colors

Evidence: `_tools/underlap-report.json` (`--palette-check` output,
original 8) and the new packages' build record
(`_tools/PACKAGE-BUILD-REPORT.md` + `anchors_added_2026-12-30` in each
new `palette.json`). The checker lists modal part colors with no exact
palette anchor; graded here by distance² to the nearest anchor
(≤~150 = sampling noise; ≥1000 = a real unanchored color).

- **zero: PARTIAL.** The face — the original defect — is fixed: head /
  beak / crest modal colors now sit within dist² ≤102 of the anchors
  added from his card (#fae5a9 eye yellow, #6d5f52 beak grey, #faaa3b
  crest orange). But his torso carries an unanchored body tone
  (#c5816c vs nearest anchor #e9a358, dist² 2852) — the largest single
  flag in the whole census.
- **brine: FAIL.** Her cream #ffeeba is unanchored (nearest #e4d8b3,
  dist² 1262) across 10 parts including head — her eyes live in her
  head, so this is the Zero-face defect class, unfixed.
- **country (cat): FAIL.** Eye yellows unanchored in both eyes
  (#ffdf8d family vs #eac280, dist² 1346–1496).
- **ron-rico: FAIL.** His one eye's yellows unanchored (#feda85 vs
  #dcc99d, dist² 2021; others 1281–1457).
- **jackson: FAIL.** eye_L yellows dist² 1086–1194; head greens also
  marginal (563–813).
- **dig: FAIL.** Head dark #2b1e21 unanchored (vs #141010, dist² 1014).
- **erv: FAIL.** Tank tone #c1b798 unanchored (vs #e5cea2, dist² 1925).
- **paka: MARGINAL.** Worst flag is her lei cream (#f5d8a0, dist² 461);
  everything else is noise-level. Closest to clean of the original 8.
- **ika, mona, town, keone, yni-green, yni-red, yni-yellow: PASS\*.**
  Built with P4 anchor enforcement: modal eye/beak/mouth/marking colors
  farther than the library merge scale were added to the palette from
  the part itself — 8 anchors (ika), 8 (mona — her red hibiscus was
  entirely unanchored), 9 (town — yellow eyes), 6 (keone), 5
  (yni-green), 9 (yni-red — eye whites at dist 65.8–79.0, the worst in
  the build), 10 (yni-yellow — eye white at dist 87.8). Build palette
  check: clean for all seven. Caveat: not independently re-runnable
  locally (vtracer, see P3).

## Side findings

- **Stale rig notes:** the yni / yni-green / yni-red / yni-yellow rig
  JSONs still carry "NAMES-UNRULED" notes, but Ryan ruled the mapping
  on 2026-12-30 (blue = Keone, red = Kimo, green = Ku, yellow = Kai).
  The notes contradict canon as written.
- **MANIFEST.md** has no entries for mona / town / ika / yni-green /
  yni-red / yni-yellow or for rig-parts generally (noted by the build
  report, still true).
- **boar / dog:** turnaround libraries only, no rig-parts — fine for
  now (not Ep1 chain rigs), named so nobody assumes packages exist.
- Mona's `beak_half/beak_open` and Ika's `eye_closed_L/R` exist as
  studio part PNGs but are not in their rig contracts, so they were not
  traced and the renderer cannot reference them (no Mona mouth
  variants, no Ika blink, until the rig contracts name them).

## Fix queue implied

1. Cast pass on the pod: `inpaint_underlap.py --apply --carry-sleeves`
   for all packages (P3 for 14, P2 for ronrico/ika/the four Guyz), then
   push the results straight to GitHub.
2. Art-sampled anchor pass (the Zero pattern) for brine, country,
   ron-rico, jackson, dig, erv — and anchor Zero's torso tone #c5816c.
3. Install vtracer/cairosvg into the local venv so `--dry-run` /
   `--palette-check` can be re-run at the desk instead of only on the pod.
4. Update the YNI rig notes with Ryan's name ruling; add the seven new
   packages to `vector-library/MANIFEST.md`.
5. Decide whether Mona's beak variants and Ika's closed eyes enter
   their rig contracts.
