# Package build report — mona, town, ika, keone + YNI Guyz (2026-12-30)

Built locally by `vector-library/_tools/build_missing_packages.py` (new tool,
kept beside `build_rig_parts.py`). **Nothing pushed to GitHub.**

## Why these were missing

`build_rig_parts.py` can only trace a studio rig if a vector-library
palette already exists for the character. Mona, Town, Ika and the YNI
Guyz had no library palette, so they were reported UNMAPPED and their
Ep1 blocks failed loud: *"rig 'X' has no vector-library package."*
Keone had a library package (turnaround, face parts, palette) but no
rig-parts — and his studio rig is the one named `yni` (blue-shirt solo
card, `art/yni-mongoose-blue-shirt.jpg`).

## Method (the library's own process, no borrowed palettes)

For each character, in `build_missing_packages.py`:

1. **Palette sampled from the character's own art** — median-cut over
   the opaque pixels of that character's studio rig part PNGs (the
   approved card art, already cut into parts). Keone kept his existing
   library palette (turnaround + face sheet) as the base.
2. **P4 anchor enforcement** — the modal colors of the eye / beak /
   mouth / marking parts (flower, scrunchie, shirt, top, shorts, head)
   were checked against the palette; any modal color farther than 20
   (RGB distance, the library's own merge scale) from the nearest
   palette entry was **added, sampled from that part itself**. This is
   the Zero face lesson: an unanchored eye color collapses into a
   neighbour and the trace invents a wrong feature. Additions are
   recorded in each `palette.json` under `anchors_added_2026-12-30`.
3. **Trace** — every part named in the studio rig's `*.rig.v2.json`,
   via `build_library.trace_rgba` (stacked VTracer, palette-locked,
   cutout fallback on the IoU guard), same speckle rule as
   `build_rig_parts.py`. Output: `vector-library/<lib>/rig-parts/*.svg`
   + `rig-parts-stats.json` in the established schema.
4. **Opaque-render guard** (new, see Defect found) — if cairosvg
   renders a traced part with no alpha channel, the part is re-traced
   in cutout mode at equal IoU.

## Per character

### mona → `vector-library/mona/` (studio rig `mona`) — 22 parts
Palette: NEW, 24 colors (16 base + 8 anchors). Source art:
`art/mona-ika-concept-v3.webp` via her studio parts.
Anchors added: top #f1c06f, #efa614; head #e4be4b; **flower #fe5437,
#984636, #b73321, #e06046, #853125** — her red hibiscus (right side of
head, per the card of record) was entirely unanchored in the base
palette and would have collapsed into her top/head yellows.
Palette check: clean. Worst fidelity: flower 31.6% px off (IoU 0.912).
Cap note: the palette hit the 24-color cap on the flower anchors;
`eye_closed_R`'s anti-alias greys (dist 25–43) and one `beak_lower`
highlight (22.9) were NOT added. Her identity colors are anchored —
open eye all ≤11.5, beak body ≤17 — the unadded shades are AA/shading
variants of the closed-eye lash line, not identity colors.
Not traced (not in the rig contract): `beak_half.png`, `beak_open.png`
exist in the studio parts folder but are not parts in
`mona.rig.v2.json`; the renderer cannot reference them.

### town → `vector-library/town/` (studio rig `town`) — 21 parts
Palette: NEW, 19 colors (10 base + 9 anchors). Source art: his own
batch-7 turnaround (`art/boards-gemini-batch7/town-turnaround-v1.webp`)
via his studio parts — white fur, black shorts, yellow eyes; his own
body, not Country's.
Anchors added: head #cbc29f; **eye_L #fddf82, #fff593, #443e25** (his
yellow eyes were unanchored); mouth #000000, #393937, #50504e;
mouth_half #ce7065, #b4574b.
Palette check: clean. Worst fidelity: hand_R 34.3% (IoU 0.934).
Known rig limitation (from the studio rig's own notes, unchanged):
Town's mouth is baked into his head part — no separate mouth model.

### ika → `vector-library/ika/` (studio rig `ika`) — 24 parts
Palette: NEW, 24 colors (16 base + 8 anchors). Source art:
`art/mona-ika-concept-v3.webp` via his studio parts.
Anchors added: shirt #658c76, #67b990, #63776a, #4d7a65, #61a281 (his
green shirt tones); head #6e5f6a; **scrunchie #9b6fa8, #805f8f**.
Palette check: clean. Worst fidelity: beak_open 43.3% (IoU 0.955).
Not traced (not in the rig contract): `eye_closed_L.png`,
`eye_closed_R.png` exist in the studio parts folder but are not parts
in `ika.rig.v2.json` — Ika has no blink channel in the chain until the
rig contract names them.

### keone → `vector-library/keone/rig-parts/` (studio rig `yni`) — 33 parts
Keone = blue. His library package already existed; this build adds the
missing rig-parts from the `yni` studio rig (blue-shirt solo card).
Palette: existing 18 colors, **anchor-extended to 24** — added:
shirt #3f829f, #3f6f81; eye_R #131711, #474843; eye_half_R #575854;
eye_closed_R #6f6f6d.
Palette check: clean. Weak parts: eye_L/eye_R fidelity 67.1% / 64.7%
px off at IoU 0.94–0.95 (small parts, soft edges — same envelope as
the existing library; cf. paka parts up to 73.8% in the shipped
stats). mouth_lower: see Defect found + Limitation below.
Not traced: `hat.png` (the shared rig's own notes exclude it — the
solo card is hatless; the straw hat is a group-card variant).

### yni-green → `vector-library/yni-green/` (Ku) — 33 parts
Tallest of the four, lanky, light line face (studio rig body lock).
Palette: NEW, 21 colors (16 base + 5 anchors): shirt #556f3d;
eye_R #3c3c3a; eye_half_R #5f5f5d; eye_closed_R #4b4b4b;
mouth_open #b2654c. Palette check: clean.
Weak parts: eye_R/eye_L fidelity 93.8% / 89.4% px off (IoU 0.93) —
his light line face means the eye parts are mostly pale pixels on a
pale ground, where the on-white fidelity metric is harshest;
silhouettes are sound. brow parts IoU 0.73–0.89, the softest traces
in this build (feathered brow edges).

### yni-red → `vector-library/yni-red/` (Kimo) — 33 parts
Shortest, fattest of the four (studio rig body lock) — his own rig,
not a recolor. Palette: NEW, 24 colors (15 base + 9 anchors): head
#855422, #e3ad54; **eye_R #d0ccbf, #fdf5e3, #42403d; eye_L #8c8981;
eye_half_L #eae5d5** — his eye whites were the most unanchored colors
in the whole build (dist 65.8–79.0) and would have collapsed into his
fur browns; eye_closed_R #2a2824; mouth_upper #535250.
Palette check: clean. Weak parts: brow_R/brow_L fidelity 86.1% /
77.4% (IoU 0.93–0.94, feathered edges).

### yni-yellow → `vector-library/yni-yellow/` (Kai) — 33 parts
Medium height, stockier than green, dark tuft + long dark back hair
(studio rig body lock). Palette: NEW, 24 colors (14 base + 10
anchors): shirt #e09f2a, #fdcb3d; head #88511b; **eye_R #fcf6e6
(dist 87.8 — the single most unanchored color in the build)**,
#3b3b39, #4d4e4b; eye_half_R #6c6c68; eye_half_L #fffffb;
mouth_half #9e693a, #bf833c. Palette check: clean.
Weak parts: brow_R 80.1% px off (IoU 0.958); eye_closed pair IoU
0.75–0.76.

## Defect found and fixed during the build — opaque `mouth_lower`

All four YNI `mouth_lower` parts are ~fully opaque in the source
(Keone's: 5 transparent corner px in 4,028). The stacked trace lost
those pixels, cairosvg then rendered the SVG as **RGB (no alpha)**,
and the chain's `load_rig` died on it: `ValueError: images do not
match` (PIL `alpha_composite` requires RGBA) — every YNI block failed
with that raw error instead of performing. A full scan confirms this
was the only such part in all 15 library packages (229 other parts
render RGBA). Fix, package-side: the builder's opaque-render guard
re-traces any no-alpha render in cutout mode, which preserves the
transparent sliver at equal IoU (0.999–1.0). All four `mouth_lower`
SVGs now render RGBA and the rigs load. No renderer change needed.

## Limitation — semi-transparent parts flatten

Keone's `mouth_lower` source is 59% semi-transparent pixels (a soft
lower-lip shadow: alpha median 207). A vector part is opaque by
nature, so the trace keeps the part's true RGB and silhouette
(IoU 0.999) but flattens the alpha gradation; the on-white fidelity
metric reads 99.45% px off for this part purely from that flattening
(a uniform ~40-point darkening vs the white-composited source, not a
color misassignment — a binarized-alpha re-trace scored the same).
The same effect, smaller, touches the Guyz' feathered brow/eye parts.
The PNG rig path keeps the softness; the vector path cannot. Named
here so it is a known trade, not a surprise.

## Part-resolution check (the chain's own test)

Replicated `render_ep01_vec.load_rig`'s resolution exactly — every
part in each studio rig JSON must exist as
`vector-library/<lib>/rig-parts/<part>.svg`:

| rig | lib | parts | missing |
|---|---|---|---|
| mona | mona | 22 | none |
| town | town | 21 | none |
| ika | ika | 24 | none |
| yni | keone | 33 | none |
| yni-green | yni-green | 33 | none |
| yni-red | yni-red | 33 | none |
| yni-yellow | yni-yellow | 33 | none |

## Blocks unblocked (chain verify, A/B on identical chain data)

`render_ep01_vec.py --verify` logic run twice against the same
`vec_chain_data.json` — once with the shipped `RIG_TO_LIB`, once with
the seven mappings below added in-memory (renderer file untouched):

- Baseline: perform 33, plate-only 7, vehicle 15, **fail 121**
- With packages: perform **37**, plate-only 7, vehicle 15, **fail 117**

**Now PERFORM (4):** blocks **6, 7, 17** (mona), **73** (yni/Keone).

**Package failure cleared, now failing on the next desk item (15):**
yni — placements not authored: 75, 76, 77, 78, 86, 87, 89, 90, 162;
flap-track windows missing: 74, 163. town — placements not authored:
107, 112, 128, 137.

**Ika: 0 blocks** — no Ep1 block references the ika rig in the
verify at all (her known gap is block 18's missing flap entry, a
different queue item). Her package is built and resolving so it is
ready the moment a block calls her rig.

Attribution note: the shipped `vec-out/verify-report.json` (24
perform / 135 fail) predates the parallel plate-mapping work; the
33/121 baseline above already includes that progress. The +4 perform
and the 19 cleared package-failures are this build's alone.
(Original report's package-fail counts — mona 3, town 4, yni 7 — grew
to 3 / 4 / 12 in the current-data baseline because plate mapping
moved other blocks past their plate failure onto the rig check.)

## Required follow-up (parent / chain side, NOT done here)

1. **`render_ep01_vec.py` `RIG_TO_LIB` must gain:**
   `"mona": "mona", "town": "town", "ika": "ika", "yni": "keone",
   "yni-green": "yni-green", "yni-red": "yni-red",
   "yni-yellow": "yni-yellow"` — until it does, the shipped renderer
   still fails these rigs loud. (Verified working via in-memory patch
   only; the file was not edited.)
2. `SPEAKER_TO_RIG` maps all four Guyz speakers to rig `yni`
   (Keone). The green/red/yellow packages are ready for whenever
   per-Guy block casting is authored; no block references those rigs
   yet, so they unblock 0 blocks today by design.
3. `vector-library/MANIFEST.md` not updated — it carries a keone
   section and no entries yet for mona/town/ika/yni-green/yni-red/
   yni-yellow or for any rig-parts.
4. Quicksilver, charley, op untouched per instructions (no face
   sheets exist) — blocks 108, 110, 111, 129, 130, 131, 132 still
   fail on their missing packages.
