# MAGENTA GATE REPORT — Half-Conch Hustle cast, full-res rigs

Date: 2026-12-31 · Gate owner: magenta-gate crew · Deliverable for Ryan's hold: "hold the batch until the parts pass the alpha check over magenta."

## The order under test

Ryan, 2026-12-31: "Stop using the wrong art." (1) The downscaled adapter rigs in `draft1-payload/rigs/` are RETIRED; renders consume the full-res packages (`animator-program/studio/rigs/<char>/fullres-v1/`). (2) Engine adaptation is manifest-only: every part PNG in an adapter must be a byte-identical copy of the full-res part. (3) Design sources are settled (batch-15 Guyz sheets and band turnarounds approved; not re-litigated).

## Method

- Every part PNG of the six Half-Conch cast packages (159 parts) composited over solid magenta (255,0,255) — per-part contact sheets and single-part views, all viewed.
- Per-part metrics: enclosed transparent components (pinholes / pockets), opaque near-white components, semi-transparent band stored-RGB whiteness, bleed check (transparent-pixel RGB vs nearest art color), interior speckle (5×5 median deviation).
- Rest assemblies per character (parts at manifest `bbox_master`, in `rest_z_order_back_to_front`) over magenta, plus face-state assemblies. Face variants composite LAYER-OVER the rest mouth/beak set — that is the engine's semantics as run in Draft 1; replace-mode gaps are not part defects and are not counted.
- Defringe verification per the research brief (`research_notes/sprite-fringe-and-grounding-20270101-0310/`): decontaminate (alpha floor) then bleed; opaque rims checked separately. Cast-wide, only 231 semi-transparent pixels store near-white RGB (≥200) and per-part ≥235 counts are 0–7 — the semi band is decontaminated. The one part with a proven original opaque white rim (paka/upperarm_R, backup p90 luminance 252) now reads p90 52.7 with a clean semi band.
- Repairs, where needed, are pinhole-class fills only: the exact see-through pixels, filled with the owning part's own art color (ring median / own eye-white). No part was redrawn, denoised, or re-cut. Pre-cleanup originals remain in each package's `parts-original-backup/`.

## Diagnostic counts — verification

- Paka beak_upper pinholes 52+29 → **CLOSED** (0 enclosed components). beak_lower 11 → **CLOSED** (0).
- Strays (Paka upperarm_R 34px, head 27px; Zero head 17px, foot_R 16px) → **removed by prior cleanup, verified absent**.
- Speckle: it is the boards' own paper/JPEG grain baked in at cutout (worst: paka/beak_open 4.5%, beak_half 3.1%; ku package-wide 2–8%; kainoa 1.6–7.2%). Over magenta it reads as the art's own texture, uniformly distributed, not as defects. **Not denoised** — Ryan's texture stays.
- Paka torso "grey patch" → the betting book under her wing, genuine ink-bounded art (verified visually in the rest assembly). Not touched.

## Repairs executed (6 fills, all re-checked)

| Part | Defect | Fill |
|---|---|---|
| zero/head | 140px see-through neck pocket [200,325,219,345] | ring-median cream (249,242,225) |
| paka/torso | 28px neck-band notch [333,40,343,47] | ring-median cream (248,226,189) |
| paka/upperarm_L | 28px enclosed hole [26,42,36,49] | ring-median cream (244,229,193) |
| kainoa/head | 62px eye-glint sliver (assembly [406,239,412,256]) | own eye-white (252,231,173) |
| kainoa/mouth_lower | 42px sliver at top rim (assembly [285,238,291,251]) | own bright median (250,241,214) |
| kimo/head | 91px eye-glint sliver (assembly [366,205,377,222]) | own eye-white (248,234,212) |

Post-repair rest assemblies (enclosed magenta): paka 0, keone 0, kimo 0, ku 0; zero 6,164px and kainoa 2,198px — both single components of natural background between the legs, not defects. Faces viewed after repair: clean, glints read as eye-white.

## Per-part table (159 parts)

### Paka — `animator-program/studio/rigs/paka/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| beak_half | PASS | Speckle 3.1% = board paper grain baked in at cutout; reads as the art's own texture over magenta, not a defect | None — grain NOT denoised (Ryan's art texture) |
| beak_lower | PASS | Diagnostic pinholes (11) — verified CLOSED: 0 enclosed components remain | None (prior cleanup verified) |
| beak_open | PASS | Speckle 4.5% = board paper grain (worst in cast, on the smallest part); reads as texture over magenta, not a defect | None — grain NOT denoised |
| beak_upper | PASS | Diagnostic pinholes (52+29) — verified CLOSED: 0 enclosed components remain | None (prior cleanup verified) |
| eye_L | PASS | Detached yellow fragment at beak-side edge = ink-bounded cheek piece, correct at board position | None |
| flower | PASS | Transparent gaps between petals = natural negative space between ink-bounded petals | None |
| foot_L | PASS | board grain 2.1% — art texture, not a defect; 32px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_R | PASS | board grain 1.8% — art texture, not a defect; 51px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_L | PASS | 79px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_R | PASS | 137px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_L | PASS | 19px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_R | PASS | 4px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| head | PASS | 27px stray already removed by prior cleanup — verified absent | None (prior work verified) |
| lei | PASS | — | None |
| shin_L | PASS | board grain 1.8% — art texture, not a defect | None |
| shin_R | PASS | Detached 248px component = ink-bounded toe art at board position | None |
| tail | PASS | — | None |
| thigh_L | PASS | — | None |
| thigh_R | PASS | 10px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| torso | PASS — repaired | Grey patch under wing = the betting book, genuine ink-bounded art (verified visually) — NOT a smear. 28px notch in neck band at [333,40,343,47] | Notch filled with ring-median cream (248,226,189); book untouched |
| upperarm_L | PASS — repaired | 28px enclosed hole at [26,42,36,49]; semi band decontaminated (mirrors upperarm_R proof) | Hole filled with ring-median cream (244,229,193) |
| upperarm_R | PASS | Original full-alpha white rim (backup opaque p90 luminance 252) converted by defringe v2 to a decontaminated semi band: 232 semi px, 0 unblending above luminance 120, opaque p90 now 52.7. 34px stray already removed by prior cleanup — verified absent | None (prior work verified) |

### Zero — `animator-program/studio/rigs/zero/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| beak | PASS | 114px enclosed pocket = head-seat contour; covered in assembly (rest + face assemblies clean) | None |
| beak_half | PASS | — | None |
| beak_open | PASS | — | None |
| crest | PASS | board grain 1.9% — art texture, not a defect; 77px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| eye_closed_L | PASS | — | None |
| foot_L | PASS | board grain 0.5% — art texture, not a defect; 28px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_R | PASS | 16px stray already removed by prior cleanup — verified absent | None (prior work verified) |
| forearm_L | PASS | 2px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_R | PASS | 69px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_L | PASS | board grain 1.0% — art texture, not a defect; 114px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_R | PASS | board grain 0.6% — art texture, not a defect; 75px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| head | PASS — repaired | 140px enclosed see-through pocket at neck [200,325,219,345] — showed in rest assembly and every face state. 17px stray already removed by prior cleanup — verified absent. Remaining pockets (338px beak seat, 175px) are layer seats, covered in assembly | Pocket filled with ring-median cream (249,242,225). Post-repair rest assembly: only natural between-legs negative space remains |
| necklace | PASS | board grain 1.7% — art texture, not a defect; 6px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_L | PASS | board grain 0.7% — art texture, not a defect; 84px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_R | PASS | board grain 0.6% — art texture, not a defect; 99px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shirt | PASS | — | None |
| tail | PASS | 19px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_L | PASS | 6px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_R | PASS | 25px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| torso | PASS | Detached fragments (752px @ gap 127, 586px @ gap 111) = wrap-around side/back panels; rest assembly coherent | None |
| upperarm_L | PASS | 377px enclosed slit = source-view negative space in the turnaround view; noted, not a hole in the art | None |
| upperarm_R | PASS | — | None |

### Keone — `animator-program/studio/rigs/yni/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| brow_L | PASS | board grain 2.1% — art texture, not a defect | None |
| brow_R | PASS | — | None |
| brow_angled_L | PASS | — | None |
| brow_angled_R | PASS | — | None |
| brow_raised_L | PASS | — | None |
| brow_raised_R | PASS | — | None |
| eye_L | PASS | board grain 1.4% — art texture, not a defect; 24px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| eye_R | PASS | board grain 1.1% — art texture, not a defect; 64px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_L | PASS | board grain 0.8% — art texture, not a defect; 7px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_R | PASS | board grain 0.6% — art texture, not a defect | None |
| forearm_L | PASS | 13px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_R | PASS | board grain 0.6% — art texture, not a defect; 22px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_L | PASS | board grain 0.8% — art texture, not a defect; 23px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| hand_R | PASS | board grain 0.7% — art texture, not a defect; 9px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| head | PASS | enclosed pocket(s) 5723px, 3264px = layer seat(s), covered in assembly; 29px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| mouth_half | PASS (alpha) — advisory | Part alpha intact. ADVISORY: leaves a 250px seat-coverage gap at the mouth's right corner (head coords [294,227,341,246]) under every compositing semantics tested (layer-over 250 / replace-lower 374 / replace-both 1084). Not an alpha defect — animation-stage item | None — flagged for animation stage |
| mouth_lower | PASS | — | None |
| mouth_open | PASS | Layer-over face assembly: 0 enclosed magenta | None |
| mouth_singing | PASS | Layer-over face assembly: 0 enclosed magenta | None |
| mouth_upper | PASS | — | None |
| shin_L | PASS | 2px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_R | PASS | — | None |
| shirt | PASS | "Pockets" = transparent ring-button centers + placket slit; rest assembly clean | None |
| tail | PASS | 2px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_L | PASS | — | None |
| thigh_R | PASS | 8px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| torso | PASS | Diagnostic "2,505px warm-grey (141,140,133)" DOES NOT EXIST in the full-res torso: exact-color count 0 in current AND backup files — the figure came from the retired adapter derivative. 293px near-white at [372,89,400,112] = ink-bounded white tee point at the arm bay | None |
| upperarm_L | PASS | 105px near-white wedge = ink-bounded tee point at the arm bay | None |
| upperarm_R | PASS | 233px near-white wedge = ink-bounded tee point at the arm bay | None |

### Kimo — `animator-program/studio/rigs/yni-red/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| brow_L | PASS | — | None |
| brow_R | PASS | — | None |
| brow_angled_L | PASS | — | None |
| brow_angled_R | PASS | — | None |
| brow_raised_L | PASS | — | None |
| brow_raised_R | PASS | — | None |
| eye_L | PASS | board grain 1.6% — art texture, not a defect; 25px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| eye_R | PASS | board grain 1.7% — art texture, not a defect | None |
| foot_L | PASS | board grain 2.7% — art texture, not a defect | None |
| foot_R | PASS | board grain 2.9% — art texture, not a defect; 6px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_L | PASS | — | None |
| forearm_R | PASS | — | None |
| hand_L | PASS | — | None |
| hand_R | PASS | — | None |
| head | PASS — repaired | 91px see-through glint sliver in the baked eye (assembly master [366,205,377,222]) — showed as a magenta dot in the eye in every stack containing the head. Remaining pockets are eye/mouth/brow layer seats, covered in assembly | Sliver filled with the head's own eye-white (248,234,212), ring ownership 1.00. Post-repair rest assembly enclosed = 0 |
| mouth_half | PASS | — | None |
| mouth_lower | PASS | board grain 1.2% — art texture, not a defect | None |
| mouth_open | PASS | — | None |
| mouth_singing | PASS | enclosed pocket(s) 610px = layer seat(s), covered in assembly | None |
| mouth_upper | PASS | — | None |
| shin_L | PASS | board grain 1.4% — art texture, not a defect; 1px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_R | PASS | board grain 1.2% — art texture, not a defect; 29px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shirt | PASS | Transparent center strip = the open shirt front; torso shows through by design in assembly | None |
| tail | PASS | board grain 2.4% — art texture, not a defect | None |
| thigh_L | PASS | board grain 2.3% — art texture, not a defect; 8px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_R | PASS | board grain 1.5% — art texture, not a defect | None |
| torso | PASS | Frame torso worn under the open shirt; assembly-verified coherent | None |
| upperarm_L | PASS | — | None |
| upperarm_R | PASS | Slivers + orange fragments = ink-bounded sleeve remainders (his arms are carried by the shirt part) | None |

### Ku — `animator-program/studio/rigs/yni-green/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| brow_L | PASS | — | None |
| brow_R | PASS | — | None |
| brow_angled_L | PASS | — | None |
| brow_angled_R | PASS | — | None |
| brow_raised_L | PASS | — | None |
| brow_raised_R | PASS | — | None |
| eye_L | PASS | board grain 2.6% — art texture, not a defect | None |
| eye_R | PASS | board grain 3.7% — art texture, not a defect | None |
| foot_L | PASS | board grain 6.6% — art texture, not a defect; 1px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_R | PASS | board grain 6.5% — art texture, not a defect | None |
| forearm_L | PASS | board grain 6.2% — art texture, not a defect | None |
| forearm_R | PASS | board grain 3.8% — art texture, not a defect | None |
| hand_L | PASS | board grain 7.8% — art texture, not a defect | None |
| hand_R | PASS | board grain 2.4% — art texture, not a defect | None |
| head | PASS | enclosed pocket(s) 403px, 399px, 137px, 124px = layer seat(s), covered in assembly; board grain 4.9% — art texture, not a defect; 29px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| mouth_half | PASS | board grain 1.2% — art texture, not a defect | None |
| mouth_lower | PASS | board grain 0.7% — art texture, not a defect | None |
| mouth_open | PASS | — | None |
| mouth_singing | PASS | — | None |
| mouth_upper | PASS | — | None |
| shin_L | PASS | board grain 3.4% — art texture, not a defect; 41px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_R | PASS | board grain 3.3% — art texture, not a defect; 12px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shirt | PASS | board grain 2.4% — art texture, not a defect | None |
| tail | PASS — note | 643px detached strip at part [132,4,195,15] lands at the tail root on the hip (master [166,717,229,728]), ~25px from the tail pivot. It is the ONLY copy of those pixels — removing it opens a hole (verified by tail-less assembly) — and sits behind thigh/torso at rest. Mis-zoned but load-bearing and pivot-adjacent | None — NOT cleared (would create the hole the gate exists to prevent) |
| thigh_L | PASS | board grain 5.6% — art texture, not a defect; 43px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_R | PASS | board grain 4.2% — art texture, not a defect; 15px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| torso | PASS | 13,094px "pocket" is the torso's front opening, filled by the shirt part in assembly (rest assembly enclosed = 0) | None |
| upperarm_L | PASS | board grain 4.4% — art texture, not a defect | None |
| upperarm_R | PASS | board grain 1.1% — art texture, not a defect | None |

### Kainoa — `animator-program/studio/rigs/yni-yellow/fullres-v1/`

| Part | Verdict | Defect | Action taken |
|---|---|---|---|
| brow_L | PASS | board grain 6.8% — art texture, not a defect | None |
| brow_R | PASS | board grain 5.3% — art texture, not a defect | None |
| brow_angled_L | PASS | — | None |
| brow_angled_R | PASS | — | None |
| brow_raised_L | PASS | — | None |
| brow_raised_R | PASS | — | None |
| eye_L | PASS | No enclosed components. The assembly glint at this eye was in head/mouth_lower, not this part | None |
| eye_R | PASS | No enclosed components. The assembly glint at this eye was in the head part, not this part | None |
| foot_L | PASS | board grain 4.7% — art texture, not a defect; 7px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| foot_R | PASS | board grain 4.3% — art texture, not a defect; 39px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| forearm_L | PASS | — | None |
| forearm_R | PASS | — | None |
| hand_L | PASS | — | None |
| hand_R | PASS | — | None |
| head | PASS — repaired | 62px see-through glint sliver in the baked eye (assembly master [406,239,412,256]). Remaining pockets (3,108px + 3,080px) are the eye seats, covered by the eye parts in assembly | Sliver filled with the head's own eye-white (252,231,173), ring ownership 1.00 |
| mouth_lower | PASS — repaired | 42px see-through sliver at the part's top rim (assembly master [285,238,291,251]), ring ownership 0.93 | Filled with the part's own bright median (250,241,214) |
| mouth_open | PASS | — | None |
| mouth_singing | PASS | — | None |
| mouth_upper | PASS | 4px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_L | PASS | board grain 2.2% — art texture, not a defect; 19px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shin_R | PASS | board grain 1.6% — art texture, not a defect; 53px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| shirt | PASS | enclosed pocket(s) 105px, 100px, 98px = layer seat(s), covered in assembly; board grain 2.3% — art texture, not a defect; 74px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| tail | PASS | — | None |
| thigh_L | PASS | board grain 4.6% — art texture, not a defect; 37px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| thigh_R | PASS | board grain 2.8% — art texture, not a defect; 2px near-white = ink-bounded art detail (eye shine / teeth / claw / accent), assembly-verified | None |
| torso | PASS | Small holes = button positions / inter-fragment gaps, covered by the shirt part in assembly | None |
| upperarm_L | PASS | board grain 7.2% — art texture, not a defect | None |
| upperarm_R | PASS | board grain 5.4% — art texture, not a defect | None |

## Torso blocker list (structural re-cuts)

**EMPTY — no torso (and no other part) requires a fresh re-cut.** Per-torso evidence:

- **Paka:** grey patch = betting book, genuine art; only defect was a 28px neck-band notch, filled (above).
- **Keone:** the diagnostic's 2,505px warm-grey region does not exist in the full-res torso (exact-color count 0 in current and backup files); it was an artifact of the retired adapter derivative. Near-white at the arm bay is the ink-bounded tee point.
- **Kimo:** frame torso under the open-front shirt; assembly-verified.
- **Ku:** the 13,094px opening is filled by the shirt part in assembly (rest enclosed = 0).
- **Zero:** side/back wrap panels; assembly coherent.
- **Kainoa:** small holes are button positions / inter-fragment gaps covered by the shirt part.

## Adapter set — byte-identical verification

New manifest-only set built at `draft1-payload/rigs-fullres/` from the CURRENT (post-repair) full-res parts: manifests re-declare only the rest part list/order (the engine requires `rest_z_order` to cover `parts` exactly); PNGs copied byte-for-byte, sha256-verified, dimensions checked.

| Character | Source package | Parts | sha256 identical | Dimensions identical |
|---|---|---|---|---|
| Paka | `animator-program/studio/rigs/paka/fullres-v1/` | 20 | 20/20 | 20/20 |
| Zero | `animator-program/studio/rigs/zero/fullres-v1/` | 19 | 19/19 | 19/19 |
| Keone | `animator-program/studio/rigs/yni/fullres-v1/` | 22 | 22/22 | 22/22 |
| Kimo | `animator-program/studio/rigs/yni-red/fullres-v1/` | 22 | 22/22 | 22/22 |
| Ku | `animator-program/studio/rigs/yni-green/fullres-v1/` | 22 | 22/22 | 22/22 |
| Kainoa | `animator-program/studio/rigs/yni-yellow/fullres-v1/` | 22 | 22/22 | 22/22 |

Retired set audit (`draft1-payload/rigs/`, now marked with RETIRED.md): **0/127 byte-identical** to full-res sources — every part was a resampled derivative.

## Advisories (not gate blockers)

1. **keone/mouth_half seat coverage:** 250px gap at the mouth's right corner under every compositing semantics — the part's alpha is intact; this is an animation-stage coverage item.
2. **ku/tail hip strip:** mis-zoned but load-bearing pixels at the tail root; left in place deliberately (removal opens a hole).
3. **Board grain:** quantified per part in the table; left as-is per the paper-doll rule.
4. **Face-variant semantics:** variants layer over the rest mouth/beak set (engine behavior). Replace-mode composites show seat gaps that are not part defects.

## Gate verdict

**GATE OPEN.** All 159 parts pass the alpha check over magenta: zero pinholes remain, the six see-through defects found were filled and re-verified, fringe is decontaminated cast-wide, no part requires a structural re-cut (torso blocker list empty), and the render-consumed adapter set is byte-identical to the full-res art (127/127 sha256-verified). The batch may proceed — on the full-res packages / `rigs-fullres/` adapters only.

Evidence: `magenta-gate/composites/` (contact sheets, assemblies), `magenta-gate/metrics.json`, `draft1-payload/rigs-fullres/checksum-verification.json`, scripts in `magenta-gate/`.
