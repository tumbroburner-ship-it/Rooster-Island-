# BEATS AUDIT — Mouth / Face Identity / Tone — Episode 1 (POSED3)

Read-only audit, 2026-12-30. Sources: `ep01-keyframe-script-POSED3.json`
(176 blocks), `FLAP-TRACK.json` (72 entries), `render_ep01_vec.py` (the
chain's own contract: `RIG_TO_LIB`, `SPEAKER_TO_RIG`, `mouth_model`,
`flap_windows`), studio rig JSONs under `studio/rigs/`, and the
vector-library rig-parts. Nothing was edited.

**Indexing, verified:** FLAP-TRACK keys are **1-based** — key = POSED3
block index + 1 (the renderer's `flap_windows(idx)` looks up
`FLAP_TRACK[str(idx + 1)]`). Verified against the data: all 72 entries'
beat labels match the block at key−1, and for the 64 entries whose
speaker labels match exactly, `block_start` equals the cumulative
POSED3 start time to within 1e-13s. Block 55 = key "56", as expected.

---

## 1. MOUTH — flap track vs dialogue

Counts: **91 blocks carry dialogue; 72 have a FLAP entry; 19 dialogue
blocks have NO flap entry; 0 flap entries sit on dialogue-less blocks;
0 orphan keys.**

### 1a. Dialogue blocks with no FLAP entry — mouth never opens (19)

| block | beat | speaker | dur | dialogue |
|---|---|---|---|---|
| 18 | 1.12 | IKA FINGER (O.S.) | 3.0s | "I wasn't going tell Country!" |
| 74 | 3.2 | KEONE | 3.0s | "Eh. You hear dat?" |
| 75 | 3.3 | KU | 3.0s | "Dawn. Da rocks. Da conch." |
| 76 | 3.4 | KIMO | 3.0s | "She tink she da only one know." |
| 77 | 3.5 | KAINOA | 3.6s | "We go early, we get um first." |
| 78 | 3.6 | KAINOA | 3.0s | "Easy money — Paka holding my bet herself." |
| 79 | 3.7 | KEONE | 3.9s | "Move. Coronet. No noise till da road." |
| 86 | 3.13 | KIMO | 3.0s | "Eh! Da bird boys stay behind us!" |
| 87 | 3.14 | KEONE | 3.0s | "Lose um in da jungle." |
| 89 | 3.16 | KU | 3.8s | "Dis road no mo' road, brah!" |
| 90 | 3.17 | KAINOA | 3.0s | "Was road yesterday!" |
| 107 | 4.4 | TOWN | 3.6s | "Every time you say simple, brah, I get wet." |
| 108 | 4.5 | QUICKSILVER | 3.6s | "I got the keys, the rope, and a sandwich." |
| 110 | 4.7 | QUICKSILVER | 3.0s | "Fell in my paw." |
| 111 | 4.8 | O.P. | 3.0s | "Wake me when he's tied up." |
| 112 | 4.9 | TOWN | 3.0s | "Why am I always the rope guy?" |
| 132 | 4.28 | CHARLEY | 3.0s | "On my water, Paka." |
| 137 | 4.33 | TOWN | 3.0s | "Bad luck. Told you." |
| 163 | 6.6 | KU | 4.0s | "Lose money." |

17 of these 19 are double-blocked: their speakers (YNI Guyz ×11, Town
×3, Quicksilver ×2, O.P., Charley) also have no vector package (§2), so
no mouth could render even with windows. Block 18 (Ika, off-screen) is
the only no-entry block from a speaker the track otherwise covers.

### 1b. Speaker match — 0 true mismatches, 8 label variants

Every entry's speaker is the block's speaker. Eight entries use a
short/variant label: FLAP "MONA" vs POSED3 "MONA PUKA" (blocks 8, 11,
13, 17), "IKA" vs "IKA FINGER" (blocks 6, 10), "MEDIUM RARE" vs
"RADIO FREE ROOSTER DJ (V.O.)" (blocks 3, 22). The renderer uses only
the entry's timing, so these are cosmetic — but the two names for the
DJ should be unified before anything else keys off the speaker field.
12 entries belong to MEDIUM RARE, who is voice-only by rule (never
depicted) — correct, not a defect.

### 1c. Windows overrun the block edge — SYSTEMATIC (61 of 72 entries)

Only **11 of 72 entries lie fully inside their block**. The rest run
past the block's duration; the renderer queries mouth state only for
t ∈ [0, duration], so the overrun is silently clipped — **409.4
seconds of authored window time sits past block edges**. The pattern
is structural: entries appear authored against the dub take / scene
stretch, not POSED3's per-block durations. Worst case, block 8 (Mona,
beat 1.4): six windows spanning 55.8s→93.8s — the whole Mona/Ika
conversation — hung on one 4.4s block. Block 55 (the proof block) is
itself affected: windows at relative [1.4, 2.0], [3.55, 5.5],
[5.75, 7.65] against a 4.1s block — only ~1.15s of flap lands inside
the block against 2.4s of spoken line ("Stay. Tell me about this
map.", 6 words).

Per-block overrun (windows past edge, seconds of window time clipped):

| block | beat | # windows past edge | clipped | dialogue |
|---|---|---|---|---|
| 3 | 1.1 | 1 | 1.55s past a 7.8s block | "Good evening, Rooster Island. Trade winds out of the east, a" |
| 6 | 1.3 | 4 | 32.25s past a 3.6s block | "— Eh, I telling you, was just sitting there by the bait buck" |
| 8 | 1.4 | 6 | 65.20s past a 4.4s block | "Is half one map, Ika. Half. Look, stay torn right here, see?" |
| 10 | 1.5 | 1 | 0.65s past a 3.0s block | "Gold shell?" |
| 11 | 1.6 | 1 | 21.55s past a 4.0s block | "Gold conch. My grandma used to talk about 'em. Buried somepl" |
| 13 | 1.7 | 1 | 9.75s past a 3.6s block | "Grandma said the conch only shows itself at dawn." |
| 15 | 1.9 | 3 | 36.65s past a 5.2s block | "Huh. Five across... "buried treasure, four letters." ... "De" |
| 16 | 1.10 | 1 | 1.60s past a 3.0s block | "…Sails in a frame." |
| 17 | 1.11 | 3 | 19.20s past a 6.0s block | "— and no tell Country. That cat going sell 'em to the YNI gu" |
| 19 | 1.13 | 1 | 15.35s past a 5.4s block | "...Zero's gonna want to hear this. Zero's gonna want to hear" |
| 22 | 1.15 | 1 | 2.85s past a 3.6s block | "Update on that low-pressure system, island: it's making land" |
| 26 | 1.18 | 3 | 39.60s past a 5.4s block | "Half a map. How careless of history. The other half, if memo" |
| 28 | 1.19 | 1 | 22.65s past a 3.6s block | "Run along, Brine. Tell Zero. Let him do what he does best..." |
| 30 | 1.20 | 1 | 17.40s past a 3.8s block | "The island's already betting on it, darling. And the big mon" |
| 33 | 1.22 | 1 | 1.30s past a 4.3s block | "Brine did what Brine does — told Zero everything, twice, and" |
| 36 | 2.2 | 1 | 0.05s past a 4.4s block | "Evening at Hut X Change. Everything's for sale. Nothing's pr" |
| 37 | 2.3 | 1 | 1.15s past a 3.0s block | "Zero." |
| 38 | 2.4 | 1 | 2.25s past a 3.0s block | "We're closed." |
| 39 | 2.5 | 3 | 13.05s past a 3.0s block | "You were never closed to me." |
| 41 | 2.7 | 1 | 3.80s past a 4.1s block | "You kept my shop nice." |
| 43 | 2.9 | 1 | 3.70s past a 3.0s block | "Semantics, darling." |
| 44 | 2.10 | 1 | 5.85s past a 3.0s block | "I hear there's a map going around." |
| 45 | 2.11 | 1 | 10.20s past a 4.0s block | "I hear lots of things. Most of them from you." |
| 46 | 2.12 | 5 | 53.60s past a 5.2s block | "Half the island's got money on dawn, Zero. I'm just… holding" |
| 49 | 2.15 | 4 | 30.70s past a 4.1s block | "Brine's puzzle. Four across: 'Sails in a frame.'" |
| 50 | 2.16 | 2 | 5.75s past a 3.0s block | "He never finishes those." |
| 55 | 2.21 | 2 | 4.95s past a 4.1s block | "Stay. Tell me about this map." |
| 56 | 2.22 | 1 | 3.55s past a 3.0s block | "Oh, now he pours." |
| 57 | 2.23 | 1 | 3.75s past a 3.0s block | "You know something." |
| 58 | 2.24 | 1 | 4.65s past a 3.0s block | "I know you're thirsty." |
| 59 | 2.25 | 1 | 6.90s past a 4.0s block | "Dawn, then. Race you to the rocks." |
| 60 | 2.26 | 1 | 2.60s past a 3.0s block | "You don't know where." |
| 61 | 2.27 | 1 | 3.05s past a 3.0s block | "I know enough." |
| 62 | 2.28 | 2 | 14.80s past a 4.4s block | "She's gonna have everybody on this island chasing you by mid" |
| 63 | 2.29 | 1 | 3.70s past a 3.0s block | "Then we leave at eleven." |
| 81 | 3.9 | 1 | 6.80s past a 3.4s block | "That's the YNI going nowhere at midnight." |
| 83 | 3.10 | 1 | 4.95s past a 3.0s block | "Nobody goes nowhere at midnight." |
| 84 | 3.11 | 1 | 1.95s past a 3.0s block | "Exactly. Move." |
| 93 | 3.20 | 1 | 3.10s past a 3.0s block | "You saw da water." |
| 94 | 3.21 | 4 | 6.25s past a 3.0s block | "I saw a shortcut." |
| 106 | 4.3 | 5 | 27.50s past a 5.6s block | "Dude. Bird comes through at dawn. We slow him down, Paka pay" |
| 109 | 4.6 | 1 | 1.20s past a 3.0s block | "Why the sandwich?" |
| 113 | 4.10 | 2 | 1.85s past a 3.0s block | "'Cause you're the anchor, brah." |
| 115 | 4.12 | 2 | 14.95s past a 4.0s block | "Be there first, little brother. Be holding this. Be loud." |
| 116 | 4.13 | 1 | 2.10s past a 3.0s block | "What if it's—" |
| 117 | 4.14 | 1 | 7.55s past a 3.0s block | "It's whatever I say it is, darling." |
| 118 | 4.15 | 2 | 9.55s past a 4.5s block | "Half the island bet on the sunrise, kiddo." |
| 120 | 4.17 | 1 | 4.10s past a 3.0s block | "Your move, Zero." |
| 121 | 4.18 | 1 | 5.20s past a 3.5s block | "Limu Cove. Charley's turf." |
| 122 | 4.19 | 1 | 2.80s past a 3.0s block | "Just passing through." |
| 123 | 4.20 | 5 | 17.45s past a 3.0s block | "Nobody just passes through a flotilla." |
| 126 | 4.23 | 5 | 30.10s past a 4.0s block | "Brothers! Stand down, yeah? Nothing personal, it's a economy" |
| 127 | 4.24 | 3 | 16.90s past a 3.0s block | "Country. Your brother's holding the rope wrong." |
| 134 | 4.30 | 2 | 2.50s past a 4.5s block | "Tell Paka the toll's paid." |
| 135 | 4.31 | 2 | 3.10s past a 3.0s block | "Dude's classy for a hostage." |
| 138 | 4.34 | 2 | 4.30s past a 3.2s block | "It's not luck if I plan it, brah." |
| 141 | 5.3 | 2 | 6.80s past a 6.0s block | "First! I win! Tell Paka her brother—" |
| 142 | 5.4 | 1 | 1.25s past a 4.0s block | "Too late, braddahs." |
| 143 | 5.5 | 1 | 2.15s past a 3.0s block | "That's not gold, Ron." |
| 144 | 5.6 | 1 | 3.35s past a 3.0s block | "Shiny is shiny!" |
| 153 | 5.15 | 3 | 13.40s past a 3.0s block | "We reach?— oh. Sorry, brah." |

**Consequence:** per-block mouth coverage cannot be trusted from this
track as keyed. Before the episode renders, the flap track needs
re-slicing against POSED3 block boundaries (windows re-based per
block from the dub), or POSED3 durations need reconciling to the dub.
As-is, most blocks will under-flap or flap on a neighbour's timing.

### 1d. Flap time vs spoken time (2.5 w/s) — 17 implausible blocks

| block | beat | flag | evidence | dialogue |
|---|---|---|---|---|
| 16 | 1.10 | OVER | 3.0s flap in-block vs 1.6s spoken (4 words) | "…Sails in a frame." |
| 26 | 1.18 | UNDER | 3.6s flap in-block vs 11.6s spoken (29 words) | "Half a map. How careless of history. The other half, if memo" |
| 40 | 2.6 | OVER | 2.7s flap in-block vs 1.2s spoken (3 words) | "Here we go." |
| 41 | 2.7 | OVER | 3.75s flap in-block vs 2.0s spoken (5 words) | "You kept my shop nice." |
| 57 | 2.23 | OVER | 3.0s flap in-block vs 1.2s spoken (3 words) | "You know something." |
| 58 | 2.24 | OVER | 3.0s flap in-block vs 1.6s spoken (4 words) | "I know you're thirsty." |
| 60 | 2.26 | OVER | 3.0s flap in-block vs 1.6s spoken (4 words) | "You don't know where." |
| 61 | 2.27 | OVER | 3.0s flap in-block vs 1.2s spoken (3 words) | "I know enough." |
| 94 | 3.21 | OVER | 2.9s flap in-block vs 1.6s spoken (4 words) | "I saw a shortcut." |
| 109 | 4.6 | OVER | 3.0s flap in-block vs 1.2s spoken (3 words) | "Why the sandwich?" |
| 116 | 4.13 | OVER | 2.95s flap in-block vs 1.2s spoken (3 words) | "What if it's—" |
| 120 | 4.17 | OVER | 2.75s flap in-block vs 1.2s spoken (3 words) | "Your move, Zero." |
| 121 | 4.18 | OVER | 3.5s flap in-block vs 1.6s spoken (4 words) | "Limu Cove. Charley's turf." |
| 122 | 4.19 | OVER | 3.0s flap in-block vs 1.2s spoken (3 words) | "Just passing through." |
| 142 | 5.4 | OVER | 3.8s flap in-block vs 1.2s spoken (3 words) | "Too late, braddahs." |
| 143 | 5.5 | OVER | 3.0s flap in-block vs 1.6s spoken (4 words) | "That's not gold, Ron." |
| 144 | 5.6 | OVER | 2.75s flap in-block vs 1.2s spoken (3 words) | "Shiny is shiny!" |

16 of the 17 are OVER, and they share a fingerprint: short lines
(3–5 words, 1.2–2.0s spoken) carrying a **~3.0s window** — a ~3-second
floor in how the windows were generated, so brief lines flap up to
2–3× too long. The single UNDER (block 26, Paka's 29-word line) is
the §1c overrun seen from inside the block: most of its window time
lives past the block edge.

### 1e. Dialogue whose speaker has no vector package — 25 blocks

These blocks have flap entries, but the speaker's rig is not in the
renderer's `RIG_TO_LIB`, so the block fails loud at render regardless
of mouth data (full rig analysis in §2):

| block | beat | speaker → rig | dialogue |
|---|---|---|---|
| 6 | 1.3 | IKA FINGER → rig `ika` | "— Eh, I telling you, was just sitting there by the bait" |
| 8 | 1.4 | MONA PUKA → rig `mona` | "Is half one map, Ika. Half. Look, stay torn right here," |
| 10 | 1.5 | IKA FINGER → rig `ika` | "Gold shell?" |
| 11 | 1.6 | MONA PUKA → rig `mona` | "Gold conch. My grandma used to talk about 'em. Buried s" |
| 13 | 1.7 | MONA PUKA → rig `mona` | "Grandma said the conch only shows itself at dawn." |
| 17 | 1.11 | MONA PUKA (O.S.) → rig `mona` | "— and no tell Country. That cat going sell 'em to the Y" |
| 18 | 1.12 | IKA FINGER (O.S.) → rig `ika` | "I wasn't going tell Country!" |
| 74 | 3.2 | KEONE → rig `yni` | "Eh. You hear dat?" |
| 75 | 3.3 | KU → rig `yni` | "Dawn. Da rocks. Da conch." |
| 76 | 3.4 | KIMO → rig `yni` | "She tink she da only one know." |
| 77 | 3.5 | KAINOA → rig `yni` | "We go early, we get um first." |
| 78 | 3.6 | KAINOA → rig `yni` | "Easy money — Paka holding my bet herself." |
| 79 | 3.7 | KEONE → rig `yni` | "Move. Coronet. No noise till da road." |
| 86 | 3.13 | KIMO → rig `yni` | "Eh! Da bird boys stay behind us!" |
| 87 | 3.14 | KEONE → rig `yni` | "Lose um in da jungle." |
| 89 | 3.16 | KU → rig `yni` | "Dis road no mo' road, brah!" |
| 90 | 3.17 | KAINOA → rig `yni` | "Was road yesterday!" |
| 107 | 4.4 | TOWN → rig `town` | "Every time you say simple, brah, I get wet." |
| 108 | 4.5 | QUICKSILVER → rig `quicksilver` | "I got the keys, the rope, and a sandwich." |
| 110 | 4.7 | QUICKSILVER → rig `quicksilver` | "Fell in my paw." |
| 111 | 4.8 | O.P. → rig `op` | "Wake me when he's tied up." |
| 112 | 4.9 | TOWN → rig `town` | "Why am I always the rope guy?" |
| 132 | 4.28 | CHARLEY → rig `charley` | "On my water, Paka." |
| 137 | 4.33 | TOWN → rig `town` | "Bad luck. Told you." |
| 163 | 6.6 | KU → rig `yni` | "Lose money." |

---

## 2. FACE IDENTITY — rig face sets and pose vocabulary

### 2a. Rigs the chain can actually perform (in `RIG_TO_LIB`)

All six Ep1 rigs in the chain have a working mouth model under the
renderer's own `mouth_model()` rules, and every studio-rig part has
its vector SVG on disk (0 missing):

| rig (lib) | pose blocks | mouth model | eye parts | face gaps |
|---|---|---|---|---|
| zero | 27 | swap triple: beak / beak_half / beak_open ✓ | **none** | No eye parts in rig or library — eyes are painted into head.svg; no blink channel (squash-blink stands in). This is the part Ryan flagged on the proof: the eye lives inside the head part, so any head/eye registration error is unfixable at part level. |
| dig | 14 | pair: beak_upper / beak_lower ✓ | eye_L, eye_R | No eye_closed parts — no blink. |
| paka | 16 | pair: beak_upper / beak_lower ✓ | eye_L, eye_closed_L | One eye only (the visible eye; flower side) — by design, but no eye_R exists if a pose ever turns her. |
| ronrico | 13 | pair: beak_upper / beak_lower ✓ | eye_R, eye_closed_R, eyepatch | One eye + patch — matches the sidedness locks (patch his left). |
| brine | 7 | pair: beak_upper / beak_lower ✓ | **none** | No eye parts — eyes painted into head; no blink channel. |
| cat (Country) | 9 | swap triple: mouth / mouth_half / mouth_open ✓ | eye_L/R + eye_closed_L/R | Complete — the only full face set in the episode. |

### 2b. Rigs with NO vector package — BlockFail at render (known, restated with face detail)

| rig | pose blocks | studio-rig mouth model | eyes | note |
|---|---|---|---|---|
| yni | 15 | pair (mouth_upper/lower) ✓ | full set incl. eye_half | Face design is complete — only the vector package is missing. |
| mona | 3 | pair (beak_upper/lower) ✓ | eye_R, eye_closed_R | One-eye set; package missing. |
| ika | 2 | pair (beak_upper/lower) ✓ | eye_L, eye_R | No closed-eye parts; package missing. |
| town | 7 | swap (mouth triple) ✓ | eye_L, eye_R | No closed-eye parts; package missing. |
| quicksilver | 5 | **none** | **none** | Studio rig has NO mouth parts and NO eye parts — frozen face even if a vector package is built. Also no face sheets exist for this character. |
| op | 3 | **none** | **none** | Same: no mouth, no eyes in the rig. |
| charley | 2 | **none** | eye_L, eye_closed_L | Eyes exist; NO mouth parts — Charley cannot speak on screen (his one line, block 132 "On my water, Paka.", also has no flap entry). |
| (rig=None) ENSEMBLE | 5 | — | — | Pose entries naming no rig at all (blocks incl. 95/160 group entries). |

### 2c. Pose vocabulary — keys resolve; `matched` often prose

- **Every pose name used in any key, in all 176 blocks, resolves**
  against the merged vocabulary (POSED3 header 56 poses ∪ engine
  vocabulary). 0 unresolved key poses; all oscillate alt-poses exist.
- But `matched` — the field that names the intended performance — is
  a **vocab pose in only 87 of 128 pose entries**. The other **41
  entries (31 blocks: 24, 79, 85, 86, 88, 91, 93, 94, 99, 111,
  124–130, 133, 137, 140, 144, 147–149, 152, 153, 157, 159, 162, 168,
  171)** carry free-text performance descriptions instead (e.g. block
  133: "freeze — Charley himself is a still presence on the deck…").
  The keys still render, but the named intent isn't executable data —
  and tone can only be machine-checked where `matched` is a pose.

---

## 3. TONE — pose register vs beat register

Register map built from the pose vocabulary's own descriptions
(laugh/sing = joy; arms-wide/twirl = celebratory; offer/wave =
warm; recoil/fall-back/flail/freeze = fear/panic; bow-head/look-down
= somber; lean-in = menace/intimate; point = accusatory; kick/swing/
rake/yank-back = violent; think = contemplative; etc.). Beat register
read from note + dialogue keywords. Only clear clashes flagged;
checked over the 87 entries where `matched` is a real pose.

**Clear clashes: 1 genuine, 1 false positive.**

1. **Block 114, beat 4.11 — PAKA, matched pose `offer` (warm/
   generous).** Beat: "THE ONE HARD CUT. Plant P4-1: in shadow away
   from the ambush, Paka slips Ron Rico the PLATED hero conch.
   Mango's Tension low." The episode's one covert, menacing handoff —
   the backstab the whole seam doctrine hangs on — is matched to the
   same generous-offer pose Zero uses pouring drinks in block 55.
   Physically an offer is a handoff, so it will read; but its
   register is open and generous where the beat is covert. A
   lean-in / hold-close class pose would carry the plant's tone.
   **Flagged for a human call, not auto-failed.**
2. Block 32, beat 1.21 — BRINE, `offer`, flagged by the keyword
   scan on the word "die" inside "au**die**nce" in the note. False
   positive; Brine delivering the crossword with an offer pose is
   correct. Recorded so the scan's limits are on the record.

Borderline: none beyond the above. Everywhere else the matched
register agrees with the beat — Paka's triumph beats ride arms-wide
prose entries (§2c, not machine-checkable), Zero's deadpan beats ride
neutral/attend, the fight beats ride the F-series poses their notes
name.

**Coverage limit, stated plainly:** tone could only be checked where
`matched` is a vocabulary pose (87 of 128 entries). The 41 prose
entries include several of the episode's biggest emotional beats
(the conch triumph, the Charley plant, the dawn shore) — those
registers are unverified by this audit, not verified-good.

---

## What blocks rendering (mouth/face only)

1. **Flap track / POSED3 duration mismatch (§1c)** — doesn't stop the
   render, but mouths will be wrong on most blocks until the track
   is re-sliced per block. This is the audit's headline.
2. **Rigs without vector packages** — mona, ika, yni, town,
   quicksilver, op, charley + rig=None ensemble entries: 42 pose
   entries across 34 blocks fail loud (already known; face detail
   added here).
3. **Frozen faces by design gaps** — quicksilver, op, charley rigs
   carry no mouth parts at all; zero and brine carry no eye parts.
   Packages alone won't fix those three rigs' mouths.
4. **~3s window floor (§1d)** — short lines over-flap 2–3×; folds
   into fix 1 if the track is regenerated from the dub.

*Audit script and findings JSON were run read-only from /tmp; no
project files were modified by this audit.*
