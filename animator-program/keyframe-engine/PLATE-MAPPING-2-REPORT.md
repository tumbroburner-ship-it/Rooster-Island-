# PLATE MAPPING 2 — Ep1 vector chain (2026-12-30)

Tranche 2, same discipline as tranche 1 (`PLATE-MAPPING-REPORT.md`).
The renderer-features pass unmasked vehicle blocks that had been
failing behind earlier gates; the latest verify carried **13 no-plate
fails**: blocks 0, 1, 85, 88, 91, 92, 99, 102, 103, 157, 160, 161, 168.
Each block's location was taken from the screenplay of record
(`EP01-SCREENPLAY-V3.md`), its POSED3 note / vehicle_track line, the
background list of record (`studio/backgrounds/gemini-packet/BACKGROUND-LIST.md`),
and the mapping conventions already in `vec_chain_data.json`. Where a
v2 plate exists for a location it was preferred. No block was mapped
to a plate of a different location or time-of-day than the data
specifies.

**Result: 11 of 13 mapped. 2 left unmapped by instruction (below).**

Updated file: `keyframe-engine/vec_chain_data.json` — `block_plates`
163 → 174 entries (local only, not pushed). Backup of the pre-pass
file: `vec_chain_data-pre-plates2.json`.

## Mapped (11)

### `travel-stock/TS03-blazer-town-night-anchored-v2.webp` — town street, night (1)
BACKGROUND-LIST row 9 names TS03 the travel-stock plate of record for
the night town; the v2 is the verified 16:9 empty reframe. Same plate
as the already-mapped blocks 86/87.
- **85** (beat 3.12) — POSED3 note: "Town edge: Coronet spots the
  Blazer in the mirror and floors it. Chase The Diamond starts."
  Screenplay Sc3 beat 5: "Chase starts RIGHT OUTSIDE TOWN — Coronet
  spots the Blazer in the mirror, drops the act, floors it." The
  chase-start beat sits at the town edge, immediately before the
  TS03-mapped town blocks 86/87.

### `travel-stock/TS02-blazer-jungle-anchored-v2.webp` — jungle dirt road, night (5)
BACKGROUND-LIST row 10 names TS02 the plate of record for the jungle
traverse (Sc3 beats 6–7); the v2 is the empty jungle road (characters
and SUV removed in the backdrop-fix batch). Same plate as the
already-mapped blocks 89/90.
- **88** (beat 3.15) — the banana-leaf beat. Screenplay Sc3 beat 6:
  "THROUGH THE JUNGLE — dirt road, headlights bouncing, banana
  leaves slapping windshields." POSED3 vehicle line entry: "jungle
  dirt road".
- **91** (beat 3.18) — washboard hill, both cars airborne in turn.
  Same jungle leg (screenplay beats 6–7 are one traverse); POSED3
  vehicle line entry: "the washboard climb". No separate washboard
  plate exists or is called for — the hill is a feature of the dirt
  road, and TS02 is the only jungle-road plate on file.
- **92** (beat 3.19) — the LEAD CHANGE: Coronet threads two palms,
  Blazer takes the lake-sized puddle and exits ahead. Screenplay Sc3
  beat 7, the near-miss gag inside the same jungle traverse; the
  puddle is on that road (its splash plays in-cab on the mapped
  blocks 93/94). POSED3 vehicle line entry: "ahead, at speed".
- **102, 103** (beat 3.27) — POSED3 note: "Blazer lights on, takes
  the other fork: the winding jungle way to the rocks road, through
  Limu Cove." The fork turn itself is on screen across blocks
  97–100 (POSED3's own `direction_reset` note on this track), so by
  102 the Blazer is off the fork and on the winding jungle way; the
  track's apex is named "the winding jungle way". TS02 is the jungle
  dirt road plate of record. Block 103 is the beat's continuation
  pass — "poses ride the first pass of the beat" — and takes the
  first pass's plate, per tranche 1's continuation convention.
  (Alternative considered and set aside: `the-fork-night-v2.webp` —
  it is the plate of the turn the beat departs from, not of the road
  the beat names and travels.)

### `the-fork-night-v2.webp` — the Fork, night (1)
BACKGROUND-LIST row 12; same plate as the already-mapped fork blocks
95–98, 100, 101.
- **99** (beat 3.24) — POSED3 note: "Zero kills the lights and
  coasts." Screenplay Sc3 beat 8: "Zero cuts engine lights and
  coasts a fork; Coronet blows past the wrong way." The coast is the
  fork beat itself, bracketed by the fork-mapped blocks 95–98
  (fork ahead) and 100 (Coronet down the fast fork).

### `east-shore-rocks-dawn-v1.webp` — the Rocks, east shore, dawn (3)
BACKGROUND-LIST row 18: the Sc6 dawn-reveal plate — sun rising
behind the formations, light through the conch-shaped rocks. Same
plate as the already-mapped blocks 158, 159, 164–167. No v2 exists
for this plate.
- **157** (beat 6.1) — POSED3 note: "Tie-In 5, ten stills,
  uncompressed: sun BEHIND the formations, cast silhouetted, light
  through the conch-shaped rocks." Screenplay Sc6 beat 1, word for
  word the row-18 description.
- **160, 161** (beat 6.4) — the laugh in three stages, Mona/Ika/
  Brine in the crowd (screenplay Sc6 beat 2, same east-shore dawn
  setting; the wrong-rocks cutaway is a different beat, already
  mapped at 162/163). Block 161 is the continuation pass and takes
  the first pass's plate.
- **168** (beat 6.9) — POSED3 note: "Hold on the flower, then the
  cast, bruised and empty-handed, watching the light." Screenplay
  Sc6 tail: Paka's flower is left at the rocks' edge (blocks
  164–167, this plate) and the whole cast watches the light
  (screenplay beat 4). Mapped — see the verify note below: it now
  fails on its true next gate, not the plate gate.

## Left unmapped (2) — by instruction

- **0, 1** (beat 0.1) — the cold-open pair. Awaiting Ryan's ruling
  (name one plate as the bed, or commission a dedicated cold-open
  bed plate). Not touched, per the standing instruction carried
  over from tranche 1.

## Not touched

- **Block 2** — its mapping rides on Ryan's open morning-vs-evening
  marker. Left exactly as it stands.

## Verification

Re-ran the chain verify locally for real with the chain interpreter:
`animator-program/vector-proof/tools/venv/bin/python
keyframe-engine/render_ep01_vec.py --verify`.

- Counts before: **perform 116, plate-only 14, vehicle 7, prop 3,
  fail 36.**
- Counts after: **perform 119, plate-only 14, vehicle 14, prop 3,
  fail 26.**
- All 7 unmasked vehicle blocks (85, 88, 91, 92, 99, 102, 103) now
  resolve **VEHICLE** on their mapped plates.
- Blocks 157, 160, 161 now **PERFORM** on the dawn plate.
- Block 168 cleared the plate gate and now fails on its true next
  gate — rig 'quicksilver' has no vector-library package (its
  coverage-pass ensemble placement includes Quicksilver/O.P.) —
  the no-package queue, not a plate gap.
- The only remaining no-plate fails in the chain are blocks 0 and
  1, left unmapped above. No block that passed before this pass
  fails after it.
