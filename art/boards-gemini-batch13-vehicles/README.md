# BATCH 13 — VEHICLE STATE SHEETS: BLAZER, CORONET, WHEEL SPRITES (2026-12-30)

Farmed to Gemini per Ryan's farming rule. POSED3's vehicle tracks are
fully authored (keyframe-engine/POSED3-COVERAGE-REPORT.md) but the art
stopped at two static plates; these sheets close that gap. Anchors were
the LITERAL plates of record — bible/props/blazer-77-plate-v1.webp and
bible/props/coronet-blue-plate-v1.webp — plus the cut Blazer profile
(animator-program/assets/blazer-profile-TS01.png) for profile
proportions on the Blazer sheet. Output 2048×1152. No parts were cut
in this run.

## Sheets

- **blazer-state-sheet-v1.webp** — PASS on the first generation, two
  minor notes. Top row: driver's-side profile, passenger-side profile,
  straight front view, rear ¾, one ground line. Front-grille spare
  PRESENT in the front view, full-size and matching, offset to the
  DRIVER'S side (vehicle's left — viewer's right in front view, as on
  the plate); edge-on at the front in both profiles. Two-tone (orange
  lower / white upper + side stripe), wheels, and body lines match the
  plate. Bottom row: braking dive (nose down, front compressed) and
  airborne (above the line, nose-up, wheels drooped) both read
  clearly. MINOR 1: the middle bottom study reads as acceleration
  squat (nose-up pitch) rather than a distinct cornering roll — in
  pure profile the roll is not separately readable; the study serves
  as the sequencer's accel_squat state, and roll is the one state not
  distinctly depicted on this sheet. MINOR 2: the state row is drawn
  slightly larger than the view row (each row is internally one scale
  on one ground line). The airborne study is a ¾ view rather than
  pure profile.
- **coronet-state-sheet-v1.webp** — PASS on the second generation.
  Top row: front ¾, straight front view, rear ¾. Bottom row: braking
  dive (hard nose-down, rear lifted), cornering roll (front ¾, body
  visibly leaning, low side compressed), airborne (profile, clear gap
  between all four tires and the ground, shadow detached below).
  Dusty blue, rust patina, chrome trim, whitewalls with blue wheels
  and chrome caps all match the plate. NOTE: the plate shows the
  Coronet in profile only, so the front and rear views are
  extrapolations in the plate's design language — there was no plate
  view to match them against; they are consistent with the profile's
  trim, lamps, and bumper treatment. Reject below.
- **wheel-sprites-v1.webp** — PASS on the first generation. Four large
  bare wheels in a row: Blazer off-road wheel front-on and at a slight
  angle (chunky tread, silver concentric rim, orange hub — identical
  to the grille spare on the plate), Coronet wheel front-on and at a
  slight angle (whitewall ring, blue rim, chrome dome cap). Both
  front-on wheels are clean circles with a small crosshair mark at
  the hub, the hub at the true geometric center of the circle, ready
  to cut as rotating layers.

## Rejects

- **coronet-state-sheet-REJECTED-no-airborne-study.webp**
  (scenes/quarantine/) — first Coronet generation: the third state
  study was a level cruise profile, not airborne, and its middle
  study was a second pitch variant; regenerated with the bottom row
  redrawn (v2 above, PASS).
