# Dataset Audit — Dig & Alton2 fault check + Ku diagnosis

Ordered by Ryan 2026-12-31: Ku is a dataset problem until shown otherwise;
ckpt 999 stays best-available but NOT production-ready; no retrain spend.
This audit cost no pod time (local files + read-only pod API verification).
Kai's training was not touched (train.py verified alive before and after).

## Verdicts

| Dataset | Verdict | One line |
|---|---|---|
| **Dig** (26) | **PASS** (1 caption fixed) | Clean single-character set: solo + true turnarounds + parts. One caption factually wrong — fixed local + pod, verified. |
| **Alton2** (21) | **PASS with flags** | No design drift in any of the 12 generated images; captions excellent. Flags are signal-strength, not contamination (below). |
| **Ku** (28) | **FAIL — dataset suspect, as Ryan ruled** | One genuinely contaminated image + the thinnest full-body signal of any run. Diagnosis below. |
| Configs / sample prompts | **CLEARED** | All nine configs are identical except output path, dataset path, trigger word, and sample prompts (which differ only by the character's own name/trigger). Settings did not make Ku different. |

Pod copies of dig and alton2 verified **byte-identical** to local
(52/52 and 42/42 files, md5-matched) before any fix.

---

## 1. DIG — PASS (runs next after Kai)

All 26 images viewed. Every image is Dig alone (white cockatoo, pink crest,
blue shirt, shell necklace): 4 turnaround views, the original solo, a blank
head, 5 feet studies, 15 face-part crops. No second figures, no
near-duplicates (the four turnaround views are distinct angles of one
design, the same structure as the healthy Zero/Paka/Keone sets), no
identity contamination. All 26 captions carry `rooster_dig` and use the
same template as the control runs.

Minor observations (no action): tiny sheet-edge slivers of neighboring art
at the right edge of `dig_head_baseblank.png` and specks at the edges of
`dig_turnaround_front.png` / `dig_turnaround_three-quarter.png` — sub-1%
of frame, same class of artifact present in the other characters'
extractions.

**Fix applied:** `dig_original_solo.txt` claimed "full body front view on
white background." The image is a **three-quarter view on a cream
background**. Caption corrected to match, in the local dataset and on the
pod (`/workspace/lora-training/datasets/dig/dig_original_solo.txt`),
verified by read-back; Kai's training confirmed undisturbed.

## 2. ALTON2 — PASS with flags (runs after Dig)

All 21 images viewed, including full-size views of the two generated
images that looked suspect at contact-sheet size.

- **Extracted (9)** — `alton2_card.png` + 8 turnaround crops: locked design
  throughout (cream-white goat, big curved tan horns, goatee, black pork
  pie hat, slim black tie; the turnaround's black collar is part of the
  approved batch-16 art).
- **Generated (12)** — no design drift found. Horns stay big/curved/tan,
  hat and tie stay on, no extra clothing anywhere.
  `alton2_gen-point-wink.webp` and `alton2_gen-arms-crossed-deadpan.webp`
  were checked at full size: the "dark garment" in point-wink is his
  pointing hoof foreshortened; arms-crossed matches the turnaround's
  collar + tie. Both clean.
- **Captions (21/21)** — the strongest in the program: the full locked
  design description is repeated verbatim in every caption, and each
  pose/background description matches its image.

Flags (signal strength, Ryan's awareness — no action taken):
1. In all 12 generated images Alton is **small in a 2048×1152 frame**
   (~15–25% of frame width). At 1024 training resolution his effective
   detail in those 12 is well below the 9 extracted crops.
2. `alton2_gen-stage-singing.webp` (painted stage, gradient lighting) and
   `alton2_gen-tiki-bar.webp` (detailed painted bar) break the flat /
   solid-background pattern of the other 19 — background style drift,
   character design intact.

## 3. KU DIAGNOSIS — what differs from the controls

Controls: Zero (35) and Keone (33) improved to their finals; Paka (39) is
the third comparison. Ku's symptoms: duplication in samples, wrong shirt
colors (yellow at step 500), identity bleed even at his best checkpoint.

**Difference 1 — a genuinely contaminated image (the duplication teacher).**
`ku_group_yni-mongooses.png` is not a dominant-figure crop. Ku stands in
the middle ~50% of the frame flanked by substantial partial figures of
**Keone (blue floral shirt, left ~25%) and Kimo (red floral shirt, right
~20%)** — three Guyz in one frame, captioned with `rooster_ku` alone
("tall figure standing in YNI Guyz group portrait"). All four Guyz
datasets contain a group crop, but Keone's, Kimo's and Kai's are
dominant-figure crops with only an edge sliver of one neighbor; Ku's is
the only three-figure slice. One image in 28, seen ~11 times per epoch
for 179 epochs, teaching "rooster_ku = a row of mongooses."

**Difference 2 — no drawn anchor art at all.** Zero, Paka and Keone each
have an original solo work + a true 4-view turnaround + multiple
expression heads. Ku has **none of those**: no solo, no turnaround, no
expression heads (his only head image is the featureless
`ku_head_baseblank.png`). Every full-body image Ku learned from is a crop
sliced from a single AI-generated candidate sheet (the batch-15
fullbody set) — plus the contaminated group crop. 100% of his full-figure
signal is generated-sheet crops; the controls' is anchored in drawn
turnaround/solo art.

**Difference 3 — thinnest full-figure signal.** 17 of Ku's 28 images
(61%) are face-part or feet component crops; only 5 show a full figure
and 1 of those 5 is the contaminated group crop. Keone carries a similar
part count but balances it with 6 full-body + 5 head images.

**On the yellow shirts:** no yellow-shirted figure exists anywhere in
Ku's dataset. But Difference 1 teaches the trigger to mean "Guyz in a
row, assorted shirt colors" (blue and red are literally in the frame),
and no caption in any Guyz dataset names a shirt color — color identity
rides on the images alone, and Ku's clean color signal is just 4
generated-sheet crops. Once the trigger binds to the group instead of
the green one, a duplicate can come out in any Guyz color, Kai's yellow
included. The wrong color is downstream of the contamination, not a
separate bad image.

**Cleared:** caption structure (identical template to the controls,
trigger present in all 28), training settings and sample prompts
(identical across all nine runs — see Verdicts). Ku's 1,969-step total
is a quantity shortfall already on record, not a settings difference.

### Warning that travels: Kimo and Kai share Ku's recipe

Kimo's (23) and Kai's (26) datasets are built exactly like Ku's — 4
candidate-sheet fullbody crops + group crop + baseblank + parts, no
turnaround, no solo, no expression heads. Kimo's final already regressed
(washed-out/duplicated at 2000, ckpt 1499 kept) — consistent with the
same weakness. **Kai is training right now on the same structure.** His
group crop is cleaner than Ku's (dominant figure, one red edge sliver),
but the structural risk is identical. Expect Kai's comparison to matter;
do not assume his final is his best.

## Fixes applied

1. `dig_original_solo.txt` corrected (local + pod, verified) — see §1.
2. `lora-output/LORA-MANIFEST.md`: Ku's canonical entry now marked
   **"BEST AVAILABLE — NOT PRODUCTION-READY (dataset suspect, Ryan
   2026-12-31)"** with a pointer to this audit.
3. Ku's dataset: **no changes** (diagnosis only, per Ryan's ruling).

## Open decisions for Ryan

1. **Ku rebuild (no spend requested now):** when/if a retrain is ever
   authorized, the dataset needs first: drop or re-crop
   `ku_group_yni-mongooses.png` to Ku alone, and add drawn anchor art
   (a true turnaround set + solo) to replace or outweigh the
   generated-sheet crops. Until then ckpt 999 stands as best-available.
2. **Kai expectation:** his run finishes on the Ku-class dataset
   structure. Recommend his wrap comparison be treated as mandatory
   (already standing rule) and his result judged with this audit in hand.
3. **Alton2 (optional, judgment call):** the two painted-background
   generations and the small-in-frame generated set could be swapped for
   tighter flat-background crops before his run starts — the dataset
   passes as-is; this is polish, not a fault fix.
