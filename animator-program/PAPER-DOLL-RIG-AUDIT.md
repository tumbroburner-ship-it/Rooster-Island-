# PAPER-DOLL & RIGGING AUDIT — 2026-12-31

Orders covered: Ryan — "Make sure all 30 characters have been paper dolled" and
"Make sure rigging works." Standard applied: the PAPER-DOLL RULE (cut only from
Ryan's original pixels, one named part per layer, no redraw/restyle/recolor) and
the act-capability standard (a rig is ready only if it can ACT — blink, mouth
flap, jointed limbs, prop hold — not merely if its files load), plus Master
rule R1 (full resolution: the 720px canvas cuts are retired as a performance
source; anything still on 720-derived parts is unfinished by definition).

Method: every package under `animator-program/studio/rigs/` was verified
programmatically for this audit (manifest integrity, pivot consistency,
capability tokens read from the rig JSON — the file the renderers actually
consume), cross-checked against `studio/check_studio.py` (run fresh today)
and the parts physically on disk. Nothing was re-cut, renamed, or rewired in
this audit — see "Completions" for why.

## Headline counts

- **Rig packages on disk: 36** (the original 30, plus individual Town,
  Quicksilver, O.P. packages and individual yni-green / yni-red / yni-yellow
  packages), covering **36 named characters**. Plus one pose-norm folder
  (`norm/`) that is not a rig.
- **Manifest integrity: PASS, 36/36.** check_studio.py: **718/718 registered
  part paths resolve.** Every package has its rig JSON + layered PSD + QC
  sheet (Zero's QC sheets are the qc-zero-*.png set instead of a single
  qc.png).
- **Pivot integrity: PASS.** For all 718 registered parts,
  pivot_part = pivot_master − bbox origin holds exactly for 712 and within
  1px rounding for the other 6 (dig/eye_L; op mouth set ×3; tackle
  mouth_half/mouth_open). Many pivots sit *outside* their part's own bbox —
  that is by design, not error: root-parented parts (torso, garments) pivot
  at the root point, head accessories (hat, horns, comb, flower, eyepatch)
  pivot at the head joint, and beaks pivot at the hinge. The identity check
  above is the consistency proof.
- **Resolution: FAIL — all 36 packages.** Every rig JSON declares
  `master_canvas: [720, 720]`. Under Master R1 every package in the studio
  is a 720-derived cut and therefore **unfinished as a performance source**,
  no matter how complete its part list is. The vector library (20 packages:
  boar/Iau, brine, charley, country, dig, dog, erv, ika, jackson, keone,
  mona, op, paka, quicksilver, ron-rico, town, yni-green/red/yellow, zero)
  inherits the same verdict — per SOURCE-AUDIT-REPORT.md its SVGs were
  traced from these same 720 cuts (props excepted). The full-res boards
  needed for the rebuild exist for the boarded cast (2048×1152: Zero,
  Brine, Jackson, Paka, Ron Rico, Erv, Keone, Country, Iau + the Gemini
  batch boards); the re-cut/re-trace rebuild remains held for Ryan's go.
- **Act-capability (on the 720 standard, R1 caveat aside):**
  - Blink-ready (registered closed-eye/lid parts): **15/36**
  - Mouth flap — true upper/lower pair: **13/36**; swap set (open/half
    registered): most of the rest; baked/none: **8/36**
  - Prop anchors registered: **14/36**
  - Full-body complete (legs + feet + full arm chains): **21/36**
  - **Act-ready (blink + flap + limbs + feet + prop hold, all at once):
    10/36** — Country (cat), Ika, Mona, Paka, Quicksilver, Ron Rico,
    Keone (yni), Ku (yni-green), Kimo (yni-red), Kai (yni-yellow).
    (check_studio.py prints 12 ACT-READY because it counts separate eye
    parts as blink-capable; Dig and Town have eye parts but no registered
    closed-eye part, so under the strict standard they are LIMITED.)

## The table — all 36 packages

Blink = registered closed-eye/lid part. Flap: pair = upper+lower parts;
set = registered open/half swaps; single = one movable mouth/beak part;
none = baked into head. Source res: ALL packages are 720-canvas cuts (R1
FAIL) — the "board" column notes whether full-res board art exists for the
rebuild.

| Character (package) | Parts (JSON/disk) | Board (full-res) | Blink | Flap | Legs/Feet | Arms | Prop anchors | Verdict |
|---|---|---|---|---|---|---|---|---|
| Zero (zero) | 21/21 | yes 2048 | **NO — no eye parts at all** | set (beak+half+open) | yes/yes | complete | yes | LIMITED — cannot blink; the lead cannot blink |
| Dig (dig) | 20/20 | card 1600 | eye parts, no closed | pair | yes/yes | complete | yes | LIMITED — no blink swap registered |
| Brine (brine) | 10/16 | **yes 2048 turnaround** | no | **pair** | **NO — legs cut on disk, NOT in JSON** | complete | yes | FAIL (performance) — see unwired parts |
| Paka (paka) | 23/23 | yes 2048 | yes (L only, 3/4 head) | pair | yes/yes | complete | yes | **PASS** (720 std) |
| Ron Rico (ronrico) | 25/25 | yes 2048 | yes (R only — other eye is the eyepatch, correct) | pair | yes/yes | complete | yes | **PASS** (720 std) |
| Mona (mona) | 22/24 | yes | yes (R only) | pair (+half/open on disk unwired) | yes/yes | complete | yes | **PASS** (720 std) |
| Ika (ika) | 24/26 | yes | closed pair **on disk, NOT in JSON** | pair | yes/yes | complete | yes | LIMITED — blink cut but unwired |
| Keone (yni, blue) | 33/34 | yes 2048 | yes | pair | yes/yes | complete | yes | **PASS** (720 std); hat.png on disk unwired |
| Ku (yni-green) | 33/33 | batch-8 faces + batch-15 body CANDIDATE | yes | pair | yes/yes | complete | yes | **PASS** (720 std) — own body (torso 4,557px, tall/slim) |
| Kimo (yni-red) | 33/33 | batch-8 faces + batch-15 body CANDIDATE | yes | pair | yes/yes | complete | yes | **PASS** (720 std) — own body (torso 11,963px) |
| Kai/Kainoa (yni-yellow) | 33/33 | batch-8 faces + batch-15 body CANDIDATE | yes | pair | yes/yes | complete | yes | **PASS** (720 std) — own body (torso 18,173px) |
| Country (cat) | 23/23 | yes 2048 | yes | set | yes/yes | complete | yes | **PASS** (720 std) |
| Town (town) | 21/21 | yes (batch-7) | eye parts, no closed | set | yes/yes | complete | yes | LIMITED — no blink swap |
| Quicksilver (quicksilver) | 21/21 | batch-15 body CANDIDATE; figure itself ~150×300 in source | yes | set | yes/yes | complete | yes | **PASS** (720 std) with source-size warning — smallest source art in the program |
| O.P. (op) | 18/18 | sheet | no | set | yes/yes | complete | no | LIMITED — no blink, no anchors |
| Great Manx (manx) | 20/20 | card | yes | set | yes/yes | complete | no | LIMITED — no prop anchors |
| Erv (erv) | 21/21 | yes 2048 | yes | set | yes/**no feet** | complete | no | LIMITED — feet baked into shins; no anchors |
| Harmony (harmony) | 22/22 | card | yes | set | yes/yes | complete | no | LIMITED — no prop anchors |
| Charley (charley) | 11/11 | concept + batch-6 board | yes (L) | single (mouth part, no open set) | n/a — fish body by design | fins by design | no | LIMITED BY DESIGN — fish rig; Ep1 mouth sheet on his snout is Ryan's open call (block 132) |
| Johnny Conure (johnny) | 14/16 | card | closed/half L **on disk, NOT in JSON** | pair | yes/no feet | **single folded wing_R only — no left wing, no segmentation** | no | LIMITED — wing is one part by source; blink cut but unwired |
| Iau (iau) | 14/14 | yes 2048 | no | none | yes/no feet | complete | no | LIMITED — no blink, no flap, no feet, no anchors |
| Block (block) | 18/18 | card + batch-5 board | no | set | yes/yes | complete | no | LIMITED — no blink, no anchors |
| Tackle (tackle) | 19/19 | card + batch-5 board | no | set | yes/yes | complete | no | LIMITED — no blink, no anchors |
| Lulu (lulu) | 19/19 | card + batch-5 board | no | set | yes/yes | complete | no | LIMITED — no blink, no anchors |
| Chico (chico) | 28/28 | card | yes | pair | yes/yes | complete | no | LIMITED — no prop anchors (rooster skeleton of record) |
| Chey (chey) | 20/20 | card + batch-3 board | no | pair | yes/yes | complete | no | LIMITED — no blink, no anchors |
| Honu (honu) | 21/21 | concept + batch-6 board | yes | set | yes/no feet | complete | no | LIMITED — no feet parts, no anchors |
| Unka Rhamen (unka) | 22/22 | batch-7 board | yes | set | yes/no feet | complete | no | LIMITED — no feet parts, no anchors |
| Jackson (jackson) | 13/19 | **yes 2048 turnaround** | eye parts, no closed | single | **NO — legs+feet cut on disk, NOT in JSON** | complete | no | FAIL (performance) — see unwired parts |
| Toaster Alton (alton) | 15/15 | CANDIDATE card v3 | no | none | yes/no feet | complete | no | LIMITED — no blink/flap/feet/anchors; card itself still CANDIDATE (Ryan's ruling) |
| GS Bass (gsbass) | 14/14 | CANDIDATE | no | none | yes/no feet | complete | no (instrument is a baked prop part) | LIMITED |
| GS Guitar (gsguitar) | 14/14 | CANDIDATE | no | none | yes/no feet | complete | no (baked prop part) | LIMITED |
| GS Drums (gsdrums) | 10/14 | CANDIDATE | no | none | **NO — thighs/shins cut on disk, NOT in JSON; no feet exist** | complete | no (kit is scenery prop) | FAIL (performance) — waist-up in the JSON; seated-by-design at his kit, but the cut legs are unwired |
| GS Sax (gssax) | 14/14 | CANDIDATE | no | none | yes/no feet | complete | no (baked prop part) | LIMITED (thigh_L partial behind sax — flagged in roster, not invented) |
| GS Trombone (gstbone) | 15/15 | CANDIDATE | no | none | yes/no feet | complete | no (prop + prop_slide parts) | LIMITED |
| GS Trumpet (gstpt) | 14/14 | CANDIDATE | no | none | yes/no feet | complete | no (baked prop part) | LIMITED |

## Cut but unwired — parts on disk that no renderer can use

These PNGs exist in the packages but are **not registered in the rig JSON**
(no bbox, no pivot, no z-order anywhere on file — placement metadata does
not exist). 23 part PNGs:

- **brine**: thigh_L/R, shin_L/R, foot_L/R (6) — legs were cut after all,
  from a fitted source; the JSON still ships the 10-part cropped-card rig.
- **jackson**: thigh_L/R, shin_L/R, foot_L/R (6) — same pattern.
- **gsdrums**: thigh_L/R, shin_L/R (4) — no feet were cut.
- **ika**: eye_closed_L/R (2) — his blink exists as files only.
- **johnny**: eye_closed_L, eye_half_L (2).
- **mona**: beak_half, beak_open (2) — her pair flap works without them;
  the swap set is unwired.
- **yni (Keone)**: hat (1).

**Completions by this audit: 0 cuts, 0 wirings — deliberately.** Wiring
these in requires inventing pivot/bbox placement data that exists nowhere
in the source art or the files, and cutting fresh full-res parts is the
held R1 rebuild. Invented pivots would be fabrication dressed as repair.
The correct fix is one authored pass per character (place each part on the
master canvas, record bbox/pivot/z, extend the layer manifest) — a small,
defined job, listed in the repair queue below. Note Brine and Jackson now
have full 2048 turnarounds, so in the R1 rebuild their legs should be
re-cut from the boards, not wired from these 720 crops.

## Named characters with NO package of their own

- **Banzai, Tragedy, Luis** — approved cards exist (art/banzai-card-v1,
  tragedy-card-v1/v2, luis-card-v1) and batch-3/4 boards; they ride the
  Chico rooster skeleton as overlays. **NEEDS PARTS LIST** — no individual
  parts list was ever established, and the overlay pattern is the same one
  Ryan overruled for the YNI Guyz and Meouii Cats (individual bodies, never
  one body recolored). Flagged for Ryan's ruling before any cut.
- **Cee, Lala** — same status on the Chey hen skeleton (cards + batch-4
  boards exist). **NEEDS PARTS LIST.**
- **Uncle Punako, Mina Cowrie** — no anchor art exists; not invented.
  Blocked on art.
- **Jerks, Wrex, Slops (the Boars)** — no cards/boards yet; design detail
  beyond names (Jerks is the big one) is still Ryan's to give. Blocked.
- **Noodle** — named in Ryan's scene work; no bible page, no card, no rig
  on file. Blocked on art/canon.
- **Medium Rare** — NO RIG BY DESIGN (never depicted; voice only). Not a gap.

## Rigging verification — what could and could not be tested

- **Verified today, in house:** manifest integrity (718/718 paths), pivot
  internal consistency (718 parts, identity check above), capability flags
  per package (table), PSD + QC presence 36/36, distinctness of the
  individual YNI bodies (torso pixel counts 4,557 / 11,963 / 18,173 /
  Keone 8,591 — four different bodies, not recolors), and the stale-data
  correction below.
- **Stale record corrected:** check_studio.py still reports Ku, Kimo and
  Kainoa as "missing rigs" because the shared `yni` JSON still declares
  itself shared. The individual yni-green/red/yellow packages exist on
  disk and pass every check. The declaration in yni's JSON (and the
  checker's serves-list) should be updated — noted, not edited here.
- **NOT testable locally — stated plainly:** engine-level rig testing in
  Godot is impossible on this machine today. There is **no local Godot
  project** (godot-rigs exists only in the GitHub repo), and the local
  Godot 4.5.1 binary **segfaults on `--version` (exit 139, re-verified
  today)**. No bend test, IK test, or render through the Godot rigs was
  run. The Python-side chain (check_studio + this audit) is fully verified;
  the Godot-side verdict waits on a working engine + a local project sync.
- Pre-existing required-missing items in check_studio (20: uncle-punako and
  mina-cowrie rigs, 5 props, the Showstopper master MP3, 12 Ep2 board-gap
  stills) are unchanged by this audit and remain open.

## Verdict summary

- Paper-dolled (complete part set on disk): **36/36 packages have a full
  cut on disk** — but 3 of them (Brine, Jackson, GS Drums) ship a JSON
  that doesn't include their own legs, and 4 more carry unwired extras.
- Completed by this audit: **0** (no fabrication; see "Cut but unwired").
- Blocked: Brine/Jackson/GS-Drums wiring (needs authored placement);
  Banzai/Tragedy/Luis/Cee/Lala (NEEDS PARTS LIST — Ryan's ruling);
  Punako/Mina/Jerks/Wrex/Slops/Noodle (no approved art); **all 36
  packages blocked on the R1 full-res re-cut** before any of them is a
  finished performance source.
- Act-ready today (720 standard): **10/36 PASS** (Country, Ika*, Mona,
  Paka, Quicksilver, Ron Rico, Keone, Ku, Kimo, Kai — *Ika counted on his
  registered pair flap + anchors + full body; his blink is cut-but-unwired,
  so strictly he drops to LIMITED until the eye_closed pair is wired).
  Strict count with that correction: **9/36**.
- FAIL (cannot perform as shipped): **Brine, Jackson, GS Drums** — legs
  exist as files, not as rig.
- LIMITED: the remaining 24, each with its gaps named in the table.
- Under Master R1, the honest program-wide verdict is: **no rig is
  finished** — 9–10 are act-capable at the retired 720 standard, and the
  full-res re-cut from the 2048–2688 boards is the one job that makes any
  of them final.

## Repair queue (in order)

1. Author placement for the 23 unwired parts (Brine/Jackson legs first —
   or fold them into the R1 re-cut, since both now have 2048 boards).
2. Zero: cut eye parts (he has none — the lead cannot blink). Source: his
   2048 turnaround + face art; parts list = eye_L, eye_R, eye_closed_L,
   eye_closed_R on his existing head — needs Ryan's parts-list OK as a new
   cut under the Paper-Doll Rule.
3. Feet for the 15 packages whose feet are baked into shins (feet sheets
   exist in art/boards-gemini-batch11/12-feet-* for much of the cast).
4. Prop anchors for the 22 packages without (all Gold Stars' instruments
   are baked prop parts, not anchored props).
5. Fix the stale "shared" declaration in yni's JSON / checker serves-list.
6. R1 full-res re-cut + re-trace for all 36 — held for Ryan's go.
