# RIG PLAN — movable vector puppets for the whole cast

Format proven by Zero (see `zero.rig.json` + `build_zero_rig.py` +
`render_bend_test.py`): approved card art → ink-barrier silhouette
extraction → polygon/color part partition (100% pixel coverage, rest
pose recomposites pixel-perfect) → JSON rig (part file, pivot at the
joint, parent, rest rotation, z-order) → hierarchical rotation renderer.

Format decision: **layered PNG parts + JSON rig**, not SVG. The cards
are raster ink art; auto-tracing quantizes the ink line and loses the
anti-aliased edge. PNG parts keep the card's exact pixels, and the rig
is format-agnostic — parts can be re-cut as true SVG later (from a
future vector-native card pass) without changing rigs or the renderer.

Shared skeleton (birds): head (+beak, +crest where present), torso,
upperarm/forearm/hand ×2 (wings on bird characters), thigh/shin/foot
×2, tail, + character accessories as separate torso/head-parented
parts. Non-bird anatomies note their deltas below.

## Production order (screen time first)

### Tier 1 — leads (Ep1 core, build first)
1. **Zero** — DONE (proof rig). Cockatoo. Accessories: red shirt
   (torso overlay), shell necklace. Sleeves stay with the shirt and
   cap the shoulder pivots.
2. **Dig** — Zero's skeleton, wider torso, shorter neck; hot pink
   crest (bigger, rounder), royal blue shirt overlay, shell necklace.
   Scale lock: only slightly taller than Zero, wider. Reuse Zero's
   mask layout scaled to his card (`art/dig-concept-v2.webp`).
3. **Brine** — pelican: LONG beak is the delta — beak becomes two
   parts (upper beak parented to head, lower beak/pouch parented to
   the upper beak) so the pouch can sag/open; wings are true wings
   (longer forearm, feather-fan hand); green board shorts = torso
   overlay part; legs thinner, feet webbed (single-piece foot, no
   toe split). Card: `art/brine-pelican.jpg`.
4. **Paka** — mynah: small bird skeleton; accessories are the point —
   flower over her LEFT eye (head part, own pivot so it can bob),
   smooth cream lei band (torso accessory, NOT a bead necklace —
   reuse Zero's necklace slot with her lei pixels). Card:
   `art/paka-female-mynah.jpg`.
5. **Ron Rico** — mynah, Paka's skeleton at male scale. Fixed
   accessories: eyepatch over his LEFT eye (head part, never moves
   independently), ankle monitor on LEFT leg (shin_L accessory —
   parented to the shin so it tracks the leg), orange aloha shirt
   overlay. Card: `art/ron-rico-mynah-eyepatch.jpg`. Sidedness is a
   QC gate on this rig (the eyepatch error has already poisoned
   contractor clips once).

### Tier 2 — Ep1/Ep2 majors
6. **Mona Puka** — aku bird: taller/teal variant of the bird
   skeleton; red hibiscus clip (head accessory), mustard cropped
   top (torso overlay). Shared card with Ika:
   `art/mona-ika-concept-v3.webp` — needs a solo crop or solo card
   before rigging (rigs are cut one character at a time).
7. **Ika Finger** — aku bird, smaller/rounder build (scale the
   skeleton, rounder torso mask); purple scrunchie (head accessory),
   mint overshirt overlay.
8. **YNI ×4 (Keone, Ku, Kimo, Kainoa)** — mongoose skeleton, ONE rig
   reused ×4: quadruped-derived but they stand/play upright — build
   as: head (+ears, snout as beak-slot part), torso, arm ×2
   (upper/fore/hand with paw fingers), leg ×2, LONG TAIL (a real
   multi-segment part: tail_1/tail_2/tail_3 chained, mongooses act
   with their tails). Aloha shirt overlay per member + instrument
   props for the YNI Guyz band versions. Individual deltas are
   color/pattern overlays, not new rigs. Group card:
   `art/yni-mongooses.jpg`; name-to-art mapping is still TBD in the
   bible — rig the four as YNI-A/B/C/D until Ryan maps names.
9. **The Great Manx** — cat skeleton at SUPER WIDE scale: torso mask
   is the rig (broad/round), short limbs, tail short. Muumuu =
   full-torso overlay part (purple/yellow) that the limbs parent
   around; the hidden hypnosis device is a prop, not a part. Card:
   `art/great-manx-card-v1.webp` (approved). Ep2's antagonist — rig
   before Ep2 full production.
10. **Meouii Cats ×4 (Country, Town, O.P., Quicksilver)** — one cat
    skeleton ×4: head (+ears, whiskers as head overlay), torso,
    arms ×2 (paw hands), legs ×2, chained 2-segment tail. Deltas
    are fur pattern + the one garment each: Country black fur/white
    shorts, Town white fur/black shorts, O.P. tabby/orange tank,
    Quicksilver fluffy Siamese/pink shorts (fluff = wider torso/
    head masks). Source: `art/meouii-cats-limu-cove.jpg` (group
    art — solo crops needed per cat, same caveat as Mona/Ika).
11. **Erv** — cane toad: NO bird parts. Squat skeleton: wide head
    fused low on torso (neck pivot minimal), stubby arms, short
    legs, no tail. Wife beater + flower board shorts overlays.
    Card: `art/erv-cane-toad.jpg`.
12. **Harmony** — frog: slim skeleton, long shins (jump legs:
    thigh/shin/foot with an extra-long foot), rust tank + leggings
    overlays, lashes as head overlay. Source:
    `art/harmony-card-v1.webp`.

### Tier 3 — recurring & featured
13. **Toothpick Charley** — a LARGE TUNA: fish rig, nothing like
    the bird skeleton: body (single part, flex via 2 chained body
    segments for swim bend), tail fin (own pivot, the oscillator),
    pectoral fins ×2 as arm-slots, dorsal fin overlay. Fedora =
    head accessory (tipped low), toothpick = mouth prop part.
    He is water/flotilla-based; rig when Limu Cove scenes go into
    production. Art: `art/charley-johnny-concept-v2.webp`.
14. **Johnny Conure** — small parrot: bird skeleton at 0.6 scale,
    pompadour crest part (his signature), wings standard.
15. **Iau** — boar: quadruped-turned-upright biker skeleton: head
    with snout part + tusks overlay, bulky torso, arms, legs, curly
    tail (1 segment). Shell necklace accessory. Card:
    `art/iau-boar-card-v1.jpg`.
16. **Block & Tackle** — rottweilers: ONE dog skeleton ×2 (canon:
    all dogs reference them): head (+jaw part for barking), ears,
    torso, legs ×4-or-×2 (they stand biped in cards — use biped
    layout with paw arms), tail 1 segment, green tank overlays.
    Cards: `art/block-card-v1.webp`, `art/tackle-card-v1.webp`.
17. **Lulu** — dog (Labrador reference per bible): Block/Tackle
    skeleton, slimmer masks. Card: `art/lulu-card-v1.webp`.
18. **Toaster Alton** — goat: head with HORNS (2 horn parts on the
    head), goatee overlay, ears; pork pie hat = head accessory,
    slim black tie = torso accessory (own pivot — the tie swings
    when he moves; that's a free gag). Body skeleton goat-biped.
    Card of record per bible (pork pie + tie version).
19. **Gold Stars ×6** — reuse skeletons: bassist black goat and
    guitarist pygmy Nubian goat = Alton's goat skeleton (beard
    overlay for the bassist; white ties for both), drummer = red
    rooster on the chicken skeleton (below) with bowtie + spangling
    overlay, 3 rams = one ram skeleton ×3 (curved horn parts, black
    ties) with instrument props (trombone/sax/trumpet — trombone
    slide should be its own 2-part prop rig). Instruments are
    PROPS with their own mini-rigs, parented to hands at pose time.
20. **Chickens — one shared rooster skeleton + one hen skeleton**
    (canon lock: all roosters on Chico's design, all hens on
    Chey's): rooster rig covers Chico, Banzai, Tragedy, Luis, Cee
    (deltas: plumage color overlays, comb size); hen rig covers
    Lala, Chey (deltas: body color, comb). Boxers get glove props.
    Cards in `art/` (chico/chey/banzai/tragedy/luis/cee/lala).
21. **Honu** — human: standard biped skeleton, human proportions
    (longer limbs, 5-finger hands as single parts), hair as head
    overlay part. Card: `art/honu-concept-v2.webp`.
22. **Unka Rhamen** — human: Honu's skeleton, broader; robe =
    torso overlay that widens the torso silhouette. Card:
    `art/unka-rhamen-concept-v2.webp`.
23. **Jackson Chameleon** — chameleon: curled tail = 3-segment
    chain (his signature part), casque head, white wrap overlay.
    Minor/recurring — rig on first story need.

### No rig — by design
- **Medium Rare (Radio Free Rooster DJ)** — NEVER depicted (Ryan's
  ruling, 2026-12-28). Voice only; his "rig" is the booth, mic and
  vinyl (props). Do not build a character rig.
- **Uncle Punako, Mina Cowrie** — no approved art yet; rig after
  their cards exist. Rigging never precedes an approved card
  (Style Anchor Rule).

## Per-rig QC gates (every rig, before it joins the library)
1. Partition coverage 100% of the extracted silhouette; rest pose
   recomposites pixel-identical to the master sprite.
2. Bend test (wave + crouch minimum): no detached joints at
   ±extremes, no part flips/mirroring, z-order holds (raised arm in
   front of torso, accessories track their parent).
3. Sidedness pass on asymmetric accessories (Ron Rico's eyepatch
   LEFT / monitor LEFT, Paka's flower LEFT) against the bible file.
4. Scale pass: rig height in master px recorded in the rig JSON;
   cross-check against the locks (Dig only slightly taller than
   Zero; birds counter-high).

## Known limits of the Zero proof (fix as the cast is built)
- Parts are raster slices of a FRONT 3/4 card: rotations beyond
  ~±40° on forearms/heads show the slice edge — the rig reads best
  in the ±35° acting band, with big moves (±130° wave) carried by
  the upper arm where the sleeve/joint discs cover the seam.
- No profile or back parts exist yet: a walk cycle needs profile
  cards rigged separately (Zero-profile rig is the first Tier-1.5
  job — the chase/vehicle work is all profile).
- The beak is one part (upper+lower fused in the card's closed
  pose): dialogue needs a lower-beak part, which needs an
  open-beak card or a hand-split of the beak pixels.
- Tail on Zero is a copy-layer of the rear feather skirt (front
  card occludes the true tail).
