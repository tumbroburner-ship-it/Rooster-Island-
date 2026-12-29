# ROOSTER ISLAND VOICE CLONER — PROTOCOL (v1, 2026-12-27)
Our own cloner: Chatterbox (open-source, MIT) running on Muse's machine via voice-cloner/clone_speak.py.
Proven 2026-12-27 on Ryan's Medium Rare TAKE2 — clone passed Ryan's ear ("This is amazing").
No subscriptions, no slots, no platform can delete a voice. Ryan supplies audio; Muse does everything else.

## 1. CONSENT (non-negotiable, first thing on every recording)
Every voice donor reads this line FIRST, on the recording itself:
"I am [full name]. I give Ryan McKenzie permission to clone my voice for the Rooster Island animated series. If I ever ask, he will delete the clone."
No consent line on the tape = no clone. No exceptions, including Ryan himself (his is on TAKE2).

## 2. THE RECORDING (what Ryan asks donors for)
- The donor's one-page sheet from bible/voices/scripts-all/ (consent line + 8 character lines + 1 minute free talk).
- Phone 6–8 inches from the mouth, quiet room, AWAY from fans/fridges/chargers/appliances.
  (TAKE1 lesson: mains hum at 180/302 Hz buried Ryan's first take — mean level −44 dB, unusable.
  TAKE2 in a quiet room: mean −26 dB, perfect. The room matters more than the performance.)
- Donor should NOT act — talk story in their natural voice. Low and slow beats theatrical.
- File name: firstname-charactername (e.g. ryan-mediumrare). Any format (m4a fine).

## 3. INTAKE (Muse, when audio lands)
1. File the raw recording untouched at bible/voices/recordings/.
2. Level check: ffmpeg volumedetect. Healthy = mean around −30 to −20 dB, peaks near 0.
   Mean below −38 dB or a visible hum tone → STOP, tell Ryan, ask for a re-record. Do not try to rescue a hum take.
3. Transcribe (faster-whisper, medium) and match lines to the sheet. Recognizers garble "YNI" and "Conch" — trust the sheet, not the transcript.
4. Cut each scripted line: tight, ±0.15s padding, loudnorm −16 LUFS, save as <name>-line<N>.wav.
   Use the FIRST clean read of each line; free-talk repeats are reference gold, not cuts.

## 4. THE REFERENCE
- Splice 20–30 seconds of the donor's cleanest cuts (usually lines 1–6) into <name>-reference.wav in recordings/clone-test/.
- More reference is not better; CLEAN is better. Never build a reference from free talk with room noise or other voices.

## 5. RENDERING (Muse)
- One render at a time (CPU box, ~4GB RAM per render — parallel renders OOM).
- Expected speed on CPU: ~40x real-time (a 5-second line ≈ 3–5 min + ~90s model load).
  An episode's dialogue ≈ an overnight batch. GPU rental is the speed lever if a deadline demands it — same script, --device cuda.
- Script mode renders a whole line list to numbered wavs; use it for episode batches.

## 6. QC (every clone render, no exceptions)
1. Re-transcribe the render. Words must match the script EXACTLY. A garbled word = re-render, never ship.
2. Volumedetect: speech-level audio (mean ≈ −16 dB after norm).
3. The donor test for a NEW voice: one cloned line the donor DID record (A/B against their real cut)
   + one line they never recorded. Ryan's ear approves the voice before it enters production.
4. Approved voice: note it in this protocol's VOICE REGISTRY (below) with reference file + approval date.

## 7. PRODUCTION USE
- Cloned lines are a voice TRACK, delivered as separate wavs per line so Ryan can cut/stretch against mouth movement (pipeline v2).
- Medium Rare breaks get the vinyl + mic treatment (DJ Break v1 recipe: needle-drop in, voice dry up front, theme instrumental sidechain-ducked 13–18 dB, swell between lines, mic-close tail, −16 LUFS).
- A donor's clone is used ONLY for Rooster Island, ONLY for their character(s).

## 8. DELETION
- Any donor asks → their reference, clone outputs, and cuts are deleted from the project within the same session Ryan relays the ask, and the registry entry is struck. The consent line promised it; we keep the promise mechanically, not eventually.

## TRANSITION FILTER (Ryan's note, 2026-12-27 ~21:20)
Raw clone renders sound HOLLOW next to the music transitions. Standing mix rule: **every clone render gets the transition filter before it is dressed into a break** — the voice must sit IN the music's world, not on top of it. Treatment: high-pass ~60 Hz (rumble out); body boost in the low-mids (~250–350 Hz, +3–4 dB) to fill the hollowness; gentle high roll-off (~12–14 kHz) for vinyl-era warmth; a touch of room/reverb so it breathes like the transitions; loudnorm −16 LUFS last. Ryan's ear is the QC — A/B the filtered render against the raw one whenever the recipe changes.
**NO COMPRESSION — Ryan's ruling, 2026-12-27 21:35 ("Yeah take it out"), after the v2 A/B.** Empirical reason found during the v2 build: EQ + compression together smeared the clone's final words (the sign-on's "fat" transcribed as "fact"/"fab"); EQ + room alone stayed word-perfect. The shipped v2 chain: highpass 60 → EQ +3.5 dB @ 300 Hz (1.5 oct) → highshelf −3 dB @ 12 kHz → aecho room (38|54 ms, low level) → loudnorm per stem. This chain is the recipe of record for all clone work, including the Ep1 clone pass.

## VOICE REGISTRY
| Voice | Character | Reference | Approved |
|---|---|---|---|
| Ryan McKenzie | DJ Medium Rare | recordings/clone-test/ryan-reference-lines1-6.wav (21.8s) | 2026-12-27 by Ryan ("This is amazing") |
