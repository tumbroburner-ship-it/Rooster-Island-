# KEYFRAME SCRIPT FORMAT — animator program, keyframe engine v1

**Status: BUILT + VALIDATED on Ep2 (2026-12-28).** Engine:
`keyframe_engine.py` in this folder. Input format `rooster-island/beats@1`,
output format `rooster-island/keyframe-script@1`.

## What this is

The Ep2 full-set run proved the path *script beats → command list →
render* by hand: `build_ep02_fullset_commands.py` carried Ep2's beats as
Python literals and emitted the command list the renderer executed. The
keyframe engine generalizes that builder into an episode-agnostic
program — beats in as data, keyframe script out — and adds the one track
the command list never had: **poses**. Every time the engine is given
screenplay beats, it writes the keyframe script: the episode skeleton
(title, typed breaks, closing tag), one block per beat with a duration
derived from the beat, a camera command, and — where the beat names an
action the pose vocabulary covers — per-character keyframes over the
vector-puppet rigs, called by pose name.

Where no rig pose applies, the block falls back to still+camera (the
proven path) and says so in `pose_fallback`. The existing renderers
(`render_ep02_fullset.py` and kin) can execute a keyframe script today
by ignoring the additive fields; the rig pass consumes the pose track
when the rigs land.

```
beats@1 ──► keyframe_engine.py ──► keyframe-script@1 ──► renderer (still+camera, now)
                                                        └─► rig pass (pose track, when rigs land)
```

## Input — `rooster-island/beats@1`

One JSON file per episode. This is the format the Ep2 builder consumed,
lifted out of its code (see `extract_ep02_beats.py`, which produced
`ep02-beats.json` from the builder's own data — the regression below is
therefore against the builder's real input, not a re-typing).

| Field | Contents |
|---|---|
| `format` | `"rooster-island/beats@1"` |
| `episode`, `run_label`, `script` | Episode title, run description, path to the script of record |
| `presentation` | `width/height/fps`, `stills_dir`, `font`, `font_color`, `outline_color`, `slate_bg` |
| `timing` | `words_per_sec`, `floor_sec`, `pass_cap_sec`, `note` (see Timing) |
| `music` | `file`, `pick`, `why`, `loop`, `target_mean_db` |
| `cue_notes` | `{scene_number: note}` — mix intentions recorded as data, attached to the scene's first picture block |
| `skeleton` | `title` (still, duration, camera, lines), `signon` (voice line, slate lines, font size, break type, justification), `seams[]` (scene, break type, duration, justification), `seam_slate` (lines, font size, note template), `signoff` (same shape as signon) |
| `characters[]` | Roster: `id`, `aliases[]`, `depicted` (false = voice-only, never posed), `rig` (rig id/path, null until built) |
| `beats[]` | The beats (below) |

**Beat:** `{scene, beat, kind, still|cameras | gap, dialogue, speaker,
action, note}` — `kind: "still"` carries a still filename + camera list;
`kind: "gap"` carries a `gap` string naming the missing shot (a gap is a
deliverable, never papered over). `action` is scripted action time in
seconds. `note` is the production note — in this format the note is
where action descriptions live, and pose inference reads it (see Pose
inference and its limits).

## Output — `rooster-island/keyframe-script@1`

Header mirrors the proven command-list header (`episode`, `run`,
`script`, `output`, `font`, colors, `timing_model`, `music` incl.
`cue_notes`, `gap_summary`) and adds `format`, `engine`,
`pose_track_role`, and the full `pose_vocabulary` (the script is
self-describing — a renderer never needs this doc to know what
`arms-wide` means).

**Blocks**, in order. Shared fields are identical to the fullset command
list; the keyframe script adds `visual_mode` to every block and
`pose_track` / `pose_fallback` to picture blocks.

| Block type | Carries |
|---|---|
| `title` | Title card over a plate (text is an overlay, never a render), `title_lines`, camera |
| `break_slate` | A Medium Rare break. `break_type` (MIC/VINYL) + `type_justification` at every seam; sign-on and sign-off slates carry `voice_line` and a duration derived from it |
| `still` | `still` (absolute path), `camera.move`, `dialogue`, `speaker`, `duration`, `duration_basis`; long beats split into two camera passes (`split_pass`, continuation carries no dialogue); a still's later uses carry `repeat_of` |
| `gap` | `missing_shot`, rendered as a MISSING SHOT slate naming the shot; `gap_renderable_by_rig: true` when its pose track gives the rig pass something to perform |

Camera vocabulary (renderer-executable, unchanged from the animatic):
`push_in`, `push_in_deep`, `pan_left`, `pan_right`, `hold`. **The engine
does not choose cameras in v1** — beats carry camera intent from the
stills board / director, exactly as the fullset builder's beats did.

**CAMERA FRAMING RULE (Ryan, 2026-12-30): the camera serves the subjects.**
Every character a block tracks stays FULLY inside the frame — head,
feet, and held props — with headroom, for the block's entire duration.
A scripted move is intent, not law: before a camera block renders, the
renderer evaluates the subjects' real bounds per frame against the
camera window (the camera-guard step). Where the scripted window would
crop or lose a subject, the WINDOW adjusts — clamped or eased, zoom
deepened only as much as needed — never the puppet, never the timing,
and every adjustment is logged per block. A push_in targets the
subject's bounds, not a fixed point in the plate. A block whose subjects
cannot all be held at the scripted zoom renders at the adjusted zoom
and is reported as camera-adjusted, not silently cropped. Cropping a
head, a held prop, or a speaking character is a defect of the same class
as a missing eyepatch: it fails the block.

## Timing model

Carried from the v2 fullset rule, unchanged (this is what the regression
pins): **duration = dialogue words ÷ 2.5 words/sec + scripted action
seconds, floor 3.0s.** A beat longer than the 6.5s pass cap with two
cameras listed splits into two passes (even halves) on the same still;
every repeat of a still is logged in `repeat_of`. Break slates at seams
take their durations from the skeleton; the sign-on/sign-off durations
are derived from their voice lines by the same word rule.

## Break typing

Every scene seam gets a break, typed by function (the house taxonomy):
**MIC** = Medium Rare explaining or foretelling; **VINYL** = a
to-be-continued. The beats file's skeleton declares each seam's type
with a justification; the engine copies both into the block verbatim
(`break_type`, `type_justification`). The engine does not re-judge
typing in v1 — the screenplay program's checker is where typing gets
challenged (its design already specifies exactly that check).

## The pose track

### Rig part contract

A pose is a sparse set of per-part transforms **from neutral**, over
these part names — the contract the rig files must expose (a rig that
names its parts differently must publish an alias map to these names):

```
root, torso, head, tail,
arm.l.upper, arm.l.fore, arm.l.tip,   arm.r.upper, arm.r.fore, arm.r.tip,
leg.l.thigh, leg.l.shin, leg.l.foot,  leg.r.thigh, leg.r.shin, leg.r.foot
```

- `arm` = the forelimb; on bird characters the rig maps `arm.*` to its
  wing segments (upper / fore / tip). One vocabulary serves the whole
  cast; the rig owns the anatomy.
- Values: `rot` in degrees, clockwise positive in screen space (y
  down); `dx`/`dy` in pixels at the rig's native canvas. A part a pose
  doesn't mention stays neutral. `root` transforms move the whole
  puppet (the crouch drop, the step-forward travel).
- Pose values are **starting values**, authored for a character facing
  camera-right; a rig facing left mirrors at render, and per-rig tuning
  at build time is expected (see Limits).

### Pose keyframes

A block's `pose_track` is a list of entries, one per posed character:

```json
{"character": "IAU", "rig": null,
 "keys": [{"t": 0.0, "pose": "neutral", "easing": "hold"},
          {"t": 0.6, "pose": "arms-wide", "easing": "ease-out"},
          {"t": 5.1, "pose": "arms-wide", "easing": "hold"},
          {"t": 5.6, "pose": "neutral", "easing": "ease-in-out"}],
 "matched": "Bellowing", "source_field": "note",
 "source_text": "Bellowing, arms wide. …", "confidence": "keyword-match"}
```

`t` is seconds from block start. Every entry opens on `neutral` at
t=0, enters the pose early (min(0.6s, 20% of the block)), holds, and
releases to `neutral` at the block's end — v1 blocks are independent,
poses do not carry across blocks. Oscillating poses (wave, sing, laugh)
expand to alternating keys against their `-alt` partner at the pose's
period. `freeze` cuts in and never releases inside the block.

Easing vocabulary: `linear`, `hold`, `cut`, `ease-in`, `ease-out`,
`ease-in-out`. `hold` = stay; `cut` = arrive instantly.

Every entry records its evidence (`matched` text, `source_field`, full
`source_text`) and `confidence: "keyword-match"` — the track is a
reviewable first draft, never a silent claim. `rig` is the character's
rig id from the beats roster, null until that character's rig is built;
a null-rig entry is advisory (the still+camera path carries the beat
meanwhile).

### Pose vocabulary

Named part-rotation sets; beats call poses by name. (`-alt` poses exist
only as oscillation partners.)

| Pose | Shape | For |
|---|---|---|
| `neutral` | all parts at rest | reference; every entry starts/ends here |
| `freeze` | locked (`lock: true`) | going very still |
| `point` | R arm raised/extended, head tips in | pointing something out |
| `lean-in` | torso +11°, head +7°, root dips | interest, menace, a confidence |
| `crouch` | root +26px down, legs bent, torso +17° | crouching, bracing, sneaking |
| `wave` / `wave-alt` | R arm high, forearm swings @0.45s | greeting, hailing |
| `carry` | both arms forward/cupped, torso +5° | carrying a load |
| `turn-away` | head +34°, torso +10°, root steps off | turning away, leaving |
| `arms-wide` | both arms thrown wide, head up | proclaiming, preaching, bellowing |
| `bow-head` | head +27°, torso +14° | reverence, prayer, a crowd going under |
| `recoil` | torso −13°, head −10°, arms half-up | startled |
| `think` | head tilted, L tip to chin/beak | the deduction pose |
| `offer` | R arm extended, presenting | handing over, offering |
| `sing` / `sing-alt` | head lifted, sway @0.8s | mid-song |
| `laugh` / `laugh-alt` | head back, bounce @0.4s | laughing |
| `shrug` | both arms half-raised, tips up | no idea, brah |
| `sit` | root dropped, legs folded | seated |
| `step-forward` | root travels +44px, stride split | entering, taking the floor |

### Pose inference (v1)

Deterministic keyword rules over the beat's action-bearing text,
searched field by field in action order — **gap description, then note,
then dialogue** — verb forms only (`singing`, `handing`, `laughs`;
never bare nouns). At most one pose per character, two per block.

**Attribution:** the character whose alias mention most closely
*precedes* the matched action in the same field (the actor is usually
named before their action: "Zero steps into the aisle…"). If no alias
precedes, the beat's speaker. Characters marked `depicted: false` are
never posed — Medium Rare is voice-only by Ryan's ruling, so the engine
structurally cannot put him in a pose.

**Fallback:** a picture block with no pose entry carries
`pose_fallback` saying why in plain words ("no pose applies —
still+camera carries this beat (proven path)"; gap blocks: "…the
stills program owes this shot"). Continuation passes note that poses
ride the beat's first pass.

## Interface — what the screenplay program feeds this engine

The screenplay program (Fountain + screenplain; design in
`screenplay-program/SCREENPLAY-PROGRAM-DESIGN.md`) already specifies a
parsed episode model — scenes with `location_id`, `time_of_day`,
`characters_present[]`, `cue`, and beats typed ACTION / DIALOGUE /
BREAK / TRANSITION with `duration_est`, dialogue `character`/`lines`,
and BREAK `break_type` + `function_note`, all carried in Fountain note
syntax (`[[...]]`) so the script stays valid Fountain. The keyframe
engine's beats@1 file is that model plus the production layer the
screenplay program does not own. The feed contract:

1. **From the parsed Fountain model, mechanically:** scene order and
   numbers; dialogue beats → `dialogue`/`speaker`; scene `cue` →
   `cue_notes`; BREAK beats → the skeleton's `seams[]` (type +
   function note become `break_type` + `justification`); the roster
   from `characters_present[]` resolved against the Bible's character
   IDs; `duration_est` seeds the `action` seconds.
2. **From the production layer (stills board / director), joined by
   scene+beat:** each beat's `kind` and its `still` + `cameras`, or its
   `gap` text; the title/signon/signoff skeleton (house constants —
   the sign-on is a verbatim lock, checked by the screenplay program);
   presentation + music defaults (house constants).
3. **Beat granularity:** Fountain has no native beat below the
   action/dialogue block; the production layer's beat numbering
   (`5.4` = scene 5, beat 4) is the join key, and `still_refs[]` on the
   screenplay side (already in its design) is where the join lands.

No implementation here — this section is the contract only. When the
screenplay program's Phase 1 parser lands, its JSON export plus a
thin production-annotation file should assemble a beats@1 file without
hand-typing; the engine will not change.

## Validation — Ep2 regression (run 2026-12-28)

`validate_ep02.py` diffs `ep02-keyframe-script.json` (engine output
from `ep02-beats.json`) against the hand-built
`ep02-fullset-commands.json`:

- **Header:** all compared fields identical (episode, run, script,
  output, font/colors, timing_model, gap_summary, music incl.
  cue_notes).
- **Blocks: 49 = 49, order identical, durations identical**
  (total 245.7s both), **zero shared-field diffs.** The generalized
  engine reproduces the Ep2 fullset command list exactly.
- **Pose track added 10 entries across 10 blocks**, every one a true
  positive on a read-through:
  Brine `freeze` (1.2, "goes very still") · Manx `arms-wide` (2.3,
  "mid-sermon") · Iau `arms-wide` (3.4, "Bellowing, arms wide") ·
  Iau `offer` (3.5 gap, "handing his own money to strangers") ·
  Iau `arms-wide` (4.2 gap, "preaching to a bar stool") ·
  Zero `think` (5.4, "Zero thinking at the counter") ·
  Iau `sing` (6.1, "singing off-key") · Zero `step-forward` (6.2,
  "steps into the aisle") · ENSEMBLE `bow-head` (6.3 gap, "every head
  bowing") · Zero `offer` (7.2, "returns the Rolex").
- **3 GAP blocks are flagged `gap_renderable_by_rig`** (3.5, 4.2,
  6.3) — beats with no still where a posed rig could perform the beat
  over a plate once rigs exist. The other 7 gaps have no resolvable
  pose and stay owed to the stills program.
- **Near-misses the verb-form discipline correctly refused:** "the
  plate *carries* the device-vane" (5.3 — a cutaway, no pose), "dogs
  down the street *sit*" (3.2 — bare verb, not a roster character),
  "the scene's biggest *laugh*" (4.4 — a note about the audience, not
  a character laughing), "The *turn*." (3.3 — a story turn, not a
  turn-away). An earlier draft of the rules caught all four; the
  shipped rules catch none of them.

## Honest limits — what the engine cannot yet infer from beats

- **Keyword inference is a first draft, not a performance.** It reads
  action verbs in production text. It cannot see the still, judge
  composition, or know that a named action is ironic, off-screen, or
  reported rather than performed. Entries carry their evidence so a
  human (or a later, smarter pass) can strike them.
- **One pose per character per block, enter-and-release.** No pose
  chains (crouch → point), no held states across blocks (a character
  who sits in beat 3 is standing again in beat 4), no two-character
  interaction timing (an offer has no matching receive), no facing,
  no props in hand, no lip sync or talk cycle. Dialogue beats get no
  performance beyond a matched action keyword.
- **Attribution is positional.** "Nearest preceding alias" is right
  for house note style and wrong in principle for passive or
  reordered sentences; unattributed matches fall back to the speaker,
  which fails for silent beats.
- **Cameras are not inferred.** v1 carries the beats' camera intent,
  as the hand-built path did. Choosing a move from a still's
  composition (the animatic builder did this by hand) is future work.
- **Break typing is declared, not judged.** The engine trusts the
  skeleton's MIC/VINYL calls; challenging them is the screenplay
  program's checker, by design.
- **Pose values are untested against real rigs.** Rotations are
  plausible starting numbers in a documented convention; the first rig
  build (Zero) will calibrate them, and some poses will need per-rig
  or per-species adjustment (a goat's `carry` is not a mongoose's).
- **Durations are estimates by construction** — the same 2.5 w/s +
  action model the fullset used, with the same known gap against
  performed runtime (the fullset runs 4:06 against a ~12-minute
  script target; that gap is performance and business no command
  list can invent).
