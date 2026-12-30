# PLATE MAPPING — Ep1 vector chain (2026-12-30)

Desk pass over the 50 blocks that failed the chain verify with "no empty
plate is mapped for this block's location". Each block's location and
time-of-day were taken from the screenplay of record
(`EP01-SCREENPLAY-V3.md` scene headings), the block's POSED3 note /
still / pose_fallback, the production's own background list of record
(`studio/backgrounds/gemini-packet/BACKGROUND-LIST.md`), the v3
renderer's authored plate tables (PLATE_EXT / PLATE_EXT3 / BLOCK_BASE),
and the mapping conventions already in `vec_chain_data.json`. Where a
v2 plate exists for a location it was preferred. No block was mapped to
a plate of a different location or a different time-of-day than the
data specifies.

**Result: 44 of 50 mapped. 6 left unmapped (below) — no plate on disk
genuinely matches them.**

Updated file: `keyframe-engine/vec_chain_data.json` — `block_plates`
115 → 159 entries (local only, not pushed).

## Mapped (44)

### `mangos-interior-night-v1.webp` — Mango's interior bar, night/lamplight (1)
- **2** (beat 0.2) — cold-open insert: the little book open on Mango's
  bar, lamplight, a stake changing hands. Screenplay cold open names
  this exact shot; BACKGROUND-LIST row 4 (plate approved 2026-12-30).
  ⚠ See the flag under Ambiguous — this beat carries Ryan's open
  morning-vs-evening ruling.

### `pier-golden-hour-v2.webp` — the Pier, golden hour (9)
Scene 1 is EXT. THE PIER — GOLDEN HOUR in full; same plate as the
already-mapped pier blocks 5, 6, 14–17, 19–21.
- **3, 4** (1.1) — radio on a crate, gulls, water on pilings.
- **8, 9** (1.4) — the torn-map insert, played at the pier in the
  Mona/Ika exchange. (Location mapping only; the chain's insert gate
  still governs the shot itself.)
- **10** (1.5) — Ika close-up. **11** (1.6) — Mona/Ika panel.
- **18** (1.12) — the walk-off. **22, 23** (1.15) — the radio coverage
  shot, same still family as 1.1.

### `mangos-exterior-v2.webp` — Mango's exterior, golden hour/sunset (2)
Paka's shadow beat plays under Mango's awning (BACKGROUND-LIST row 3);
the surrounding blocks 24, 26, 28–31 already sit on this plate.
- **25** (1.17) — insert: her wing down the little book's page, inside
  that beat. **27** (1.18) — continuation pass of block 26's shot.

### `travel-stock/TS03-blazer-town-night-anchored-v2.webp` — town street, night (2)
- **86** (3.13), **87** (3.14) — screenplay chase beat 5: the chase
  starts right outside town. BACKGROUND-LIST row 9 names TS03 the
  travel-stock plate of record for the night town; the v2 is the
  verified 16:9 empty reframe from the backdrop-fix batch.

### `travel-stock/TS02-blazer-jungle-anchored-v2.webp` — jungle dirt road, night (2)
- **89** (3.16), **90** (3.17) — through the jungle, dirt road,
  headlights bouncing (C05 coverage). BACKGROUND-LIST row 10; the v2
  came back from Gemini with characters and the SUV removed — an
  empty jungle road.

Note: 86/87/89/90 are the first `block_plates` values carrying a
subfolder path. The renderer resolves `studio/backgrounds/<value>`,
so the paths resolve as-is.

### `the-fork-night-v2.webp` — the Fork, night (1)
- **101** (3.26) — Medium Rare's line plays over the wrong-fork shot;
  same location as the already-mapped fork blocks 95–100.

### `limu-cove-flotilla-dawn-v1.webp` — Limu Cove flotilla (2)
- **104** (4.1), **105** (4.2) — the Scene 4 establishing beats
  (flotilla, hoods asleep in boats, the shack). Mapped to the same
  plate as all 25 other Scene 4 flotilla blocks in the chain, so the
  scene sits on one plate. (BACKGROUND-LIST row 13 names
  `limu-cove-flotilla-v2.webp` as the stocked Sc4 plate — the chain's
  existing convention is dawn-v1 throughout; flagged here rather than
  splitting two blocks onto a different-looking plate mid-scene.)

### `east-shore-rocks-predawn-v1.webp` — the Rocks, east shore, pre-dawn grey (11)
Scene 5's setting per the screenplay: "rocky point at the island's
east shore, pre-dawn grey-blue" (BACKGROUND-LIST row 17). No v2 exists
for this plate.
- **139** (5.1, the formations held in the grey), **145** (5.7),
  **146** (5.8, Paka above on the rocks), **147** (5.9), **148** (5.10),
  **149** (5.11), **150** (5.12), **151** (5.13), **152** (5.14),
  **153** (5.15), **154** (5.16, Ron Rico in the sand).

### `east-shore-rocks-dawn-v1.webp` — the Rocks, east shore, dawn (7)
- **155, 156** (5.17) — the beat where light starts on the horizon
  ("Dawn ART waits"; screenplay: "Light begins at the horizon behind
  the rocks — hands into Scene 6 dawn"). The predawn→dawn boundary is
  placed here, at the beat that names it.
- **158** (6.2) — Medium Rare over the sunrise; Scene 6 stands on the
  east shore with the sun rising behind the formations. Same plate as
  the already-mapped block 159.
- **164, 165** (6.7) — Paka works the crowd at the rocks, stakes
  returned. **166, 167** (6.8) — Paka alone at the rocks' edge, the
  flower left on the stone. (The v3 chain used the T5-10 character
  still as these blocks' base — a character still is not a plate;
  this is the empty plate of that location and hour.)

### `wrong-rocks-dawn-v1.webp` — the Wrong Rocks, dawn (1)
- **163** (6.6) — Ku at the wrong rocks (T5-08 silhouettes); same
  plate as the already-mapped block 162.

### `hut-x-change-interior-morning-v2.webp` — Hut X Change interior, morning (6)
Scene 7, the Hut tag, first light — same plate as the already-mapped
block 171.
- **169, 170** (7.1), **172, 173** (7.3), **174, 175** (7.4).

## Still unmapped (6) — true gaps, exact plate needed

- **33, 34** (beat 1.22) — the bridge's closing frame, established in
  the script's own pose_fallback as characterless plate content: "the
  empty Hut doorway in lamplight". **Needed: an empty Hut X Change
  doorway/exterior plate, evening lamplight.** None exists in
  `studio/backgrounds/` (the T2-10 doorway frame is a still, not a
  stocked empty plate, and the Hut interior-night plate is a different
  shot). Once stocked, these blocks go plate-only.
- **93, 94** (beats 3.20, 3.21) — in-cab dialogue over the
  lake-puddle splash beat (Zero unbothered, Dig soaked). **Needed: a
  '77 Blazer cab interior plate, night.** None exists; the v3 chain
  named in-cab as a no-plate location too.

## Ambiguous (2 blocks + 1 flag)

- **0, 1** (beat 0.1) — the cold open's first half is a montage bed:
  the travel-stock plates TS01–TS04 re-cut under the DJ line, plus the
  waking-radio insert. No single plate is this block's location, and
  the four TS plates are different shots (coastal, jungle, town,
  coastal). Left unmapped — needs either a ruling naming one plate as
  the bed or a dedicated cold-open bed plate.
- **Block 2 flag** (mapped, above): beat 0.2's note carries
  "[OPEN — Ryan] Morning vs. evening". The data as written specifies
  night plates and lamplight, and the screenplay's cold open describes
  lamplight, so it is mapped to the night interior — but if Ryan rules
  the beat to morning/evening, this one mapping changes with the
  ruling.

## Verification

Re-ran the chain verify locally for real:
`python3 render_ep01_vec.py --verify` (it runs without the pod;
cairosvg is not installed on this VM but the verify path does not
need it).

- Counts before: perform 24, plate-only 2, vehicle 15, fail 135.
- Counts after: **perform 33, plate-only 7, vehicle 15, fail 121.**
- Of the original 50 plate-fail blocks, only the 6 named above still
  fail on the plate gate. 14 of the 44 newly mapped blocks now perform
  or resolve plate-only (104, 105, 139, 145, 151, 154, 155, 156, 164,
  165, 166, 167, 169, 172). The other 30 now fail on their true next
  gates — no pose track / not established as characterless (11),
  missing placements (7), the yni package gap (5), the insert gate
  (4), speaker-without-pose-track (3) — which is the coverage queue's
  remaining work, now visible instead of masked behind the plate
  failure.
