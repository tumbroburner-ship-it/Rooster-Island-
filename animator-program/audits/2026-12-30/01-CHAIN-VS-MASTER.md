# Audit 1 — CHAIN vs MASTER (2026-12-30)

Scope: `animator-program/ANIMATION-MASTER.md` (the law) vs
`animator-program/keyframe-engine/render_ep01_vec.py` (937 lines) +
`vec_chain_data.json`. Read-only; nothing changed.

## Verdict

- **Construction rules: PASS** — the renderer is built the way the Master
  orders: no stills, empty plates only, camera guard wired, mouths gated
  only on FLAP-TRACK, closed camera set, everything else fails loud.
- **Episode coverage: FAIL** — 121 of 176 blocks still fail loud. That is
  the chain working as designed (no silent substitutes), but the episode
  does not render end-to-end. Breakdown in §6.
- **One chain-code defect found:** `RIG_TO_LIB` wires only 8 of the 15
  built packages (§7).

## 1. MAIN RULE — no stills past the sync draft: PASS

- Header states the construction rule (render_ep01_vec.py:25–30): "NO
  STILLS. There is no fallback-still, fallback-slate, fallback-plate,
  gap-fill, or still-as-plate path in this file, by construction."
- Grep for `fallback|slate|gap-fill|still` returns only: the docstring,
  the banned-channels list (line 44), and the still-as-plate *rejection*
  at lines 552–559 — a block's `still` key is consulted only if the file
  is itself a plate inside `studio/backgrounds`; a character still is
  refused with "a character still is not a plate."
- Every unperformable path raises `BlockFail` (class at line 137:
  "Loud, named, and final for that block — never a fallback").

## 2. EMPTY-PLATE RULE: PASS

- Plate comes from `vec_chain_data.json` `block_plates` (159 entries) or
  a backgrounds-dir plate file; no plate → BlockFail (lines 552–559);
  plate file missing on disk → BlockFail (line 561).
- Plate-map consistency with the plate audit: PASS (see Audit 3 — 17
  distinct referenced plates, 0 aspect failures).

## 3. CAMERA FRAMING RULE + closed camera set: PASS

- Closed set at lines 87–88: `{push_in, push_in_deep, pan_left,
  pan_right, hold}`; any other move raises BlockFail (lines 545–549);
  unauthored camera defaults to `hold` and is noted, not invented
  (lines 543–544).
- Guard present and wired: `guard_window()` at line 669 ("adjust the
  WINDOW (never the puppet…)"), pre-pass at lines 786–802 computes each
  subject's real bounds per frame and adjusts, adjustments counted and
  logged into the render log (line 853: `"guard": {"adjusted_frames":
  guard_adj, …}`).

## 4. Mouths gated only on FLAP-TRACK.json: PASS (mechanism) / FAIL (track data)

- `flap_windows()` (lines 384–393) reads only `FLAP-TRACK.json`
  (loaded line 125); `mouth_state_at()` (lines 395–403): open inside a
  window, half within 0.07 s of an edge, closed in dead air. Sole call
  site (line 768) uses the plan's FLAP windows. A dialogue block with no
  FLAP entry fails loud (lines 630–634) — the mouth has "no authority
  to move."
- No synthetic envelope exists: grep finds "envelope" only in the
  banned-channels docstring (line 43). The `math.sin` uses at lines
  366–368 are body bob/tilt idle, not mouth.
- DATA FAIL (not a code defect): the beats audit
  (`keyframe-engine/BEATS-AUDIT-MOUTH-FACE-TONE.md`, on main) found the
  track was authored against the dub stretch, not POSED3 durations —
  only 11 of 72 entries lie fully inside their block; 409.4 s of window
  time is clipped at block edges; 19 dialogue blocks have no entry. The
  chain obeys the track exactly; the track itself needs re-slicing
  before the episode renders honestly.

## 5. Speakers / placements are authored, never invented: PASS

- Speaker with dialogue but no pose track → BlockFail (lines 571–576).
- Depicted rig with no authored placement → BlockFail (lines 619–623).
- Characterless blocks perform only when the script establishes them as
  plate content in `pose_fallback` (lines 583–604); insert/prop blocks
  fail loud (no prop path in the chain yet); ensemble entries naming no
  rig fail loud.

## 6. Coverage (chain verify, re-run this audit): FAIL

`python3 render_ep01_vec.py --verify` → **perform 33, plate-only 7,
vehicle 15, fail 121** (of 176). Fail reasons, bucketed from
`vec-out/verify-report.json`:

| Count | Reason |
|---|---|
| 38 | no authored placement for a depicted rig |
| 26 | rig has no vector package *as wired* (see §7) |
| 22 | speaker has dialogue but no authored pose track |
| 14 | characterless block not established as plate content |
| 10 | insert/prop block (no prop path in the chain) |
| 6 | no empty plate mapped (93/94 cab, 33/34 doorway, 0/1 cold-open, +1) |
| 5 | ensemble entry names no rig |

## 7. DEFECT — RIG_TO_LIB wires only 8 of 15 packages

`render_ep01_vec.py` lines 91–94 map only zero, brine, erv, jackson,
paka, ronrico→ron-rico, dig, cat→country. The packages for mona, town,
ika and the YNI Guyz now exist on disk (Audit 2) but `load_rig()` (lines
216–220) still raises "has no vector-library package" for them. The
package build's A/B verify (in-memory patch only, renderer untouched)
showed wiring the seven mappings moves perform 33 → 37 and clears 19
package-gate failures onto their next desk items (placements, flap
windows). Quicksilver / charley / op genuinely have no packages (no
face sheets exist).

## Fix queue implied

1. Add the seven mappings to `RIG_TO_LIB` (one dict; verified working
   in-memory by the package build).
2. Author the 38 missing placements, then the 22 missing speaker pose
   tracks (desk work, POSED3 side).
3. Re-slice FLAP-TRACK per POSED3 block; add block 18's missing entry.
4. Build the prop/insert path (10 blocks) or rule the inserts' treatment.
5. Commission the 2 missing plates (cab interior, Hut doorway — Gemini
   generation already in flight) and rule the cold-open bed (blocks 0/1).
6. Resolve the 14 "characterless not established" and 5 ensemble entries
   in the script data — author them explicitly or give them tracks.
