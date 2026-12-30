# Audit 3 — PLATES (2026-12-30)

Scope: `studio/backgrounds/gemini-packet/audit_plates.py` re-run against
the current `keyframe-engine/vec_chain_data.json`, plus a disk-vs-map
enumeration of every plate image under `studio/backgrounds/`.
Read-only; nothing changed.

## Verdict: PASS (geometry), with 6 softness warnings and 3 known plate gaps

- **0 code-referenced plate failures.** The map now references **17
  distinct plates across 159 blocks**; every one exists on disk and is
  true 16:9.
- **6 upscale warnings** (not failures): plates at 2048×1152 render onto
  the 2560×1440 plate canvas — aspect-correct, softer than native.
- Emptiness caveat: `audit_plates.py` verifies aspect only. Emptiness of
  the v2 set rests on the earlier visual pass (hut interior, training
  hall, tent, ck-bait-shop eyeballed clean; TS02's baked-in characters
  were removed in its v2) — the script itself cannot prove a plate is
  character-free.

## Referenced plates (17) — all PASS aspect

Native 2688×1512: hut-x-change-interior-v2, hut-x-change-interior-morning-v2,
hut-x-change-interior-night-v2, limu-cove-shack-v2,
limu-cove-shack-interior-v2, mangos-exterior-v2, pier-golden-hour-v2,
street-day-v2, the-fork-night-v2, travel-stock/TS02-blazer-jungle-anchored-v2,
travel-stock/TS03-blazer-town-night-anchored-v2.

Upscale warnings (2048×1152, 16:9 but below the 2560×1440 canvas):
east-shore-rocks-dawn-v1, east-shore-rocks-predawn-v1,
limu-cove-flotilla-dawn-v1, mangos-exterior-night-v1,
mangos-interior-night-v1, wrong-rocks-dawn-v1.

No referenced plate is missing on disk.

## Plates on disk that no block references (66 of 83 image files)

Not defects — Ep1's map covers 17 locations; the rest are superseded
v1s, other episodes'/scenes' stock, and the mockup working set. Grouped:

- **Superseded v1 originals of referenced v2s (10):** hut-x-change-interior-v1,
  hut-x-change-interior-morning-v1, hut-x-change-interior-night-v1,
  limu-cove-shack-v1, limu-cove-shack-interior-v1, mangos-exterior-v1,
  pier-golden-hour-v1, street-day-v1, the-fork-night-v1,
  travel-stock/TS02-blazer-jungle-anchored (non-v2), TS03 (non-v2).
- **Unreferenced v2 candidates (13):** ck-bait-shop-v2, honus-marina-v2,
  lagoon-dawn-v2, limu-cove-flotilla-v2, radio-free-rooster-booth-v2,
  showstage/SHOWSTAGE-02-golden-palms-framing-v2,
  travel-stock/TS01-anchored-test-coastal-v2, TS04-coronet-coastal-v2,
  unka-rhamen-courtyard-v2, unka-rhamen-fortress-v2,
  unka-rhamen-fortress-night-v2, unka-rhamen-training-hall-v2,
  yni-condo-exterior-v2, yni-condo-interior-v2. (14 counting
  tent-exterior-v1, the true empty tent plate added in the fix batch —
  it is unreferenced because no Ep1 block maps to the tent exterior yet.)
- **Other-location / other-episode stock (12):** ck-bait-shop-v1,
  ervs-fish-fry-v1, honus-marina-v1, lagoon-dawn-v1,
  mangos-exterior-OG-sunset.jpg (Ryan's original art — never to be
  regenerated), mangos-interior-afternoon-v1,
  punakos-bait-shop-interior-v1, radio-free-rooster-booth-v1,
  radio-free-rooster-tower-v1, showstage/SHOWSTAGE-01-naked-showroom-stage,
  showstage/SHOWSTAGE-02-golden-palms-framing (non-v2),
  tent-interior-day-v1, tent-interior-night-v1,
  travel-stock/TS01-anchored-test-coastal (non-v2),
  TS04-coronet-coastal-anchored (non-v2), yni-condo-exterior-v1,
  yni-condo-interior-v1, unka-rhamen-* v1 set (4).
- **gemini-packet/mockups/ working set (20 files):** the pre-fix
  mockups (east-shore, hut, lagoon, limu, mangos, punakos,
  radio tower, street, tent interiors, fork, unka set, wrong-rocks) —
  working papers, not plates.

(Full per-file list was enumerated in the audit run: 83 image files
total, 17 referenced, 66 unreferenced, 0 referenced-but-missing.)

## Known plate gaps (from Audit 1's verify — plates that do not exist yet)

- Blocks 93/94: '77 Blazer cab interior, night — does not exist.
- Blocks 33/34: empty Hut doorway, evening lamplight — does not exist.
  (Both were farmed to Gemini at audit time; nothing filed on disk yet.)
- Blocks 0/1: the cold-open montage bed — unmapped pending Ryan's
  ruling (name one plate, or commission a bed plate).
- Block 2's plate rides on Ryan's open morning-vs-evening ruling.

## Fix queue implied

1. File, verify and map the two Gemini plates when they land
   (cab interior → 93/94; Hut doorway → 33/34), then push.
2. Get Ryan's cold-open ruling for blocks 0/1 and the morning/evening
   ruling that settles block 2.
3. Optional sharpness pass: re-source the six 2048×1152 referenced
   plates at ≥2560×1440 if the upscale softness reads on screen —
   aspect is legal today, so this is a quality call, not a defect fix.
4. When Ep2 enters the chain, map its locations against the 14
   unreferenced v2 candidates before generating anything new.
