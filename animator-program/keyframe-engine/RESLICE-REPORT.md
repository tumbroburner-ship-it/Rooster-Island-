# FLAP-TRACK RE-SLICE — Episode 1 (POSED3)

2026-12-30. `FLAP-TRACK.json` re-sliced against POSED3 block durations,
per the mouth findings in `BEATS-AUDIT-MOUTH-FACE-TONE.md` §1c/§1d.
Original preserved as `FLAP-TRACK-pre-reslice.json`. Format unchanged:
1-based keys (key = POSED3 index + 1), windows stored absolute,
`block_start` = cumulative POSED3 start. For all 72 pre-existing
entries only `windows` changed — beat, speaker and block_start are
byte-identical to the original.

## Method

- Basis of record: POSED3's own timing model — dialogue at **2.5
  words/sec** (word = token containing a letter or digit).
- Each block's windows are rebuilt from **that block's own dialogue**:
  the line is split into phrases at sentence enders, em-dashes and
  ellipses; each phrase gets a window of words ÷ 2.5 s; phrases are
  separated by dead air (mouth closed), nominally 0.30 s; the spoken
  span starts at a lead-in of up to 0.20 s.
- Pauses and lead-in are **elastic**: they shrink before any spoken
  time is lost, so a line whose spoken length fits its block always
  fits whole. The old track's ~3.0 s window floor is gone — a 3-word
  line now flaps 1.2 s, not 3.0 s.
- Windows never cross a block edge. No block was stretched and no
  dialogue was trimmed, anywhere.
- Medium Rare's entries stay voice-only by design (he is never
  depicted); they were re-sliced on the same basis as every other
  entry.

## Totals

| measure | before | after |
|---|---|---|
| entries | 72 | 91 |
| dialogue blocks with no entry | 19 | 0 |
| window seconds authored | 652.0 | 243.2 |
| window seconds inside their block | 242.6 | 243.2 |
| window seconds past a block edge (clipped by renderer) | 409.4 | 0.0 |
| entries lying fully inside their block | 11 of 72 | 91 of 91 |

## Added entries (19)

Every dialogue block that had no entry now has one, sized to its own
line. Block **18** (beat 1.12, Ika Finger O.S., "I wasn't going tell
Country!") — the audit's standalone miss — gets one window of 2.0 s
for its 5 words inside its 3.0 s block. The other 18 are the
double-blocked speakers (YNI Guyz ×11, Town ×3, Quicksilver ×2, O.P.,
Charley): their blocks still fail loud on missing vector packages,
but the mouth authority now exists the moment a package lands.

| block | beat | speaker | words | spoken | block dur | windows | flap in-block |
|---|---|---|---|---|---|---|---|
| 18 | 1.12 | IKA FINGER (O.S.) | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 74 | 3.2 | KEONE | 4 | 1.6s | 3.0s | 2 | 1.6s |
| 75 | 3.3 | KU | 5 | 2.0s | 3.0s | 3 | 2.0s |
| 76 | 3.4 | KIMO | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 77 | 3.5 | KAINOA | 7 | 2.8s | 3.6s | 1 | 2.8s |
| 78 | 3.6 | KAINOA | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 79 | 3.7 | KEONE | 7 | 2.8s | 3.9s | 3 | 2.8s |
| 86 | 3.13 | KIMO | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 87 | 3.14 | KEONE | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 89 | 3.16 | KU | 6 | 2.4s | 3.8s | 1 | 2.4s |
| 90 | 3.17 | KAINOA | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 107 | 4.4 | TOWN | 9 | 3.6s | 3.6s | 1 | 3.6s |
| 108 | 4.5 | QUICKSILVER | 9 | 3.6s | 3.6s | 1 | 3.6s |
| 110 | 4.7 | QUICKSILVER | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 111 | 4.8 | O.P. | 6 | 2.4s | 3.0s | 1 | 2.4s |
| 112 | 4.9 | TOWN | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 132 | 4.28 | CHARLEY | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 137 | 4.33 | TOWN | 4 | 1.6s | 3.0s | 2 | 1.6s |
| 163 | 6.6 | KU | 2 | 0.8s | 4.0s | 1 | 0.8s |

## Lines that cannot fit their block — the split-pass eleven

No single (non-split) block has a line whose spoken length exceeds
its block: **zero true cannot-fit blocks.** The only lines longer
than the block that carries them are the eleven split-pass (1/2)
blocks, where POSED3 puts the full line on pass 1 and an empty
dialogue field on pass 2. Each of the eleven fits its split pair
exactly on spoken time (that is how the pair durations were built).
Their re-sliced windows cover the pass-1 portion at natural pacing;
the remainder belongs to pass 2, which carries no dialogue field in
POSED3 and therefore no flap authority — a POSED3 data convention,
named here rather than papered over. Note the pair durations carry
no pause allowance: at 0.30 s phrase pauses the full span of these
lines runs up to ~1.2 s past the pair, absorbed by the pass-1 clip.

| block | beat | speaker | words | spoken | block dur | pair dur | flap in this block | remainder |
|---|---|---|---|---|---|---|---|---|
| 3 | 1.1 | RADIO FREE ROOSTER DJ (V.O.), over radio | 39 | 15.6s | 7.8s | 15.6s | 7.5s | 8.1s |
| 6 | 1.3 | IKA FINGER | 18 | 7.2s | 3.6s | 7.2s | 3.6s | 3.6s |
| 8 | 1.4 | MONA PUKA | 22 | 8.8s | 4.4s | 8.8s | 3.8s | 5.0s |
| 11 | 1.6 | MONA PUKA | 20 | 8.0s | 4.0s | 8.0s | 3.6s | 4.4s |
| 19 | 1.13 | BRINE | 27 | 10.8s | 5.4s | 10.8s | 5.1s | 5.7s |
| 22 | 1.15 | RADIO FREE ROOSTER DJ (V.O.) | 18 | 7.2s | 3.6s | 7.2s | 3.6s | 3.6s |
| 26 | 1.18 | PAKA | 27 | 10.8s | 5.4s | 10.8s | 4.8s | 6.0s |
| 28 | 1.19 | PAKA | 18 | 7.2s | 3.6s | 7.2s | 3.0s | 4.2s |
| 30 | 1.20 | PAKA | 19 | 7.6s | 3.8s | 7.6s | 3.5s | 4.1s |
| 33 | 1.22 | MEDIUM RARE (V.O.) | 15 | 6.0s | 4.3s | 8.6s | 4.0s | 2.0s |
| 81 | 3.9 | ZERO | 7 | 2.8s | 3.4s | 6.8s | 2.8s | 0.0s |
| 172 | 7.3 | MEDIUM RARE (V.O.) | 8 | 3.2s | 3.8s | 7.6s | 3.2s | 0.0s |
| 174 | 7.4 | MEDIUM RARE (V.O.) | 11 | 4.4s | 4.2s | 8.4s | 3.9s | 0.5s |

## Tight blocks (pauses compressed)

On 14 blocks the line's spoken length leaves less than the
nominal 0.30 s per phrase gap (nine of them fill their block to the
exact second: blocks 17, 36, 45, 46, 53, 101, 106, 115, 126). Their
pauses were compressed — down to 0.0 s where the line fills the
block — rather than clipping speech. Blocks: 15, 17, 36, 45, 46, 53, 78, 86, 101, 105, 106, 115, 126, 127.

## Verification (fresh pass over the written file)

- Entries == the 91 dialogue blocks exactly; 0 entries on
  dialogue-less blocks; 0 orphan keys.
- Every window satisfies block_start ≤ start < end ≤ block_start +
  duration for its block — **0 windows past an edge** (was 61 of 72
  entries overrunning, 409.4 s clipped).
- Every entry's `block_start` equals the cumulative POSED3 start;
  every beat label matches its block.
- In-block flap time equals spoken time (words ÷ 2.5) on all 80
  non-split dialogue blocks; deviations exist only on the eleven
  split-pass blocks above, by the amount tabled.
- Renderer check (`render_ep01_vec.py --verify`): before the
  re-slice 37 perform / 7 plate-only / 15 vehicle / 117 fail; after:
  **39 / 7 / 15 / 115**. No remaining failure cites the flap track.
  Block 18's residual failure is its missing pose track ("no pose
  track … not assumed"), a coverage-queue item, not a mouth item.
  (The +2 perform delta landed in the same window as the
  package-mapping work on the renderer; the flap-attributable facts
  are the two sentences before it.)

## Full entry table (all 91)

| block | beat | speaker | words | spoken | block dur | windows | flap in-block |
|---|---|---|---|---|---|---|---|
| 2 | 0.2 | MEDIUM RARE (V.O.) | 16 | 6.4s | 21.0s | 1 | 6.4s |
| 3 | 1.1 | RADIO FREE ROOSTER DJ (V.O.), over radio | 39 | 15.6s | 7.8s | 2 | 7.5s |
| 6 | 1.3 | IKA FINGER | 18 | 7.2s | 3.6s | 1 | 3.6s |
| 8 | 1.4 | MONA PUKA | 22 | 8.8s | 4.4s | 3 | 3.8s |
| 10 | 1.5 | IKA FINGER | 2 | 0.8s | 3.0s | 1 | 0.8s |
| 11 | 1.6 | MONA PUKA | 20 | 8.0s | 4.0s | 2 | 3.6s |
| 13 | 1.7 | MONA PUKA | 9 | 3.6s | 3.6s | 1 | 3.6s |
| 15 | 1.9 | BRINE | 12 | 4.8s | 5.2s | 7 | 4.8s |
| 16 | 1.10 | BRINE | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 17 | 1.11 | MONA PUKA (O.S.) | 15 | 6.0s | 6.0s | 2 | 6.0s |
| 18 | 1.12 | IKA FINGER (O.S.) | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 19 | 1.13 | BRINE | 27 | 10.8s | 5.4s | 2 | 5.1s |
| 22 | 1.15 | RADIO FREE ROOSTER DJ (V.O.) | 18 | 7.2s | 3.6s | 1 | 3.6s |
| 26 | 1.18 | PAKA | 27 | 10.8s | 5.4s | 3 | 4.8s |
| 28 | 1.19 | PAKA | 18 | 7.2s | 3.6s | 3 | 3.0s |
| 30 | 1.20 | PAKA | 19 | 7.6s | 3.8s | 2 | 3.5s |
| 33 | 1.22 | MEDIUM RARE (V.O.) | 15 | 6.0s | 4.3s | 2 | 4.0s |
| 36 | 2.2 | MEDIUM RARE (V.O.) | 11 | 4.4s | 4.4s | 3 | 4.4s |
| 37 | 2.3 | PAKA | 1 | 0.4s | 3.0s | 1 | 0.4s |
| 38 | 2.4 | ZERO | 2 | 0.8s | 3.0s | 1 | 0.8s |
| 39 | 2.5 | PAKA | 6 | 2.4s | 3.0s | 1 | 2.4s |
| 40 | 2.6 | DIG | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 41 | 2.7 | PAKA | 5 | 2.0s | 4.1s | 1 | 2.0s |
| 42 | 2.8 | ZERO | 2 | 0.8s | 3.0s | 1 | 0.8s |
| 43 | 2.9 | PAKA | 2 | 0.8s | 3.0s | 1 | 0.8s |
| 44 | 2.10 | PAKA | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 45 | 2.11 | ZERO | 10 | 4.0s | 4.0s | 2 | 4.0s |
| 46 | 2.12 | PAKA | 13 | 5.2s | 5.2s | 3 | 5.2s |
| 49 | 2.15 | PAKA | 8 | 3.2s | 4.1s | 2 | 3.2s |
| 50 | 2.16 | ZERO | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 53 | 2.19 | MEDIUM RARE (V.O.) | 10 | 4.0s | 4.0s | 2 | 4.0s |
| 55 | 2.21 | ZERO | 6 | 2.4s | 4.1s | 2 | 2.4s |
| 56 | 2.22 | DIG | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 57 | 2.23 | PAKA | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 58 | 2.24 | ZERO | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 59 | 2.25 | PAKA | 7 | 2.8s | 4.0s | 2 | 2.8s |
| 60 | 2.26 | ZERO | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 61 | 2.27 | PAKA | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 62 | 2.28 | DIG | 11 | 4.4s | 4.4s | 1 | 4.4s |
| 63 | 2.29 | ZERO | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 69 | 2.34 | MEDIUM RARE (V.O.) | 10 | 4.0s | 5.1s | 2 | 4.0s |
| 74 | 3.2 | KEONE | 4 | 1.6s | 3.0s | 2 | 1.6s |
| 75 | 3.3 | KU | 5 | 2.0s | 3.0s | 3 | 2.0s |
| 76 | 3.4 | KIMO | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 77 | 3.5 | KAINOA | 7 | 2.8s | 3.6s | 1 | 2.8s |
| 78 | 3.6 | KAINOA | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 79 | 3.7 | KEONE | 7 | 2.8s | 3.9s | 3 | 2.8s |
| 81 | 3.9 | ZERO | 7 | 2.8s | 3.4s | 1 | 2.8s |
| 83 | 3.10 | DIG | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 84 | 3.11 | ZERO | 2 | 0.8s | 3.0s | 2 | 0.8s |
| 86 | 3.13 | KIMO | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 87 | 3.14 | KEONE | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 89 | 3.16 | KU | 6 | 2.4s | 3.8s | 1 | 2.4s |
| 90 | 3.17 | KAINOA | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 93 | 3.20 | DIG | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 94 | 3.21 | ZERO | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 101 | 3.26 | MEDIUM RARE (V.O.) | 15 | 6.0s | 6.0s | 2 | 6.0s |
| 105 | 4.2 | MEDIUM RARE (V.O.) | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 106 | 4.3 | COUNTRY | 14 | 5.6s | 5.6s | 4 | 5.6s |
| 107 | 4.4 | TOWN | 9 | 3.6s | 3.6s | 1 | 3.6s |
| 108 | 4.5 | QUICKSILVER | 9 | 3.6s | 3.6s | 1 | 3.6s |
| 109 | 4.6 | COUNTRY | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 110 | 4.7 | QUICKSILVER | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 111 | 4.8 | O.P. | 6 | 2.4s | 3.0s | 1 | 2.4s |
| 112 | 4.9 | TOWN | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 113 | 4.10 | COUNTRY | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 115 | 4.12 | PAKA | 10 | 4.0s | 4.0s | 3 | 4.0s |
| 116 | 4.13 | RON RICO | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 117 | 4.14 | PAKA | 7 | 2.8s | 3.0s | 1 | 2.8s |
| 118 | 4.15 | PAKA | 8 | 3.2s | 4.5s | 1 | 3.2s |
| 120 | 4.17 | PAKA | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 121 | 4.18 | DIG | 4 | 1.6s | 3.5s | 2 | 1.6s |
| 122 | 4.19 | ZERO | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 123 | 4.20 | DIG | 6 | 2.4s | 3.0s | 1 | 2.4s |
| 126 | 4.23 | COUNTRY | 10 | 4.0s | 4.0s | 3 | 4.0s |
| 127 | 4.24 | ZERO | 7 | 2.8s | 3.0s | 2 | 2.8s |
| 132 | 4.28 | CHARLEY | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 134 | 4.30 | ZERO | 5 | 2.0s | 4.5s | 1 | 2.0s |
| 135 | 4.31 | COUNTRY | 5 | 2.0s | 3.0s | 1 | 2.0s |
| 137 | 4.33 | TOWN | 4 | 1.6s | 3.0s | 2 | 1.6s |
| 138 | 4.34 | COUNTRY | 8 | 3.2s | 3.2s | 1 | 3.2s |
| 141 | 5.3 | RON RICO | 7 | 2.8s | 6.0s | 3 | 2.8s |
| 142 | 5.4 | RON RICO | 3 | 1.2s | 4.0s | 1 | 1.2s |
| 143 | 5.5 | ZERO | 4 | 1.6s | 3.0s | 1 | 1.6s |
| 144 | 5.6 | RON RICO | 3 | 1.2s | 3.0s | 1 | 1.2s |
| 153 | 5.15 | DIG | 5 | 2.0s | 3.0s | 3 | 2.0s |
| 158 | 6.2 | MEDIUM RARE (V.O.) | 9 | 3.6s | 6.0s | 1 | 3.6s |
| 159 | 6.3 | RON RICO | 1 | 0.4s | 5.0s | 1 | 0.4s |
| 163 | 6.6 | KU | 2 | 0.8s | 4.0s | 1 | 0.8s |
| 172 | 7.3 | MEDIUM RARE (V.O.) | 8 | 3.2s | 3.8s | 2 | 3.2s |
| 174 | 7.4 | MEDIUM RARE (V.O.) | 11 | 4.4s | 4.2s | 2 | 3.9s |
