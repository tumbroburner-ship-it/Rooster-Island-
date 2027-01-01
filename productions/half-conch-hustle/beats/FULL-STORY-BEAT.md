# THE HALF-CONCH HUSTLE — FULL STORY BEAT (AUDIT DOCUMENT)

**Production:** `half-conch-hustle` — "Mango's Bar – The Half-Conch Hustle"
**Source of truth:** `productions/half-conch-hustle/screenplay.fountain` (Ryan's text, verbatim). All dialogue and action lines below are quoted exactly from the screenplay. Nothing is paraphrased, completed, or invented.
**Beat data:** `beats/half-conch-beats.json` — 18 beats, total runtime **68.9 seconds** (Ryan's hand-corrected sheet, 2026-12-31; the generator now reproduces it exactly). Timings are estimates (dialogue at 150 wpm, action 2.5 s; Alton's sung beat is timed as a song — one 10.0 s beat) and are the audit baseline until the sync draft locks them.
**Status:** This scene is the standing TEST SCENE for the production process (Ryan, 2026-12-31). Once the animation machine nails this scene, everything else goes back through the same process.

---

## 1. PURPOSE IN THE SERIES

A single-location island-noir pressure scene that runs the show's core machinery in miniature: a split prize (the conch, in two halves), four parties converging on it, information traded as threat, and a quadruple-cross set up but not sprung. It establishes, in 68.9 seconds:

- The conch exists in two halves, and both halves are in play before dawn (the series' betting/conch machinery in one line of dialogue).
- Paka operating as the Moriarty figure — she enters, reprices the room without raising her voice, and states the show's thesis herself: "Winner never wins big."
- The YNI Guyz as a unit: scheming in the booth, freezing when Paka turns, rising together when the package clinks.
- Zero carrying the MacGuffin on his body and choosing to stand his ground smiling.
- Toaster Alton & the Gold Stars as the house band whose stage performance comments on the floor action (the sung line is the scene's only "narration" besides the close).
- The Radio Free Rooster frame: Medium Rare, voice only, closes the scene and points at dawn — the deadline the whole scene leans on.

It is also the process test: screenplay → beats → rigs → animation → dub → music, end to end, on one short scene before the pipeline is trusted with episodes.

## 2. CAST AND RIG STATUS

| Character | In scene | Rig status (as of 2026-12-31) |
|---|---|---|
| ZERO | Yes — enters beat 8, carries the package | Rig package exists. **NOT act-ready:** no eye parts, cannot blink (capability audit, 2026-12-30). Flagged in audit summary. |
| PAKA | Yes — enters beat 5 | Act-ready (blink, flap, prop anchors). |
| KEONE (YNI Guyz, blue, bass) | Yes — booth, speaks beats 3 & 12 | Act-ready. Distinct body — not a recolor. |
| KAINOA / KAI (YNI Guyz, yellow, guitar) | Yes — booth, speaks beat 4 | Act-ready. Distinct body. |
| KU (YNI Guyz, green, keys/Rhodes + trumpet) | Yes — booth, rises beat 13 | Act-ready. Tall, light line face. Distinct body. |
| KIMO (YNI Guyz, red, drums/percussion) | Yes — booth, rises beat 13 | Act-ready. Shorter, fatter body. Distinct body. |
| TOASTER ALTON | Yes — on stage, sings O.S. beat 14 | **No studio rig package.** Art is a CANDIDATE card (v3) — not Ryan-approved. On stage / off-screen voice in this scene, which limits exposure, but the gap is flagged. |
| THE GOLD STARS | Yes — band on stage, background | Background performance only; no individual rigs called for in the screenplay. |
| BARTENDER | Referenced beat 6 (Paka speaks to him) | No lines. No rig on file. Treated as off-screen / out-of-frame recipient unless a framing puts him in shot — flagged. |
| MEDIUM RARE | Voice only — beat 18 | **Never depicted** (standing rule). No rig, no art, by design. |

## 3. LOCATIONS AND PLATES

| Plate ID (beats JSON) | Scene | Plate on file |
|---|---|---|
| `mangos-bar-ext-dusk` | EXT. MANGO'S BAR - DUSK (beat 1) | Exterior plates exist in `animator-program/studio/backgrounds/`: `mangos-exterior-OG-sunset.jpg` (**canon anchor of record** — OG art supplied by Ryan 2026-12-28, per STUDIO-MANIFEST), plus `mangos-exterior-v1.webp`, `mangos-exterior-v2.webp`, `mangos-exterior-night-v1.webp`. Dusk ≈ the OG sunset plate. |
| `mangos-bar-int-booth` | INT. MANGO'S BAR - CONTINUOUS (beats 2–17) | Interior plates exist: `mangos-interior-afternoon-v1.webp`, `mangos-interior-night-v1.webp`. **No dedicated dusk interior plate** — the scene is CONTINUOUS from dusk; which interior plate carries it is an open audit item (see §7). |
| *(none)* | RADIO FREE ROOSTER BREAK (beat 18) | Voice only. No plate, no picture — vinyl break convention. |

Plates are EMPTY plates under the Empty-Plate Rule: no characters baked in; all characters enter as rigs over the plate.

Key props (continuity-tracked through the scene):

- **The wrapped package** — under Zero's arm from beat 8; clinks conch-like at beat 11; Paka's hand goes to it at beat 15; Zero does not let go. Prop rig/anchor required on Zero; Paka hand contact at beat 15.
- **The folded paper map** — on the booth table from beat 2; revealed **upside-down** at beat 17. Same map, same table position, all scene.
- **Half-empty bottle** — on the booth table from beat 2; set dressing, stays put.
- **Matching jackets** — YNI Guyz wardrobe, beat 2 onward.

## 4. MUSIC PLAN

- **Underscore: MANGO'S TENSION.** Paka is in the scene, so her leitmotif carries it (standing antagonist-leitmotif doctrine; Ryan's ruling 2026-12-31: "since it's Paka it's got to be Mango's Tension"). It runs under the interior from beat 2 through the close.
- **Alton's sung line (beat 14):** Ryan's lyric, sung over the band. Two Suno takes of "Alton Line Vocal" exist (created 2026-12-31). **Mix ruling (Ryan, 2026-12-31): fade Alton's vocal version and ride the instrumental through the whole scene** — the vocal is a moment, not the bed.
- **Exterior (beat 1):** the Gold Stars' ska leaks from inside — jukebox/stage sound, horns bright, per the screenplay.
- **Close (beat 18):** Mango's Tension tail into the Radio Free Rooster vinyl break.
- Mango's Tension lyric drafts ("Finger to My Lips" v2 / earlier v1) are **not** sung in this scene; the cue runs instrumental here. Lyrics are a separate song deliverable awaiting Ryan's ruling.

## 5. VOICE PLAN

- **MEDIUM RARE — Ryan's own voice clone** (Chatterbox, passed Ryan's ear) **+ the standardized radio pass** on every break. Voice only, never depicted.
- **All other speaking characters — Muse model stand-in voices**, one consistent voice per character across the scene (standing Episode 1 casting solution, applied here): Paka, Zero, Keone, Kainoa.
- **ALTON — SUNG, not spoken.** His line is a sung lyric over the band; the Suno "Alton Line Vocal" takes are the source. No stand-in spoken voice is used for him.
- Voices are never a blocker to picture work; the dub is its own track and can be cut/stretched to mouth movement.

## 6. STANDING RULES THE AUDIT ENFORCES

1. **Style Anchor Rule (Lock 19):** every generated image is anchored on Ryan's approved art as literal input. Text-only style descriptions are banned as anchors. Wrong art style = automatic reject.
2. **Empty-Plate Rule:** backgrounds are empty plates; characters are never baked into a render base — they enter as rigs/cutouts over the plate.
3. **No Stills Past Sync Draft:** past the first beat-and-sync draft, no held stills — every shot is a keyframe sequence over its plate, even if the adjustment is slight. A held still fails QC.
4. **Camera Framing Rule:** every tracked character fully in frame; the renderer adjusts the camera window only — never crops a character.
5. **Paper-Doll Rule:** Ryan's artwork is final — no redrawing, restyling, upscaling, or recoloring. Parts are cut from the original pixels only.
6. **Instruments-Are-Rigged:** in performance beats, the band's instruments are rigged and sequenced alongside the characters, not baked or static.
7. **Sidedness locks:** Paka's flower over her **LEFT** eye; never flip a sprite. (Scene-specific locks are called out per beat below.)
8. **Text is an overlay** (Luckiest Guy font), never part of a render.
9. **Finish-on-Final-Only:** the finish pass runs on the Final only.
10. **Medium Rare is never depicted.**

---

## 7. THE BEATS

### Beat 1 — 0.0s–2.5s (2.5s) — EXT. MANGO'S BAR - DUSK
- **Plate:** `mangos-bar-ext-dusk` (OG sunset exterior — canon anchor).
- **Action (verbatim):** "The jukebox is mid-ska. TOASTER ALTON & THE GOLD STARS are on the small stage, horns bright. Outside, the pier lights flicker on."
- **On screen / rigs:** No floor characters. Alton & the Gold Stars are inside/on stage — heard, not featured. Pier lights flicker (plate lighting effect, not a character).
- **Camera:** Wide establishing shot, full exterior in frame.
- **Camera / formation:** `hold` / none
- **Music:** Gold Stars ska leaking outside, horns bright.
- **Voice:** None.
- **Sound design:** Ska muffled through the bar walls; pier-light electrical flicker; dusk ambience (water, distant gulls) under.
- **AUDIT:** ☐ Exterior matches the OG sunset anchor art. ☐ No characters baked into the plate. ☐ Light state is dusk, pier lights coming ON (not full night).

### Beat 2 — 2.5s–5.0s (2.5s) — INT. MANGO'S BAR - CONTINUOUS
- **Plate:** `mangos-bar-int-booth`.
- **Action (verbatim):** "The YNI GUYZ (KEONE, KU, KIMO, KAINOA) occupy the corner booth in matching jackets. A half-empty bottle and a folded paper map sit between them."
- **On screen / rigs:** KEONE, KU, KIMO, KAINOA — four distinct rigs, seated in the corner booth, matching jackets.
- **Camera:** Wide-to-medium interior establish; all four Guyz fully in frame.
- **Camera / formation:** `hold` / `yni-booth`
- **Music:** MANGO'S TENSION enters under; Gold Stars live on stage in the room.
- **Voice:** None.
- **Sound design:** Bar room tone; stage band at room distance; glassware murmur.
- **AUDIT:** ☐ Four DISTINCT bodies (Ku tall/light line face; Kimo shorter/fatter) — not one body recolored. ☐ Map and bottle present on the table from this beat forward. ☐ Map is the same prop that reads upside-down at beat 17.

### Beat 3 — 5.0s–11.0s (6.0s) — INT.
- **Dialogue (verbatim):** KEONE *(low)* — "Half the conch is already in play. We just need the other half before dawn."
- **On screen / rigs:** KEONE speaking; the other three Guyz in booth coverage.
- **Camera:** Medium on Keone over the booth table; map in frame if the framing allows without crowding.
- **Camera / formation:** `push-in` / `yni-booth`
- **Music:** MANGO'S TENSION under, ducked for dialogue.
- **Voice:** KEONE — Muse stand-in voice (Keone's consistent voice). Delivered low — a scheme being shared, not announced.
- **Sound design:** Room tone dips with the "low" delivery; band continues at distance.
- **AUDIT:** ☐ Line verbatim, including "before dawn" (the scene's deadline). ☐ Mouth flap tracks the line; no other character's mouth moves. ☐ Color lock: Keone = BLUE.

### Beat 4 — 11.0s–13.4s (2.4s) — INT.
- **Dialogue (verbatim):** KAINOA *(grinning)* — "And who holds the other half?"
- **On screen / rigs:** KAINOA speaking, grinning; booth coverage.
- **Camera:** Cut or pan to Kainoa, medium.
- **Camera / formation:** `hold` / `yni-booth`
- **Music:** MANGO'S TENSION under.
- **Voice:** KAINOA — Muse stand-in voice (Kainoa's consistent voice).
- **Sound design:** Room tone steady.
- **AUDIT:** ☐ Line verbatim. ☐ Grin reads in the face rig during the line. ☐ Color lock: Kainoa/Kai = YELLOW.

### Beat 5 — 13.4s–15.9s (2.5s) — INT.
- **Action (verbatim):** "The door swings. PAKA steps in, flower over her left eye, lei loose. She clocks the booth and keeps walking to the bar."
- **On screen / rigs:** PAKA — full entrance: door, walk to bar, one look at the booth.
- **Camera:** Frame holds door-to-bar path; Paka fully in frame for the whole walk (Camera Framing Rule — the camera window moves, she is never cropped).
- **Camera / formation:** `pan-right` / none
- **Music:** MANGO'S TENSION — her leitmotif is already running; it owns the entrance.
- **Voice:** None.
- **Sound design:** Door swing; room noise subtly thins as she crosses; her footsteps.
- **AUDIT:** ☐ **Flower over her LEFT eye** — hard canon lock, automatic fail if flipped. ☐ Lei reads as the smooth cream band, loose. ☐ She clocks the booth (eyeline to the Guyz) and keeps walking — no stop, no double-take.

### Beat 6 — 15.9s–21.5s (5.6s) — INT.
- **Dialogue (verbatim):** PAKA *(to the bartender, loud enough)* — "Ron Rico's sister needs a quiet corner. The loud ones can keep the booth."
- **On screen / rigs:** PAKA at the bar, speaking to the bartender (off-screen/out-of-frame recipient); the booth hears it.
- **Camera:** Medium on Paka at the bar; booth may sit in background depth.
- **Camera / formation:** `hold` / none
- **Music:** MANGO'S TENSION under, ducked.
- **Voice:** PAKA — Muse stand-in voice (Paka's consistent voice). "Loud enough" — pitched to carry to the booth, not a shout.
- **Sound design:** Delivery carries over room tone; a beat of room reaction after "the loud ones."
- **AUDIT:** ☐ Line verbatim. ☐ The line is a plant, not exposition: she names Ron Rico's sister without explaining her (canon: the sister is not introduced in this scene and must not be shown). ☐ No bartender rig exists — he stays out of frame.

### Beat 7 — 21.5s–24.0s (2.5s) — INT.
- **Action (verbatim):** "She turns. The YNI Guyz freeze mid-scheme."
- **On screen / rigs:** PAKA turning; KEONE, KU, KIMO, KAINOA frozen mid-gesture.
- **Camera:** Two-shot relationship — Paka's turn and the booth's freeze must read in one beat (wider framing or a fast pan; nobody cropped).
- **Camera / formation:** `hold` / `paka-vs-yni`
- **Music:** MANGO'S TENSION holds.
- **Voice:** None.
- **Sound design:** Booth scheming murmur cuts off with the freeze; room tone carries.
- **AUDIT:** ☐ The freeze is a genuine freeze of four distinct mid-scheme poses — after the sync draft this beat is still keyframed (breath/idle micro-motion is fine; a swapped-in still is not). ☐ All four Guyz accounted for in frame.

### Beat 8 — 24.0s–26.5s (2.5s) — INT.
- **Action (verbatim):** "ZERO enters from the side door, dust on his jacket, a small wrapped package under one arm. He stops when he sees Paka."
- **On screen / rigs:** ZERO — entrance from the side door, package rigged under one arm; stop on seeing Paka. PAKA in frame or eyeline target.
- **Camera:** Side-door framing; Zero fully in frame; his stop lands inside the beat.
- **Camera / formation:** `pan-left` / none
- **Music:** MANGO'S TENSION under.
- **Voice:** None.
- **Sound design:** Side door; dust-off movement is silent — room tone and band carry; a small cloth/paper shift from the package as he stops.
- **AUDIT:** ☐ Package present from his first frame and stays under the same arm through beat 15. ☐ Dust on the jacket reads (he came from outside/dry side). ☐ The stop is caused by seeing Paka — eyeline must land on her.

### Beat 9 — 26.5s–30.1s (3.6s) — INT.
- **Dialogue (verbatim):** ZERO — "Paka. Didn't expect you on the dry side tonight."
- **On screen / rigs:** ZERO speaking; PAKA receiving.
- **Camera:** Medium two-shot, Zero and Paka.
- **Camera / formation:** `push-in` / none
- **Music:** MANGO'S TENSION under, ducked.
- **Voice:** ZERO — Muse stand-in voice (Zero's consistent voice).
- **Sound design:** Room tone low; the room is listening now.
- **AUDIT:** ☐ Line verbatim. ☐ Zero rig mouth flap tracks; note Zero's known rig limit (no blink parts) — no audit failure is charged for blink in this scene, but the gap is logged in §8.

### Beat 10 — 30.1s–33.3s (3.2s) — INT.
- **Dialogue (verbatim):** PAKA — "Didn't expect you still breathing with that package."
- **On screen / rigs:** PAKA speaking; ZERO holding the package, receiving.
- **Camera:** Medium two-shot, favoring Paka.
- **Camera / formation:** `hold` / none
- **Music:** MANGO'S TENSION under, ducked.
- **Voice:** PAKA — Muse stand-in voice (consistent with beat 6).
- **Sound design:** Room tone low; package cloth micro-shift as her eyes go to it.
- **AUDIT:** ☐ Line verbatim. ☐ Her eyeline drops to the package on "that package" — the package becomes the scene's center from here. ☐ Flower still over LEFT eye in this closer framing.

### Beat 11 — 33.3s–35.8s (2.5s) — INT.
- **Action (verbatim):** "The package shifts. Something inside clinks—hard, hollow, conch-like."
- **On screen / rigs:** The package (prop rig on Zero's arm) — the shift is a small keyframed move, not a still swap.
- **Camera:** Tighten toward the package if framing allows; Zero's arm and the package fully in frame.
- **Camera / formation:** `push-in` / none
- **Music:** MANGO'S TENSION — the clink lands on the underscore, not under band noise.
- **Voice:** None.
- **Sound design:** **The clink is the beat.** Hard, hollow, conch-like — shell on shell. Everything else ducks for it.
- **AUDIT:** ☐ Clink is audible and isolated — hard and hollow, not glass, not metal. ☐ The package is never opened, unwrapped, or shown to contain anything in this scene. ☐ The shift is small — the package stays under Zero's arm.

### Beat 12 — 35.8s–37.4s (1.6s) — INT.
- **Dialogue (verbatim):** KEONE *(standing)* — "Now that is interesting."
- **On screen / rigs:** KEONE rising from the booth as he speaks.
- **Camera:** Booth framing widens or tilts to keep standing Keone fully in frame (camera window adjusts; he is not cropped at the head).
- **Camera / formation:** `hold` / `yni-booth`
- **Music:** MANGO'S TENSION under.
- **Voice:** KEONE — Muse stand-in voice (consistent with beat 3).
- **Sound design:** Booth bench/seat movement under the line.
- **AUDIT:** ☐ Line verbatim. ☐ The stand and the line are one motion — he is standing BY the end of the line. ☐ Keone = BLUE in the wider framing.

### Beat 13 — 37.4s–39.9s (2.5s) — INT.
- **Action (verbatim):** "KU and KIMO rise with him. KAINOA stays seated, watching the exits."
- **On screen / rigs:** KU and KIMO rising; KAINOA seated, eyes on the exits; KEONE standing.
- **Camera:** Booth wide enough for three standing + one seated, all fully in frame.
- **Camera / formation:** `hold` / `yni-booth`
- **Music:** MANGO'S TENSION under.
- **Voice:** None.
- **Sound design:** Two more bodies rising — bench, jackets, tableware micro-noise; the bottle and map do not move.
- **AUDIT:** ☐ **Kainoa does NOT rise** — he stays seated watching the exits (his job in the geometry of the cross). ☐ Ku tall, Kimo shorter/fatter as they rise — scale difference reads. ☐ Map and bottle undisturbed on the table.

### Beat 14 — 39.9s–49.9s (10.0s) — INT. (the sung beat)
- **Dialogue (verbatim):** ALTON (O.S.) *(from the stage, singing over the band)* — "Listen up the answer rise past the beach, double cross always in reach. On hardest Island that is the way. Easy easy nice and easy."
- **On screen / rigs:** ALTON — O.S. only, on the stage, not featured in frame. The floor holds: Paka, Zero, the Guyz mid-standoff; all eyes where they were — the song comments, nobody reacts to it as dialogue.
- **Camera:** Hold the standoff framing; do not cut away to a featured Alton close-up (he is O.S. by the screenplay). A slow push is permitted if it keeps everyone fully in frame.
- **Camera / formation:** `hold` / `stage-os`
- **Music:** Band + vocal over the top; MANGO'S TENSION weaves under. Per Ryan's mix ruling the vocal version fades and the instrumental rides the scene — the fade runs across this beat and completes as the horns punch into beat 15.
- **Voice:** ALTON — SUNG, never spoken. Source: Suno "Alton Line Vocal" takes (see §8 gap on downloads). The lyric is Ryan's verbatim text — no word may be altered, "corrected," or re-ordered.
- **Sound design:** Vocal sits on top of the horns, not buried in them; stage sound swells toward the floor; room tone begins its drop under the standoff; horns bright under the vocal tail.
- **AUDIT:** ☐ The line is sung, never spoken or spoken-word. ☐ Lyric verbatim — including "On hardest Island that is the way" exactly as Ryan wrote it. ☐ Alton stays O.S. — no invented on-camera Alton business, and nobody on the floor lip-syncs or mouths the lyric. ☐ The floor action does not freeze dead while the stage takes the moment (idle/keyframed life continues). ☐ Instruments on stage are rigged/sequenced, not static (Instruments-Are-Rigged) wherever the stage is visible. ☐ Vocal fade follows Ryan's ruling — it does not cut off abruptly.

### Beat 15 — 49.9s–52.4s (2.5s) — INT.
- **Action (verbatim):** "The horns punch. Paka's hand goes to the package. Zero doesn't let go. The YNI Guyz step closer. The bar noise drops just enough."
- **On screen / rigs:** PAKA hand to the package (prop contact); ZERO holding on; KEONE, KU, KIMO stepping closer; KAINOA — screenplay does not move him; he stays where beat 13 left him unless framing shows otherwise.
- **Camera:** The scene's tightest grouping — Paka, Zero, the package, and the closing Guyz all fully in frame. This is the framing the Camera Framing Rule is audited hardest against.
- **Camera / formation:** `hold` / `standoff`
- **Music:** Horn punch (band), then MANGO'S TENSION alone in the dropped room noise.
- **Voice:** None.
- **Sound design:** Horn punch → bar noise drops "just enough" — the room goes quiet around the standoff; the package cloth strains.
- **AUDIT:** ☐ Both hands on the package: Paka's hand ON it, Zero's grip unbroken — the package changes hands NEVER in this scene. ☐ Guyz step closer but do not touch anyone. ☐ The noise drop is a drop, not silence — room tone remains under Mango's Tension.

### Beat 16 — 52.4s–58.4s (6.0s) — INT.
- **Dialogue (verbatim):** PAKA — "Winner never wins big. But tonight somebody's leaving with less than they came in with."
- **On screen / rigs:** PAKA speaking, hand still at the package; ZERO smiling held for beat 17; Guyz close.
- **Camera:** Medium close on Paka within the group framing; nobody cropped.
- **Camera / formation:** `push-in` / `standoff`
- **Music:** MANGO'S TENSION under, ducked — this is her line and her cue.
- **Voice:** PAKA — Muse stand-in voice (consistent with beats 6 & 10). Even, smiling menace — not raised.
- **Sound design:** Room at its quietest; her line carries the room.
- **AUDIT:** ☐ Line verbatim — "Winner never wins big" is the show's thesis in Paka's mouth; no word changes. ☐ Flower over LEFT eye in close framing. ☐ Her hand stays at the package through the line (continuity from beat 15).

### Beat 17 — 58.4s–60.9s (2.5s) — INT.
- **Action (verbatim):** "She smiles. Zero smiles back. The map on the table is upside-down."
- **On screen / rigs:** PAKA smiling; ZERO smiling back; the MAP on the booth table — upside-down.
- **Camera:** The smiles first, then the map must read — framing or a tilt down to the table that keeps the map legible as upside-down.
- **Camera / formation:** `hold` / `standoff`
- **Music:** MANGO'S TENSION tail begins.
- **Voice:** None.
- **Sound design:** Near-quiet room; the scene exhales.
- **AUDIT:** ☐ **The map is upside-down** — the scene's closing tell; it is the same folded map from beat 2, same table. ☐ Both smiles land — neither breaks first. ☐ Nobody picks up, rights, or touches the map.

### Beat 18 — 60.9s–68.9s (8.0s) — RADIO FREE ROOSTER BREAK (VOICE ONLY)
- **Dialogue (verbatim):** MEDIUM RARE (V.O.) — "This is Radio Free Rooster. Clear skies. Conch at dawn. Same time tomorrow—if anybody still has a piece of it."
- **On screen / rigs:** NONE. Voice only — Medium Rare is never depicted; no booth, no mic, no figure on screen. Picture is out (CUT TO: from the bar).
- **Camera:** None (no picture).
- **Camera / formation:** `hold` / none
- **Music:** MANGO'S TENSION tail, vinyl break under the voice.
- **Voice:** MEDIUM RARE — **Ryan's own voice clone + the standardized radio pass.** Lower and slower register per canon — not a DJ shout.
- **Sound design:** Vinyl break texture; the clone runs the broadcast chain (radio pass standard) — no re-record in a "radio voice."
- **AUDIT:** ☐ Line verbatim. ☐ Voice is Ryan's clone with the radio pass — NOT a stand-in voice (Medium Rare is the one role stand-ins never cover). ☐ No image of Medium Rare, his booth, or a presenter appears. ☐ "Conch at dawn" lands as the forward pointer — end of scene, no extra tag, sting, or credits business added.

---

## 8. AUDIT SUMMARY — OPEN QUESTIONS AND KNOWN GAPS

**Continuity locks an auditor checks first (any failure = scene fails):**
- Paka's flower over her LEFT eye in every beat she appears (5, 6, 10, 15, 16, 17).
- The package: enters under Zero's arm at beat 8, never leaves it, never opens, clinks once (beat 11), two hands on it at beat 15, still Zero's at the close.
- The map: on the booth table from beat 2, untouched, upside-down at beat 17.
- YNI Guyz color/body locks: Keone blue, Kimo red (shorter, fatter), Ku green (tall, light line face), Kainoa yellow — four distinct bodies.
- Kainoa stays seated at beat 13; the other three rise.
- All dialogue and the sung lyric verbatim from `screenplay.fountain`.

**Known gaps (open, not silently resolved):**
1. **Interior plate choice.** No dedicated dusk interior plate exists for Mango's Bar; on file are afternoon and night interiors. Which one carries a CONTINUOUS-from-dusk scene — or whether a dusk interior plate gets made — is Ryan's call.
2. **Zero's rig cannot blink** (no eye parts — capability audit 2026-12-30). He performs dialogue and action in beats 8–17 with that limit until the rig is completed. Logged, not hidden.
3. **Alton has no rig package and his card is a CANDIDATE (v3), not Ryan-approved.** The scene protects this — he is O.S. and sung — but any future on-camera Alton work waits on his approved card and a rig.
4. **Alton's sung takes are not on disk.** The two Suno "Alton Line Vocal" takes exist on Suno (created 2026-12-31) but Suno's Pro download quota is exhausted until **2027-01-25**; the vocal cannot be mixed locally until then. Picture work is not blocked (voices never block), but the final mix is.
5. **Bartender has no rig and no design on file.** The scene as written keeps him out of frame; any reframing that puts him in shot needs a design decision first.
6. **RESOLVED (2026-12-31) — the old beats 14–16 split.** The generator originally split Alton's sung moment three ways (direction / parenthetical / lyric). Ryan's hand-corrected sheet merges it into a single sung beat — beat 14, 10.0 s, timed as a song — and the generator has been revised to reproduce that corrected sheet exactly (18 beats, 68.9 s). Remaining caveat: spoken dialogue timings are still word-count estimates, not measured reads, until the sync draft locks them.
7. **Gold Stars members** have no individual rigs; they are background stage performance. If any framing features them, that is new rig work, not a given.
8. **Ron Rico's sister** is named in dialogue only. She has no design, no rig, and no presence in this scene by the screenplay's own construction — an auditor fails any frame that invents her.

**Audit verdict line (to be completed by the auditor):**
☐ PASS — all 18 beats verified against the screenplay and the locks above. / ☐ FAIL — beats failing, with the one-line reason per beat, returned for fix before the scene proceeds through the animation process.
