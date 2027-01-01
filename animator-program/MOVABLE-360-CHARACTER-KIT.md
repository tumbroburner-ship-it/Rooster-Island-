# The Movable 360 Character Kit — what one character needs to move properly

Ryan asked (2026-12-30): "give me the things I need to make a movable 360 character."
This is that list. Build one character to this spec — in an app, from Gemini
originals, or cut by Muse from the boards — and the rig performs at the
art's real quality. The Ep1 failure was NOT this spec: the parts were cut
onto a 720×720 canvas and traced at an 18-color cap with heavy speckle
filtering (see vector-library/_tools/SOURCE-AUDIT-REPORT.md).

## The one rule that fixes the trace problem

**Vectors born as vectors stay clean; traces only copy what they're fed.**
Either deliver the character as separated full-resolution layers (the tracer
then runs at native size with per-part palettes), or build it as vectors in
the app and skip tracing entirely. Never cut onto a downscaled canvas.

## Per character — the kit

### 1. Turnaround art (the 360)
Five views, one sheet or matched files, all the SAME scale, feet on the
SAME baseline, neutral standing pose, arms slightly away from the body:
- front
- front three-quarter
- side profile
- back three-quarter
- back

Resolution: 2048 px on the long edge or better, per view. Flat ink-line
house style, the character's approved palette. No text.

### 2. Face set
- Head in three views: front, three-quarter, side
- Eyes: open / half / closed, per eye (left and right separate parts)
- Brows: neutral / raised / angled
- Mouths: closed, half-open, open — plus any signature shape (toothpick,
  grin, beak variants) the character performs with
Face parts are line-critical: they are cut at the head crop's FULL
resolution (Dig's board offers a 923×1081 head crop — use all of it).

### 3. Body parts (the paper-doll cut list)
One named part per piece, cut from the turnaround art only (paper-doll
rule — Ryan's pixels, never redrawn):
- head, neck, torso
- upper arm L / R, forearm L / R, hand L / R
- thigh L / R, shin L / R, foot L / R
- tail (if any), wings (if any)
- accessories as their own parts: hat, lei, eyepatch, flower, shirt if it
  moves separately from the torso

Every part carries its UNDERLAP (Master P3): a margin of the part's own
colors extending past the joint line, hidden under the neighboring part at
rest, so a rotated limb never opens a gap. Sleeves belong to the arm part
(P2). Limbs ride above the body in rest z-order (P1).

### 4. Format — either route works
- **Layered route (app):** one file (PSD / SVG / AI) with one NAMED layer
  per part above, transparent background, native resolution, layers aligned
  so the character assembles correctly when stacked. Vector layers export
  as SVG per part.
- **Separated route:** one transparent PNG per part, native resolution,
  named exactly as the cut list, plus one assembled reference image of the
  character at rest so placement can be verified.

### 5. Palette
The character's approved colors, sampled from their own card (P4). Fills
come from that palette only — no new colors introduced by the cut or trace.

## Who has what today (from the source audit)

- **Boards already on disk at full res (2048–2688):** Zero, Dig (best —
  2688 board, 923×1081 head crop), Brine, Erv, Jackson, Paka, Ron Rico,
  Country, Keone, Town, Charley, Ika, Mona. These need re-cutting at native
  resolution, not new art.
- **No full-res solo art exists — new sheets needed:** Quicksilver and
  O.P. (only ~300 px tall in the Limu Cove group shot) and Ku, Kai, Kimo
  (Keone has a solo card; the other three Guyz share one 720 px group
  card). A Gemini solo sheet per the kit above — turnaround + face set —
  closes each one.

## Proof before scale

One character first — Zero or Dig — re-cut at full resolution and posed
side by side against the 720 version for Ryan's eye. Only on his pass does
the rest of the cast get rebuilt.
