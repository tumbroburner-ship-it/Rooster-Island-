# SHOWSTOPPER PROOF OF LIFE — the keyframe pipeline's proving run

**Status: SPEC (2026-12-28).** Ryan's sequence: once the builds land,
solidify the protocol, then run the Showstopper on the keyframe engine —
a performance piece shorter than a full episode (1:44 against Ep2's
~12-minute script target). Once Showstopper LOCKS, production goes full
speed ahead on the protocol this proof writes.

**The act of record (Ryan's ruling, 2026-12-28): the YNI Guyz** —
Keone, Ku, Kimo, Kainoa, exactly four mongooses — performing the
Showstopper Medley on their hotel-residency stage (the golden-palms
showroom). Not the Gold Stars, not Alton. The Gold Stars are a
different band with a different show; nothing from their lineup,
cards, or horn section applies to this piece.

---

## 1. The piece

| | |
|---|---|
| Song | "The Showstopper Medley" — YNI Guyz (sheet of record: `bible/music/SHOWSTOPPER-MEDLEY.md`) |
| Master | **Take 2 (1:44)**, Ryan's pick 2026-12-28 ("so Waikiki show band"). Suno song `c0148395-5501-427a-b5f3-10b1b957192e` |
| Structure | The Jumbotron chant frames it; each of the four commission songs contributes its signature passage; Shipwreck'd takes the big build; the Jumbotron finale buttons it. All lyrics Ryan's verbatim lines from the four masters + the Jumbotron sheet |
| Arrangement arc (Suno master prompt) | tender ballad → reggae strut → dreamy float → power ballad build → huge chant-along finale; brass stabs, bubbling organ |
| Duration | 104 s (1:44) → ≈3,120 frames at the house 1280×720@30 |
| Audio file | **NOT ON DISK.** Suno download quota exhausted (0 left); refreshes **2027-01-25** with the plan renewal. No download pack purchased (not authorized). The master is safe on Suno |

### Beat grid — honest state

The proof is beat-timed, and the grid must come from the medley
recording itself. **The medley's BPM cannot be measured yet — the file
isn't here.** What was measured (librosa, this spec's session; method
validated against Chase The Diamond, which reproduced the house's
prior measurement of 161.50 BPM *exactly*):

| Source recording (NOT the medley) | Tempo |
|---|---|
| A Love Note — master (`bible/music/a-love-note-MASTER.mp3`) | 103.36 BPM |
| Haole Tourist — master | 143.55 BPM |
| What Is Time — master | 152.00 BPM |
| Shipwreck'd — master | 107.67 BPM |
| Jumbotron — take 1 / take 2 (standalone) | 129.20 / 123.05 BPM |

These are the *source songs'* tempos. The medley is a fresh Suno
performance with seamless segues — its sections may or may not hold
the sources' tempos, and Suno may have imposed one grid over the
whole piece. **Planning use only:** the shot plan below is built
section-relative (poses and accents keyed to beats within each
section, using each section's source tempo as the working
assumption), so it re-times mechanically when the real grid lands.
**Grid procedure, the day the MP3 arrives:** librosa `beat_track` on
the medley file (toolchain now standing at `~/.bpmvenv`) → beat list
+ section boundaries by ear against the lyric sheet → grid written
into the beats file. No lock is possible before that day (see §4).

### Section map (planning estimates — replace with measured boundaries)

Times are estimates from lyric-line counts and the arrangement arc,
**not** measurements. They exist so the shot plan has something to
hang on; every one of them moves when the MP3 is timed.

| # | Section | Est. window | Character | Lyric content (of record) |
|---|---|---|---|---|
| S0 | Overture — Jumbotron | ~0:00–0:10 | chant frame, showtime | "Jumbotron / I don't want to be your man / just your favorite artist" |
| S1 | A Love Note | ~0:10–0:30 | tender ballad | "And what began as a tear / Ended up a river…" |
| S2 | Haole Tourist | ~0:30–0:48 | reggae strut | "in affaires de cœur one shouldn't muddle / when the sky has become an upside down puddle" (×2) |
| S3 | What Is Time | ~0:48–1:08 | dreamy float | "What is time / A thousand yesterdays…" |
| S4 | Shipwreck'd | ~1:08–1:30 | power ballad build | "mast on the night / the sky capsized… / The sea saw and checked move" |
| S5 | Finale — Jumbotron | ~1:30–1:44 | huge chant-along | "Author a good story / A righteous story / Endless options / Few Dead ends / Jumbotron" |

---

## 2. Shot plan — keyframe-script outline

An outline for the engine to formalize into a beats@1 file → keyframe
script. Not a hand-built script. Staging grammar borrows the
Ryan-approved YNI performance grammar from the A Love Note video
production: **lead rotates by section, tight-on-lead ↔ full-band wide,
the four resolve shoulder-to-shoulder** — adapted from that project's
close-harmony staging to a full stage band. Cameras use only the
engine's vocabulary (`push_in`, `push_in_deep`, `pan_left`,
`pan_right`, `hold`). No Medium Rare breaks — this is a performance
piece, not an episode; title card and fades are edit-layer (text is
always an overlay, never a render).

**Instrumentation of record (Ryan, 2026-12-28, verbatim):** guitar,
ukulele, keys — a **Fender Rhodes** specifically — tambourine, bass,
drums, trumpet. Seven instruments, four Guyz.

**Assignments (Ryan's ruling, 2026-12-28 — by mongoose COLOR;
production identifies the Guyz by color, name mapping still TBD):**
- **YELLOW = guitar** — and doubles on **ukulele for the ballad**
  (the A Love Note section; Ryan's ruling, 2026-12-28)
- **BLUE = bass**
- **GREEN = keys (Fender Rhodes) + trumpet**
- **RED = drums + percussion** (tambourine rides here)

All seven instruments now have a player — the "who plays what"
question is fully resolved (see §5.1).

The Rhodes and the drum kit are anchored stage pieces (GREEN sits
at the Rhodes, RED behind the kit); guitar, bass, trumpet and
tambourine are held. The outline below names the player color
wherever a section's instrument has one.

| Section | Plate | On stage | Poses / performance | Camera |
|---|---|---|---|---|
| S0 Overture | SHOWSTAGE-02 (palms framing) | All four, front line at the mics; band set behind them | `sing` ×4; `arms-wide` on the chant hits; instruments at rest (held or seated, not yet playing) | `push_in` through the palms toward the stage — the room reveals the act |
| S1 A Love Note | SHOWSTAGE-01 (wide stage) | Lead Guy front-center; other three flank in harmony; GREEN seated at the Rhodes | Lead `sing`; flanks `sing` (harmony, lower energy); `play-rhodes` (GREEN); gentle `play-ukulele` (YELLOW, doubling from guitar for the ballad) strum cycles | `hold` wide, then slow `push_in` to the lead; `push_in_deep` on the harmony swell |
| S2 Haole Tourist | SHOWSTAGE-01 | Full band in the groove | `play-bass` (BLUE) + `play-drums` (RED) carry it; `play-tambourine` (RED, percussion) on the offbeats; `step-forward` strut accents down the line; `sing` on the doubled "upside down puddle" line | `pan_right` across the line, settle `hold` |
| S3 What Is Time | SHOWSTAGE-02 (palms framing) | Full four, softer formation; Rhodes featured | `sing`/`sing-alt` sway (the vocabulary's built-in 0.8 s sway period); `play-rhodes` (GREEN) feature passages; sparse `play-guitar` (YELLOW) | slow `push_in`, dreamier and shallower than S1 |
| S4 Shipwreck'd | SHOWSTAGE-01 | Full band, biggest formation | Everything playing; `arms-wide` on the build; `play-trumpet` (GREEN) stabs on "The sea saw and checked move"; `play-drums` (RED) at full energy; `sing` ×4 stacked | `push_in_deep` through the build, release to wide `hold` at the peak |
| S5 Finale | SHOWSTAGE-01 (bookend option: SHOWSTAGE-02) | All four front, shoulder-to-shoulder, instruments down or held high | `sing` ×4 chant; `wave` / `arms-wide` chant-along accents; `freeze` on the final hit, held to the fade | `hold` wide; fade to black is edit-layer |

**Engine work this outline implies:** each section becomes a scene in
the beats file, its beats carrying the pose notes above; pose accents
(chant hits, trumpet stabs, the build) are keyed to the measured beat
grid once it exists. The engine's keyword inference gets the first
draft; performance beats are exactly where its evidence trail
(`matched` / `source_text`) earns review — a human pass over the pose
track is part of the proof, not a failure of it.

---

## 3. Prerequisites checklist

State as of 2026-12-28. **12 open items** (1–11 + the still-maker note
at 12, which is parallel, not blocking), 1 done (plates, item 0).

### Music
- [ ] **1. Medley master MP3 on disk** — MISSING. Take 2, Suno song
  `c0148395-5501-427a-b5f3-10b1b957192e`. Blocked on the Suno download
  quota (refreshes **2027-01-25**) or a download pack (not purchased,
  not authorized). **The proof's one hard blocker** — picture can be
  built against estimates, nothing can lock without the audio.
- [ ] **2. Beat grid measured from the medley MP3** — cannot start
  until item 1. Method and toolchain ready (librosa at `~/.bpmvenv`,
  validated against Chase The Diamond = 161.50 BPM).
- [ ] **3. Section boundaries timed from the MP3** — cannot start
  until item 1. §1's windows are placeholders.

### Rigs & props
- [ ] **4. The mongoose rig (YNI ×4)** — NOT BUILT. RIG-PLAN #8
  (Tier 2): one rig, four color/pattern overlays. Source art:
  `art/yni-mongooses.jpg` (group card) + the approved LN solo stills
  (one per color identity: blue, tall-green, red, yellow). Rigs are
  cut one character at a time, so solo crops/cards per Guy are part
  of this item. Until Ryan maps names to art, the four build as
  YNI-A/B/C/D (RIG-PLAN already flags this). The rig must expose the
  engine's part contract, incl. the chained 3-segment tail.
- [ ] **5. Instrument prop mini-rigs ×7** — NOT BUILT. Guitar
  (YELLOW), ukulele (YELLOW, ballad double), Fender Rhodes (GREEN),
  tambourine (RED, percussion), bass (BLUE), drum kit (RED),
  trumpet (GREEN) —
  props with their own pivots, parented to hands at pose time (the
  RIG-PLAN prop doctrine). Rhodes and drum kit are anchored stage
  pieces: they take stage positions, and their players' roots sit at
  them (GREEN at the Rhodes, RED at the kit). (The trombone's 2-part
  slide rig in RIG-PLAN is a Gold Stars item — not this piece.)
- [ ] **6. Mic props** — NOT BUILT. The act sings; the record shows a
  vintage stand mic (Island Wide cover) and handheld/shared mics
  (LN production). Props needed either way; which style(s) is
  Ryan's call (§5).

### Engine
- [ ] **7. Instrument poses in the vocabulary** — NOT BUILT. The
  engine's 17 poses include `sing` but **no instrument playing**.
  Additions: `play-guitar`, `play-ukulele`, `play-rhodes`,
  `play-bass`, `play-drums`, `play-trumpet`, `play-tambourine` —
  each a named part-rotation set in the format doc's convention,
  with `-alt` oscillation partners where the motion cycles (strum,
  stick hits, tambourine shake — same mechanism as `wave`/`sing`),
  plus keyword rules for the inference pass ("strumming", "shaking",
  "on the Rhodes", "trumpet stab"…). `play-rhodes` and `play-drums`
  are seated poses — they compose with `sit`-family root placement
  at the anchored props (item 5).
- [ ] **8. Pose-track renderer (the rig pass)** — NOT BUILT as a
  general tool. `render_bend_test.py` proves single-rig rendering
  (Zero); the proof needs the compositor that executes a
  keyframe-script@1 pose track: multiple rigs + parented props over
  a plate, camera moves applied, at 1280×720@30.
- [ ] **9. Showstopper beats file (beats@1)** — NOT WRITTEN. Written
  from §2's outline once the grid (item 2) exists; player
  assignments (§5.1) are fully ruled, ukulele included.
  Section-relative draft can be written before the grid and
  re-timed after.

### Assets
- [x] **0. Stage plates** — DONE. SHOWSTAGE-01 (naked showroom
  stage) + SHOWSTAGE-02 (palms framing), batch 1, QC-passed
  (`scenes/showstopper-assets/`, indexed in its ASSETS.md).
- [ ] **10. Asset batch 2** — NOT BUILT: spotlight rig, show
  curtain, single golden palm (close-up/foreground). Same anchored
  generation path as batch 1.
- [ ] **11. YNI instrument art pass** — PARTIAL, and the existing
  plate skews Gold Stars. `INSTRUMENTS-01` holds guitar, bass,
  drums, trumpet (usable for this piece — but it's one sheet; the
  four need cutting into individual prop files for item 5) **plus
  trombone, sax and lap steel, which are Gold Stars instruments and
  NOT YNI of record — do not use them here.** Missing entirely:
  **ukulele, Fender Rhodes, tambourine**. The Rhodes is the big one:
  a full stage piece that must match the plates' showroom. New art
  anchored on the plates + Guyz art, Style Anchor Rule as always.
- [ ] **12. Still-maker GPU session** — package work-ready (runner
  refuses unanchored jobs; QC gate demonstrated); Ryan approved
  renting a 4090 by the hour; the session hasn't run. **Not on this
  proof's critical path** — items 10–11 can come from the same
  anchored path as batch 1. It becomes the path if the proof wants
  new plates or stills at volume.

---

## 4. Lock criteria — what "it locks" means

All checkable, all must pass, in this order. Ryan's approval is the
final gate; nothing below substitutes for it.

1. **Joints hold under performance poses.** Frame-check every
   performance pose at its extremes — strum cycles, trumpet raise,
   drum hits, tambourine shake, Rhodes playing, the S4 build — for
   all four Guyz: no detached joints, no part flips or mirroring,
   z-order holds (instruments in front of torso, hands on
   instruments, props track their parent hand). This is the
   RIG-PLAN per-rig QC gate, applied to the whole band at once.
2. **Poses read at stage distance.** In the SHOWSTAGE-01 wide at
   final render size (1280×720), a single frame names each Guy's
   action: the trumpeter reads as trumpet, the Rhodes sitter reads
   as keys, tambourine reads as tambourine. Test: frames pulled
   from the render, identified blind.
3. **Action lands on the beat grid.** Every section change, chant
   hit, trumpet stab and build accent lands within **±1 frame**
   (30 fps) of the measured beat grid from the actual medley MP3.
   Verified by diffing keyframe timestamps against the beat list —
   a numbers check, not a vibe.
4. **No style drift.** Rigs, props and plates all trace to approved
   art (Style Anchor Rule — nothing generated from text alone).
   Rendered frames side-by-side against the approved LN stills and
   the stage plates: flat ink look and full-color house palette
   hold. (The Island Wide cover's sepia is album art treatment,
   not show palette.)
5. **Count lock.** Exactly four mongooses in every frame of the
   piece — no fifth, no dropouts, no doubled member standing in as
   filler. (The album cover doubles two Guyz across its six panels;
   that's cover design, not staging.)
6. **End-to-end from the script.** The full 1:44 renders from the
   keyframe script with no hand-edits to the output — beats →
   engine → script → render, the Ep2 regression standard applied to
   a rig piece. Full decode clean; picture duration matches the
   MP3 to the frame; audio is the master Take 2, muxed whole.
7. **Ryan approves it.** His eye is the final gate, as always.

### On lock — the protocol solidifies

The proof's workflow is written into **PRODUCTION-METHOD.md** as a
new standing section (working title: *KEYFRAME PROTOCOL — the
Showstopper standard*): beats authoring for performance pieces, the
pose vocabulary including the instrument poses, per-rig QC gates,
the measure-the-grid-then-key-to-it procedure, the render +
frame-check list, and §4's criteria as the standing lock gate for
keyframe production. From that commit, the protocol is what Ep2
full production — and everything after — runs on. **Full speed
ahead is a protocol with a name, not a mood.**

---

## 5. Honest unknowns — Ryan's calls

1. **Who plays what — FULLY RESOLVED (Ryan's rulings,
  2026-12-28).** Assignments are by mongoose color (production
  identifies the Guyz by color; the name mapping in §5.2 is still
  TBD): **YELLOW = guitar, doubling on ukulele for the ballad (the
  A Love Note section); BLUE = bass; GREEN = keys (Fender Rhodes)
  + trumpet; RED = drums + percussion (tambourine rides here).**
  All seven instruments have a player — no open sub-item remains
  on this question.
2. **Names to faces.** Which name — Keone, Ku, Kimo, Kainoa — goes
  with which mongoose is still unmapped in the bible (RIG-PLAN
  flags it; the LN production identifies the four by color: blue,
  tall-green, red, yellow). The rigs build as YNI-A/B/C/D until
  Ryan maps them.
3. **The medley MP3.** Not on disk; Suno quota refreshes
  **2027-01-25**; no download pack bought. Picture can be built to
  §1's estimates meanwhile, but criteria 3 and 6 can't be checked —
  and the piece can't lock — until the file lands. (Housekeeping:
  the medley also has no Jukebox number yet, where Haole Tourist
  is #11 and What Is Time is #12.)
4. **Mic style.** Vintage stand mic (the Island Wide cover), LN-
  style handhelds, a shared mic for the harmony pile-in — or a mix
  by section? Unruled for this stage.
5. **Lead rotation.** The LN grammar rotates the lead by section;
  the medley's sections are the four source songs. Who fronts each
  section — and whether the Jumbotron frame is all-four chant or a
  single voice over the others — is staging direction Ryan may
  want to keep.
6. **Wardrobe.** Album cover says aloha shirts + straw hats; the
  LN lounge wardrobe was matching 70s showband. The residency
  stage could go either way; the rigs' overlays differ accordingly.
