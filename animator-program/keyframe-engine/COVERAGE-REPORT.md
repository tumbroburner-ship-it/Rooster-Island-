# COVERAGE REPORT — Ep1 pose tracks & placements (2026-12-30)

Desk pass over the vector chain's fail-loud queue: the missing pose
tracks authored, the prose pose entries converted to the renderer's
executable vocabulary, the ENSEMBLE entries split into named
individuals, and placements authored for every block that was
failing on them.

**Files changed** (originals backed up alongside as
`*-pre-coverage.json`; nothing pushed to GitHub):

- `ep01-keyframe-script-POSED3.json` — pose tracks, `matched`
  conversions, ensemble splits, two staging corrections; a
  `coverage_pass` note is recorded in the file itself.
- `vec_chain_data.json` — 110 placements added across 70 blocks
  (all other keys, including the prop build's `prop_tracks` and
  `vehicle_geometry`, preserved untouched).
- Authoring script kept for provenance: `coverage_author.py`.

**Counts** (renderer `render_ep01_vec.py --verify`, 176 blocks):

| | perform | plate-only | vehicle | prop | fail |
|---|---|---|---|---|---|
| Start of this pass* | 39 | 7 | 15 | — | 115 |
| End of this pass | **116** | **11** | 7 | 3 | **39** |

\* Measured in-session after the package-mapping landed. Attribution
caveat: three parallel builds landed *during* this pass — the
renderer wiring for the prop path and the vehicle path, and the
Gemini plates (Blazer cab interior, Hut doorway) being mapped.
Those account for the vehicle bucket's reclassification (15 → 7,
with several chase blocks now reaching the plate gate instead) and
the 3 prop performs (blocks 2, 25, 65). Everything itemized below
is this pass's own data work, and every block it touched was
re-checked individually. No block that performed at the start of
the pass fails at the end of it.

---

## 1. Pose tracks authored — the 22 speaker-no-track blocks

All 22 now perform, except block 8, which resolves to its correct
gate (insert — see §5). Keys follow the script's own grammar
(neutral hold → action key ~0.6s ease-out → hold → neutral at
duration); every pose is in the script's vocabulary. New entries
carry `confidence: "authored-coverage-2026-12-30"`.

- **Scene 1, the pier** — 10 (Ika, `attend`; staged as her
  close-up per the beat's own pose_fallback, Ika alone in frame),
  11 (Mona `attend` with a lean-in on the story's turn + Ika
  listening `attend`), 13 (Mona `attend` with a look-up on "only
  shows itself at dawn" + Ika listening). Placements reuse blocks
  6/17's established two-shot values exactly; block 10's close-up
  is placed (0.50, 0.02, 1.10).
- **Scene 1, Mango's exterior** — 26 (Paka `attend`→`lean-in`,
  her close-up per the beat's pose_fallback), 28 (Paka
  `attend`→`point` on "Run along, Brine" + Brine `attend`→
  `turn-away` as he is sent off; Brine's placement matches the
  continuation block 29's established staging). Blocks 27/29 ride
  these tracks as continuations and now perform.
- **Scene 2, the Hut** — the scene's established grammar is
  speaker singles (blocks 41/54/55/57), and the new tracks follow
  it: 38 Zero `attend` ("We're closed."), 39 Paka `lean-in`, 42
  Zero `attend`, 43 Paka `attend`→`shrug` ("Semantics, darling."),
  44 Paka `step-forward`→`reach` (she stops at the shelf, picks
  up the shell — the beat's note), 45 Zero `think`, 46 Paka
  `look-down`→`count` (the little book on the counter, opened),
  49 Paka `reach`→`look-down` (picks up the newspaper scrap,
  reads the clue), 56 Dig `attend`→`shrug` ("Oh, now he pours.",
  placed exactly as block 40 places Dig), 58 Zero `offer`, 59
  Paka `reach`→`point` (sets the shell down; "Race you to the
  rocks."), 60 Zero `attend`, 61 Paka `freeze` ("I know enough."
  — Moriarty stillness), 63 Zero `think`→`attend` (the decision
  lands). 62 is the scene's two-shot, as its note stages it (Dig
  looks at Zero): Dig `lean-in`, Zero `attend`.
- **142 (5.4)** — Ron Rico's arrival line: `arms-wide`, the
  triumph state he performs in 140/144; Zero and Dig were already
  tracked. He is placed left (0.18, 0.20, 0.72) against their
  established right-side staging.

## 2. Block 114 — the plant is covert now

The beats audit flagged beat 4.11 matched to `offer` — the warm
handoff Zero uses pouring drinks — for the episode's one hard
cut, where Paka covertly slips Ron Rico the plated conch. The
entry's keys are re-authored to **`tuck-carry`**: the wing folded
across the body (forearm −96° in the vocabulary's own data), the
conch passing low and close, held 0.6s→4.0s, then released. Of
the vocabulary's candidates, `hold-close` reads as a clutch to
the chest (too visible, both wings up); `tuck-carry` is the one
that reads as a slip. The reasoning is recorded in the entry's
new `performance_note`. So a covert pose the vocabulary supports
exists; nothing had to be flagged as unstageable.

## 3. Prose `matched` fields converted — 38 entries

Every one of the 41 prose entries the beats audit counted had
vocabulary-valid *keys*; what was prose was the `matched` label.
Each is now the entry's headline vocabulary pose, with the
original prose preserved verbatim in a new `performance_note`
field. **No key timing changed anywhere** — the fight contact
frames ride their keys, and they are untouched: F-01 (block 128,
Town: look-down → freeze hold → yank-back → splash-sit), F-02
(block 149, `rake`), F-04 (block 147, the flourish ending on
`tap`), B06 (block 152, the cooler `swing` with Ron Rico's
reaction in F5 order — `recoil` → `fall-back` → `sit`).

Headline choices, briefly: 24 Paka → `freeze` ("very still" is
the freeze key she already held); 79 Keone → `stride-plant`;
85 → `drive-lean`; 88 Dig → `reach` (the leaf peel); 91 Zero →
`drive-lean`, Dig → `ride-brace`; 99 → `drive`; 111 O.P. →
`bow-head` (asleep is the state, the wake is a moment); 124 Zero
→ `drive`, Dig → `ride-brace`; 125 ×4 Cats → `hop-air`; 126 →
`arms-wide`; 127 → `point`; 128 Town → `yank-back`; 129
Quicksilver → `reach`; 130 Charley → `freeze`; 133 ×4 Cats →
`look-up`; 137 → `attend`; 140/144 Ron Rico → `arms-wide`; 148
→ `kick`; 152 Dig → `swing`, Ron Rico → `fall-back`; 153 →
`sit`; 159 → `hold-close`; 162 Kainoa → `reach-face` (the shades
come off); 171 Zero → `attend`; 86/93/94 → `attend`.

## 4. ENSEMBLE entries split — 5 entries, 25 individuals

The renderer routes pose entries by character
(`POSE_CHAR_TO_RIG`), so each named individual now has his own
entry, keys copied verbatim from the group entry, prose preserved
in `performance_note`:

- **79 (3.7)** — the other three Guyz scramble with Keone:
  Ku (`yni-green`), Kimo (`yni-red`), Kainoa (`yni-yellow`)
  added beside Keone's existing entry. **Performs** — all four
  Guyz, distinct bodies, distinct rigs.
- **95 (3.22)** — the four Guyz lean together: Keone, Ku, Kimo,
  Kainoa. The block itself performs via the vehicle path (it
  carries the Blazer/Coronet vehicle track; occupants ride
  in-cab per that path's doctrine), so these entries and their
  placements stand as the staged pose data behind it.
- **157 (6.1)** — Zero, Dig, Ron Rico, Mona, Ika, Brine in the
  silhouette line the entry's own text names, `watch` keys,
  placed left→right in that order. **Still fails — no plate**
  (see §6).
- **160 (6.4)** — the laugh: Ika and Brine added beside Mona's
  existing entry (the note names the three of them in the
  crowd), placed in the crowd beside her. **Still fails — no
  plate.**
- **168 (6.9)** — the whole cast watching the light: the named
  six plus the Cats (Country, Town, Quicksilver, O.P.), placed
  in one line. **Still fails — no plate**, and would next fail
  on Quicksilver/O.P.'s missing packages.

## 5. Staging corrections (script's own claims, completed)

Three judgment calls, all reversible from the backups, all made
from the script's own stated staging rather than new invention:

- **Block 8 (1.4), speaker field**: `MONA PUKA` → `MONA PUKA
  (O.S.)`. The block's own pose_fallback stages an insert — the
  torn map scrap fills the frame and Mona speaks *over* it. With
  the correction the block fails at its true gate (insert, no
  vector for the scrap) instead of demanding a performance the
  script never staged.
- **Block 18 (1.12)**: Ika's protest is off-screen; the shot's
  content is the walk-off, which beat 1.11 (block 17) staged as
  Mona's turn-away. Mona's exit now continues through this block
  (`turn-away` → steps → stride) instead of the block assuming
  an empty frame. **Performs.** This is the one genuinely
  directorial call in the pass — flagged here for review.
- **Continuation stubs (4, 9, 23, 34, 66, 170, 173, 175)**: a
  `2/2` block's pose_fallback is a stub ("poses ride the first
  pass") that never carried the beat's content claim, which the
  script states on the first pass. The claim was carried over:
  170/173/34 now resolve plate-only on exactly the content their
  first passes already pass on (the Hut in first light; the
  weather tag over the morning plate; the empty doorway), and
  4/9/23/66/175 now fail with the correct reason (insert — the
  radio, the map scrap, the souvenir conch) instead of
  "not established."

## 6. Placements authored — 110 across 70 blocks

Every block failing on placements at the start of the pass is
placed, following each scene's established staging (values
reused from the scene's performing blocks wherever they exist).
Axis discipline kept throughout: Scene 5 plays Ron Rico left /
Zero right (as in 144/148/154); Scene 4's Paka singles reuse
(0.42, 0.10, 0.84) verbatim; the Hut singles sit at the scene's
established sizes. Placements carry position/scale only — no
sprite is flipped, ever. Per-block detail:

- **Scene 1**: 28 Brine; 32 Brine+Zero (the beat-1.21 Hut
  tie-in two-shot); 10/11/13/18 in §1.
- **Scene 2 (Hut)**: 37 Paka's entrance; 48 Zero (the seal
  beat); 50/52/67 Zero; 64 Zero (the picture tie-in); 70 Paka
  alone (71 inherits as its continuation); 72 Paka leaves; the
  §1 dialogue singles.
- **Scene 3**: 75 Ku, 76 Kimo, 77/78 Kainoa (singles matching
  block 74's framing, each under his own rig); 79 the three
  added Guyz around Keone's established spot; 81 Zero+Dig
  loading the Blazer (82 inherits); 83 Dig; 84 Zero; 86 Kimo,
  87 Keone, 89 Ku, 90 Kainoa (in-car singles on the travel
  plates); 95 the four Guyz (staged behind the vehicle path).
- **Scene 4 (Limu Cove)**: 106/109/113 Country; 107/112/128/
  137 Town (128 is F-01's block — Town centered on the boards,
  (0.48, 0.20, 0.72)); 116 Ron Rico; 117/120 Paka; 121/123 Dig;
  122/127 Zero; 125 all four Cats spread boat-to-boat; 126
  Country (the stand-down); 133 all four Cats low in frame,
  looking up; 135/138 Country; 136 Country+Town counting.
- **Scene 5**: 146 Paka on the rocks (her established vantage
  values from 151/164); 147/149/150 Ron Rico; 148 Ron Rico
  beside Zero's existing placement; 152 Ron Rico beside Dig's;
  153 Dig + the seated Ron Rico; 142 in §1.
- **Scene 6/7**: 157/160/168 staged (§4 — plate-gated); 162
  Kainoa on the wrong rocks, matching 163's scale; 171 Zero at
  his counter (block 54's values).
- **93/94**: the cab-interior plate landed during this pass —
  Dig placed as passenger (0.62, 0.28, 0.64), Zero as driver
  (0.38, 0.28, 0.64). **Both perform.**

## 7. Still failing — 39 blocks, named by cause

- **No plate mapped (13)** — the plate lane's queue, not pose
  data: 0, 1 (the cold-open montage — Ryan's open ruling);
  85, 88, 91, 92, 99, 102, 103 (chase beats the vehicle path
  now reaches; their road/cab plates are unmapped); 157, 160,
  161, 168 (the Scene 6 cast beats — east-shore dawn plates
  unmapped for them; 157's own note says its dawn art waits on
  Paka's lei).
- **Insert, subject has no vector (13)** — 3, 4, 8, 9, 22, 23,
  47, 51, 53, 66, 68, 69, 175: the radio, the map scrap, the
  newspaper, the USS Conch picture, the book pages. The prop
  lane's queue (the batch-1 traces cover the book, conch, map
  halves, sticker, tray — blocks 2, 25, 65 already perform as
  props).
- **No vector package (9)** — 108, 110, 125, 129, 133
  (Quicksilver), 111 (O.P.): no face sheets exist — art-gated.
  130, 131, 132 (Charley): cutting source is Ryan's open call.
  Blocks 125/133 now reach this gate because their Cat/Town
  placements cleared — the queue advanced, it did not grow.
- **Unperformable vehicle (1)** — 119: the SKIFF has no layers
  or wheel art on file.
- **Not established (3)** — 101, 158, 174: **left untouched on
  purpose.** Each is a Medium Rare voice-over beat whose
  pose_fallback claims characterless content (the fork at
  night; the dawn reveal; the souvenir conch) in phrasing the
  renderer's characterless patterns don't recognize. The
  script's claims look true, but completing them is a wording
  change that flips FAIL → plate-only on a block nobody has
  performed — that call belongs to the parent/Ryan, not this
  pass. (174's subject, the souvenir conch, may also be a prop-
  lane candidate instead.)

## 8. Verification

- Every key pose in every entry of the edited script asserted
  against the script's pose vocabulary: 0 unresolved; every
  entry's `matched` is now a vocabulary pose.
- `render_ep01_vec.py --verify` re-run at the end of the pass:
  **perform 116 / plate-only 11 / vehicle 7 / prop 3 / fail 39**
  (report: `vec-out/verify-report.json`).
- Spot-resolved plans inspected for blocks 11, 18, 28, 62, 79,
  95, 114, 142 — characters, placements and speaker routing all
  as authored.
