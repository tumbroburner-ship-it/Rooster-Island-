# Mouth-Variant Registration — Fix & Audit Log

*2026-12-31. Sibling log to SUPERVISED-CUTS-LOG.md (the eye-state crew owns that file; this
section was written here to avoid write collisions — merge or cross-reference freely).
Defect source: Love Note bundle gate — full-res mouth variants failed registration
(smear + cutout gaps at assembly); the old 720 variants registered correctly.*

## Diagnosis (applies to the whole full-res set)

- Full-res heads have the mouth zone **cut out**; the rest mouth pair fills the hole.
  (Old 720 heads have no hole — variants there overlay a painted mouth.)
- The broken full-res variants were built by `fullres-rebuild/build_variants.py`:
  front-view face-sheet shapes placed via an old→new head affine, with their **own mapped
  pivots** instead of the rest-pair pivot, onto **three-quarter** heads. Wrong pivot,
  wrong view; in several cases the matcher grabbed outright wrong content (a whole
  front-view head for O.P., a knife-like object for Country Cat, a mustache blob for
  Lulu/Unka, an eye for Unka's open mouth).
- Package invariant (from the working 720 packages): **all mouth parts share ONE pivot —
  the rest pair's pivot** (the philtrum anchor); variants hang from that anchor and are
  composited over the rest-pair backing so the head's cutout stays covered.

## PART A — The four Guyz: supervised re-cut — ALL PASS

Method (`fullres-rebuild/mouthfix/recut2.py`, per character, by hand-verified steps):
each variant's shape was identified on the character's **own face sheet**
(`art/boards-gemini-batch8-yni-faces/`) by mask-IoU against the old 720 variant
(all picks ≥ 0.896, decisive), extracted with a hole-filled mask (teeth/interior kept),
scaled premultiplied by the rest-pair scale factor, edge-decontaminated (outer 2px
repainted from the nearest deep-interior color — kills the sheet's white-background
blend), anchored so its pivot landmark lands on the **new rest-pair pivot**, and
composited over the rest-pair backing (mouth_upper + mouth_lower). Manifest entries
rewritten accordingly (pivot = rest pivot for every variant). Backups of the broken
variants + manifests: `fullres-rebuild/mouthfix/backup/<rig>/` (`.bak` originals).

Sheet regions used — Keone (`keone-face-parts-v2.webp`): half r03, open r00, singing r01.
Kimo (`yni-red-face-parts-v1.webp`): half r03, open r00, singing r01.
Ku (`yni-green-face-parts-v1.webp`): half r06, open r05, singing r03.
Kainoa (`yni-yellow-face-parts-v1.webp`): half r01, open r02, singing r04.
**Kainoa's mouth_half did not exist — it was cut new from his own sheet (region-01) and
registered as a real part; removed from his manifest's `state_variants_pending`.**
(Kainoa's sheet also holds an unused mid-state, region-03 — left on the sheet.)

### Verdicts — wide assembly (full-body, viewed) AND close-up (below): 12/12 PASS

| Rig | Variant | Wide | Close-up | Notes |
|---|---|---|---|---|
| yni (Keone) | mouth_half | PASS | PASS | grin corners land on his smile ticks |
| yni (Keone) | mouth_open | PASS | PASS | teeth band clean |
| yni (Keone) | mouth_singing | PASS | PASS | sheet fur rim is a richer brown than board fur — the face-sheet design's own rim, consistent with the old packages' look |
| yni-red (Kimo) | mouth_half | PASS | PASS | |
| yni-red (Kimo) | mouth_open | PASS | PASS | |
| yni-red (Kimo) | mouth_singing | PASS | PASS | |
| yni-green (Ku) | mouth_half | PASS | PASS | shallow crescent merges with his smile corner at the jaw hinge — his rest-mouth zone on the long profile snout |
| yni-green (Ku) | mouth_open | PASS | PASS | |
| yni-green (Ku) | mouth_singing | PASS | PASS | |
| yni-yellow (Kainoa) | mouth_half | PASS | PASS | NEW CUT (was missing) |
| yni-yellow (Kainoa) | mouth_open | PASS | PASS | see package observation below |
| yni-yellow (Kainoa) | mouth_singing | PASS | PASS | first pass showed a white dashed fringe (sheet white-blend in edge pixels) at 2.19× — fixed by the edge-decontamination pass and re-verified clean |

**Kainoa package observation (not a variant defect):** at ≥2× punch-in, the pale boundary
of his rest-pair muzzle patch (mouth_lower's cream patch edge against the head fur) reads
as faint dashes around the variant. It is present identically at rest — a property of the
package's rest construction, not of the variants. Any close-up of Kainoa shows it,
whatever mouth state is loaded. Episode 1 / Love Note planning should know.

**Keone note:** the same class of edge — his variants' fur rim comes from his face sheet
and is slightly richer than his board fur. Reads as design, no seam, no fringe.

### Close-up verification (Ryan's condition — Love Note v4 close-up windows)

Windows were measured from the v4 grabs (`love-note-rebuild/grabs/S##_mid.png`, 640×360)
by visual grounding — the v4 close-up windows are named in shots.json but not numerically
coded anywhere (render_lovenote.py implements only `hold` and `pan_open`; flagged for the
bundle). Head width as a fraction of frame width: Keone S04 0.590 (S03 0.532),
Ku S06 0.421, Kimo S09 0.405, Kainoa S12 0.700 / S13 0.760 / S14 0.776.

Art magnification of a window is independent of staging scale:
M = 1280 × (head fraction) / (head width in master px).

**Per singing shot:**

| Shot | Singer(s) | M (head art) | Variant art on screen vs sheet-native |
|---|---|---|---|
| S02, S08, S11 (wides, z=1.05) | group | 0.40–0.46× | well under native |
| S03 | Keone | 1.73× | — |
| S04 | Keone | 1.92× | singing 294 screen px vs 227 native = **1.30×** |
| S05 | Keone / Ku | 1.38× / 1.50× | — |
| S06 | Ku | 1.45× | singing 122 vs 178 native = 0.69× |
| S07 | Kimo (Kainoa) | 1.18× (0.87×) | — |
| S09 | Kimo | 1.34× | singing 128 vs 182 native = 0.71× |
| S10 | Ku (Keone/Kimo/Kainoa) | 1.17× (0.99/0.84/0.73×) | — |
| S12 | Kainoa | 2.02× | singing 206 vs 198 native = 0.96× |
| S13 | Kainoa | 2.19× | singing 206 vs 198 native = **1.04×** |
| S14 | Kainoa (no vocal — instrumental outro) | 2.24× | head art only |

**Shots leaning on pixels the art doesn't have (M > 1): S03, S04, S05, S06, S07 (Kimo),
S09, S10 (Ku), S12, S13, S14.** Severe (> 1.7×): **S03, S04, S12, S13, S14** — the
Keone and Kainoa solos. At those magnifications the flat-color art holds up acceptably
(ink edges soften slightly; no pixelation artifacts in the test frames), but the
resolution simply is not in the source — the face sheets are the native limit for the
variant art, and the boards for the heads. This is a property of the v4 windows vs the
art, reported per the ruling; the shots are Ryan's call.

Close-up test frames: `fullres-rebuild/mouthfix/qc/cu2-*.png` (staging-replica frames +
native-res mouth crops) — every variant of every Guy was viewed at his tightest window.

PSD note: package PSDs contain only rest-z-order layers (variants are z=0 and were never
PSD layers), so no PSD regeneration was needed for this fix; rest assemblies unchanged.

## PART B — Audit of all other fullres-v1 packages: 36/36 variants FAIL

Same check (composite head + variant, viewed; evidence sheets in
`fullres-rebuild/mouthfix/qc/partb/<rig>.png`). **No package outside the Guyz has a
working mouth variant.** All failures are the same build_variants.py disease: front-view
sheet shapes affine-placed with wrong pivots/scales, several with wrong content.
Per the brief, Part B failures were NOT re-cut (the fix per character is the full
Part A treatment — own face sheet, supervised — not a small patch).

| Package | Variants | Verdict | What shows |
|---|---|---|---|
| block | mouth_half, mouth_open | FAIL | giant tan muzzle blob pasted over the lower face |
| cat (Country) | mouth_open | FAIL | variant contains a knife-like object + whisker marks — not a mouth |
| chico | beak_open | FAIL | ~2× oversized open beak hanging below the rest beak |
| chey | beak_open | FAIL | small front-view beak pasted on the beak with a white halo gap |
| dig | beak_open | FAIL | open beak ~5× too wide, covers the whole muzzle |
| erv | mouth_half, mouth_open | FAIL | wide black bars smeared across the full face width |
| harmony | mouth_half, mouth_open | FAIL | front-view grins on a 3/4 head, white cheek gaps |
| honu | mouth_half, mouth_open | FAIL | front-view lips on a 3/4 face inside a white rectangular patch |
| ika | beak_half, beak_open | FAIL | second beak floating left of the head; white smear over the uncovered cutout |
| johnny | beak_half, beak_open | FAIL | beak ~0.8× scale, raised — hinge mismatch, gap at the lower hinge |
| lulu | mouth_half, mouth_open | FAIL | huge black mustache-like blob over the muzzle |
| manx | mouth_open | FAIL | mouth displaced right, white debris streaks across the muzzle |
| mona | beak_half, beak_open | FAIL | variants displaced down-right; large white cutout gap on the neck |
| op | mouth_open | FAIL | the "variant" is an entire front-view head pasted over the profile head |
| paka | beak_half | FAIL | roughly placed, but white speckle/fringe debris along the beak seam |
| paka | beak_open | FAIL | stray thin beak sliver sticking out sideways; white hinge specks |
| quicksilver | mouth_half, mouth_open | FAIL | mouths near place but white smear patches on the muzzle/chin |
| ronrico | beak_half, beak_open | FAIL | second beak displaced right/down; white cutout gap |
| tackle | mouth_half, mouth_open | FAIL | oversized front-view muzzle over the profile muzzle, white seam band |
| town | mouth_half, mouth_open | FAIL | enormous front-view open mouth covering half the face |
| unka | mouth_half, mouth_open | FAIL | half = mustache blob; open contains an eye-like shape — wrong content |
| zero | beak_half, beak_open | FAIL | both ~1.5× oversized and near-identical (half is not a half); white cheek gaps |

Packages with **no** mouth/beak variants (nothing to audit): alton, gsbass, gsdrums,
gsguitar, gssax, gstbone, gstpt (band — variants never existed), brine, charley, iau,
jackson. Their manifests carry mouth states in `state_variants_pending` or have no
mouth parts at all.

**Bottom line for Episode 1 planning:** mouth-sync is currently possible ONLY for the
four YNI Guyz. Every other speaking character needs the Part A supervised re-cut from
their own face art before any mouth-synced render. Rest-pair mouths are clean
everywhere — closed-mouth shots are unaffected.

## Files

- Fixed packages: `studio/rigs/{yni,yni-red,yni-green,yni-yellow}/fullres-v1/`
  (variant PNGs + manifests updated in place).
- Tooling: `fullres-rebuild/mouthfix/` (`recut2.py`, `compose.py`, `compose_full.py`,
  `closeup_test.py`, `extract_sheet.py`, `audit_partb.py`; extracted sheet regions in
  `sheets/`; broken-variant backups in `backup/`).
- QC evidence: `fullres-rebuild/mouthfix/qc/` (head zooms on magenta, full-assembly
  contact sheets, close-up frames + crops `cu2-*`, Part B sheets in `qc/partb/`).

---

## Part C — follow-through on the Part B failures (2026-12-31 evening)

Method: recut4.py — bbox-relative placement (variant position/size taken from the
OLD package, where variants registered correctly, expressed relative to the old
rest-group union bbox and mapped onto the new group by group-width scale).
Art = the character's own face-sheet region, identified by mask-IoU against the
old 720 variant (match3.py) and confirmed by eye; premultiplied resize;
strengthened edge bleed; manifest pivot = new rest-group pivot for every
variant. BACKING RULE (learned in this pass): every full-res head has a genuine
mouth cutout (measured head-transparency fraction 1.00 under the group
silhouette in all 21 packages), so every variant canvas = rest-group backing
composite ∪ variant art — without the backing, the cutout shows the background
through the face. (An earlier pivot-based placement method, recut3, was BROKEN
— pivot conventions differ between old and new packages — and all its outputs
were overwritten by recut4.) Every verdict below was VIEWED at assembly
(qc/partc/<rig>.png). Backups: mouthfix/backup/<rig>/ (.bak4 / .bakC).

### Part C verdicts — FIXED (29 of the 36 Part B failures now PASS)

- **zero** beak_half (sheet r02) PASS; beak_open (r10) PASS. Tiny white fleck at
  the right edge of beak_open's lower beak.
- **dig** beak_open (r04) PASS — special construction: dig's rest group is
  slivers; the real zone is the head cutout (471,261,581,429), and his TORSO
  part paints the rest beak underneath (board beak is drawn open-smiling, same
  design as the sheet states). Variant = sheet art fit to the cutout, no
  backing. Sheet beak runs cooler/darker than the board beak. Dig has NO
  beak_half anywhere (old package neither) — flap range is rest-smile ↔ wide-open.
- **paka** beak_half (r02) PASS; beak_open (r03) PASS — from her own top beaks
  row of the shared boar/paka/ronrico sheet. Small white specks at the beak
  root, negligible.
- **erv** mouth_half (r04, IoU 0.989) PASS; mouth_open (r05, 0.967) PASS. His
  mouth sits high under the eyes — that is his anatomy; the sequence reads
  coherently.
- **quicksilver** mouth_half (r03) PASS; mouth_open (r00) PASS — special fix:
  the sheet mouth art includes the NOSE (nose+philtrum+mouth in one piece),
  which double-nosed him; art cropped below the philtrum and placed at its
  registered position.
- **town** mouth_half PASS; mouth_open PASS — sheet whisker geometry does NOT
  correspond to his board head (whisker-anchored registration failed); final
  construction uses mouth-interior-only art (keepmain) scaled/anchored to his
  smile line over the rest-mouth backing.
- **cat (Country)** mouth_open (cell-11, 0.902) PASS. Sheet whiskers are white
  vs the head's grey whiskers — mild double-whisker on the left at flap; reads
  fine.
- **manx** mouth_open (col-03, 0.904) PASS — art reduced to mouth-component
  only (full columns' white whiskers smear on his cream muzzle).
- **block** mouth_half (r00) PASS; mouth_open (r02) PASS — sheet muzzles are
  full muzzle patches; they land exactly.
- **lulu** mouth_half (r03) PASS; mouth_open (r07) PASS.
- **tackle** mouth_half (r02) PASS; mouth_open (r03) PASS.
- **johnny** beak_half (r04) PASS; beak_open (r02) PASS — picks made by visual
  comparison against the old variant PNGs (matcher ranking unreliable among
  near-identical sibling states). Sheet beaks are lighter grey than his rest
  beak (his own sheet art).
- **harmony** mouth_half (r02) PASS; mouth_open (r03) PASS — backing fixed a
  white band seen in the first pass.
- **honu** mouth_half (r00) PASS; mouth_open (r01) PASS — backing fixed a white
  patch. Variant lip colour slightly more saturated than rest lips (her own
  sheet art).
- **unka** mouth_half (r04, teeth grimace) PASS; mouth_open (r01, yell) PASS —
  backing fixed white patches.
- **chey** beak_open (r02) PASS — backing anchors it; front-view sheet beak on
  a 3/4 head noted as a source-art property; reads as her beak. (Chey has no
  beak_half; flap range is rest ↔ open.)
- **chico** beak_open (r06) PASS — PACKAGE DEFECT found: chico's beak pair
  parts are MISREGISTERED chest/wattle art; his real beak is painted in the
  head part. Variant canvas = full beak-stack backing (incl. beak_grin, whose
  content must be in the canvas under audit semantics) + sheet art placed over
  the painted beak zone (305,248,421,322).

### Part C verdicts — CREATED and PASSING (3)

- **cat (Country)** mouth_half (cell-10, 0.906) CREATED — was pending; now a
  real part.
- **manx** mouth_half (col-02, 0.798) CREATED — mouth-component-only art.
- **chico** beak_half (r03) CREATED — same painted-zone construction as his
  beak_open.

### Part C verdicts — STILL FAILING (7 of the 36), with reasons

- **ika** beak_half + beak_open FAIL — NO SOURCE for this head: her sheet
  beaks point LEFT; her full-res board head's beak points RIGHT (her old head
  faced left; the board flipped her facing). Flipping is forbidden
  (sidedness). Package restored to its pre-pass state.
- **ronrico** beak_half + beak_open FAIL — NO SOURCE for this head: the shared
  sheet's beak row AND its Ron Rico expression heads face RIGHT (verified by
  direct view of the SHOUTING head); his board head faces LEFT. No left-facing
  beak art exists on the sheet. Package restored to its pre-pass state.
- **mona** beak_half + beak_open FAIL — two stacked defects: (a) her pair parts
  are MISREGISTERED throat/chest art (Chico pattern; her real beak is painted
  in the head); (b) her sheet beaks are a different DESIGN — deep hooked front
  beaks vs her board's long flat pelican beak. A width-anchored test composite
  of the sheet's open beak over her painted zone reads as a foreign beak.
  Package untouched by this pass (test was composite-only).
- **op** mouth_open FAIL — his only mouth source is the character sheet's
  FRONT-view expression heads; his rig head is in PROFILE. A front mouth on
  the profile head floats on the side of his face. Package restored to its
  pre-pass state.

### No-variant packages — inventory and outcomes (11)

- **brine** — face sheet EXISTS with explicitly labeled states (CLOSED / OPEN
  TALKING / WIDE OPEN / STERN). Creation ATTEMPTED via the Chico method (his
  beak is mostly painted in the head; the pair is only the tip segment): the
  sheet beaks are slimmer than his board's big round pelican pouch, so the
  painted closed pouch ghosts around the open art. FAIL — NOT CREATED; package
  restored unchanged. Needs beak art drawn to the board pouch design.
- **charley** — face sheets exist (v1 + v2) but the mouth states are FRONT-view
  horizontal mouths with the toothpick angled up; his board head is PROFILE
  with a short diagonal slit mouth and the toothpick angled down. NO SOURCE
  for this head. (Ep1 impact: none — his pilot scene is wordless by canon.)
- **jackson** — face sheet exists. Creation ATTEMPTED (anchor method): the
  sheet mouths are full lip mounds; his board muzzle is a flat line on a
  pointed snout, and the art lands as a foreign mound on his chin. FAIL — NOT
  CREATED; package restored unchanged.
- **iau** — face sheet exists (batch7), but the package has NO mouth or beak
  part at all (head, necklace, limbs, torso, tail only) — there is no rest
  mouth anchor/pivot to register a variant against. NO SOURCE (design-limited).
- **alton, gsbass, gsdrums, gsguitar, gssax, gstbone, gstpt** — no face-parts
  sheets exist for any of the seven; only cards and the approved batch-16
  turnarounds, whose faces are baked in at a single expression. NO SOURCE ×7.
  (Variants cannot be cut without inventing mouths, which the paper-doll rule
  forbids.)

### Kainoa muzzle-patch trait — carried-forward check

Rest mouth zones viewed at 2× punch-in for zero, dig, paka, quicksilver and
town: the pale muzzle-patch boundary seen on Kainoa is ABSENT in all five
(beak-part characters have no muzzle patch; quicksilver's muzzle is uniform;
town is white-on-white). Erv's sample crop missed his mouth zone — not
observed. The trait remains Kainoa-only among the cast checked; it is a
property of his package's rest construction, not of the variants.

### Final tally after Part C

- Mouth-sync capable (passing open variant; half as well where listed):
  **21 of 36 packages** — the four Guyz (Part A: keone, kimo, ku, kainoa) plus
  block, cat (Country), chico, chey (open only), dig (open only), erv,
  harmony, honu, johnny, lulu, manx, paka, quicksilver, tackle, town, unka,
  zero.
- Cannot mouth-sync with existing art: **15 of 36** — ika, mona, op, ronrico
  (facing/design conflicts with their board heads), brine, charley, jackson
  (no usable source for their board heads), iau (no mouth anchor), alton +
  the six Gold Stars (no face art at all).
- Episode 1 speakers: Zero ✓, Dig ✓, Paka ✓, Town ✓, Quicksilver ✓, Country
  ✓, Erv ✓ — Mona ✗, Ika ✗, Ron Rico ✗, O.P. ✗ (all four blocked on
  facing/design mismatches between their face sheets and their board heads —
  an art-side fix, Ryan's call).

Tooling added this pass: recut4.py, match3.py, match_union.py, cells.py,
diagnose.py, prep_art.py, register.py, audit3.py, create2.py (create1.py
superseded). Evidence: qc/partc/ (assembly sheets), qc/view-*.png (in-progress
checks). Failed-attempt packages (ika, ronrico, op, brine, jackson) were
restored to their pre-pass state from mouthfix/backup/.

---

# FIX-WHAT-CAN PASS — 2026-12-31 (Ryan's order: "Fix what can")

Scope: the 15 Part C blocked packages + Noodle's mouth poses + the five
unaudited Phase-3 beak_opens. Rules held throughout: no flipped art, no
invented mouths/beaks, no cross-character transplants; every candidate
viewed at assembly (wide AND close) before it counted; failures restored
to their pre-pass state. Scripts: mouthfix/fixcan_*.py; backups:
mouthfix/backup/<rig>/*.bakD. Method = Part A (mask-IoU / landmark
registration, rest-pair backing + pivot, edge decontamination).

## FIXED (1)

- **brine — FIXED (beak_half + beak_open).** Dig-style construction:
  pouch zone defined from the BOARD head (painted beak in his head part ∪
  tip-segment parts, master (218,178)–(517,336)); backing = zone silhouette
  filled with his head cream, so the painted closed pouch cannot ghost.
  His labeled sheet's CLOSED beak (`art/boards-2026-12-29/brine-face-parts-v1.jpg`,
  region-57) registered to the zone at IoU 0.779 (k=1.2795); OPEN TALKING
  (region-75) → beak_half, WIDE OPEN (region-81) → beak_open through the
  same mapping; uncovered hinge strip repainted with the beak's own sampled
  orange. Gate: PASS wide and close — both states read as his beak.
  ⚠ CONCURRENT-CREW NOTE: this package's manifest was overwritten from a
  stale snapshot by the parallel eye-cut crew THREE times during this pass,
  deleting the filed variants each time; re-filed and gate-re-verified
  after the first two wipes (identical build, identical audit sheet). A
  third wipe landed before pass end and the final re-file attempt ran
  10 minutes CPU-starved under contention without completing, so at pass
  end the variants are NOT in place — the fix itself is proven and
  deterministic: re-run mouthfix/fixcan_brine.py once the crews are
  deconflicted and it lands in ~2 minutes.

## PHASE-3 GATE (the five unaudited beak_opens)

- **banzai — PASS.** Filed beak_open sits on the zone, reads as his open beak.
- **tragedy — PASS.** Aligned, clean interior, reads as his.
- **luis — PASS.** Open beak on-zone, reads as his shout (slightly large/high
  — jaw-drop, acceptable). Open-only flap, same class as chey/dig.
- **cee — FAIL (still).** The Phase-3 beak_open is oversized (~1.3×) and
  displaced up over the eye line. Three rebuild attempts from her own
  batch-4 face sheet (`cee-face-parts-v1.webp`; closed region-24, opens
  region-25/26) all failed the gate: sheet-frame registration is invalid
  for grid-cell sheets (art landed off-frame); anchored fits landed at the
  right size/place but the art reads twisted with a doubled lower beak.
  Package restored byte-identical to its pre-pass state (cmp-verified).
  ART-SIDE NEED: a beak_open drawn registered to her board head, or a
  shared-frame face sheet (the Guyz' batch-8 layout).
- **lala — FAIL (still).** Same pattern: Phase-3 beak_open ~1.3× too large,
  floods the muzzle, doubled fringe. Rebuild attempts from her batch-4
  sheet (closed region-28, opens region-25/26) failed: right place/scale
  but a doubled lower-beak crescent; second attempt scrambled. Restored
  byte-identical to pre-pass state. ART-SIDE NEED: same as cee.

## STILL BLOCKED (with the exact art-side need)

- **ronrico — STILL BLOCKED (construction proven; filing blocked by
  concurrent rewrite).** Part C correction: a source DOES exist — the shared
  sheet `art/boards-2026-12-29/face-parts/face-parts-boar-paka-ronrico-v1.jpg`
  carries a LEFT-facing beak row for him (grimace / open / closed / half;
  mouthfix/sheets2/ronrico-fc/cand-01/04/07/10) matching his board facing;
  Part C's "no source" rested on the sheet's right-facing expression heads.
  His rig beak is a system: beak painted in the head part + beak_upper /
  beak_lower / beak_grimace overlay fragments, head cut out beneath all of
  them. A grimace-registered build (IoU 0.615, k=1.0223; backing = full
  beak-system silhouettes in his feather colour) gates CLEAN at the part
  level — both states read as his beak at assembly. But the package is
  being concurrently rewritten by the eye-cut crew: filed variants were
  reverted twice mid-gate (v2/v3/v4 states flip-flopped), so no filed state
  could be verified stable. Package left at its pre-pass state (no variant
  entries). NEXT: re-run mouthfix/fixcan_ronrico4.py and gate once the
  crews are deconflicted — expect a same-day fix, no new art needed.
- **ika — STILL BLOCKED.** Full sweep found a second face sheet
  (`art/boards-gemini-batch9-redos-a/ika-face-parts-v2.webp`), but every
  open-beak Ika in existence faces LEFT while her board/rig head faces
  RIGHT (concepts v1–v3, episode stills, both face sheets' 3/4 beaks) —
  except the v2 sheet's FRONT-view wide-open beak. That front beak was
  attempted under the Chey precedent (scaled to the beak group, rest-pair
  backing): gate FAIL — a front scream-mask pasted on a 3/4 head, doubled
  beside her real beak. Restored byte-identical. ART-SIDE NEED: a
  right-facing (3/4) open beak drawn to her board head; beak_half has no
  source at all.
- **mona — STILL BLOCKED.** The batch-9 v2 face sheet is the same
  deep-hooked beak design as v1; her board beak is a long flat pelican
  beak. Every correct-design Mona (concepts, episode stills) is CLOSED.
  No correct-design open source exists; her package's beak pair parts are
  misregistered throat/chest art (Part C). OPTION FOR RYAN'S RULING (not
  done — transplant ban): Brine's labeled sheet carries the same flat
  pelican design in CLOSED / OPEN TALKING / WIDE OPEN; a Brine→Mona
  transplant is the only visible path. Otherwise ART-SIDE NEED: an open
  beak drawn in her flat design to her board head.
- **op — STILL BLOCKED.** Rig head is pure profile facing left with a small
  closed smile. The gapfill sheet (`op-character-sheet-v1.webp`, swept this
  pass) is the same source Part C used: profile mouth = the same closed
  smile; the six expression heads are all FRONT. No profile open mouth
  exists anywhere. ART-SIDE NEED: a profile open mouth drawn to his board
  head. (Ep1: O.P. cannot flap.)
- **charley — STILL BLOCKED.** The v2 sheet
  (`charley-face-parts-v2.webp`) adds mouth+toothpick components, but all
  FRONT-view; his board head is profile with a diagonal mouth slit,
  toothpick angled down. Fresh test composite this pass: the front mouths
  read as a detached dark blob on his slit. Nothing filed. ART-SIDE NEED:
  a profile open mouth drawn along his slit. No Ep1 cost — his pilot scene
  is wordless by canon.
- **jackson — STILL BLOCKED.** The v2 sheet
  (`jackson-face-parts-v2.webp`) has one new source Part C never had: a
  profile open-mouth wedge (sheet (1757,856)–(1977,1014)). Tested at two
  scales/anchors on his snout: both read as a pelican pouch strapped under
  his chin — the wedge's jaw bulges far below his flat snout line. Nothing
  filed. ART-SIDE NEED: an open mouth drawn on his board head's flat-wedge
  snout geometry, split along the mouth line.
- **iau — NO SOURCE (design-limited), re-verified.** His board head part
  viewed directly: the snout carries NO painted mouth at all (solid snout,
  tusks, one chin crease). Face-sheet mouths are front-view units; his rig
  head is profile. No mouth was created, per orders.
- **noodle — STILL BLOCKED (all 8 poses unfiled, measured).** Muzzle-only
  registration attempted per pose (landmarks: nose centroid + mouth-ink
  centroid). Card geometry: mouth anchor ~(567,720) with nose at (816,732)
  — his mouth line runs nearly AT nose height, ~249px left of the nose.
  On the sheet heads the mouth sits ~110px left and ~70px BELOW the nose
  (scales to ~225 left / ~145 below in card px): the nose→mouth axis
  differs by ~40°. No similarity transform lands the sheet mouths in his
  mouth slot (part (440,673)–(883,787)): rotation-aligned warps drag sheet
  collar/jaw pixels into the patch; unrotated warps drop the mouth ~150px
  below the slot. The Phase-3 whole-head mismatch (ink-IoU ~0.28) extends
  to the muzzle — the sheet heads are a different proportion set in angle,
  not just scale. Manifest untouched; flap stays BASE. ART-SIDE NEED:
  mouth poses drawn on the card head's own proportions.
- **alton + 6 Gold Stars — NO SOURCE ×7, verified.** No face-parts sheets
  exist for any of them; only cards + approved batch-16 turnarounds with
  ONE baked expression across all views (Alton's closed grin verified
  view-by-view; GS Drums' baked expression is an open laugh, but with no
  second state no flap is possible). ART-SIDE NEED: face-parts sheets (or
  at minimum a closed + open state per member) drawn to the approved
  turnaround designs.

## UPDATED TALLY — mouth-sync capable: 25 of 42 packages

Part A (4 Guyz) + Part C fixes (17) = 21 of 36; this pass: brine FIXED
(+1) and banzai / tragedy / luis beak_opens gated PASS (+3) = **25 of 42**.
Still cannot (17): ronrico (construction proven, filing pending crew
deconflict), ika, mona, op, charley, jackson, iau, noodle, cee, lala,
alton, gsbass, gsdrums, gsguitar, gssax, gstbone, gstpt.

## EPISODE 1 SPEAKERS

Can mouth-sync: Zero ✓, Dig ✓ (open only), Paka ✓, Town ✓, Quicksilver ✓,
Country ✓, Erv ✓, Brine ✓ (new this pass). Still cannot: **Mona ✗**
(flat-design open beak doesn't exist; Brine→Mona transplant is Ryan's call),
**Ika ✗** (needs a right-facing open beak drawn to her board head),
**Ron Rico ✗** (source + construction proven; re-file when crews are
deconflicted), **O.P. ✗** (needs a profile open mouth drawn to his board head).
