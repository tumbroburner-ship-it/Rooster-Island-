# SOURCE AUDIT — where every Ep1 vector package actually came from

Commissioned by Ryan's charge, 2026-12-30 20:00 HST: *"I think we are using bad
images, these lines are atrocious, no way a program did those."*

**Verdict up front: Ryan is right about the performed art.** The parts that
actually move on screen in Episode 1 (the `rig-parts/` SVGs the renderer poses)
were **not** traced from the high-resolution boards. Every one of them was
traced from studio rig PNGs that live on a **720×720 master canvas**, cut from
cards that are mostly **720 px wide themselves** — and two characters
(Quicksilver and O.P.) were cut at native scale from figures only **~300 px
tall** inside a 720×480 group photo. The good 2048–2688 px boards exist in the
library, but they feed the `views/` and `face/` sets, which the Ep1 renderer
does not perform with. Detail was then capped a second time by the tracer:
palettes locked at **18 colors** (original batch) and speckle filtering up to
**32** on base heads.

All figures below were measured on disk (PIL) on 2026-12-30. Where a package's
records don't name its source, that is stated rather than guessed.

---

## How the chain is actually built (two layers)

1. **Library layer** — `build_library.py`: `turnaround.svg`, `views/`,
   `face/` traced from the turnaround boards and face sheets in
   `art/boards-2026-12-29/` (2048×1152 JPEG; Dig: `art/boards-gemini-batch1/`,
   2688×1512). **The Ep1 renderer does not pose these.**
2. **Performed layer** — `build_rig_parts.py` / `build_missing_packages.py` /
   the gap build: `rig-parts/*.svg` traced from the part PNGs in
   `animator-program/studio/rigs/<rig>/parts/`. **This is what renders.**
   Every studio rig declares `master_canvas: [720, 720]` and a `source_art`
   card in its `*.rig.v2.json`; the parts were cut from that card onto the
   720×720 canvas (CUTOUT-PROGRAM), then traced.

So for every character there are two provenances. The table gives both, but
the verdict grades the **performed** layer, because that's what's on screen.

## Tracer settings on record (all builds)

From `build_library.py` (`vt_config`, `trace_rgba`), `build_rig_parts.py`,
`build_missing_packages.py`, `studio/props/vectored/_tools/build_props.py`:

- VTracer, `mode="spline"`, hierarchical stacked (cutout fallback on IoU < 0.92).
- **Palette hard cap: 18 colors** for the whole original library and all props
  (`palette_from_images(..., max_colors=18)`, median-cut k=32, merge_dist 12).
  Later packages run 15–24 colors (median-cut over the studio PNGs + anchors).
- **Speckle filter (`filter_speckle`): 16** for whole boards, **32 for
  base-heads**, 8 eyes, 4 brows, 12 beaks/mouths. Rig parts: 4 / 6 / 8 by part
  size (`speckle_for`). A speckle of 32 deletes any detail cluster under
  ~32 px² — on a 213–628 px-wide head crop, that is real linework.
- `length_threshold` 3.0 (parts) / 4.0 (files), `corner_threshold` 60,
  `splice_threshold` 45, `path_precision` 2, `max_iterations` 10.
- **Downscaling — the honest answer:** the trace tools themselves do **not**
  downscale; traces run at the native size of the crop/part PNG (the only
  resizes in `build_library.py` are QC preview renders). The resolution is
  lost **upstream and downstream of the tracer**:
  - **Upstream:** every studio rig is cut onto a 720×720 canvas no matter how
    big the card is — Dig's 1600×1600 card, Mona/Ika/Charley's 1792×1344
    cards, and Town's 2048×1152 board (norm fit `FIT_H=690`, called "a
    downscale, the normal pipeline" in `animator-program/rigs/build_cat_norms.py`)
    were all reduced to 720 before any tracing happened.
  - **Quicksilver / O.P.** were placed at **native scale, factor 1.0** from
    the 720×480 group photo (`build_cat_norms.py` says so in its docstring:
    "~300 px tall in a 720x480 image… no upscaling, no interpolated pixels").
  - **Pass 2 face parts** (Quicksilver/O.P. mouths and eyes, cut 2026-12-30
    from the 2688×1512 Gemini gap sheets) are **resized DOWN with LANCZOS to
    register onto those same ~300 px rigs** (`build_gap_faces.py`). The new
    sheets are good; the rigs they were fitted to are not.
  - **Downstream:** the renderer rasterizes the SVGs at SS=2 (1440 px,
    `render_ep01_vec.py`), which supersamples the trace — it cannot add back
    detail the trace never captured — and camera push-in crops then magnify
    the result onto the 1280×720 output.

---

## Per-package table

"Performed source" = the studio rig PNGs the `rig-parts/` were traced from,
with the card they were cut from (rig JSON `source_art`, verbatim) and the
rig's figure/part sizes measured on disk. "Library source" = the boards the
`views/`+`face/` sets were traced from, where they exist.

| Character (package) | Performed parts traced from | Card the rig was cut from (approved source) | Key sizes | Verdict |
|---|---|---|---|---|
| **zero** | `studio/rigs/zero/parts/*.png`, canvas 720×720 | `art/zero-cockatoo.jpg` — **720×720 JPEG** (approved card of record) | head 283×321, torso 345×237, smallest part 71 px. Library: 2048×1152 boards; face base-head crop 628×873, eyes ~171×83 | **Performed parts traced from a 720 px card.** A 2048 board and a 628×873 head crop existed and were not used for the rig. ~2.2× less linear resolution on the head than the face sheet offered. |
| **brine** | `studio/rigs/brine/parts/*.png`, canvas 720×720 | `art/brine-pelican.jpg` — **720×724 JPEG** | torso 433×477, head 346×302. Library face imported from vector-proof, traced from `brine-face-parts-v1.jpg` 2048×1152 | Performed parts from a 720 px card. Biggest parts of the 720-card cast, still 720-source. |
| **erv** | `studio/rigs/erv/parts/*.png`, canvas 720×720 | `art/erv-cane-toad.jpg` — **720×1080 JPEG** | head 413×329, torso 464×172, smallest part 35 px (hand_L). Library: 2048×1152 board | Performed parts from a 720 px-wide card. |
| **jackson** | `studio/rigs/jackson/parts/*.png`, canvas 720×720 | `art/jackson-chameleon-unnamed.jpg` — **720×724 JPEG** (card cropped at the wrap) | head 345×310, torso 360×290, **eye_R part 23×24 px** | Performed parts from a 720 px card; his eye part is a 23 px source traced at speckle 4. |
| **paka** | `studio/rigs/paka/parts/*.png`, canvas 720×720 | `art/paka-female-mynah.jpg` — **720×720 JPEG** | head 286×239, torso 388×305. Library face base-head crop only **213×274** (smallest head crop in the batch), eyes ~100×95 | Performed parts from a 720 px card; even her library face set was cut from a small sheet region. |
| **ron-rico** | `studio/rigs/ronrico/parts/*.png`, canvas 720×720 | `art/ron-rico-mynah-eyepatch.jpg` — **720×720 JPEG** | head 285×255, torso 406×279. Library face base-head 240×270 | Performed parts from a 720 px card. |
| **country** (package `country`, rig `cat`) | `studio/rigs/cat/parts/*.png`, canvas 720×720 | `art/country-black-cat.jpg` — **720×720 JPEG** | head 281×263, torso 381×298. Library: `meouii-black-cat-turnaround-v1.jpg` 2048×1152; face parts down to 54×55 | Performed parts from a 720 px card. |
| **keone** (rig `yni`) | `studio/rigs/yni/parts/*.png`, canvas 720×720 | `art/yni-mongoose-blue-shirt.jpg` — **720×720 JPEG** (solo card) | norm figure 483×590, head 335×278, torso 408×300. Library: 2048 boards, but face base-head crop only 190×185, eyes ~68×69 | Performed parts from a 720 px card; library face parts are among the smallest crops in the batch. |
| **dig** | `studio/rigs/dig/parts/*.png`, canvas 720×720 | `art/dig-concept-v2.webp` — **1600×1600 WEBP** (approved solo card) | head 309×309, torso 365×298. Library: batch-1 boards **2688×1512**, face base-head crop **923×1081** (best in the library) | **Card downscaled ~2.2× at the rig cutout** (1600 → 720 canvas). Library package is genuinely high-res; the performed parts are not. |
| **mona** (rig-parts only) | `studio/rigs/mona/parts/*.png`, canvas 720×720 | `art/mona-ika-concept-v3.webp` — **1792×1344 WEBP** (shared card) | head 266×292, torso 294×259, forearm/hand parts **25 px wide**. Palette sampled from the studio PNGs themselves | **Card downscaled ~2.5× at the rig cutout.** No library views/face exist for Mona — rig-parts are the whole package. |
| **ika** (rig-parts only) | `studio/rigs/ika/parts/*.png`, canvas 720×720 | `art/mona-ika-concept-v3.webp` — **1792×1344 WEBP** (shared card) | head 281×345, torso 309×182, **tail part 12×13 px**, scrunchie 32×21 | **Card downscaled ~2.5× at the rig cutout**; several parts are tens of pixels at source. |
| **town** (rig-parts only) | `studio/rigs/town/parts/*.png`, canvas 720×720 | `art/boards-gemini-batch7/town-turnaround-v1.webp` — **2048×1152 WEBP**, front view, via `build_cat_norms.py` FIT_H=690 | norm figure 390×690, head 335×273, torso 370×163, **hand_R 19×44** | **Board figure downscaled to fit the 720 canvas** (the norm builder's own docstring calls it a downscale). Source board was full-res; the rig is not. |
| **yni-green — Ku** (rig-parts only) | `studio/rigs/yni-green/parts/*.png`, canvas 720×720 | `rig-sources/yni-guyz/build/yni-green-norm.png` (720×720), cut from **`art/yni-mongooses.jpg` — 720×720 JPEG group card** (all four Guyz in one 720 px image) | norm figure 401×655, head **162×223**, torso 211×218, **eye parts 10×16 px**, brow 16×7 | **Traced from a per-Guy slice of a 720 px group card.** His eyes were traced from 10×16 px sources. |
| **yni-red — Kimo** (rig-parts only) | `studio/rigs/yni-red/parts/*.png`, canvas 720×720 | `yni-red-norm.png` (720×720), from **`art/yni-mongooses.jpg` — 720×720 group card** | norm figure 498×560, head 222×188, torso 456×257 | Same group-card provenance as Ku; parts bigger than Ku's, same ceiling. |
| **yni-yellow — Kai** (rig-parts only) | `studio/rigs/yni-yellow/parts/*.png`, canvas 720×720 | `yni-yellow-norm.png` (720×720), from **`art/yni-mongooses.jpg` — 720×720 group card** | norm figure 498×585, head 211×213, torso 366×258 | Same group-card provenance. |
| **charley** (rig-parts only) | `studio/rigs/charley/parts/*.png`, canvas 720×720 (rig JSON `source_art`: `art/charley-johnny-concept-v2.webp`, shared card, Charley separated) | `art/charley-johnny-concept-v2.webp` — **1792×1344 WEBP** | body_upper 346×243, head 334×242 — the largest gap-package parts | **Card downscaled ~2.5× at the rig cutout**, but his parts are comparatively big. Note: the package was traced from the studio rig PNGs, not from the concept file directly (GAP-PACKAGES-REPORT verifies the tuna design on the rig's own qc.png). |
| **quicksilver** (rig-parts only) | `studio/rigs/quicksilver/parts/*.png`, canvas 720×720 | **`art/meouii-cats-limu-cove.jpg` — 720×480 JPEG group photo** (all the Meouii Cats in one image); norm by `build_cat_norms.py` at **native scale** | **figure 172×301 px total**, head **129×171**, torso **135×116**, shin 14×28 | **Worst in the library.** The character only exists at ~300 px tall in the approved art on file, and the rig kept that scale. Pass-2 mouths/eyes from the 2688×1512 gap sheet were downscaled to fit this rig. |
| **op** (rig-parts only) | `studio/rigs/op/parts/*.png`, canvas 720×720 | **`art/meouii-cats-limu-cove.jpg` — 720×480 JPEG group photo**; norm at native scale | **figure 156×301 px total**, head **115×149**, torso **119×80**, feet 25×26 | **Tied worst.** Same 720×480 group-photo provenance as Quicksilver, slightly smaller parts. |
| **boar** (library only) | — no `rig-parts/`; does not perform in the vec chain | Library traced from `boar-turnaround-v1.jpg` + shared face sheet, **2048×1152** | face base-head crop 271×318 | Library-only. Traced from the full-res board, at the 18-color / speckle settings above. |
| **dog** (library only) | — no `rig-parts/`; does not perform in the vec chain | Library traced from `dog-character-v1.jpg` **2048×2048** + `dog-face-parts-v1.jpg` 2048×1152 | base-head crop 235×335; single-pose sheet, no views | Library-only, full-res board source. |

## Props (`animator-program/studio/props/vectored/`)

The props are the **healthiest packages in the audit** — the only ones traced
directly from full-resolution approved art:

| Prop | Traced from | Plate size | Crop sizes traced | Verdict |
|---|---|---|---|---|
| betting-book | `studio/props/gemini-packet/mockups/01-betting-book.jpg` | 2688×1512 | 944×935, 1300×947 | Full-res source. (Palette hit the 18 cap; book-open 32.5% px-off noted in its stats.) |
| plated-conch | `02-plated-conch.jpg` | 2688×1512 | 682×710 – 829×752 | Full-res source. |
| souvenir-tray | `04-souvenir-tray.jpg` | 2304×1728 | 2014×1086 | Full-res source. |
| price-sticker | `05-price-sticker.jpg` | 2304×1728 | ~944×940 | Full-res source. |
| map-half-a | `06-map-half-a.jpg` | 2688×1512 | 1011×788, 1093×1063 | Full-res source. |
| map-half-b | `07-map-half-b.jpg` | 2304×1728 | 1622×1437 | Full-res source. |
| uss-conch-frame | `08-uss-conch-frame.jpg` | 2688×1512 | 906×1004, 908×1004 | Full-res source (built in the gap lane from the same approved mockup). |

Same tracer family and same 18-color cap, but the sources are 3–4× the linear
resolution of the character rig sources, so the traces hold up.

---

## Built on bad or small images — worst first

Ranked by the resolution of what the **performed** parts were traced from:

1. **quicksilver** — figure 172×301 px, head 129 px wide, cut at native scale
   from the 720×480 group photo `art/meouii-cats-limu-cove.jpg`. No larger
   approved source exists on file. Pass-2 face parts were downscaled to fit.
2. **op** — figure 156×301 px, head 115 px wide, torso 119×80, same group photo.
3. **yni-green (Ku)** — eyes traced from **10×16 px** parts; head 162 px wide;
   from one quarter of the 720×720 group card `art/yni-mongooses.jpg`.
4. **yni-yellow (Kai)** — head 211 px wide, same 720 px group card.
5. **yni-red (Kimo)** — head 222 px wide, same 720 px group card.
6. **ika** — 1792×1344 card cut down to a 720 canvas; tail part 12×13 px,
   scrunchie 32×21.
7. **mona** — same 1792 card → 720 canvas; hand/forearm parts 25 px wide.
8. **town** — 2048×1152 board figure downscaled (FIT_H=690) into the 720
   canvas; hand_R 19×44.
9. **jackson** — 720 px card; eye_R part 23×24 px.
10. **dig** — best card of the cast (1600×1600) still cut down to the 720
    canvas (~2.2×); performed head 309 px vs the 923×1081 head crop his own
    library package traced from the 2688 board.
11. **zero, brine, erv, paka, ron-rico, country, keone, charley** — performed
    parts from 720 px-wide sources (charley from a 1792 card reduced to 720;
    the rest from cards that are natively 720). Heads 266–413 px wide. No
    downscale for the native-720 cards — but 720 px is all the approved card
    art there is for them, while 2048 boards of the same characters sit unused
    by the rigs.

## What this means, plainly

- The pipeline did run a real tracer (VTracer) — Ryan's "no way a program did
  those" is half right: the program traced faithfully, but it was fed
  **720 px (and in two cases ~300 px) sources**, capped at **18 flat colors**,
  with speckle filtering that eats fine linework, and the renderer then
  magnifies the result. Garbage in, gospel out.
- The fix is not a different tracer. It is re-cutting the studio rigs at the
  resolution of the best approved art (the 2048–2688 boards/cards), or
  generating missing full-res solo art where none exists (Quicksilver and
  O.P. have no approved source bigger than ~300 px tall on file), and
  re-tracing from those cuts.
- Records gap, stated honestly: for the original batch, the library's own
  `stats.json`/`src/` folders document the board traces exactly; the rig
  cutout step itself (card → 720 canvas parts) is documented only by each
  rig JSON's `source_art` + `master_canvas` fields and the CUTOUT-PROGRAM
  reference in them — there is no per-part cut log for the studio rigs.
