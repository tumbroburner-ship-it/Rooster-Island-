# ANIMATION MASTER — Rooster Island

The animation craft book of record for the animator program. Production pipeline, locks and episode grammar live in `../PRODUCTION-METHOD.md`; this file holds the *craft rules* — how motion itself is built so it reads. Rules here are checkable: a layout, a keyframe script, or a QC pass can pass/fail a shot against them.

---

## MAIN RULE — NO STILLS PAST THE SYNC DRAFT (Ryan, 2026-12-30)

**No stills are to be used past the first beat and sync draft. After that, all stills are to be keyframe sequenced — even if just slight adjustments to object.**

Stills are scaffolding for the first beat and the sync draft only. Past that stage, every shot is a keyframe sequence: if a shot's content would ride a held still, it is rebuilt as keyframes over its plate, and the motion may be as small as a slight adjustment to an object in frame — small is fine, held is not. QC: past the sync-draft stage, any block rendering as a held still fails, whatever its reason was at draft stage. This rule is a main rule: it outranks pipeline convenience, stockpile labels, and renderer fallback paths.

---

## FIGHT SCENES & CAR CHASES — craft rules

*Added 2026-12-28 on Ryan's order ("Read about proper fight scenes and car chases like in Aristocats and store them in our animation master file"). Distilled from the sources listed at the end. Frame counts assume 24 fps.*

### The one law under both: the audience must always know who is where, and feel every hit land.

---

### PART A — FIGHT SCENES

**A hit is four phases, in order, and you may only cut from the front.**
Anticipation → strike → impact hold → recovery. If a shot is too short to hold all four, drop anticipation first — never drop the impact hold. A hit with no wind-up is a pose swap; a hit with no hold is a wave through air.

**F1 — Wind-up scales with weight (anticipation).**
The preparation moves *opposite* the strike, and the bigger the blow, the bigger and longer the wind-up. Working numbers at 24 fps: jab wind-up 2–3f; heavy punch 6–8f; kick 4–6f (and a kick is chamber → snap → retract: knee up, foot out in 1–2f, knee back before the foot lands). In our pipeline the anchor still for a strike clip must already contain either the wind-up pose or the contact pose — never a neutral mid-pose (PRODUCTION-METHOD already locks this: action stills drawn super-detailed, contact surfaces aligned).

**F2 — The strike is 1–2 frames, animated on ones.**
Everything else in the fight can ride on twos; strikes and falls go on ones. *Even timing is the #1 fight killer*: if every move takes the same number of frames, nothing feels fast and nothing feels heavy. Vary the counts on purpose.

**F3 — One smear frame connects the strike — and only the strike.**
On the fastest move, a single in-between drawn stretched along the fist/foot/weapon's arc, connecting the position before to the position after. Never smear the wind-up or the recovery. In Flow/Grok clips we can't draw the smear ourselves, so the QC version of this rule: if a strike reads as a teleport (limb here, then there, no path), the clip fails — re-brief with a slower wind-up so the engine's own blur has a path to draw.

**F4 — Impact is a HOLD, and the target is already displaced.**
Freeze on contact: light hit ≈ 2f, solid hit 3–4f, heavy/finisher up to ~6f (100–150 ms of held pose). The contact frame shows the weapon/limb *on or past* the target's surface and the target already moved by the blow — fist touching an unmoved chin reads as a tap. This is why our fight doctrine specs a named CONTACT FRAME per clip (see `scenes/EP01-FIGHT-CONTACTS.md`): F-01's rope taut on the ankle ≥2f before Town leaves the boards, F-04's blade flat resting on the conch ≥2f with the conch wobbling under it, B05's blade-on-shell scratch, B06's cooler contact at 0.9s. Those specs are this rule, already in force.

**F5 — The reaction starts on the very next frame, head → body → feet.**
A hit only feels real if the body that takes it reacts immediately, in that order: head snaps first, torso follows, feet last (overlapping action). The reaction shot is not decoration — in our fights it carries the comedy (Zero's non-reaction in Sc5 is the joke precisely because F5 is violated *by the character*, deadpan, while the world obeys it around him). QC: if the victim's pose is unchanged 2+ frames after contact, the hit didn't land, whatever the attacker did.

**F6 — Power travels up the chain; recovery overshoots.**
Hips → torso → arm → wrist → weapon tip, each starting a frame after the one before. After the strike, the limb overshoots its rest pose slightly, then settles — never stop dead on the final pose (that reads robotic/PowerPoint). Recovery takes *longer* than the strike and returns on a different arc than it went out on.

**F7 — Geography: draw the line, keep the camera on one side of it.**
Before boarding a fight, draw the space from above: fighters' start/end positions, obstacles, exits. Draw the axis through the two fighters; every camera stays on one side, so A always faces right and B always faces left, and every gain of ground moves the same screen direction. Cross the axis only on camera (a move that carries the audience across) or after a neutral head-on/overhead shot. In a fight, screen direction *is* the scoreboard: hero advancing = movement one way; driven back = movement reversed.

**F8 — Wide–tight oscillation.**
Wide shots answer "where is everyone?"; tight shots answer "how did that hit feel?" Never run more than 4–5 tight shots without a wide re-establish — spatial memory decays in about 3–4 seconds of hard action. Our Sc5 hybrid cut obeys this instinctively (B02/B03 wides and reaction holds bracket B04–B06 tights); make it deliberate in keyframe scripts.

**F9 — One strike per beat.**
Already house doctrine (EP01-FIGHT-CONTACTS: "one strike per clip"). Craft agrees: a beat the audience can't parse is a beat that didn't happen. If two strikes must share a clip, the second gets its own full F1–F4 treatment or it gets cut.

**F10 — End on the hit.**
House rule, craft-backed: don't walk everyone out of a brawl. Land the POW, hold it, DJ break covers the cut (PRODUCTION-METHOD, DJ breaks as scene exits).

**Fight QC checklist (any fight clip):** wind-up present and sized to the blow □ · strike ≤2f or smeared path readable □ · contact frame exists and is held ≥2f □ · target displaced in the contact frame □ · reaction starts next frame, head first □ · recovery longer than strike, with overshoot □ · screen direction unbroken □ · a wide re-establish within the last ~4 shots □

---

### PART B — CAR CHASES (and chases generally)

**C1 — Map the route before drawing a panel.**
Top-down diagram of the whole chase: route, waypoints, chokepoints, forks, obstacles, where it ends. Every shot must be placeable on that map. Our Sc3 chase already has this in prose (town → jungle dirt roads → fork; YNI take the wrong fork toward Limu Cove, Blazer takes the rocks road) — the rule is that the map gets *drawn and kept beside the boards*, and any new chase shot names its waypoint.

**C2 — Open by establishing THE GAP in one frame.**
First chase shot shows pursuer and pursued in the same frame with the distance between them readable. From then on, every shot answers one question: *how close?* The gap is a living thing — it must visibly shrink and stretch across the sequence; a chase at constant distance is traffic.

**C3 — Screen direction is locked to travel direction.**
Pick the travel vector (ours: left-to-right) and hold it for *both* vehicles — pursuer travels the same screen direction as the pursued, or the audience reads them as approaching head-on. Direction may flip only via an on-screen turn (we see the car turn around) or a neutral front/back shot. This is the rule our rejected first Sc3 chase cut broke (cars driving backwards) — it stays a first-pass QC fail, no exceptions.

**C4 — The obstacle is shown before it is met.**
Wide shot reveals the upcoming obstacle while it's still ahead; then tight coverage of the lead vehicle solving it; then the pursuer's answer to the same obstacle. Sc3 beat 7 is built exactly this way (Coronet squeezes between two palms → Blazer takes the long way through the lake-puddle). Keep the pattern: no obstacle may appear in the same shot it is first hit.

**C5 — Escalate in three tiers, or the chase dies.**
Tier 1 — the rules: vehicles, relative skill, terrain, clean geography, longer shots. Tier 2 — complications: terrain changes, near-misses, mechanical trouble, a second party; shots get tighter and shorter. Tier 3 — the rules bend or break: the biggest gag, the decisive mistake, the payoff. *Attrition is the classic tier mechanism*: The Aristocats' country chase strips Edgar one item at a time — hat, basket, shoes, umbrella, finally the sidecar itself tears loose and keeps rolling on its own. Each loss is a beat, each beat is worse than the last. Our Sc3 escalation should likewise be countable: every beat must cost somebody something (ground, dignity, a dry shirt — Dig's soaking is a tier-2 attrition beat; the wrong fork is the tier-3 payoff).

**C6 — A held beat BEFORE the chase starts (the charge beat).**
The Aristocats chase doesn't start with motion; it starts with Napoleon waking, identifying the motorcycle *by ear* ("two-cylinder, chain drive, one squeaky wheel"), and the two dogs squabbling over who gets to say "charge" — anticipation and character, held, *then* release. Jones plans the same pause on the exposure sheet: the beat between an action and its consequence registering is timed as carefully as the action. Rule: every chase opens with a still, loaded beat (a look, a rev, a mirror check) before the first fast frame. Our Sc3 beat 5 has it in dialogue ("Da bird boys stay behind us!") — the keyframe script must give it frames, not just a line.

**C7 — Speed is spacing, and the world must move in layers.**
Speed reads from how far things move between frames, not from how fast drawings change. Vehicles traverse the frame; backgrounds move in parallax layers at differentiated rates (our launch clip's measured stack: far 0.15×, sea 0.5×, shore 0.8×, road 1.0×, verge 1.55× — keep those ratios as the house starting point). Foreground elements whipping past at >1× sell speed more than any speed line. A locked camera with a "moving" car is a treadmill and fails (house rule, reaffirmed).

**C8 — Wheels turn at ground speed; nothing slides.**
A planted tyre/foot must not drift against the ground: wheel rotation rate must match road speed, and a vehicle that translates without its wheels turning reads as a sliding toy. (Known gap: the launch clip pitches the whole sprite with no wheel spin — logged under Contradictions.)

**C9 — Camera: track with a lag, shake only on impact.**
The chase camera tracks the lead vehicle with a slight delay (our launch used 0.3s lag — keep it), which lets speed changes read as the vehicle surging ahead of or falling back into frame. Shake is punctuation: a jolt on impacts and rough terrain, settling immediately. Constant shake is noise and hides the geography C1–C3 protect. Reaction cutaways (driver's face, mirror check, passenger's terror) are the chase's tight shots — they obey F8's oscillation: back to a wide gap-shot within ~4 shots.

**C10 — Landmarks anchor a returning route; the finish is the biggest gag.**
The Aristocats chase keeps returning to the windmill — a fixed landmark the audience re-recognizes, so a long, wild sequence never loses its map. If our chase revisits ground (the fork, the cove road), re-show the landmark in the wide. And per Jones: a chase is a string of gags *built toward a strong finish* — the last beat must be the largest (ours: the hollow win at the wrong fork — good, but it must be *staged* as the biggest visual, not just the last line).

**C11 — Humiliation over harm; rules make it funny.**
Jones's chase rules for Road Runner boil down to: the pursuer is undone by his own ineptitude and his tools, gravity is the great enemy, and he is always more humiliated than harmed. Our chases are crewed by pros (the YNI are *good*), so the house translation: defeat comes from one clean mistake (the wrong fork), never from everyone suddenly driving badly — competence is the setup, the single error is the punchline.

**Chase QC checklist (any chase clip):** placeable on the route map □ · gap readable and changed since last shot □ · travel direction unbroken (or reset on camera) □ · obstacle pre-shown if one is hit □ · beat costs somebody something (escalation count) □ · parallax layers moving at differentiated rates, vehicle traversing □ · wheels turning at ground speed □ · shake only on impacts □ · landmark/gap re-established within ~4 shots □

---

### PART C — THE ARISTOCATS, SPECIFICALLY (Disney, 1970, dir. Wolfgang Reitherman)

What the country-road chase (Edgar's motorcycle + sidecar vs Napoleon & Lafayette, the hounds animated by Frank Thomas) does that we steal:

1. **Sound before picture.** The chase is announced by ear — Napoleon identifies the vehicle from its engine note before it appears. Anticipation you can hear. (Our equivalent: Medium Rare / music cue changes can pre-announce a chase before the first fast frame.)
2. **The charge beat** (see C6): leadership squabble, a deliberate false start (Napoleon trips Lafayette to re-assert who says "charge"), *then* release. The delay makes the release faster.
3. **Fixed landmark, wild route.** The windmill anchors the geography while the chase loops around, over and through it — including Edgar getting flung onto its blades. One memorable structure the audience can hold is worth ten new locations.
4. **Attrition escalation** (see C5): hat → basket → shoes → umbrella → the sidecar detaches and becomes an independent vehicle with its own gags. Nothing resets between beats; losses accumulate.
5. **The vehicle becomes a character.** The detached sidecar keeps chasing on its own momentum; the dogs end up *driving* the motorcycle. When a prop gains agency, the chase gains a second act without new cast.
6. **The cautionary tale:** the film's most-voted continuity error is in this very chase — *the sidecar swaps sides of the motorcycle between shots*, and its wheel changes sides after it detaches. Even Disney's A-team, mid-masterpiece, shipped a sidedness flip in a chase. That is exactly the error class our locks exist to catch (Blazer front spare: present, driver's-side grille offset, zero tolerance; Ron Rico's eyepatch/monitor side locks in fights). Geography discipline is not pedantry — it's the difference between the chase Disney meant to make and the mistake everyone can still spot 55 years later.

---

### SOURCES (read for this section)

- Richard Williams, *The Animator's Survival Kit* (2001) — anticipation, timing/spacing, arcs, overlapping action; as summarized in: Diamond Animator, "How to Animate a Stick Figure Fight" — https://www.diamondanimator.com/blog/how-to-animate-a-stick-figure-fight/ ; Pixeli rules 44 "Attacks and impacts" & 40 "Timing and spacing" (Williams-cited frame tables) — https://pixeli.pebbly.space/knowledge/rules/44-attacks-and-impacts , https://pixeli.pebbly.space/knowledge/rules/40-timing-and-spacing ; Grasp, "Animating a Melee Attack: In-Between Frames" — https://grasp.study/courses/00f871d7-6510-48a6-920d-5981f92f7e1d/modules/0d3fd536-76eb-4862-b665-7fad02672e00/lessons/39cdc7eb-ae24-4e92-bf2c-5d2fc80b5e80
- Thomas & Johnston, *The Illusion of Life* (1981) — the twelve principles; via University2U Foundations of Animation — https://university2u.com/arts/animation-film-craft/papers/foundations-of-animation/
- StoryboardCast, "How to Storyboard Action Scenes: Fights, Chases & Stunts" (geography-first method, 180° rule, crossing on camera, neutral resets) — https://storyboardcast.com/guides/how-to-storyboard-action-scenes
- SkillDB, "Action Blockbuster Storyboarding" (wide–tight oscillation, impact frame, re-establish cadence) — https://skilldb.dev/skills/storyboard-styles/storyboard-action-blockbuster ; "Storyboard Chase Sequence" (pursuit corridor, gap, three-tier escalation, geography problem) — https://skilldb.dev/skills/storyboard-styles/storyboard-chase-sequence
- Chuck Jones's Road Runner rules, from *Chuck Amuck*, via American Museum of the Moving Image program notes — https://www.movingimagesource.us/files/dialogues/0/35784_program_resources_file_20.pdf ; and Wolfesque, "Warner Bros. Animation: Chuck Jones & Termite Terrace" (gag strings building to a strong finish; timing the pause on exposure sheets) — https://wolfesque.com/journal/warner-bros-animation-chuck-jones-and-the-geometry-of-the-animated-gag/
- The Aristocats (1970): plot/chase breakdown — https://retromedialibrary.fandom.com/wiki/The_Aristocats and scene transcript — https://the-aristocats.fandom.com/wiki/The_Aristocats_transcript ; Frank Thomas animated Napoleon & Lafayette, chase construction notes — https://www.untitledartgallery.com/post/original-production-animation-cel-of-lafayette-and-edgar-from-the-aristocats-1970 ; sidecar side-swap continuity error — https://checkflicks.com/deep/the-aristocats.html and https://www.fredscorner.nl/movie-mistakes-the-aristocats-1970/
- Multiplane/parallax history (Disney, *The Old Mill*, 1937) and layer-rate practice — https://www.aicssanimations.com/directory/Motion-Prompts/walk-cycle-city ; University2U Character Animation I (multiplane layer math) — https://university2u.com/media-communication/character-animation/papers/charanim-1/

---

### CONTRADICTIONS WITH OUR CURRENT EP1 WORK (named plainly)

1. **The launch clip's wheels don't turn (violates C8).** `animator-program/anim-first-launch-coast.mp4` pitches the whole Blazer sprite with no wheel spin or steering. It passes on parallax and beat timing, but by C8 the vehicle reads as sliding at speed. Fix belongs to the vehicle sequencer: a wheel-spin layer matched to road speed before this clip is used as chase stock.
2. **B04's knife is already loose before the cause (violates F1/F4 causality).** In flow-sc05-B04 the knife tumbles free in the first frame and the conch is absent — the audience sees an effect (knife dropped) whose cause (F-02's skim) hasn't happened yet. Already flagged in EP01-FIGHT-CONTACTS edit-side item 1; this section upgrades it from "reconcile in edit" to a named craft violation: if it can't be trimmed or covered, it goes to Ryan — it cannot ship as-is.
3. **Uniform 3-second blocks flatten chase escalation (tension with C5).** The flipbook method (a still every ≤3s) and Ryan's own Proper Chase v2 (13 blocks × 3s) hold shot length constant, so escalation must be carried *inside* the blocks (speed/spacing, gap changes, attrition) rather than by the cutting rhythm tightening toward the climax, as C5's tiers assume. **Ruled by Ryan, 2026-12-30: block length CAN extend — on both fight and chase work.** The uniform 3-second grid no longer binds fight or chase sequences; keyframe scripts vary block length (longer in tier 1, shorter in tier 3, and a fight beat may breathe when the hit needs it), so escalation is carried by the cutting rhythm as well as by the action inside the blocks.
4. **No contradiction — confirmation:** the rejected first Sc3 chase cut (vehicles travelling backwards, locked-camera stills) violated C3/C7 and was correctly quarantined; the F-01–F-04 contact specs were written to F4 before F4 was written down. The craft and the house doctrine agree; the gaps are execution items 1–2 above.

## EMPTY-PLATE RULE (Ryan, 2026-12-30)
Backgrounds are EMPTY plates. Characters are never baked into a render base — they enter as rigs (or approved cutouts) composited over the plate, so a character can always be corrected, re-posed, or replaced without redrawing the frame. Stills with characters in them are staging reference, not render bases. (Ruled after the Ep1 stills-composite render inherited 121 defects from character-baked stills that had been waved through as "approved.")

## CAMERA FRAMING RULE (Ryan, 2026-12-30)
The camera serves the subjects. Every tracked character stays fully in frame — head, feet, held props — with headroom, for the whole block. Scripted camera moves are intent: the renderer checks the subjects' real bounds against the camera window before rendering (the camera-guard step) and adjusts the WINDOW — never the puppet, never the timing — wherever the scripted move would crop or lose someone, logging every adjustment per block. A cropped head or a character drifting out of frame is a block-failing defect. (Ruled after block 25's push-in cropped Paka's head and block 160's move lost Mona — the keyframe packet defined the camera vocabulary but carried no framing guidance; the guidance now lives in KEYFRAME-SCRIPT-FORMAT.md as well.)

## PUPPET CONSTRUCTION — layers, sleeves, underlap, palette (added 2026-12-30, Ryan's order, from the block-55 proof fixes)

**P1 — LIMBS RIDE ABOVE THE BODY.** In the rest draw order, the arm/wing chains (upperarm, forearm, hand, both sides) stack ABOVE the torso and shirt. A limb that slides under the body reads as broken, however good the drawing is. QC: in the character's working poses, the wing crosses over the shirt — never under it.

**P2 — THE SLEEVE BELONGS TO THE ARM.** A garment sleeve is cut from the garment part along the shoulder seam and moved into the upperarm part — the character's own pixels, relocated, never repainted — so shoulder, sleeve and arm rotate as one unit about the shoulder pivot. A sleeve left on the torso tears at the shoulder the moment the arm raises. The floor the sleeve vacates on the torso is painted in the character's own body tones (paper-doll rule: hidden areas only). QC: at the arm's fullest raise, the sleeve sits on the arm's root, rotated with it, and the armhole shows body, not background.

**P3 — EVERY PART CARRIES ITS UNDERLAP.** The area a part covers at rest must stay covered through its full range of motion: the hidden margin behind every joint is painted in, in the part's own colors, before the part is traced. No pivot ever opens a dark spot. QC: sweep each joint through its working range; any uncovered pixel inside the filled rest silhouette fails the part. (Measured by `vector-library/_tools/inpaint_underlap.py`.)

**P4 — THE PALETTE CARRIES THE CHARACTER'S OWN COLORS.** Before tracing, sample the palette anchors from the approved card — eyes, beak/mouth, crest and markings. A color missing from the palette collapses into the nearest palette color, and the trace invents a wrong feature in its place: Zero's eye yellow, unanchored, traced as crest orange — the "red slash" in his eye. QC: palette-check against the card — a modal color in the art with no palette anchor within tolerance fails the package. (Checked by `inpaint_underlap.py --palette-check`.)

## FULL-RES RESTORATION & CLEAN-QUEUE RULE (Ryan, 2026-12-31) — BINDING ON ALL AI ASSISTANTS WORKING ROOSTER ISLAND

**R1 — CHARACTERS ARE RESTORED TO FULL RESOLUTION.** Every character is restored to and worked at the proper full-resolution animation standard — the ~2000px class of the approved boards (2048–2688px). The 720-pixel canvas cuts are retired: they are never a performance source, a tracing source, or a reference for new work again. Any character still standing on 720-derived parts is unfinished by definition, whatever state its files claim.

**R2 — TEST AND AUDIT IN HOUSE BEFORE ART MOVES.** All systems are tested and audited in house — rigs, renderers, programs, pipelines — before their output goes anywhere. No assistant's say-so ships art; the audit is the gate, and a readiness claim measures whether the thing can actually do its job (a rig that can act, a renderer that consumes the real library), not whether its files load.

**R3 — PASSED ART IS FILED; BAD ART IS DELETED.** Art that passes audit goes into its appropriate folder, in its proper place, the moment it passes. Art that fails is deleted off the workspace — not parked, not kept "just in case," not left in a corner folder. The workspace holds passed work and work in progress, nothing else. (Ryan's own ordered deletions and the recoverable-trash record are the only exceptions, and they are his calls, not the assistant's.)

**R4 — NOTHING HANGS AROUND IN A QUEUE.** Every queue drains to zero: no finished work sits unfiled, no failed work sits unexamined, no completed job's leftovers linger. Each extraction starts FRESH from its source after every completion — no stale caches, no carried-over intermediates, no reusing the last job's outputs as this job's inputs. When a job completes, its queue is empty and its sources are clean for the next one.

## A GATE AT EVERY QC SPOT (Ryan, 2026-12-31) — BINDING ON ALL AI ASSISTANTS WORKING ROOSTER ISLAND

**Every stage transition in the pipeline has a gate: a named check, run at that spot, with a PASS/FAIL verdict recorded before work moves forward.** Work that has not passed its gate does not advance, does not get rendered from, and does not get reported as ready. A gate is an inspection of the thing itself (the art, the files, the frames), never the say-so of whoever produced it. The standing gates:

1. **Source gate** — art entering production is an approved design of record, anchored on Ryan's approved art (Style Anchor Rule). Candidates are labeled candidates until Ryan passes them.
2. **Cut gate** — every paper-doll part passes the alpha check over magenta (no holes, no enclosed background pockets, no fringe, no speckle fields) and the character's rest recomposite is pixel-perfect against the source board.
3. **Rig gate** — capability, not file-loading: the rig can blink, flap, bend at its joints, and hold its props; pivots measured from the art; parenting chains verified (foot → shin → thigh).
4. **Payload gate** — what a render will consume is verified before the render: part files byte-identical to the full-res packages (checksums), manifests complete, no derivatives (see NO DOWNSCALE DERIVATIVES).
5. **Staging gate** — formations measured against real body widths, grounding and contact shadows verified, camera guard passed (every character fully in frame, window adjusted, never the puppet).
6. **Render gate** — the driver proves its inputs (checksums of the parts in the rigs folder), clears stale outputs, and fails loud: a failed beat stops the run and no completion banner prints over a failure.
7. **Assembly gate** — the cut is compared against the beat sheet as parsed data (timings, order, content), backgrounds verified to fill the frame edge to edge, audio per the scene's sound rulings.
8. **Delivery gate** — a finished file is delivered only with its verified repo link or the file itself in front of Ryan; the audit at this gate is never the producer's own claim.

**The clutter clause:** an item that fails a gate is fixed, deleted, or quarantined with its reason AT THAT GATE (R3/R4) — never passed forward on a promise, and never left unlabeled in a workspace, a folder, or on a desktop. Garbage that slips a gate is a gate failure, and the fix is to repair the gate, not just the item. (Ruled after the Half-Conch Draft 1 chain: 720-derived traces, downscaled adapters, a stale-staging render, and cut defects all reached Ryan's eye because the spots where they should have been caught had no gate standing on them.)

## NO DOWNSCALE DERIVATIVES (Ryan, 2026-12-31) — BINDING ON ALL AI ASSISTANTS WORKING ROOSTER ISLAND

**Character art is consumed at full resolution, end to end. There is no excuse for downscale derivatives.** No step in any pipeline — authoring, adapting, staging, rendering — may shrink, resample, or re-encode a character part to a smaller canvas for convenience, speed, or file size. Adaptation for an engine is DATA-ONLY (manifests, part lists, draw order, pivots): the part PNGs an engine consumes are byte-identical copies of the full-res package parts, checksum-verifiable against them. Output size is achieved by the camera and the engine's transforms at render time, never by shrinking the source art. A render found to have consumed downscaled derivatives is a failed render, whatever else it got right. (Ruled after Draft 1 of the Half-Conch Hustle rendered from ~600×960 adapter derivatives of the full-res rigs instead of the rigs themselves.)

## INVERSE KINEMATICS — posing by targets (added 2026-12-31, Ryan's order, from the IK reference he supplied)

**THE IDEA.** Forward kinematics (FK) goes from joint angles to position: set the shoulder, elbow and wrist angles and the hand lands where it lands. Inverse kinematics (IK) runs it backwards: place the end of the chain — hand, foot, tool tip — where the shot needs it, and the solver works out the joint angles that put it there. IK is how a character reaches for a conch, plants a foot, or holds a prop on a mark without hand-tuning every joint. Used across robotics, animation, games and biomechanics; our rigs use it for arms, legs, wings, necks and tails.

**WHY IT IS HARD — THE FOUR FAILURE MODES.**
- **No solution:** the target is out of reach. The chain cannot stretch; the solver must clamp to full extension toward the target, never invent length.
- **Several solutions:** a two-link arm reaches the same point elbow-up or elbow-down. Both are correct math; only one is the pose the shot wants.
- **Infinite solutions:** with spare joints (a human arm, a tail, a spine), the elbow can swivel while the hand stays put. The spare freedom has to be spent on a secondary goal, not left to drift.
- **Singularities:** at a fully straight arm, one direction of motion is lost and naive solvers demand huge joint speeds. Poses near full extension are where solvers shake, snap or blow up.

**THE WORKHORSE: THE TWO-LINK ARM.** Most cartoon limbs are two links — upperarm/forearm, thigh/shin — with lengths L1 and L2 and a target (x, y):

- c2 = (x² + y² − L1² − L2²) / (2·L1·L2)
- θ2 = ±acos(c2) — the elbow angle; the ± IS the elbow-up / elbow-down choice
- θ1 = atan2(y, x) − atan2(L2·sin θ2, L1 + L2·cos θ2) — the shoulder angle

If |c2| > 1 the target is unreachable (see failure mode one). The two-link analytic solution is fast, exact, and returns every solution — it is the default solver for our arms, legs and wings. Analytical solutions only exist for certain structures (the standard general case is a 6-joint arm with a spherical wrist); everything longer or stranger goes numerical.

**NUMERICAL SOLVERS — FOR CHAINS THE FORMULA CAN'T COVER.** Numerical methods iterate from a guess. The key tool is the Jacobian J, which says how small joint changes move the end: Δx ≈ J·Δθ, where e is the error between target and current position.

- **Jacobian transpose** — Δθ = α·Jᵀe. Simple, slow.
- **Pseudoinverse** — Δθ = J⁺e. Faster, unstable near singularities.
- **Damped least squares** — Δθ = Jᵀ(JJᵀ + λ²I)⁻¹e. Stable; the good default when a numerical solver is needed.
- **CCD** — rotate one joint at a time toward the target. Easy; can look curly.
- **FABRIK** — slide the chain's points along the links, forward and backward. Fast, natural-looking; the pick for tails, spines and necks.
- **Optimization** — minimize error under constraints. Flexible, costs more.

Learned approaches (neural networks) exist, mostly to supply good starting guesses or natural poses.

**PRACTICAL RULES FOR OUR RIGS.**
- **Orientation matters as well as position.** A hand holding a book or a gun has an angle, not just a point. (A full 3D pose needs at least 6 degrees of freedom in general.)
- **Constraints are part of the pose:** joint limits, collisions, balance. A solved angle outside the joint's limits is not a solution.
- **Spare joints serve secondary goals through the null space** — (I − J⁺J)z: the elbow swivels to a natural rest, the tail settles, while the end stays exactly on target.
- **Smoothness comes from warm starts:** each frame's solve starts from the previous frame's solution. A solver restarted cold every frame pops.
- **Pole targets decide the bend.** A pole target tells the rig which way the knee or elbow points — it is how the ± choice above gets art-directed instead of left to the math. Every IK limb on a Rooster Island rig carries a pole: elbows point down/back, knees forward, per the character's anatomy.

**REFERENCE TOOLS** (for study and experiments, not dependencies): robotics — MoveIt, KDL, TRAC-IK, IKFast, Pinocchio, Drake; animation and games — Blender's IK constraint, Unity's Animation Rigging, Unreal's Control Rig; Python experiments — ikpy, PyBullet. In our own stack, IK lives in the Godot rigs project (the Deformation Engine's IK Solver component) — Godot handles this natively; no second animation engine is bought.
