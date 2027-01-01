# THE HALF-CONCH HUSTLE — production notes

## Status (Ryan, 2026-12-31)

- **This scene is the standing TEST SCENE for developing the production process.** All GPU work when needed; Python and LoRA scripts are created, executed, and added to the repo as the process is built. Once the animation machine nails this scene, everything else we have goes back through the same process.
- Screenplay: `screenplay.fountain` (Ryan's text; Alton's line replaced with his sung lyric on 2026-12-31, verbatim).

## Sound design (Ryan, 2026-12-31)

- **Toaster Alton SINGS the line** over the band: "Listen up the answer rise past the beach, double cross always in reach. On hardest Island that is the way. Easy easy nice and easy." — Suno take in an instrumental like Pier Walk.
- **Mix ruling:** Alton's vocal version fades, and the instrumental rides through the whole scene.
- **Underscore is MANGO'S TENSION** — because Paka is in the scene, her leitmotif carries it (standing leitmotif doctrine: Paka = "Mango's Tension").
- **Mango's Tension lyrics:** filled out from Ryan's prose file, used for minor foretelling only — implication and image, never plot summary ("we aren't captain obvious"). Lyric draft: `MANGOS-TENSION-LYRICS-DRAFT.md` (Ryan rules before any Suno take of the full song).
- Medium Rare stays voice-only (the closing Radio Free Rooster break), per the standing pipeline rule.

## Cast and rigs the scene needs

Zero, Paka, the four YNI Guyz (Keone, Ku, Kimo, Kainoa — four distinct bodies), Toaster Alton & the Gold Stars on stage (background performance), Mango's Bar interior (established location).

## Draft-2 defect rulings (Ryan, 2026-12-31) — SET

Made on the DRAFT-2 defect register (38 defects, 18 of 18 beats). The authoring
rebuild proceeds on the trusted repo Godot engine only, frame gate built in
from the start. The cleared `half_conch_beats.py` remains the generator of
record; these amendments were made by hand to the sheet, not by regeneration.

1. **Beat 1 — band visible.** Stage it as an interior stage shot. Alton and
   the Gold Stars are built; the beat text describes them performing. An
   empty exterior hold that contradicts the text is worse than a short
   interior stage view that matches it. The sheet and JSON are updated so the
   exterior establishing beat becomes a stage interior (the screenplay's
   exterior heading stands as the heading of record; the staging is the stage
   interior). Rigs exist; use them.
2. **Beat 11 — insert on the package.** Treat it as an insert. The sheet and
   text call for the package shifting and the clink; a frozen Zero push-in
   performs neither. Sheet, JSON, and staging are reconciled to a close
   insert on the package with a visible shift. Zero is not the subject of
   the beat.
3. **Character scale — scale to the plate.** Scale the characters down to
   match the plate (target roughly two-thirds current height so feet and
   furniture can agree). The plate is the established environment; rebuilding
   every staging element around oversized figures multiplies the grounding
   failures already logged. Once scale is locked to the plate, floor contact,
   stool/counter heights, and lamp clearance are re-checked on the trusted
   engine with the frame gate active.

Execution record: `staging/STAGING-MAP.md` + `staging/staging.json` (plate
measurements, locked scale table, cast-presence rule) and the beat-2 proof
gate in `staging/`.

## Verification gate (Ryan, 2026-12-31)

- The beats regression gate compares PARSED JSON (json.load(a) == json.load(b)), never raw bytes. Ryan's corrected sheet is data of record; serialization (indent, \u2014 escapes vs literal —) is not part of the comparison.
- Cue rule: a character cue's name stays ALL CAPS; lowercase letters and commas are allowed only inside the parentheses. Ordinary action lines must never parse as cues.
