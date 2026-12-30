# Push manifest — block-55 fixes + underlap tool (2026-12-30)

All files are staged under `animator-program/repo-push-staging/` in repo
layout. Push to GitHub main (repo tumbroburner-ship-it/Rooster-Island-,
browser web upload, batches of ≤40 files), verify each live on main.

## Commit 1 — "Zero: arm layer above body, face palette anchors, underlap completion, sleeve carry (block 55 fixes)"

FOUR defects fixed (Ryan's proof review): (1) arm layer — both wing
chains moved above shirt+necklace in the rest z-order; (2) face —
palette anchors; (3) dark spot — underlap completion; (4) SLEEVE
CARRY — the sleeves were cut out of the shirt part along the shoulder
seam and moved into the upperarm parts (R 9,457 px, L 6,926 px of
Ryan's own shirt pixels, relocated not repainted) so shoulder,
sleeve and arm rotate as one unit; the torso is floored under the
vacated sleeve footprint (narrow armhole band in chest cream +
shoulder-slope extension; torso completion total now 28,246 px).
Offer-pose (−56°) silhouette loss in the R shoulder disc: 225 → 7 px.

| Repo path | Source (local) |
|---|---|
| animator-program/studio/rigs/zero.rig.v2.json | animator-program/studio/rigs/zero/zero.rig.v2.json (21 parts incl. beak_half/beak_open; arms above shirt in rest z-order; sleeve-carry + completion bookkeeping in notes; bboxes/pivots/pixels updated for torso/upperarms/shirt) |
| animator-program/studio/rigs/zero-parts-v2/torso.png | animator-program/studio/rigs/zero/parts/torso.png (underlap completion + sleeve armhole/shoulder floor, 42,356 alpha px) |
| animator-program/studio/rigs/zero-parts-v2/upperarm_R.png | animator-program/studio/rigs/zero/parts/upperarm_R.png (completion + the R sleeve, bbox grown to [178,286,302,549]) |
| animator-program/studio/rigs/zero-parts-v2/upperarm_L.png | animator-program/studio/rigs/zero/parts/upperarm_L.png (completion + the L sleeve, bbox grown to [434,312,531,525]) |
| animator-program/studio/rigs/zero-parts-v2/shirt.png | animator-program/studio/rigs/zero/parts/shirt.png (sleeves cut out along the shoulder seam; armholes remain) |
| animator-program/vector-library/zero/palette.json | +3 of Zero's own colors sampled from his card: #fae5a9 eye yellow, #6d5f52 beak grey, #faaa3b crest orange |
| animator-program/vector-library/zero/rig-parts/head.svg | re-traced with corrected palette (eye census vs card: 0.00% orange in both eye boxes) |
| animator-program/vector-library/zero/rig-parts/beak.svg | re-traced |
| animator-program/vector-library/zero/rig-parts/beak_half.svg | re-traced |
| animator-program/vector-library/zero/rig-parts/beak_open.svg | re-traced |
| animator-program/vector-library/zero/rig-parts/crest.svg | re-traced (fidelity 30.9% → 14.2% off) |
| animator-program/vector-library/zero/rig-parts/necklace.svg | re-traced |
| animator-program/vector-library/zero/rig-parts/torso.svg | re-traced from painted part |
| animator-program/vector-library/zero/rig-parts/upperarm_R.svg | re-traced from painted part (incl. sleeve) |
| animator-program/vector-library/zero/rig-parts/upperarm_L.svg | re-traced from painted part (incl. sleeve) |
| animator-program/vector-library/zero/rig-parts/shirt.svg | re-traced from the cut shirt part |
| animator-program/vector-library/zero/rig-parts-stats.json | refreshed by build_rig_parts for all 21 parts |

## Commit 2 — "Underlap completion + sleeve-carry tool (generalized Zero fixes)"

| Repo path | Source (local) |
|---|---|
| animator-program/vector-library/_tools/inpaint_underlap.py | same local path — modes: --dry-run / --apply (measured underlap paint + re-trace), --apply --carry-sleeves (garment-sleeve → upperarm carry + armhole floor, run before the underlap plan), --palette-check (unanchored modal colors — the face-defect class). Cast carry detection verified: ronrico shirt sleeves 8,247 L / 5,424 R px; bare-armed characters (dig, brine, paka, erv, cat, jackson) correctly skip. |

## After both commits are live on main — pod session (cheap pod 0j1j2fgzumo9df)

1. Start pod (POST https://api.runpod.io/v2/pods/0j1j2fgzumo9df/action {"action":"start"}; key from ~/.runpod/config.toml at runtime, never logged). SSH via the ONE shared master (socket ~/workspace/.pod-ssh.sock, UserKnownHostsFile=~/workspace/.pod-known-hosts; endpoint root@63.141.33.201 -p 22046 via the socat egress-proxy route, credentials parsed from $http_proxy at runtime).
2. On the pod: git pull (or re-clone) the repo; rebuild the renderer's expected layout (studio/rigs/<char>/ folders from the flat repo rig JSONs); copy hut-x-change-interior-v1.webp up if the clone lacks it; restore the Luckiest Guy font path the POSED3 config points at; pip install cairosvg vtracer if missing.
3. FIRST re-render block 55 with render_ep01_vec.py --only 55 and pull block-0055.mp4 + frames at t=0.5/1.7/2.8/3.8 plus two extra frames at the wing's widest displacement (t≈1.0 and t≈3.3, offer held) to animator-program/keyframe-engine/proof-block/ (overwrite). Verify ALL FOUR: arm above shirt; face matches card (eyes yellow, no slash); no dark spot at the wing pivot in ANY frame; the red sleeve RIDES WITH the raised arm (sleeve sits on the arm's root, rotated with it — not left on the torso).
4. THEN the cast pass: run `vector-library/_tools/inpaint_underlap.py --apply --carry-sleeves` on the pod (carry first, then the measured underlap paint + re-trace, in place inside the clone), commit the changed files from the pod clone's diff list, and push them back in ≤40-file batches via the browser flow (parent step) — or leave the clone's diff on the pod and hand the changed-file list back for the browser push. NOTE from the palette check: brine's cream anchor is off her art (#ffeeba vs palette #e4d8b3, dist² 1262) and cat/ronrico/jackson eye yellows are moderately unanchored — the apply only re-traces parts it paints, so no new damage, but an art-sampled anchor pass for those characters is the recommended follow-up (the Zero face fix pattern).
5. STOP the pod in the same session. Report pod minutes + cost.
