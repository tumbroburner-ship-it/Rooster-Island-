# Showstopper medley — open items

Content draft only. Nothing below has been guessed. The pipeline should keep reporting these until the director rules and the missing pieces land.

## Decisions needed from the director

- **Named Guy ↔ color.** BLUE, GREEN, RED, and YELLOW share the `yni` mongoose rig. Which of Keone, Ku, Kimo, and Kainoa wears which color is still open.
- **S1 lead.** Lead is front-center and still unruled. Flank harmony assignments stay open with that call.
- **S2 stage.** Haole Tourist has no stage named.
- **S4 stage.** Shipwreck’d has no stage named.
- **S5 stage.** Finale has no stage named.
- **S1 instruments besides GREEN Rhodes and YELLOW ukulele.** Lead and flank instruments are unspecified.
- **S2 instruments besides BLUE bass, RED drums, and RED tambourine.** GREEN and YELLOW instruments are unspecified. Whether anyone else plays is unspecified.
- **RED on drums and tambourine in S2.** Both are in the notes. How one player covers drums and tambourine offbeats is open.
- **S3 Rhodes player.** Rhodes is a feature; the notes do not say who plays it.
- **S3 sing vs sing-alt.** The notes keep both: “Sing/sing-alt sway.”
- **S3 instruments besides YELLOW guitar and the Rhodes feature.** BLUE, GREEN, and RED instruments are unspecified.
- **S4 instruments besides GREEN trumpet.** Everybody is playing; the other three instruments are unspecified.
- **S5 instruments.** None named.
- **S0 instruments.** All four are at mics with instruments at rest; which instruments, and who holds them, is unspecified.
- **Formations.** S1 flanks, S3 softer formation, S4 biggest formation, and S5 shoulder to shoulder are named, not blocked. Exact slots are open.
- **Lyrics.** Only the quoted fragments in the notes are on file: “upside down puddle.” and “The sea saw and checked move,” Full lyrics are not in this draft.
- **Section timings and beat grid.** Durations in the screenplay and beat sheets are 1-second PROVISIONAL placeholders. The medley MP3 arrives Jan 25; the beat grid locks off that.
- **Time of day / INT vs EXT.** The notes do not say. Scene headings use the stage name only.

## Missing poses

The `yni` library currently has `rest`, `fold`, `crouch`, and `raise` only. This draft does not map the show onto those test poses.

Needed, named from the notes, not authored:

- mic stance / instruments at rest (S0) — `rest` exists as a library default, not as an authored mic pose
- sing (S0, S2, S3, S4)
- sing-alt (S3, kept open against sing)
- arms wide (S0 chant hits, S4 build, S5 accents)
- chant (S0, S5)
- harmony (S1 flanks)
- lead vocal (S1, singer unruled)
- Rhodes play (S1 GREEN; S3 feature, player open)
- ukulele play (S1 YELLOW)
- bass play (S2 BLUE)
- drums play (S2 RED)
- tambourine offbeats (S2 RED)
- full band groove (S2)
- step-forward strut (S2)
- sway (S3)
- guitar play, sparse (S3 YELLOW)
- trumpet stabs (S4 GREEN)
- full energy (S4 RED)
- stacked vocal (S4)
- wave (S5)
- freeze (S5)

## Missing props

- Mics (S0, and any later section that still uses them — later mic use is unspecified)
- Rhodes (S1, S3)
- Ukulele (S1)
- Bass (S2)
- Drums (S2)
- Tambourine (S2)
- Guitar (S3)
- Trumpet (S4)
- Any other band instruments the unspecified parts need

`studio/props/` has no approved prop art.

## Missing backgrounds

- SHOWSTAGE-01 plate (S1). Not in `studio/locations.yaml`.
- SHOWSTAGE-02 plate (S0, S3). Not in `studio/locations.yaml`.
- S2 stage plate, once the stage is named.
- S4 stage plate, once the stage is named.
- S5 stage plate, once the stage is named.

## Missing color variants

- Shirt-color overlays for BLUE, GREEN, RED, and YELLOW on the shared `yni` rig. Until those exist, all four draw as the same shared skeleton.

## Missing camera features

The kit only has still framings: `wide`, `two-shot`, `medium`, `close`, with slots `left`, `center`, `right`.

Needed, from the notes:

- palms framing (S0)
- push in through the palms (S0)
- hold (S1, S2)
- slow push-in (S1)
- deep push on the swell (S1)
- pan right, then hold (S2)
- slow shallow push-in (S3)
- deep push-in to a wide hold at the peak (S4)
- freeze on the final hit to fade (S5)
- four-person (and “biggest formation”) slots; the kit has three named slots
- front-center lead placement (S1), distinct from a single `center` slot

Beat sheets keep kit framing as `palms` (S0) or `open` (S1–S5) so these stay visible. Camera moves, instruments, formations, and other direction the pipeline cannot express live in each shot’s `notes` field and in the screenplay boneyard comments, which survive `ri.py beats` regeneration.
