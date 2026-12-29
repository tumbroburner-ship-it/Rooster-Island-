# ASSET STATUS — expected vs present in studio/

*ADDED 2026-12-29 by Muse, as an extension to STUDIO-PROTOCOL.md and
animator-program/setup.sh (which now runs the machine check for this list).
Source of record: Muse's workspace STUDIO-MANIFEST.json. Statuses:
installed | candidate (awaiting Ryan's approval) | partial | missing.*

## Rigs — 30 packages pushed to studio/rigs/ (JSON + parts-v2/ + PSD)

- Installed (22): block, cat, charley, chey, chico, dig, erv, harmony, honu,
  iau, ika, johnny, lulu, manx, mona, paka, ronrico, tackle, unka, yni, zero
  (+ normalized card sprites restored under the workspace rigs/norm/).
- CANDIDATE (7): alton, gsbass, gsdrums, gsguitar, gssax, gstbone, gstpt —
  rigs are built and proven, but on CANDIDATE character cards. Card approval
  is Ryan's ruling. The candidate cards themselves are in
  studio/candidate-cards/, flagged, NOT in the finished art.
- Partial (2): brine (source card cropped at mid-shorts — no leg/foot art
  exists; legs NOT invented), jackson (cropped at the wrap — same rule).
- Missing by design/decision: uncle-punako and mina-cowrie — canon characters
  with NO anchor art; not invented; each needs a character card first.
  medium-rare — NO RIG BY DESIGN: never depicted, voice only.

## Props — pushed to studio/props/

Installed: crossword pack (sheet, folded, pencil), Ep2 pack (device, Rolex,
glass two-states), Blazer '77 plate, blue Coronet plate, souvenir conch
(brass whelk of record), INSTRUMENTS-01 + INSTRUMENTS-02 (YNI additions).
Missing (no standalone plate; exist only inside episode stills): collection
hat, Manx suitcase, punch bowl + jars, carried fish, crate radio.

## Backgrounds — pushed to studio/backgrounds/

Installed (19 plates of record): C&K bait shop, Erv's fish fry, Honu's
marina, Hut X Change interior, Limu Cove flotilla + shack, Mango's exterior
(OG sunset + v1), pier golden hour, Radio Free Rooster booth, Unka Rhamen
fortress, YNI condo exterior + interior, travel stock TS01–TS04,
SHOWSTAGE-01 + SHOWSTAGE-02.
Missing: tent interior (day), tent interior (night), street, Mango's
interior — all Ep2; they exist only inside Ep2 stills.

## Audio

Missing: Showstopper Medley Take 2 master MP3 (Suno download quota
refreshes Jan 25, 2027). Showstopper beat-grid lock waits on it.

## Pending documents

- animator-program/ep01-beats.json — Paka's Gambit beats in beats@1 JSON:
  PENDING (the Markdown beats exist at bible/episodes/EP01-PAKAS-GAMBIT-BEATS.md
  in Muse's workspace; the JSON conversion had not landed when this push was
  staged). Flagged here and in PUSH-MANIFEST.md; everything else in the push
  is complete without it.
