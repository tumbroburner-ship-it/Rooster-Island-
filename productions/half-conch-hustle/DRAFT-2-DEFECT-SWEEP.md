# Half-Conch Hustle — DRAFT 2 Defect Sweep (repair register)

**Film:** `DRAFT-2-SYNC.mp4` — 1280×720, 24 fps, 68.900 s, sha256 `87486803…adf0b`
**Verdict that prompted this sweep:** Ryan, 2026-12-31 20:06 HST — "This thing is broken all over the place,"
with his priority-one specifics: **"Missing characters, blank screens."**
**Method:** frames extracted at full 1280×720 — 3 frames per beat (early / mid / late) for all
18 beats, plus a 2 fps full-film pass (138 frames), plus `blackdetect` and `freezedetect`
scans of the shipped file. Every sampled frame was viewed. Payload evidence from
`draft2-payload/` (shot JSONs, `camera.json`, `assemble.py`, `run_all.sh`) and the beat sheet
of record (`beats/half-conch-beats.json`, Ryan's 18 beats / 68.9 s).
**Beats affected: 18 of 18.** Every beat carries at least one defect in this register.
**Total numbered defects: 38** (A: 9 · B: 4 · C: 5 · D: 6 · E: 5 · F: 4 · G: 3 · H: 2 — audio gap
counted inside A8/B3 where it lands).

Severity: **CRITICAL** = breaks the scene's meaning or the Master's standing rules ·
**MAJOR** = plainly visible breakage a viewer catches · **MINOR** = visible on inspection.

---

## CLASS A — MISSING CHARACTERS (Ryan priority 1)

The headline mechanism: the film is built as alternating solo/group shots in an otherwise
empty bar. Whoever is not in a beat's shot JSON **ceases to exist** for that beat — there is
no background presence, no over-shoulder, no booth silhouette. Cast members vanish and
reappear between cuts with no entrances or exits, and in the two group beats after beat 2,
characters who ARE in the JSON are occluded into fragments.

### A1 — Beat 1 (0.0–2.5 s): the band the text describes is not there — CRITICAL
Beat text: "The jukebox is mid-ska. TOASTER ALTON & THE GOLD STARS are on the small stage,
horns bright." The frame is an **empty exterior** — a building on a pier at dusk. No Alton,
no Gold Stars, no stage, no people at all, for the full 2.5 s. The beat sheet's rig list is
`[]`, so the JSON and the film agree — the absence was authored, not lost in render: the
exterior plate hold cannot show the interior stage the text describes.
*Cause: staging data (plate hold for a beat whose text is a performance). Fix requires a
beat-1 staging decision: interior stage plate with the band, or an exterior text/beat change
— Ryan's call, not a renderer fix.*

### A2 — Beat 14 (39.9–49.9 s): Alton, the beat's only rig, is absent for his own song — CRITICAL
The beat sheet rigs **[ALTON]** and nobody else; the text is Alton's sung lyric, 10.0 s.
The film shows the four Guyz standing in a line, frozen (see C2), for the entire 10 seconds.
Alton is not visible (the `stage-os` formation marks him `visible: false` — off-screen by
design), **and his vocal is absent** (Suno quota; known gap), so the beat's subject is
missing in both channels: a song with no singer, no voice, and no performance — just four
motionless mongooses. *Cause: formation design (visible:false) compounding the known vocal
gap. Fix requires the vocal track and/or a visible stage performance; a held still of the
audience is not a substitute.*

### A3 — Beat 18 (60.9–68.9 s): Medium Rare's closing break has no Medium Rare — CRITICAL
Beat sheet rigs `[]` (voice-only by canon — he is never depicted, correctly). But the voice
track does not exist in this cut: the 8.0 s closing line plays over a **dimmed, empty
interior plate** with only the music fading. The scene's sign-off beat is an empty room.
*Cause: missing voice asset (clone line never rendered), logged in the run log as a gap but
shipped as the film's final 8 seconds. Fix requires the Medium Rare line recorded and mixed,
or the beat trimmed until it exists.*

### A4 — Beats 5, 6, 10 (13.4–21.5 s, 30.1–33.3 s): the YNI Guyz vanish — MAJOR
Beats 2–4 establish the Guyz in the booth. At beat 5 Paka enters and "clocks the booth" —
but the booth is empty: beats 5 and 6 show Paka alone in the bar (shot JSONs contain Paka
only), and beat 10 (Paka's reply to Zero) is again Paka alone. The four characters the scene
is about are absent for 8.1 s of Paka's entrance and dialogue, then reappear at beat 7 with
no transition. *Cause: shot authoring (solo JSONs for dialogue beats). Fix requires the
booth group present (even still, even backgrounded) in Paka's beats, or explicit
shot/reverse-shot grammar that acknowledges them.*

### A5 — Beats 8, 9, 11 (24.0–35.8 s): Paka vanishes for Zero's entrance and the package beat — MAJOR
Beat 8's text: Zero "stops when he sees Paka." Paka is not in the frame — Zero stops and
stares at empty space, and stays alone through his dialogue (beat 9) and the package-clink
insert (beat 11). The person the whole exchange is aimed at is missing for 11.8 s.
*Cause: shot authoring (Zero-only JSONs). Fix requires Paka in frame or a reverse angle.*

### A6 — Beats 12–14 (35.8–49.9 s): Zero and Paka vanish while the Guyz react to their package — MAJOR
The Guyz rise and react to the conch clink (beats 12–13) and hold through Alton's song
(beat 14) — 14.1 s in which the two principals and the package, the scene's entire object,
are nowhere on screen. *Cause: shot authoring (Guyz-only JSONs). Fix requires the standoff
parties in frame or intercutting that keeps them present.*

### A7 — Beat 15 (49.9–52.4 s): Ku and Kainoa are in the JSON and effectively missing on screen — CRITICAL
All six characters are in `beat15.json`, but the staging stacks them into one clump
(x ≈ 250–1110, with the four Guyz compressed into x ≈ 700–1110 at the bar). Viewed at full
resolution (t = 51.1 s): **Ku** is a head and a sliver of green shirt between Keone and Kimo
— no body, no limbs. **Kainoa** is half a face and a yellow shirt edge behind Kimo — one eye
visible. A viewer counting the cast finds four characters, not six. *Cause: staging data —
beat-15 offsets put Ku (x 699) and Kainoa (x 868) behind Keone (x 585) / Kimo (x 801) at
nearly identical scales (0.51–0.53) with list-order draw putting them at the back. Fix
requires respacing the standoff so every named character reads as a full figure.*

### A8 — Beat 16 (52.4–58.4 s): Zero is half a character for Paka's 6-second line — MAJOR
Zero's offset (x 417) sits ~165 px from Paka's (x 253) while each figure is ~290 px wide:
Zero renders mostly **behind** Paka — crest, half a face, red shirt edge, one wing, legs.
For the whole push-in he reads as a second head growing out of Paka's shoulder, and the
package hangs between their legs with neither hand on it. *Cause: staging data (offsets vs
body widths — the same arithmetic the booth guard was built to catch, not applied to the
standoff beats). Fix requires standoff spacing ≥ body width or a deliberate over-shoulder
framing.*

### A9 — Beat 11 (33.3–35.8 s): beat sheet says nobody; film shows Zero — the inverse mismatch — MINOR
Ryan's sheet rigs beat 11 `[]` (a sound/insert beat: "The package shifts. Something inside
clinks"). `beat11.json` contains Zero with the package, and the film is a 2.5 s push-in on
static Zero. Not a loss, but the sheet, the JSON, and the film disagree about what this beat
is — and what the film chose (a frozen mannequin zoom) performs neither the shift nor the
clink: the package does not move. *Cause: authoring drift from the sheet of record. Fix
requires the beat to be decided (insert on the package with a visible shift, per the text)
and the three records reconciled.*

---

## CLASS B — BLANK SCREENS (Ryan priority 1)

Objective scan first: `blackdetect` (pix_th 0.10) over the shipped file finds **no**
unintended black or blank segment anywhere in the 68.9 s. The only black detections are
the two authored fades — **60.88–61.13 s** (0.25 s dip between beat 17's fade-out and beat
18's fade-in) and **68.42–68.83 s** (the end fade tail). There are no white/empty frames.
What the film DOES contain is 10.5 s of **characterless screen** — picture present, nobody
in it — which is what reads as "blank" in the room:

### B1 — Beat 1 (0.0–2.5 s): empty exterior hold — MAJOR
2.5 s of an unoccupied building on a pier (see A1). No plate defect — the plate is clean and
edge-to-edge — but the film opens on nobody, doing nothing, while the text describes a band
playing. *Cause: plate-hold authoring for a performance beat.*

### B2 — Beat 18 (60.9–68.9 s): 8.0 s empty dim interior — CRITICAL
The longest single shot in the film is an empty room getting darker (see A3). The plate is
the dimmed flipped composite; by t = 68.7 s the frame is effectively black (authored fade).
8.0 s is 11.6 % of the film. Combined with B1, **10.5 s of 68.9 s (15 %) has no character on
screen.** *Cause: plate-hold authoring + missing voice asset.*

### B3 — The fade dip at 60.88–61.13 s is the film's only true black — MINOR
0.25 s of near-black between beats 17 and 18 (beat 17 fade-out 0.5 s + beat 18 fade-in
0.5 s overlapping the cut). Authored, but stacked on top of B2 it makes the ending feel like
the picture gives up before the music does. *Cause: assembly fade recipe (`assemble.py`
applies both fades at the same boundary). Fix: crossfade through the plate, not through
black, or drop one fade.*

### B4 — No other blank frames — verified negative
For the record: no beat renders black, white, or empty-plate-only by accident; no segment
is missing from the concat (all 18 beats present, durations match `beats-min.json` exactly,
total 68.900 s). The Draft-1 failure mode — a segment assembled from a stale render — was
checked where local evidence allows: the shipped beat-2, beat-7, and beat-15 frames match
the payload JSONs' staging (offsets, scales, draw order) to the eye. The pod's per-beat
engine renders stayed on the pod, so a frame-for-frame JSON↔segment diff for all 16 engine
beats is **UNVERIFIED** — but no sampled frame contradicts its JSON.

---

## CLASS C — HELD STILLS / NO PERFORMANCE (Master: NO STILLS PAST SYNC DRAFT)

`freezedetect` (d ≥ 2 s) on the shipped file: frozen picture at **2.5–5.0** (beat 2),
**11.0–13.4** (beat 4), **15.9–21.5** (beat 6, 5.58 s), **21.5–24.0** (beat 7),
**30.1–33.3** (beat 10), **37.4–49.9** (beats 13+14 — **one continuous 12.5 s freeze**),
**58.4–60.4** (beat 17), **61.4–67.9** (beat 18 plate). The push-in beats (3, 9, 11, 16)
escape freezedetect only because the zoompan window moves over a still image.

### C1 — 14 of 16 engine beats hold exactly ONE pose for their whole duration — CRITICAL
Every shot JSON in the payload was checked: beats 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 16,
17 contain **a single distinct pose** (start key = end key). Only beats 5 and 8 move (a
whole-body `__dx` slide) and beat 15 (one arm reach at t = 0.8 s). Dialogue is delivered by
statues: Keone's 6.0 s line (beat 3), Paka's 5.6 s line (beat 6), Paka's 6.0 s line (beat 16)
— no gesture, no head move, no mouth flap (adapter manifests carry no mouth variants; known
gap, still a defect against the beat sheet). This is the Master's MAIN RULE failed wholesale:
past the sync draft, a held still fails QC. *Cause: authoring — poses were never keyframed
beyond the rest/seated pose per beat. Fix requires per-beat keyframe sequences (the rule's
minimum: slight adjustments count — breath, head turns, arm moves), not new art.*

### C2 — Beats 13–14 are one 12.5-second freeze — CRITICAL
Beat 13's staging (Guyz risen, Kainoa seated) holds unchanged through the beat 13→14 cut —
the "cut" changes nothing on screen — and through all 10 s of Alton's song. 12.5 continuous
seconds of a single still is the longest freeze in the film and it covers the musical number.
*Cause: beat14.json duplicates beat13.json's poses verbatim. Fix requires performance
keyframes for the song beat (sway, reactions, the Guyz as an audience that moves) — the
Love Note timing doctrine (movement = singing performance) applies by analogy.*

### C3 — Beat 7's "freeze" is indistinguishable from every other beat — MAJOR
Beat 7 is the scripted freeze (Guyz freeze mid-scheme at Paka's turn; `freeze` block in the
sheet). Because every surrounding beat is equally frozen (C1), the one deliberate freeze
has no contrast and does not read. Paka's own turn isn't performed either — her beat-7 pose
(torso 6°) is held from a standing rest. *Cause: C1. Fix: motion everywhere else makes the
freeze land; Paka needs the turn keyframed.*

### C4 — Entrances are glides: beats 5 and 8 slide whole bodies at constant height — MAJOR
Paka (beat 5, `__dx` −1057 → 0, linear) and Zero (beat 8, `__dx` +945 → 0) slide sideways
with legs locked, feet skimming a straight line at their ground height — across the bar
front and **across the tops of the bar stools** (see D1). No walk cycle, no bob, no step.
Neither entrance uses a door: at beat 5's first frame (13.5 s) Paka is already fully inside
the room standing on the booth furniture; at beat 8's first frame (24.0 s) Zero is already
fully in frame standing on two stools. The "entrance" is a pop-in followed by a glide.
*Cause: authoring (single __dx channel, no leg keys — the rigs' arm/leg geometry limits are
noted in the run log, but a slide was chosen over any stepped alternative). Fix requires
walk/step keyframes or a door-masked entrance.*

### C5 — Beat 3's push-in is camera motion over a still, centred on the wrong man — MINOR
The guard moved beat 3's push-in centre to (631, 391) — the group centre — although the
beat is Keone's line and Keone stands at the far left (x ≈ 84–367). The speaker stays at
the frame edge for his own 6-second close-up while the camera zooms toward the middle of
the group. *Cause: camera guard optimised for "everyone in frame" over "the speaker is the
subject." Fix: push-in centred on the speaker, per the Master's camera doctrine.*

---

## CLASS D — GROUNDING, SEATING, SHADOWS

### D1 — Paka stands ON the bar stools in beats 6 and 10; Zero lands on them in beat 8 — CRITICAL
Viewed full-res: beat 6 (t = 18.7 s) — Paka's right foot rests flat **on top of a bar
stool's seat**, her left foot dangles in the air beside the next stool, toes pointed,
touching nothing. Beat 10 (t = 31.7 s) repeats it exactly (same staging). Beat 8's first
frame (t = 24.0 s) — Zero stands with **both talons on stool seats**, and his whole slide
(beat 8) and Paka's (beat 5) travel at a constant sole height that intersects the stool
row. *Cause: staging data — Paka's `ground_y` 595 and Zero's 545 were set as single
frame-wide floor lines, but at their x-positions the plate's foreground furniture at that
depth is the stool row (seats ≈ y 560–610). A floor line that is correct in open floor is
a stool-top line where the stools stand. The camera guard checks frame bounds, not floor
contact, so nothing caught it. Fix requires per-position ground lines traced over the
plate's actual floor, or moving the characters' x-positions off the stool row.*

### D2 — The booth group is not in the booth (beats 2, 3, 4) — CRITICAL
The plate's corner booth (purple benches, far left) is **empty in every booth beat**. The
four Guyz are arrayed across the bar front instead: Keone floats at the booth's table
(his hips at table height, legs dangling, feet above the floor — t = 3.8 s), Ku is cut in
half by the foreground table (torso above it, legs hidden, **his feet visible poking out
below the table's bottom edge**, disconnected from his body by the table slab), Kimo sits
on a bar stool in front of the bar, and Kainoa sits on the next stool with his feet folded
onto the adjacent stool's seat. Nobody's hip meets the booth bench the formation names.
*Cause: staging data + the foreground-table device — the respacing (run log fix 4) spread
the Guyz across the full frame width to avoid overlap, which moved them out of the booth
entirely; the fg table (a booth-table cutout from the plate, centred on the group at
(545, 488)) then reads as a floating slab across the bar floor, hiding legs it was meant
to sit in front of. The __dy seat math (hips → 509) was computed against the seat line, but
the bodies were placed where there is no seat. Fix requires staging the group inside the
plate's actual booth geometry (accepting tighter spacing / depth staggering), not across
the bar.*

### D3 — Shadows: absent where feet leave the floor, invisible where they don't — MAJOR
The patched engine draws per-character shadows, but in the shipped frames no contact
shadow is visible under: Paka's dangling/stool-top feet (beats 5, 6, 10), the booth group
(beats 2–4 — the floor under all four is clean plate), or Zero (beats 8, 9, 11). A shadow
**is** visible in beat 15 (dark blobs under Paka's and Zero's feet) — which proves the
system works there and is imperceptible elsewhere on the dark floorboards. For the beats
where characters hover or stand on furniture, a floor shadow at the floor line would at
least have flagged the error; none reads. The run log's "subtle, correctly placed" verdict
does not survive a full-res look at beats 2 and 6. *Cause: shadow opacity/tint vs the dark
plate (Multiply at 0.45–0.5 over near-brown floor ≈ invisible) + shadow y set to the same
wrong ground lines as D1. Fix requires contrast-checked shadows (the magenta-gate style
proof: view over the actual plate) and shadows anchored to true floor contact.*

### D4 — Kainoa's feet fold onto furniture (beats 2, 3, 4, 12) — MAJOR
In the seated beats Kainoa's shins fold so his feet rest **on the seat of the stool beside
him** at hip height (t = 3.8 s, far right). The shared seated pose (thigh 72 / shin −68 /
foot 6) was authored for a bench; on a stool it puts the feet in the air at seat level with
nothing under them. *Cause: one seated pose reused across seating types. Fix: per-seat pose
or feet-to-floor staging.*

### D5 — Ku's tail is on the floor, detached (beats 2, 7) — MAJOR
Beat 2 (t = 3.8 s): a tan tail-shaped piece lies on the floorboards at (≈270, 625), left of
the table, visually severed from Ku (whose body is behind the table at x ≈ 380–640). Beat 7
(t = 22.8 s) repeats it (tail sweeping the floor at x ≈ 400–470 while Ku stands in the
clump). The run log noted "Ku's tail tip hangs below the table's left edge" as a minor
trait; at full res it reads as a piece of a character left on the floor. *Cause: rig tail
part + seated pose geometry (tail swings under the table and emerges on the floor plane).
Fix: tail pose per beat, or tail z/placement so it stays with the body.*

### D6 — Kainoa's tail tip sits on an empty stool (beats 2, 3, 4, 7, 12–15) — MINOR
A green leaf-shaped tail tip rests on the seat of the empty stool to Kainoa's right in
every booth/standoff beat, separated from his body by a visible gap — it reads as a green
object left on the stool (it was mistaken for a leaf in early frame reviews). *Cause: tail
part length/pose vs stool spacing. Fix with D5's tail pass.*

---

## CLASS E — PROPS AND THE FOREGROUND TABLE

### E1 — The map floats (beats 2, 3, 4, 7, 12, 13, 14) — MAJOR
In every booth beat the folded map/book lies tilted ≈ 25–30° in mid-air over the corner of
the foreground table, its left half overhanging the table edge and touching nothing. It
never lies flat on the surface it is supposedly resting on, and it is identical — same
angle, same hover — in all seven beats. *Cause: prop baked into the fg table composite at
a fixed tilt (build_assets), never seated on the table plane. Fix: draw the map in the
table's perspective plane with a contact shadow, or place it as a shot-level prop with
its own seating.*

### E2 — The bottle grows out of the table edge (beats 2, 3, 4, 7, 12, 13, 14) — MAJOR
The bottle stands with its base hidden behind the foreground table's top edge, directly in
front of Ku's (later Kainoa's) chest — it reads as emerging from the table's edge / the
character's torso rather than standing on a surface. In beats 13–14 it has moved to
Kainoa's chest at the second table, same problem. *Cause: same baked-composite seating as
E1 (run log claimed "contact shadows" for both props; none is visible in the frames).
Fix with E1.*

### E3 — The package is a bare conch, and nobody holds it (beats 8, 9, 11, 15, 16, 17) — MAJOR
The "small wrapped package" renders as an **unwrapped conch shell** clutched at Zero's side
(prop art depicts the shell, not a parcel — flagged in Draft 1, carried into Draft 2
unchanged). In beat 15, the one beat where hands matter ("Paka's hand goes to the package.
Zero doesn't let go"), Paka's hand is on her hip and the shell hangs between the two
characters' legs with **no hand from either of them on it** — the run log's IK claim (hand
pivot lands inside the package rect) does not produce visible contact: her arm is bent at
her side and the shell is ~a body-width from her hand. Beat 16 holds that same reach pose
frozen for 6 s after the moment has passed. *Cause: prop art (shell vs wrapped parcel) +
pose/contact authoring. Fix requires the wrapped-package art and a reach pose whose hand
visibly closes on it, released in beat 16.*

### E4 — Beat 17's text says "the map on the table"; there is no map and no table — MINOR
Beat 17's beat text ends on the upside-down map. The frame shows Paka and Zero standing in
open floor; the map (and the booth table it sat on) is absent — the one prop the beat is
about is missing (the flipped plate's baked map patch is not readable at their position).
*Cause: beat-17 staging places the pair away from the table; the plate patch can't carry
the beat. Fix: stage the pair at the table or give the map as a prop in this beat.*

### E5 — Paka's betting book reads as grey tabs poking out of her body (beats 5–7, 10, 15–17) — MINOR
The book tucked under Paka's wing renders as two small grey rectangles protruding from
**both** sides of her torso at waist height. The magenta gate established the patch is
genuine art on the torso part; at render scale it reads as grey artifacts embedded in her
sides, not as a book under a wing. *Cause: part-level art reading at 0.53 scale. Fix is a
staging/pose matter (wing position) or Ryan's art call — flagged, not to be pixel-patched
(paper-doll rule).*

---

## CLASS F — CROWDING AND DRAW ORDER

### F1 — Beat 7: the Guyz teleport into a clump and merge (21.5–24.0 s) — MAJOR
From beat 4's spread line, the four Guyz jump to a tight stack at frame right (x ≈ 525–
1110 in the JSON, drawn into ≈ 40 % of the frame): Keone's legs are cut by the fg table,
Ku is torso-only between Keone and Kimo, Kainoa is half-hidden behind Kimo, heads and hat
brims overlap in a row. The formation is named `paka-vs-yni` (a confrontation line); the
frame reads as four bodies sharing two silhouettes. *Cause: beat-7 offsets compress the
group to make room for Paka at left, without the depth stagger the booth beats used.
Fix: restage with depth (front/back rows at different scales) or a wider frame.*

### F2 — Beat 15: six characters, one silhouette stack — CRITICAL
See A7. Additionally the Guyz in beat 15 stand **on the bar stools** (Keone's and Kimo's
feet rest on stool seats at the back line, t = 51.1 s) — the standoff's "step closer" was
staged onto the furniture row — and Paka/Zero overlap each other at left (A8's geometry,
worse: Paka's beak crosses Zero's face). The scene's climax is its least readable frame.
*Cause: beat-15 staging (offsets + the stool-row ground line, D1's error at the back
line y 565). Fix requires a full restage of the beat on open floor.*

### F3 — Every group beat re-stages from scratch; nobody keeps a place — MAJOR
Beats 2 → 7 → 12 → 13 → 15 place the same four Guyz in five unrelated configurations
(spread line / right clump / booth line with Keone standing / standing line / stool clump),
with the fg table teleporting with them (centres (545,488) → (770,488) → (620,488) →
(945,488)). Within one continuous scene in one room, screen geography resets at every cut.
*Cause: per-beat authoring against formations, with no continuity pass across beats.
Fix: one staging map for the room, beats blocked against it.*

### F4 — Draw order in the clumps puts faces behind hats and beaks — MINOR
Beat 7: Ku's snout passes behind Keone's hat brim; beat 15: Paka's beak overlaps Zero's
face, Ku's head is sandwiched between Keone's and Kimo's hats. List order is farthest →
nearest as authored, but at these spacings the order produces interlaced heads rather than
depth. *Cause: F1/F2 spacing. Fix follows the restage.*

---

## CLASS G — SCALE, CAMERA, CONTINUITY

### G1 — Characters are giants in the room — MAJOR
Paka and Zero stand ≈ 510–540 px tall in a 720 px frame; their heads reach the hanging
lamps and the bar counter meets them at mid-thigh; a bar stool reaches Paka's ankle. The
Guyz standing (beats 13–14) are ≈ 480 px. The plate was drawn for figures roughly
two-thirds this size (its booth bench, stool heights, and bar all sit low against the
rigs). Every grounding error in Class D is amplified by this mismatch: at this scale
there is no floor position in the plate where these figures' feet and the furniture agree.
*Cause: rig scale (0.50–0.55) chosen against frame width, not against the plate's furniture
geometry. Fix requires scale set from the plate (booth scaling rule: from where the
seat/table meets the floor), which will also change the booth fit (D2).*

### G2 — Beat 16 → 17 transition: the pair shrinks and the room changes — MAJOR
Beat 16 ends pushed-in (scale 0.84 window) on Paka/Zero large at centre-left. Beat 17 cuts
to the wide flipped plate with the pair suddenly ~15 % smaller at frame left, on a
differently-composited background (`bg_int_flip.jpg`). The run log documents the flip
plate's rebuild (map patch corrected), but the cut still reads as a jump to a different
room angle with no camera motivation, and beat 17's pair then holds frozen (58.4–60.4 s)
into the fade. *Cause: per-beat plate variant + no window continuity at the boundary.
Fix: one plate for the standoff beats, or a motivated reframing.*

### G3 — Push-ins upscale a still and soften it (beats 3, 9, 11, 16) — MINOR
Zoompan ends at 1.14–1.36× on a 1280×720 render of parts that were already at their
resolution limit; beat 11's 1.36× on Zero is visibly softer than the wide beats. Known
cost of the window recipe; logged here because beat 11 (the package insert) is the beat
that most needed the detail. *Cause: assembly zoompan on rendered segments rather than
rendering the window at engine level. Fix: render push-in beats at the window, not over
the full frame.*

---

## CLASS H — ARTIFACTS IN THE FRAMES

### H1 — White pocket at Keone's arm bay (beats 2, 3, 4) — MINOR
A small white trapezoid shows between Keone's right arm and torso (t = 3.8 s, ≈ (100, 395))
— the enclosed-white-pocket family the magenta gate was built to close, present in the
booth beats. The gate report cleared the full-res parts; this pocket appears at the
arm-over-torso overlap in the seated pose, i.e., it is pose-dependent, not part-resident.
*Cause: UNVERIFIED at part level — likely the torso completion / arm gap in the seated
pose. Fix: pose-level check on the magenta proof for the seated pose specifically.*

### H2 — Board grain / speckle in flat fills — MINOR (known, accepted elsewhere)
Paper grain from the boards is visible in the large flat areas (Paka's black body shows it
least; the Guyz' shirts show it most, e.g., Kainoa's yellow). Already quantified in the
magenta-gate report and left by the paper-doll rule. Listed for completeness; not a
Draft-2 regression.

---

## What the run log claimed vs what the frames show (gate failures, for the repair)

| Run-log claim | Frame evidence |
|---|---|
| "Hips meet the seat line; no hover is being hidden" (beat 2) | The booth is empty; Keone dangles at the table, Ku is bisected by it, Kimo/Kainoa sit on bar stools (D2) |
| "Shadows under the soles at the floor contact point only… correctly placed" | No shadow visible under any foot in beats 2, 5, 6, 8, 9, 10 (D3); feet are on stools in 6, 8, 10 (D1) |
| "Book and bottle seated on the table surface with contact shadows" | Map floats tilted off the table edge; bottle's base is hidden behind the table edge; no contact shadow visible (E1, E2) |
| "Paka's hand lands inside the package rect — a valid grip" (beat 15) | Her hand is on her hip; the shell hangs between the pair's legs, untouched (E3) |
| "Camera guard PASS on all 16 beats" | Guard checks frame bounds only; it passed beats where characters stand on furniture (D1) and a push-in centred away from the speaker (C5) |
| "Draw-order eyeball pass — depth reads correctly" (beats 2, 14, 15) | Beat 15: Ku = a head, Kainoa = half a face, Zero half-hidden behind Paka (A7, A8, F2) |
| "Beat 17 frame: room matches every other interior beat" | Beat 17 cuts to a different plate composite at a different scale (G2) |

The pattern: the gates measured the **data** (checksums, JSON bounds, numeric hip lines)
and passed it; none of the gates **looked at the assembled frames** against the plate's
furniture, the beat text, or the cast list. Every Class A and D defect is visible in a
single full-res frame.

## Repair shape (what a fix has to change — for Ryan's ruling, nothing here was re-rendered)

1. **Staging before rendering:** one room staging map (booth geometry, stool row, floor
   lines per x-position, standoff area on open floor) that all 18 beats block against;
   cast-presence rule — a character established in a location stays in frame (or in an
   acknowledged reverse angle) until they exit on screen.
2. **Performance pass:** per-beat keyframes (minimum: no beat holds one pose; dialogue
   beats get gesture/head/mouth work) — the sync-draft exemption is over.
3. **Grounding proof per beat:** one full-res frame per beat viewed against the plate,
   checking feet-vs-furniture and shadow visibility, before assembly — a gate that looks,
   not a gate that measures.
4. **Assets owed:** Alton vocal (Suno, after 2027-01-25), Medium Rare beat-18 line,
   wrapped-package art (vs the bare conch), mouth variants for flap.
5. **Decisions for Ryan:** beat 1 (band visible vs exterior text), beat 11 (insert vs
   Zero shot — sheet vs film), character scale vs the plate (G1 drives D1/D2/F2).
