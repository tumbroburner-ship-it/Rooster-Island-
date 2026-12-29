# Production Method (Ryan 2026-12-25)
- **Flipbook style:** generate a new still image every 3 seconds or less of action, paste together at end. Stills from approved character/background stock for continuity.
- **Pacing:** DJ Medium Rare music + narration carries episodes (Radio Free Rooster cues library). Dialogue economical but cutting, Guy Ritchie style — short lines, no fat.
- **Layers:** flipbook stills + cue music beds + DJ narration + dialogue + soundboard effects.
- **Lyrics:** Ryan will write more lyric songs later; instrumental underneath music exists now (theme instrumental + cues).

## Keyframe doctrine (Ryan, 2026-12-25 evening)
"We want great shots we join together like we were really animating this, keyframe by keyframe." Every still is a KEYFRAME, judged as a great shot on its own. Slow generation (5 min/image is fine) is the accepted cost. Scene 3 rebuild proved the method: plate-anchored briefs, profile driving shots, split coverage, count checks.

## TEXT IS AN OVERLAY, NEVER A RENDER (Ryan, 2026-12-25)
- All words — character name cards, episode titles, credits, captions — are an EDITORIAL overlay layer applied at edit time, never baked into generated stills or Flow renders. Never waste renders/credits on text.
- Universal font: Luckiest Guy (OFL, free commercial use), sunset-gold fill (255,190,60), deep-navy outline (20,40,60). Font file + ready-made name PNGs live in bible/music/title-font/ — anyone (Ryan, Muse, another AI) can slap them on with a simple overlay.
- Renders stay text-free so any wording can be fixed in seconds at the edit stage.

## PIPELINE v2 (Ryan, 2026-12-26)
1. SCREENPLAY — written here (Ryan + Muse).
2. (No outside edit pass — Ryan + Muse write it, Ryan has final say.)
3. STILLS — Muse generates the keyframe stills for the episode from the edited screenplay, under all the locks, batches of 3, QC gate.
4. STITCHING — stills go to BOTH Flow and Grok for animation/stitching (bake-off; Grok is on trial during its free week, judged against Flow as control). Anything either returns passes Muse's frame-check before use.
5. VOICES — dubbed as their OWN track over the top; Ryan cuts and stretches the voice track to hit mouth movement.
6. DJ TRACK — Medium Rare's narration/music is its OWN separate track, laid in independently.
Assets live in the hub AND on GitHub (assets/ folders) so Grok/Flow can pull the same approved material. NOTE (Ryan, 2026-12-26): Jessie does NOT sharpen or edit Rooster Island material. Ryan is on GitHub because Jessie wants him in Jessie's virtual mall project; Jessie's role stays hosting/domain/mall, not creative.

## BUSINESS TARGET (Ryan, 2026-12-26)
Target: Rooster Island should generate ~$500/month of income to pay for itself (covers Flow/Google AI Plus, Suno, Muse, Grok if kept, ElevenLabs when voices start, misc). Monetization paths to develop: YouTube (episodes + shorts of best gags), the virtual mall storefront via Jessie (merch), Patreon/ Ko-fi for behind-the-scenes, music (theme + Radio Free Rooster tracks are originals Ryan owns the masters conversation for). Full process/cost analysis lands with Episode 2 planning.

## EPISODE BEAT GRAMMAR (Ryan, 2026-12-26 — from the original bible)
The screenwriting beat order for an episode:
1. **MEDIUM RARE DROP** — open with DJ Medium Rare (Radio Free Rooster): narration/music sets the island's buzz and drops us in.
2. **BRINE + MINOR CHARACTERS** — then into Brine and a couple of minor characters in a scene (Brine's unusual interaction / overheard thing / crossword clue is planted here).
3. **FACTION UNRAVEL** — then either the ZERO FACTION or the ANTI-ZERO FACTION (Paka's side) gets a scene that unravels a little more of the story.
From there the episode alternates and builds on that spine (crosses, chases, brawls), and per the Story Lock the winner never wins big.
Also locked with this: the Radio Free Rooster Mixcloud mixes are the island's AMBIENT soundscape and the pacing backbone for Medium Rare (see bible/music/MIXCLOUD-STYLE-PACKAGE.md) — scenes dip into the buzz; songs are not used whole by default.

### Beat grammar addendum — DJ BREAKS AS SCENE EXITS (Ryan, 2026-12-26)
- Medium Rare is also the TRANSITION device: use DJ breaks for action breaks and unresolved scenes.
- Do NOT walk everyone out of a scene (e.g., don't stage everyone leaving a bar brawl). End on the hit — a POW — then DJ BREAK straight into the following scene.
- The DJ break covers the cut; the next scene opens wherever the story needs to be. Unresolved energy carries over the break instead of being tidied up on screen.

### Why instrumentals + radio vocals are separate (Ryan, 2026-12-26)
Instrumentals run as the island's constant buzz; Medium Rare's radio vocals ride as their own track over them. Keeping them separate is what lets a scene take any stretch of music, drop DJ narration anywhere, and cut on a POW into a DJ break without the music and voice being baked together.

### TRAVEL STOCK LIBRARY (Ryan, 2026-12-26)
Generate 25 travel stills on different roads as permanent clean stock, so travel coverage is always on the shelf for later episodes instead of being regenerated per scene. Same travel grammar (wide side-profile compositions, room to traverse) and all vehicle/character locks apply.

### Travel stock correction (Ryan, 2026-12-26)
First travel-stock batch (TS01–TS06) REJECTED by Ryan: "This isn't my art." The richer/painterly rendering and soft gradients are NOT the show's art, even with correct vehicles and counts. Files quarantined in bible/backgrounds/travel-stock/quarantine/. Travel stock must be anchored on the show's actual approved art (approved stills/plates as literal image inputs, flat palette), the same FINALE METHOD rule as the falls — never on text style descriptions alone.

## ADDENDUM 2026-12-26 (17:47): FIGHT STILLS GO SUPER-DETAILED + FLOW CHOREOGRAPHS
Evidence: Flow's B06 clobber (cooler contact frame at 0.9s, recoil, spiral-eye flight, conch splash) beat Grok's fight cut, where the clobber contact was cut around entirely. Ryan: "I love that action" + "you'll have to draw the stills super detailed."
RULES:
1. FIGHT/ACTION ROUTES TO FLOW FIRST. Grok = stitching + second-opinion QC, not choreography.
2. ACTION STILLS ARE DRAWN SUPER-DETAILED: the ingredient still carries the choreography — exact limb positions at the key pose, contact surfaces aligned (weapon/object ON the target's surface in the drawn pose where the beat is contact), clear profile staging with daylight between bodies, expressions at full sell. The more precise the still, the more precise Flow's motion. Action stills get extra detail passes before they ever go to Flow; do not send a loose sketch of a fight and expect the animator to invent the contact.

## ADDENDUM 2026-12-27 ~20:34-20:37 — THE EPISODE SKELETON: MEDIUM RARE BREAKS AT EVERY SEAM (Ryan)
Every episode is strung on Medium Rare breaks — no scene ever touches another scene directly. The skeleton:
**OPENER → MIC TRANSITION (Medium Rare drop) → SCENE 1 → EPISODE TITLE BREAK → SCENE 2 → VINYL BREAK → SCENE 3 → vinyl break → … → final scene → tag/credits.**
- MIC TRANSITION (episode entry): needle drop, mic opens, the DJ drop plays, mic closes into Scene 1. Home slot of the CLONE DROP (Clone Drop v1, built 2026-12-27 from Ryan's cloned voice, lines 1 + 5).
- EPISODE TITLE BREAK (after Scene 1): the episode's title presented as its own break, Medium Rare-framed.
- VINYL BREAKS (every later seam): needle drop, DJ line over the record, into the next scene. Companion to DJ-breaks-as-scene-exits: breaks exit scenes, the mic transition ENTERS the episode, the title break names it.
- BREAK TAXONOMY (Ryan, 2026-12-27 ~20:38): a break is typed by FUNCTION, not position. **If Medium Rare is EXPLAINING or FORETELLING — narrating, laying out what's what, telling you what's coming — it's a MIC break** (him on the mic, talking). **If it's a TO BE CONTINUED — the beat that leaves the story hanging and carries you over — it's a VINYL break** (the record carries it). When scripting any seam, ask which job the break is doing: explaining/foretelling → mic; to-be-continued → vinyl.
- The v5-ROUGH-what-we-have (delivered 2026-12-27) has NONE of this yet — it rides v4's audio. The v5 voice pass builds the full break set: mic transition (clone drop), title break, and a vinyl break per seam, drawn from Ryan's 8 TAKE2 line cuts + clone renders under CLONER-PROTOCOL.
- TEST ORDER (Ryan, 2026-12-27 ~20:38): **test this skeleton on the NEXT DRAFT.** The next Ep1 draft is built WITH the full break structure — mic transition in, title break after Scene 1, every seam typed by function (mic = explaining/foretelling, vinyl = to-be-continued) — and Ryan judges how it plays. The skeleton graduates from test to house rule on his verdict.
- EP1 BREAK MAP note (Ryan, 2026-12-27 ~20:50): Medium Rare is ALSO talking at the head of DIG'S SCENE (the Hut scene, Ep1's Scene 2) — a talk break opens it, MIC type (he's explaining/foretelling there). When the next draft's breaks are laid out, Dig's scene gets its Medium Rare talk break at its head; don't leave that seam bare or music-only.
- THE TALK CONTINUES INTO THE SCENE (Ryan, 2026-12-27 ~21:11): the entry break does NOT end at the sign-on — Medium Rare KEEPS TALKING into the head of Dig's scene, opening with a **"good morning"** line. The break's full shape: sign-on → good-morning talk piece → the scene's first line. STATUS: the good-morning line is UNWRITTEN — checked 2026-12-27, no good-morning line exists in Ryan's TAKE2 takes or his Medium Rare sheet. Ryan's words to come; then the clone renders it. Never invent his patter.
- REPLACE THE TRAILING VOICE + STATION ID (Ryan, 2026-12-27 ~20:53): the OLD Medium Rare voice currently trailing off into the scene (v4-era audio) gets REPLACED by the new break — not layered over it. And the break must IDENTIFY the station and the man: the sign-on formula is **"This is Radio Free Rooster…" / "…Medium Rare bringing you…"** — the DJ names the station and himself bringing you the show. TAIL LANDED (Ryan, ~20:55): **"…bringing you just the fat."** Full sign-on: "This is Radio Free Rooster — Medium Rare, bringing you just the fat." Renders in Ryan's clone under CLONER-PROTOCOL as the entry-break ID.
- SYNC DIVIDEND (Ryan, 2026-12-27 ~20:39): the breaks should naturally help MOUTH-MOVEMENT SYNC. Medium Rare talks over records and station shots — no on-screen mouth to sync — and every break is a buffer at a seam: the voice track (kept separate, cut and stretched to hit mouth movement) gets a fresh sync point at each scene instead of drift accumulating across the episode. When the next-draft test is judged, sync ease is one of the things being tested, not just feel.

## ANIMATION MASTER FILE (2026-12-28, Ryan's order)
Animation craft rules — how motion is built so it reads — now live in `animator-program/ANIMATION-MASTER.md`. First section stored: **"FIGHT SCENES & CAR CHASES — craft rules"** (fight rules F1–F10, chase rules C1–C11, QC checklists for both, an Aristocats chase breakdown, and named contradictions with current Ep1 work). Layout, keyframe scripts and QC passes on any fight or chase are judged against it. This file (PRODUCTION-METHOD) remains the pipeline/locks record; the master file is the craft record.

## ADDENDUM 2026-12-26 (18:36): GROK PLAYBOOK EXISTS
See GROK-PLAYBOOK.md. Headline: Grok ignores negative prompts entirely — all Grok briefs must be rewritten positive-only (this explains the blurred side-fill/add-ons better than "rigid rules" or stubbornness). Plus unused tools: first-and-last-frame, reference-to-video (7 refs), extension, edit mode, native audio naming.

## ADDENDUM 2026-12-26 ~21:00 — THE HYBRID CUT IS THE HOUSE ACTION METHOD (Ryan: "This more of exactly what we like")
Validated on Scene 5: Grok supplies TEMPO and invention (his scratch, his flight), Flow supplies TRUTH (the verified contact frame), the EDIT supplies CANON (freelanced beats that break character — e.g. Zero punching back — are cut, however good they look). Formula: Grok body + Flow contact + canon trim. Apply to all future action scenes; draw MORE keyframe dots (10-still rule) so both engines have material. Ryan hearted the hybrid and approved v4 (hybrid in the episode) the same night.
