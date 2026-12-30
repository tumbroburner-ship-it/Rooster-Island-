# RIG CAPABILITY AUDIT — 2026-12-30

MEASURE ONLY — no rig was fixed, cut, or renamed in this run.

## Why this audit exists

The studio audit (`studio/check_studio.py` + CHARACTER-CHAIN-MARKING-AUDIT.md)
verified structure: part paths resolve, viewBoxes exist, PSD stacks match
JSON. It never tested whether a rig can **act**. That is how packages
"passed" for months with eyes baked into the head (no blink possible),
mouths baked in (no flap possible), legs and feet missing, and one package
silently standing in for four named characters.

`check_studio.py` now carries a **CAPABILITY section** (same checker, new
test group, after the F1 part-path test). It inspects each rig package's
real part list and reports, per rig: eyes, mouth class, legs, feet, arms,
prop anchors — plus an identity check for shared packages. The structural
tests are untouched: the F1 part-path test still reports **OK for all 30
packages, 411/411 part paths resolve**, and the checker's exit behavior
is unchanged (still INCOMPLETE on the pre-existing required-missing
manifest items). The capability section reports loudly per rig; it does
not gate the exit code.

## How it measures

- **Eyes:** a separate part whose name carries an `eye` / `eyelid` / `lid`
  / `blink` token. Token-matched, so Ron Rico's `eyepatch` does **not**
  count as an eye part.
- **Mouth:** `pair` = separate upper+lower beak/mouth parts; `single` =
  one movable beak/mouth part; `none` = mouth baked into the head part.
- **Legs / feet:** `thigh`+`shin` (resp. `foot`) parts present on both
  sides. **Arms:** `upperarm`+`forearm`+`hand` on both sides = complete;
  fins and single-piece wings are reported as what they are.
- **Prop anchors:** a non-empty `prop_anchors` block with hand entries in
  the rig JSON — verified from the files, not assumed from the rigging
  run's report.
- **Identity:** a package whose own `character` field declares it a
  *shared* rig is standing in for every named character it serves
  (serves-lists grounded in RIG-ROSTER.md). Every served character beyond
  the unit of record has no rig of their own and is listed as missing.

## Per-rig table (all 30 packages, as measured)

| Rig | Eyes (blink) | Mouth | Legs | Feet | Arms | Prop anchors |
|---|---|---|---|---|---|---|
| alton | no | none | yes | no | complete | no |
| block | no | none | yes | no | complete | no |
| brine | no | **pair** | **no** | no | complete | **yes** |
| cat (Country) | no | none | yes | no | complete | **yes** |
| charley | no | none | no (fish body) | no | fins — no hand segments | no |
| chey | no | none | yes | no | complete | no |
| chico | no | none | yes | no | complete | no |
| dig | no | none | yes | no | complete | **yes** |
| erv | no | none | yes | no | complete | no |
| gsbass | no | none | yes | no | complete | no |
| gsdrums | no | none | **no** | no | complete | no |
| gsguitar | no | none | yes | no | complete | no |
| gssax | no | none | yes | no | complete | no |
| gstbone | no | none | yes | no | complete | no |
| gstpt | no | none | yes | no | complete | no |
| harmony | no | none | yes | no | complete | no |
| honu | no | none | yes | no | complete | no |
| iau | no | none | yes | no | complete | no |
| ika | no | none | yes | no | complete | **yes** |
| jackson | no | none | **no** | no | complete | no |
| johnny | no | none | yes | no | single-piece wing — `wing_R` only, no left wing part | no |
| lulu | no | none | yes | no | complete | no |
| manx | no | none | yes | no | complete | no |
| mona | no | none | yes | no | complete | **yes** |
| paka | no | none | yes | no | complete | **yes** |
| ronrico | no | none | yes | no | complete | **yes** |
| tackle | no | none | yes | no | complete | no |
| unka | no | none | yes | no | complete | no |
| yni (Keone) | no | none | yes | no | complete | **yes** |
| zero | no | **single** | yes | **yes** | complete | **yes** |

## Readiness count — the honest headline

Across the 30 packages on disk:

- **Can blink: 0 of 30.** No rig anywhere has a separate eye or eyelid
  part. The renderer's blink code is built and dormant; this is a parts
  gap on every single character, Zero included.
- **Can flap a mouth: 2 of 30.** Brine is the only `pair` (beak_upper /
  beak_lower — a true flap). Zero is the only `single` (one beak part —
  rotation pulse). The other 28 mouths are baked into their head parts.
- **Can hold a prop: 9 of 30.** Exactly the nine principals the rigging
  run anchored — Zero, Dig, Paka, Brine, Ron Rico, Mona, Ika, the cat
  (Country), the yni (Keone) — verified present in the studio JSONs.
- **Full-body complete: 1 of 30.** Zero alone has legs *and* feet *and*
  complete arm segments. Every other rig is missing feet at minimum:
  **Zero is the only rig in the program with foot parts at all.**
- **Act-ready (all of the above at once): 0 of 30.** Every package prints
  LIMITED in the checker, each with its gaps named.

Supporting counts: legs complete 26/30 (missing: Brine, Jackson,
gsdrums, Charley); arms complete 28/30 (exceptions: Charley, Johnny).

## Missing rigs — named characters with no rig of their own

Two packages declare themselves shared in their own JSON. The other
characters they stand in for are not covered by any package:

- **Ku** — stood in for by the shared `yni` rig (unit of record: Keone)
- **Kimo** — stood in for by the shared `yni` rig (unit of record: Keone)
- **Kainoa** — stood in for by the shared `yni` rig (unit of record: Keone)
- **Town** — stood in for by the shared `cat` rig (unit of record: Country)
- **Quicksilver** — stood in for by the shared `cat` rig (unit of record: Country)
- **O.P.** — stood in for by the shared `cat` rig (unit of record: Country)

So the cast the program claims (36 named characters across the roster)
is served by 30 packages, and "the YNI rig passed" concealed three
missing mongoose rigs — exactly the gap the full-episode run hit when
Ku, Kimo, and Kainoa had nobody to perform them. The cat rig's x4
sharing conceals three more.

## Notable measured finds

- **gsdrums has no leg parts at all** (10 parts: torso, arms, head, tail,
  prop) — previously unrecorded; he exists from the waist up.
- **Johnny Conure has only `wing_R`** — there is no left wing part in the
  package, segmented or otherwise.
- **Charley's arms are fins with no hand segments** — correct for a tuna
  and consistent with the parts-gap verdict that his Ep1 beats need
  nothing more; recorded here so the table reads as design, not damage.
- **Brine's beak hinge** (from the rigging run): his pair flap is clean
  to −12°; past that an unpainted hinge wedge shows. Capability class is
  unaffected — he is still the program's only true flap.
- The nine prop-anchor packages match the rigging run's claim exactly;
  the other 21 rigs cannot hold anything, including all six Gold Stars
  (their instruments are baked `prop` parts, not anchored props).

## What this changes

"Rig roster rollout is pau, 21 fully proven" was a statement about
loading. The capability numbers above are the performance statement:
**0 can blink, 2 can flap, 9 can hold a prop, 1 is full-body complete,
6 named characters have no rig.** The repair queue is PARTS-GAP-LIST.md
plus the six missing rigs; this audit is the measuring stick future
rigging runs get checked against — re-run `check_studio.py` and the
CAPABILITY section prints the new counts.
