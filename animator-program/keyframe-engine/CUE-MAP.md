# EP1 CUE MAP — the music chart for the 856s body

The music equivalent of SEAM-MAP.md: every scene's cue, gear, and
timecodes, so "add music" is a drop-in at assembly. Built 2026-12-30
from EP01-SCREENPLAY-V3.md (rulings + per-scene cue lines),
ep01-keyframe-script-POSED2.json (block timings), SEAM-MAP.md (seams),
and the masters **verified on disk** in bible/music/ (durations by
ffprobe — names alone were not trusted).

## Doctrine (Ryan, locked 2026-12-29)

- Every scene's background music is its main **antagonist's cue**, and
  the cue returns whenever that character does. Paka = **Mango's
  Tension** — "without a doubt." YNI Guyz = **Con Men Swagger**,
  shifting into **Chase The Diamond** for the chase proper.
- **Slow gear** = the assigned cue played real low out of a Medium Rare
  break (a quiet scene gets the low treatment; Jumbotron-chant flavor
  off the medley where the notes say so).
- **Seams are blends:** Medium Rare's voice ducks over his last ~6 s
  while the incoming cue enters low underneath (windows in SEAM-MAP.md).
- **The single hard cut (S5, the Plant)** takes its music with it: no
  blend, no duck — the outgoing cue stops dead at the cut and Mango's
  Tension enters low *with* the Plant picture, per the P4-1 music note.

## Verified masters on disk (bible/music/)

| Cue | File | Duration |
|---|---|---|
| Mango's Tension | `mangos-tension-suno.mp3` | 142.1s (2:22) |
| Con Men Swagger | `con-men-swagger-suno.mp3` | 83.7s (1:24) |
| Chase The Diamond (take 1, Ryan's pick) | `chase-the-diamond-suno.mp3` | 110.0s (1:50) |
| Cat Snitch (take 2, Ryan's pick) | `cat-snitch-suno.mp3` | 148.0s (2:28) |
| Flotilla Nights | `flotilla-nights-suno.mp3` | 214.0s (3:34) |
| Pier Walk | `pier-walk-suno.mp3` | 150.4s (2:30) |
| Island Morning | `island-morning-suno.mp3` | 178.0s (2:58) |
| Theme (instrumental) | `theme-instrumental-suno.mp3` | 131.1s (2:11) |
| Theme (vocal master take) | `rooster-island-theme-suno-take.m4a` | 119.2s (1:59) |
| Theme opener cut (locked 60s) | `theme-opener-60s-v2.mp3` | 60.0s |
| A Love Note (master, Cover Take 1) | `a-love-note-MASTER.mp3` | 124.0s |
| Shipwreck'd (master, Take A) | `shipwreckd-MASTER.mp3` | 159.2s |
| Haole Tourist (master, Take 2) | `haole-tourist-MASTER.mp3` | 120.0s |
| What Is Time (master, Take 2) | `what-is-time-MASTER.mp3` | 91.2s |
| Medium Rare in/out track ("The Way You Touch My Mind" Take 1) | `medium-rare-in-out-touch-my-mind.mp3` | 95.0s |

The four song masters (A Love Note, Shipwreck'd, Haole Tourist, What Is
Time) are **not cued anywhere in Ep1's body** — they are the Showstopper
Medley's ingredients and station material, listed here so nobody goes
looking for them at assembly. The medley itself: see the gap list.

## The map (body timecodes; add 60.0s for assembled time with the opener)

### B0 — Master opener (assembly, outside the body)
- **Cue:** Theme — locked master opener (Ryan's own edited master;
  music cut `theme-opener-60s-v2.mp3`, 60.0s). Plays before body 0.000.
  No blend in-body (SEAM-MAP B0).

### Scene 0 — Cold Open · body 0.000–30.000 (blocks 1–3)
- **Antagonist/cue:** none assigned in V3. The scene's only music event
  is the book already working in Mango's — Paka's territory, her cue
  not yet entered. **No cue is named for the cold-open body in V3** —
  see gap list (assignment gap, not a missing master).
- **Under the Medium Rare break** (blk 3, beat 0.2, 9.0–30.0, Ryan's
  "red sky morning" line): no named bed. The cue sheet
  (RADIO-FREE-ROOSTER-CUES.md) documents the Theme (Instrumental) as
  the DJ talk-over bed — `theme-instrumental-suno.mp3` is on disk if
  Ryan rules it in.
- **Exit:** seam S1 (30.000) BLEND — his voice ducks over 24.0–30.0
  while Scene 1's groove enters low (V3 cold-open seam note).

### Scene 1 — The Pier · body 30.000–181.600 (blocks 4–35)
- **Cue 1 (scene bed):** the pier's lazy ska groove — V3: "Rooster
  Island House Band, original lazy ska groove fades under." The
  library's match on disk is **Pier Walk** (110 BPM ska stroll;
  cue sheet: "Brine/crossword, town errands") — `pier-walk-suno.mp3`,
  150.4s against a 151.6s scene. Assignment by library fit; V3 names
  the groove, not the title.
- **Gear:** full under the pier talk; at blk 17–24 the groove
  "tightens — a string sting, a shift in the rhythm" (V3 MUSIC CHANGE,
  ≈117.4s) as Brine's second clue lands within earshot of the awning.
  The sting is an edit inside the groove, not a separate master.
- **Cue 2 (antagonist enters):** **Mango's Tension**, real low, from
  blk 25 (beat 1.16, **120.400**) — Paka in the awning shadow, "her
  cue, under the shadow" (V3). `mangos-tension-suno.mp3` (142.1s
  available; 61.2s needed to the seam). It owns the scene's tail: her
  book closes, the Moriarty smile, "Run along, Brine."
- **Under the Medium Rare break** (blk 34, beat 1.22, 173.0–177.3 +
  silent continuation blk 35 to the seam): Mango's Tension, low.
- **Exit:** seam S2 (181.600) BLEND — the break ducks over its last
  ~6s; Tension carries into the Hut (it is already Scene 2's cue).

### Scene 2 — Hut X Change: The Seduction · body 181.600–356.700 (blocks 36–73)
- **Antagonist/cue:** PAKA — **Mango's Tension**, "low, hers from the
  moment the door bell rings" (V3 scene header; blk 38, beat 2.3,
  189.000: "Mango's Tension low from the bell"). Ruling: Ryan
  2026-12-29, "without a doubt."
- **Master:** `mangos-tension-suno.mp3` (142.1s). Scene runs 175.1s —
  the master **loops or re-enters once**; one pass does not cover the
  scene. Loop point is an assembly edit decision (the cue is a
  groove; no marked loop point exists yet).
- **Gear:** low throughout — this is the chess scene. **Slow gear**
  at the tail: blk 73 (beat 2.36, 341.700–356.700), Paka smooths her
  lei and leaves — POSED2 note: "Mango's Tension, slow gear." The
  Tie-In B bridge ("She Leaves the Picture," inside this scene's
  span in the block order) is scored in V3 the same way: "Mango's
  Tension, at the slow gear — real low, out of the dark."
- **Under the Medium Rare breaks:** blk 37 (beat 2.2, 184.6–189.0,
  "Evening at Hut X Change…") — Tension enters under it from the
  bell; blk 54 (beat 2.19, 256.7–260.7, "The map never left the
  building") — Tension low; blk 70 (beat 2.34, 326.6–331.7) —
  Tension low. All three breaks ride the scene cue; none changes it.
- **Exit:** seam S3 (356.700) BLEND — no break sits at this seam
  (SEAM-MAP S3); bed-only blend into Con Men Swagger.

### Scene 3 — The Chase · body 356.700–506.400 (blocks 74–104)
- **Antagonist/cue:** THE YNI GUYZ — **Con Men Swagger** from blk 74
  (beat 3.1, **356.700**): "MUSIC: Con Men Swagger — the YNI's cue —
  running into Chase The Diamond once the chase proper starts" (V3).
- **GEAR SHIFT — Swagger → Chase The Diamond:** **block 86, beat
  3.12, body 399.500** — "Coronet spots the Blazer in the mirror and
  floors it. Chase The Diamond starts" (POSED2 blk 86 note; V3 beat
  5: "Chase starts RIGHT OUTSIDE TOWN — Coronet spots the Blazer in
  the mirror, drops the act, floors it").
  - Swagger segment: 356.700–399.500 = 42.8s of the 83.7s master.
  - Chase segment: 399.500–506.400 = 106.9s of the 110.0s master —
    **fits in one pass, 3.1s to spare.**
- **Gear:** Swagger full (lounge-act menace, beats 3.1–3.4 are
  stillness, not speed — the cue carries the confidence); Chase The
  Diamond full from the shift. Zero's lights-off coast at the fork
  (blk ≈100, beat 3.25) plays under the chase cue's tail — no gear
  change is marked in V3; the cue runs out across the seam.
- **Under the Medium Rare break** (blk 102, beat 3.26, 492.7–498.7,
  "The YNI just won the race…"): Chase The Diamond, its tail.
- **Exit:** seam S4 (506.400) BLEND — the break ducks over its last
  ~6s (window is the break's own; it ends 7.7s before the seam) while
  Flotilla Nights enters low over the cove (V3 Scene 3 seam note).

### Scene 4 — Limu Cove: The Ambush + The Plant · body 506.400–641.400 (blocks 105–139)
- **Antagonist/cue:** the Cats' ambush is Paka's paid operation, but
  she is never seen directing it (V3 director's note) — and the
  scene's scored cues are the Cats' own: **"Music: Cat Snitch →
  Flotilla Nights"** (V3 scene header; POSED2 blk 105: "Cat Snitch
  into Flotilla Nights"). Paka's cue does NOT play over the ambush;
  it is withheld for the Plant, which is the doctrine working —
  the audience hears whose scene it is, and it isn't hers. Yet.
  - **Cat Snitch** — `cat-snitch-suno.mp3` (148.0s) — from blk 105
    (506.400), the briefing and ambush set.
  - **Flotilla Nights** — `flotilla-nights-suno.mp3` (214.0s) — the
    cove's dubby night bed. The Snitch → Flotilla handoff point
    inside the scene is **not marked** in V3 or POSED2 (assembly
    edit decision; both masters cover any split of the 135.0s
    scene). Flotilla also owns the Charley wordless plant — "No
    music sting" (V3): the bed continues under it, unstabbed.
- **Under the Medium Rare break** (blk 106, beat 4.2, 510.9–513.9,
  "Paka doesn't chase. Paka makes phone calls."): Cat Snitch,
  entering.
- **THE HARD CUT — S5, block 114|115, body 541.700:** the music
  takes the cut with the picture. Cat Snitch/Flotilla stops dead —
  no blend, no duck, no tail. **Mango's Tension, low, enters with
  the Plant coverage** (POSED2 blk 115: "THE ONE HARD CUT… Mango's
  Tension low"; V3 P4-1: "MUSIC: Mango's Tension, low"). Her cue
  arriving exactly on the episode's only hard cut is the doctrine's
  point: the backstab is the one moment the music is allowed to
  *jump*.
- **The Plant segment:** blocks 115–≈124 (beats 4.11–4.16+),
  541.700 onward — Tension low under the handoff, the wing over
  his, the skiff departure. Where Tension hands back to Flotilla
  Nights for the ambush spring and the trade (beats 4.17–4.34) is
  **not marked** in V3/POSED2 — assembly edit decision, flagged in
  the gap list as a specification gap (both masters exist).
- **Exit:** seam S6 (641.400) BLEND — bed-only (no break at the
  seam); Flotilla/Tension tail blends into Scene 5's Tension.

### Scene 5 — Ron Rico's Conch · body 641.400–716.400 (blocks 140–157)
- **Antagonist/cue:** PAKA (watching from the rocks; her fake, her
  moment) — **Mango's Tension**. POSED2 blk 142 (beat 5.3): "Low
  tension cue"; blk 147 (beat 5.8, 666.400): "Paka above on the
  rocks; Mango's Tension." V3 beat 3: "MUSIC: Mango's Tension."
- **Master:** `mangos-tension-suno.mp3` — 75.0s scene, master covers
  it in one pass.
- **Gear:** low throughout — pre-dawn grey, a man talking to an
  empty shore. **Then the episode's loudest music event is none:**
  blk 151 (beat 5.12, **685.400–691.400**) — "Record-stop silence.
  Plating curls off, dull metal. **No music**" (POSED2; V3 beat 4:
  "Record-stop silence"). The cue dies with the scratch; the
  clobber (blk 153) and the pieces clicking (blk 156–157) play in
  the silence's aftermath — no cue re-entry is marked before the
  seam.
- **Under Medium Rare breaks:** none in this scene.
- **Exit:** seam S7 (716.400) BLEND — "the record-stop silence
  gives way to the dawn, no cut" (V3). The blend rides out of
  near-silence; whatever dawn bed is ruled in enters here, low.

### Scene 6 — The Dawn Reveal · body 716.400–821.400 (blocks 158–169)
- **Antagonist/cue:** none — the antagonist's machinery has voided
  itself; Paka works the laugh and leaves inside this scene, but
  **her cue does not return with her**: V3 scores no cue for the
  dawn, and the void plays on the sunrise, not on Tension. That
  absence is the point (she leaves richer and *unscored* — the
  theme stated as an exit, V3 beat 3).
- **Bed:** **no cue is assigned in V3 for Scene 6.** The library's
  sunrise cue is **Island Morning** (92 BPM rocksteady; cue sheet:
  "lazy sunrise, DJ weather/opening scenes") — `island-morning-suno.mp3`,
  178.0s against a 105.0s scene, on disk and covering. Assignment
  needs Ryan's ruling — see gap list.
- **Under the Medium Rare break** (blk 159, beat 6.2, 746.4–752.4,
  Ryan's line: "Well, ain't that like a conch, right on time."):
  the dawn bed, quiet — V3 seats the line "quiet, over the
  sunrise." The wrong-rocks cutaway (KU: "Lose money.") plays in
  the same bed; no YNI cue — they lost, and Swagger does not
  follow them here.
- **Exit:** seam S8 (821.400) BLEND — bed-only into the theme
  instrumental under the tag.

### Scene 7 — The Hut Tag · body 821.400–856.000 (blocks 170–176)
- **Cue:** **Theme (Instrumental)** — V3, verbatim: "Cue: theme
  instrumental under." `theme-instrumental-suno.mp3` (131.1s;
  34.6s needed). Morning, the kept Hut, the tray with its empty
  slot.
- **Under the Medium Rare breaks:** blk 173 (beat 7.3, 840.0–843.8,
  weather tag) and blk 175 (beat 7.4, 847.6–851.8, the "Witch
  Doctor Wore a Muumuu" hook) — both ride the theme instrumental;
  the sign-off is a mic break over the theme, per the seam
  doctrine (a to-be-continued is a vinyl break).
- **Sign-off / B9 (856.000):** body ends. The post-credits sting
  (beat 7.5, the Cats and the price sticker) is outside runtime
  (V3) and carries no cue assignment.

## Medium Rare breaks — what's under each (summary)

| Block | Beat | Body window | Under it |
|---|---|---|---|
| 3 | 0.2 | 9.0–30.0 | No named bed (see Scene 0) |
| 34 | 1.22 | 173.0–177.3 | Mango's Tension, low |
| 37 | 2.2 | 184.6–189.0 | Mango's Tension, entering from the bell |
| 54 | 2.19 | 256.7–260.7 | Mango's Tension, low |
| 70 | 2.34 | 326.6–331.7 | Mango's Tension, low |
| 102 | 3.26 | 492.7–498.7 | Chase The Diamond, tail |
| 106 | 4.2 | 510.9–513.9 | Cat Snitch, entering |
| 159 | 6.2 | 746.4–752.4 | Dawn bed (unassigned — see gap list), quiet |
| 173 | 7.3 | 840.0–843.8 | Theme (Instrumental) |
| 175 | 7.4 | 847.6–851.8 | Theme (Instrumental) |

## GAP LIST — what the episode needs that is not a verified master on disk

1. **The Showstopper Medley master (Take 2, 1:44) — the Jumbotron
   source.** The slow-gear doctrine's "Jumbotron-chant flavor off
   the medley" (V3 header) has no master to come off of:
   bible/music/ holds only SHOWSTOPPER-MEDLEY.md. Ryan chose Take 2
   on 2026-12-28; the Suno download was blocked ("Out of
   Downloads," refresh 2027-01-25) and whether the $3.14 Google
   Play download credit bought 2026-12-29 was ever spent on it is
   not recorded. A 117.7s `showstopper-medley.m4a` exists in
   repo-pull's showstopper-**test** production — a test asset, not
   the ruled master, and 117.7s ≠ Take 2's 1:44. **To make it:**
   spend/verify the Suno download for Take 2 at the Jan 25 quota
   refresh (or the purchased credit, if unspent) and file it as the
   master; failing that, the music regeneration program
   (ACE-Step) re-cutting the chant sections from the four song
   masters on disk. Until then, Ep1's slow-gear passages (Scene 2
   tail, Tie-In B) play the assigned cue low *without* the chant
   flavor — the doctrine's base layer works; the flavor layer is
   what's missing.
2. **Scene 6 dawn bed — unassigned (not unmade).** No cue is named
   in V3 for the dawn reveal. Island Morning exists on disk and
   fits the library's own description; it needs Ryan's ruling, not
   a generation. Named here so assembly doesn't improvise it.
3. **Scene 0 cold-open bed — unassigned (not unmade).** Same
   class: V3 names no bed under the sign-on. Theme (Instrumental)
   is the cue sheet's documented DJ talk-over bed and is on disk;
   needs a ruling.
4. **Scene 1's "lazy ska groove" — titled by fit, not by ruling.**
   Pier Walk is the library match and is on disk at 150.4s against
   the scene's 151.6s (assembly trims the tail or lets the Tension
   entry cover it). If Ryan meant a different groove, this is a
   re-assignment, not a generation.
5. **Specification gaps (masters exist; edit points don't):**
   Mango's Tension's loop point inside Scene 2 (scene 175.1s >
   master 142.1s); the Cat Snitch → Flotilla Nights handoff point
   in Scene 4; the Tension → Flotilla hand-back after the Plant.
   Each is an assembly edit decision to be marked on this map when
   made — no new music required for any of them.

*Named, not solved — per the brief. Every other cue the episode
calls for exists on disk as a verified master.*
