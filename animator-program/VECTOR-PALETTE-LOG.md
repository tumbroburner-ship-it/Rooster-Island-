# VECTOR PALETTE LOG — 2026-12-31

Ryan's order: build the missing `palette.json` files that had the full-res vector
re-trace blocked, then run the re-traces they unblock. **18 characters: Block, Chey,
Chico, Harmony, Honu, Iau, Johnny, Lulu, Manx, Tackle, Unka + the seven band members
(alton, gsbass, gsdrums, gsguitar, gssax, gstbone, gstpt). All 18 PASS.**

**Method (the library's own discipline — no invented colors, no borrowed palettes):**
base palette = `build_library.palette_from_images()` on the character's OWN approved
turnaround board (+ face-parts sheet where one exists) — median-cut extract, union
merge_dist 12, cap 18, the exact function that produced the existing 18 palettes.
Anchor pass (the 2026-12-30 paka/dig anchor discipline, generalized): a rig part earns
an anchor only for pixel mass the base palette does not cover — part pixels >18 (RGB
euclidean) from every entry; a part needs >=5% of its opaque pixels AND >=500 px
uncovered, a sub-cluster >=3% of the part and >=300 px; candidates are merged among
themselves at distance 20 (JPEG/WebP mottle variants of one fill collapse to one
anchor, recorded as the pixel-weighted median) and the palette is capped at 22 total
(existing range 14-20), largest uncovered masses winning; anything the cap dropped is
listed per character below. Builder: `vector-library/_tools/build_missing_palettes.py`.

**Verification per palette:** every entry's nearest-entry pixel share was computed over
the character's pooled full-res part pixels (alpha>=250) and over their board. Result:
**no dead entries** — all 339 entries across the 18 palettes have real sampled pixels
in their own character's art (none below 0.05% on both measures). Coverage (share of
pooled part pixels within distance 12 of the palette) is reported per character; for
calibration, the EXISTING proven palettes score paka 84.31% / dig 81.05% / zero 83.05%
on the same metric, so the new set (60.06-92.73%, median ~82%) sits in the same family —
the remainder is board mottle/anti-alias spread that VTracer snaps to the palette,
exactly as it does for the existing cast.

**Re-trace:** `build_rig_parts_fullres.py` (PALETTE_MAP extended with the 18 identity
mappings) from each character's `fullres-v1` package. **308 SVGs, palette check CLEAN
on every traced part (zero non-palette fills, all 18 characters).** None of the 18 had
prior library rig-parts, so no `rig-parts-720/` move-asides were needed. Trace fidelity
(mean % of pixels off by >16 vs source, over white) runs 8.29-23.71% per character vs
the existing full-res baseline of 8.35% (dig) to 20.89% (mona) — same band. Alpha IoU
means 0.890-0.967 vs existing 0.896-0.951.

**Notes:**
- gsbass `tie` traces at alpha IoU 0.0 because the rig part itself is a 10x19 px sliver
  holding 4 opaque pixels (the visible tie lives in his torso part). The trace is
  faithful to the source part and both of its colors are in the palette; the IoU is a
  render-threshold artifact on a 4-px part, not a trace failure.
- gsdrums has the lowest coverage (60.06%): his gold spangle-star texture is heavy
  small-scale mottle over the red, so more of his pixels sit between palette entries.
  His trace fidelity (22.50% mean) is in the existing band (mona 20.89%).
- Band boards are single-source (turnaround only, no face sheets) and shade softly, so
  their base extracts run small (6-16) and the anchor pass does more of the work —
  every anchor is still sampled from that member's own full-res parts.

## Block (block) — PASS

- Palette: **13 colors** (base 12 + 1 anchors), from 18 full-res parts, 401,567 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch5/block-turnaround-v1.webp, boards-gemini-batch5/block-face-parts-v1.webp + `studio/rigs/block/fullres-v1/parts/`
- Coverage within dist 12: **92.26%** of pooled part pixels.
- Anchors: #ce873b (foot_R+foot_L, dist 48.5).
- Re-trace: **18 SVGs** in `vector-library/block/rig-parts/`, palette check **clean**, fidelity mean 9.69% off>16 (worst part 21.39%), IoU mean 0.967 (min 0.940).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.399% / 54.191%
  - `#1a1a16` — 40.135% / 21.566%
  - `#c86d13` — 13.428% / 6.638%
  - `#34963c` — 18.733% / 9.922%
  - `#070603` — 13.248% / 5.746%
  - `#72b074` — 0.374% / 0.252%
  - `#5b401e` — 0.746% / 0.254%
  - `#668838` — 0.181% / 0.108%
  - `#bc6c15` — 9.9% / 0.224%
  - `#dfc681` — 0.589% / 0.293%
  - `#884e15` — 0.453% / 0.122%
  - `#fdf9e1` — 0.265% / 0.194%
  - `#ce873b` — 1.55% / 0.492%

## Chey (chey) — PASS

- Palette: **22 colors** (base 17 + 5 anchors, 1 candidate(s) dropped at the 22 cap), from 20 full-res parts, 288,859 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch3/chey-turnaround-v1.webp, boards-gemini-batch3/chey-face-parts-v1.webp + `studio/rigs/chey/fullres-v1/parts/`
- Coverage within dist 12: **89.41%** of pooled part pixels.
- Anchors: #261e16 (torso, dist 19.2); #9d582d (tail, dist 25.2); #f8e3c4 (thigh_L, dist 23.3); #f3c337 (foot_L, dist 21.5); #962d0d (beak_open, dist 29.3).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #483b02 (foot_L, 333 px).
- Re-trace: **20 SVGs** in `vector-library/chey/rig-parts/`, palette check **clean**, fidelity mean 10.86% off>16 (worst part 27.17%), IoU mean 0.940 (min 0.817).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 2.05% / 61.37%
  - `#fce3ad` — 0.226% / 0.097%
  - `#a14a10` — 6.349% / 3.065%
  - `#b65d19` — 23.886% / 10.324%
  - `#c14310` — 27.226% / 9.998%
  - `#060905` — 17.969% / 7.057%
  - `#ecb229` — 0.169% / 0.058%
  - `#b06831` — 1.763% / 0.764%
  - `#45230f` — 1.389% / 0.522%
  - `#f8d697` — 0.295% / 0.111%
  - `#feec88` — 1.226% / 0.441%
  - `#febd0e` — 4.496% / 1.379%
  - `#8e461a` — 0.716% / 0.265%
  - `#17150e` — 1.223% / 0.495%
  - `#fcf1aa` — 0.113% / 0.036%
  - `#cb9b39` — 0.402% / 0.149%
  - `#f4cd4a` — 0.396% / 0.13%
  - `#261e16` — 0.922% / 0.204%
  - `#9d582d` — 1.162% / 0.484%
  - `#f8e3c4` — 7.575% / 2.946%
  - `#f3c337` — 0.304% / 0.094%
  - `#962d0d` — 0.144% / 0.012%

## Chico (chico) — PASS

- Palette: **22 colors** (base 17 + 5 anchors, 14 candidate(s) dropped at the 22 cap), from 25 full-res parts, 323,144 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch2/chico-turnaround-v1.jpg, boards-gemini-batch2/chico-face-parts-v1.jpg + `studio/rigs/chico/fullres-v1/parts/`
- Coverage within dist 12: **73.75%** of pooled part pixels.
- Anchors: #383a2f (torso+forearm_L, dist 62.2); #bc423b (tank+comb+shorts+beak_upper, dist 30.7); #9a9790 (torso, dist 93.9); #261e16 (torso, dist 22.0); #827462 (torso, dist 43.4).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #edc258 (beak_open+foot_L+foot_R, 2,521 px); #3f2815 (beak_open+shorts+foot_L+hand_L, 2,474 px); #bfbcb5 (torso, 2,138 px); #feef99 (comb+brow, 2,076 px); #d76a31 (upperarm_R+forearm_R, 1,815 px); #533d24 (forearm_R+foot_R, 1,052 px); #df725e (beak_open, 1,018 px); #796335 (foot_L+brow, 744 px); #3e0e05 (comb, 723 px); #a39163 (foot_R, 479 px); #cc7240 (hand_R, 438 px); #c88a59 (forearm_R, 429 px); #b8a066 (foot_L, 406 px); #d1d0cd (forearm_R, 343 px).
- Re-trace: **25 SVGs** in `vector-library/chico/rig-parts/`, palette check **clean**, fidelity mean 16.36% off>16 (worst part 25.11%), IoU mean 0.941 (min 0.921).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.953% / 62.171%
  - `#d9352c` — 10.111% / 4.624%
  - `#f1932a` — 24.926% / 10.732%
  - `#faf3e6` — 21.914% / 8.6%
  - `#090101` — 8.56% / 2.998%
  - `#270e07` — 3.663% / 1.384%
  - `#fbc240` — 7.849% / 2.05%
  - `#915944` — 1.432% / 0.54%
  - `#e1a14f` — 1.493% / 0.616%
  - `#e35a2b` — 1.823% / 0.881%
  - `#e6c775` — 0.936% / 0.331%
  - `#f6efcc` — 1.106% / 0.403%
  - `#d74a2f` — 0.477% / 0.262%
  - `#bf2d25` — 0.225% / 0.095%
  - `#fcf3b7` — 1.127% / 0.419%
  - `#13110c` — 2.015% / 0.765%
  - `#e19845` — 1.992% / 0.762%
  - `#383a2f` — 3.011% / 0.653%
  - `#bc423b` — 1.143% / 0.526%
  - `#9a9790` — 2.443% / 0.471%
  - `#261e16` — 1.429% / 0.349%
  - `#827462` — 1.37% / 0.368%

## Harmony (harmony) — PASS

- Palette: **22 colors** (base 18 + 4 anchors, 8 candidate(s) dropped at the 22 cap), from 20 full-res parts, 335,839 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch2/harmony-turnaround-v1.jpg, boards-gemini-batch2/harmony-face-parts-v1.jpg + `studio/rigs/harmony/fullres-v1/parts/`
- Coverage within dist 12: **81.32%** of pooled part pixels.
- Anchors: #9baf55 (mouth_open+mouth_half+foot_L+eye_L+hand_R+eye_R, dist 28.6); #db7d6d (mouth_open+mouth_half, dist 64.2); #6c3130 (mouth_open+mouth_half, dist 19.9); #f18c2a (foot_L+foot_R, dist 68.9).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #2d1d0b (foot_L+mouth_open+foot_R, 2,646 px); #e6e09f (mouth_open+mouth_half, 2,214 px); #fbea8d (eye_L+eye_R, 1,578 px); #d69651 (foot_L+foot_R, 1,018 px); #a2b26d (foot_R, 538 px); #d3d3d3 (foot_L, 426 px); #1a1d04 (eye_L, 341 px); #72673c (foot_R, 331 px).
- Re-trace: **20 SVGs** in `vector-library/harmony/rig-parts/`, palette check **clean**, fidelity mean 11.04% off>16 (worst part 20.13%), IoU mean 0.964 (min 0.942).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 1.077% / 58.627%
  - `#b65729` — 13.033% / 5.994%
  - `#94ad39` — 24.305% / 12.601%
  - `#51504c` — 20.894% / 9.526%
  - `#0e0a07` — 8.208% / 3.276%
  - `#e6dc7b` — 6.573% / 2.391%
  - `#36372a` — 1.499% / 0.585%
  - `#899b42` — 0.711% / 0.267%
  - `#ad9341` — 0.253% / 0.156%
  - `#9c5733` — 0.75% / 0.385%
  - `#bcc56e` — 0.741% / 0.222%
  - `#f5f0d1` — 0.671% / 0.31%
  - `#6b4531` — 0.444% / 0.144%
  - `#ebe087` — 5.094% / 0.544%
  - `#020303` — 6.068% / 2.623%
  - `#5a3227` — 0.674% / 0.113%
  - `#919048` — 0.794% / 0.341%
  - `#bf603b` — 0.388% / 0.173%
  - `#9baf55` — 3.721% / 1.192%
  - `#db7d6d` — 1.254% / 0.073%
  - `#6c3130` — 1.832% / 0.011%
  - `#f18c2a` — 1.015% / 0.446%

## Honu (honu) — PASS

- Palette: **21 colors** (base 16 + 5 anchors), from 19 full-res parts, 305,341 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch6/honu-turnaround-v1.webp, boards-gemini-batch6/honu-face-parts-v1.webp + `studio/rigs/honu/fullres-v1/parts/`
- Coverage within dist 12: **82.25%** of pooled part pixels.
- Anchors: #db9e68 (shin_L+shin_R+thigh_L+thigh_R, dist 29.7); #b86b57 (mouth_half+mouth_open, dist 25.6); #735328 (shin_L, dist 19.5); #3c1c1f (mouth_open, dist 20.1); #824c1a (thigh_L, dist 21.7).
- Re-trace: **19 SVGs** in `vector-library/honu/rig-parts/`, palette check **clean**, fidelity mean 17.08% off>16 (worst part 42.42%), IoU mean 0.946 (min 0.915).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 3.037% / 62.156%
  - `#d48644` — 24.914% / 9.713%
  - `#060604` — 18.331% / 8.107%
  - `#27261f` — 29.354% / 10.712%
  - `#13130f` — 6.476% / 2.409%
  - `#49443a` — 1.216% / 0.566%
  - `#ca8d57` — 1.377% / 0.58%
  - `#ab6e38` — 0.711% / 0.298%
  - `#e7d9ca` — 0.609% / 0.273%
  - `#2b2015` — 1.868% / 0.58%
  - `#a26e49` — 1.028% / 0.371%
  - `#ba7640` — 1.961% / 0.752%
  - `#fdf6e3` — 0.223% / 0.156%
  - `#3b362d` — 3.487% / 1.635%
  - `#845431` — 0.709% / 0.206%
  - `#efdabd` — 0.164% / 0.059%
  - `#db9e68` — 1.832% / 0.76%
  - `#b86b57` — 0.992% / 0.059%
  - `#735328` — 0.455% / 0.177%
  - `#3c1c1f` — 0.653% / 0.187%
  - `#824c1a` — 0.602% / 0.245%

## Iau (iau) — PASS

- Palette: **15 colors** (base 14 + 1 anchors), from 14 full-res parts, 244,776 pooled opaque px sampled.
- Sources sampled (own art only): boards-2026-12-29/boar-turnaround-v1.jpg, boards-gemini-batch7/iau-face-parts-v1.webp + `studio/rigs/iau/fullres-v1/parts/`
- Coverage within dist 12: **80.74%** of pooled part pixels.
- Anchors: #51473c (shin_R, dist 23.5).
- Re-trace: **14 SVGs** in `vector-library/iau/rig-parts/`, palette check **clean**, fidelity mean 11.05% off>16 (worst part 22.46%), IoU mean 0.938 (min 0.643).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.476% / 67.079%
  - `#7d4f2c` — 60.565% / 19.951%
  - `#1f160e` — 16.868% / 5.278%
  - `#4b3626` — 5.024% / 1.99%
  - `#f8eec9` — 0.4% / 0.136%
  - `#30271d` — 2.653% / 0.894%
  - `#967458` — 0.651% / 0.231%
  - `#62442c` — 1.561% / 0.496%
  - `#feeebc` — 3.963% / 1.18%
  - `#c3774f` — 1.197% / 0.343%
  - `#41291f` — 1.13% / 0.355%
  - `#7f5b3c` — 2.982% / 1.109%
  - `#fbf6e1` — 0.51% / 0.304%
  - `#e4d9b9` — 1.143% / 0.382%
  - `#51473c` — 0.877% / 0.273%

## Johnny (johnny) — PASS

- Palette: **22 colors** (base 18 + 4 anchors, 9 candidate(s) dropped at the 22 cap), from 14 full-res parts, 186,821 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch6/johnny-turnaround-v1.webp, boards-gemini-batch6/johnny-face-parts-v1.webp + `studio/rigs/johnny/fullres-v1/parts/`
- Coverage within dist 12: **70.77%** of pooled part pixels.
- Anchors: #595a52 (eye_L+shin_R+pompadour+beak_lower+beak_half+beak_open, dist 31.9); #f63b0f (tail+torso, dist 76.9); #fda63b (eye_L+head, dist 42.0); #181800 (tail, dist 24.1).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #2d3435 (pompadour+beak_open, 1,452 px); #29340c (head, 1,318 px); #55a12c (tail+wing_R, 1,267 px); #fb5e11 (eye_L, 1,229 px); #918c86 (shin_R+beak_half, 1,191 px); #a79c93 (shin_R, 793 px); #817b77 (shin_R, 483 px); #bcb2aa (shin_R, 409 px); #e28336 (eye_L, 407 px).
- Re-trace: **14 SVGs** in `vector-library/johnny/rig-parts/`, palette check **clean**, fidelity mean 21.03% off>16 (worst part 33.32%), IoU mean 0.949 (min 0.893).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#fdfdfd` — 4.058% / 75.185%
  - `#212626` — 8.396% / 2.432%
  - `#64ad30` — 32.527% / 9.624%
  - `#378325` — 7.496% / 2.132%
  - `#040503` — 13.127% / 2.934%
  - `#af4929` — 0.936% / 0.264%
  - `#161918` — 5.676% / 1.467%
  - `#568f39` — 1.754% / 0.577%
  - `#2b4328` — 2.144% / 0.522%
  - `#b78454` — 1.183% / 0.257%
  - `#85ae3e` — 0.414% / 0.153%
  - `#e7eddd` — 0.919% / 0.225%
  - `#352622` — 0.497% / 0.123%
  - `#677172` — 6.734% / 0.444%
  - `#fe881d` — 0.989% / 0.293%
  - `#54453a` — 1.092% / 0.258%
  - `#f2f2f0` — 1.777% / 0.734%
  - `#73a945` — 1.001% / 0.251%
  - `#595a52` — 2.89% / 0.552%
  - `#f63b0f` — 3.569% / 0.888%
  - `#fda63b` — 1.368% / 0.281%
  - `#181800` — 1.452% / 0.402%

## Lulu (lulu) — PASS

- Palette: **18 colors** (base 15 + 3 anchors), from 19 full-res parts, 381,110 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch5/lulu-turnaround-v1.webp, boards-gemini-batch5/lulu-face-parts-v1.webp + `studio/rigs/lulu/fullres-v1/parts/`
- Coverage within dist 12: **81.61%** of pooled part pixels.
- Anchors: #28872f (shirt, dist 33.3); #055618 (shirt, dist 48.4); #161614 (mouth_half, dist 22.0).
- Re-trace: **19 SVGs** in `vector-library/lulu/rig-parts/`, palette check **clean**, fidelity mean 12.85% off>16 (worst part 27.45%), IoU mean 0.952 (min 0.875).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.668% / 50.232%
  - `#ffd77e` — 40.995% / 20.579%
  - `#26a738` — 12.689% / 7.559%
  - `#0a0a06` — 18.044% / 6.636%
  - `#fff3ce` — 1.037% / 0.545%
  - `#f1ffe5` — 1.41% / 0.794%
  - `#fbca65` — 8.035% / 4.896%
  - `#4e954a` — 1.924% / 1.034%
  - `#334d24` — 0.863% / 0.365%
  - `#d0c57e` — 1.082% / 0.573%
  - `#f9e7af` — 1.281% / 0.687%
  - `#e2e7b3` — 1.084% / 0.588%
  - `#d0a76d` — 0.7% / 0.334%
  - `#fbf6e5` — 4.793% / 2.712%
  - `#6e512f` — 1.042% / 0.446%
  - `#28872f` — 1.718% / 0.943%
  - `#055618` — 0.824% / 0.481%
  - `#161614` — 1.81% / 0.597%

## Great Manx (manx) — PASS

- Palette: **22 colors** (base 18 + 4 anchors, 6 candidate(s) dropped at the 22 cap), from 19 full-res parts, 303,665 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch2/manx-turnaround-v1.jpg, boards-gemini-batch2/manx-face-parts-v1.jpg + `studio/rigs/manx/fullres-v1/parts/`
- Coverage within dist 12: **71.01%** of pooled part pixels.
- Anchors: #844f82 (muumuu+torso+upperarm_R+forearm_R, dist 20.3); #2c1f1c (muumuu+head+mouth_open, dist 41.6); #865a58 (head+torso+thigh_L, dist 23.6); #da8f47 (head+forearm_R+hand_R+thigh_L+thigh_R+shin_L, dist 23.2).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #dda74a (torso, 2,514 px); #eab78f (head, 2,243 px); #a5755a (torso, 2,053 px); #522d25 (mouth_open, 1,211 px); #da8d6d (mouth_open, 991 px); #faf5a3 (eye_L, 338 px).
- Re-trace: **19 SVGs** in `vector-library/manx/rig-parts/`, palette check **clean**, fidelity mean 16.29% off>16 (worst part 45.14%), IoU mean 0.907 (min 0.744).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.082% / 54.544%
  - `#f9cc33` — 12.935% / 6.238%
  - `#824a96` — 34.066% / 16.782%
  - `#f4bb6d` — 5.083% / 3.091%
  - `#10050b` — 4.02% / 1.514%
  - `#fae1b2` — 12.079% / 4.261%
  - `#d4965c` — 1.472% / 0.508%
  - `#864d6c` — 2.051% / 0.96%
  - `#8f656d` — 1.245% / 0.558%
  - `#f5cc53` — 2.913% / 1.274%
  - `#6a416c` — 1.118% / 0.442%
  - `#fad766` — 0.841% / 0.409%
  - `#f7f2e2` — 0.32% / 0.259%
  - `#f1b060` — 1.493% / 0.815%
  - `#030303` — 2.42% / 0.993%
  - `#fbe7c2` — 1.076% / 0.434%
  - `#c18559` — 1.602% / 0.681%
  - `#e1b57e` — 3.023% / 1.33%
  - `#844f82` — 4.164% / 1.839%
  - `#2c1f1c` — 2.968% / 0.781%
  - `#865a58` — 2.69% / 1.25%
  - `#da8f47` — 2.338% / 1.036%

## Tackle (tackle) — PASS

- Palette: **16 colors** (base 11 + 5 anchors), from 19 full-res parts, 378,123 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch5/tackle-turnaround-v1.webp, boards-gemini-batch5/tackle-face-parts-v1.webp + `studio/rigs/tackle/fullres-v1/parts/`
- Coverage within dist 12: **92.73%** of pooled part pixels.
- Anchors: #c26615 (mouth+foot_R+foot_L, dist 19.8); #281109 (mouth_open+mouth, dist 20.9); #a54334 (mouth_open, dist 42.7); #ce8743 (mouth+foot_R+foot_L, dist 57.5); #fff0a3 (head, dist 37.1).
- Re-trace: **19 SVGs** in `vector-library/tackle/rig-parts/`, palette check **clean**, fidelity mean 9.77% off>16 (worst part 26.60%), IoU mean 0.961 (min 0.927).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 2.566% / 60.59%
  - `#181914` — 43.814% / 19.89%
  - `#2e7d30` — 12.859% / 7.952%
  - `#b05d14` — 8.984% / 0.561%
  - `#070804` — 17.744% / 6.35%
  - `#8eae7d` — 0.435% / 0.222%
  - `#727227` — 0.27% / 0.113%
  - `#245625` — 0.335% / 0.163%
  - `#fcf7e5` — 0.253% / 0.172%
  - `#e8d5ae` — 0.248% / 0.133%
  - `#70381b` — 0.478% / 0.103%
  - `#c26615` — 8.355% / 3.03%
  - `#281109` — 1.411% / 0.164%
  - `#a54334` — 0.6% / 0.015%
  - `#ce8743` — 1.145% / 0.314%
  - `#fff0a3` — 0.505% / 0.228%

## Unka (unka) — PASS

- Palette: **22 colors** (base 18 + 4 anchors, 10 candidate(s) dropped at the 22 cap), from 22 full-res parts, 408,986 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch7/unka-rhamen-turnaround-v1.webp, boards-gemini-batch7/unka-rhamen-face-parts-v1.webp + `studio/rigs/unka/fullres-v1/parts/`
- Coverage within dist 12: **75.0%** of pooled part pixels.
- Anchors: #cf8348 (upperarm_R+shin_L+forearm_L+thigh_R+thigh_L+upperarm_L+hand_L, dist 19.9); #724013 (shin_L+shin_R+forearm_L+thigh_L+hand_R+thigh_R, dist 36.7); #a48a74 (head, dist 39.8); #57554d (head, dist 27.7).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #ab6d39 (torso+hand_R+thigh_L+shin_L, 3,828 px); #f1c092 (shin_L+shin_R+forearm_L+upperarm_L+hand_R+thigh_R+thigh_L, 3,718 px); #c2b398 (head, 2,807 px); #895323 (shin_R+upperarm_L+hand_L, 2,135 px); #411f00 (shin_R+shin_L+hand_L, 1,848 px); #a1612a (forearm_L+thigh_R, 1,231 px); #895b32 (shin_L, 831 px); #97683c (shin_R, 754 px); #fee496 (mouth_open, 496 px); #cb9366 (hand_R, 365 px).
- Re-trace: **22 SVGs** in `vector-library/unka/rig-parts/`, palette check **clean**, fidelity mean 23.71% off>16 (worst part 43.78%), IoU mean 0.932 (min 0.625).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 3.033% / 49.22%
  - `#34322a` — 6.061% / 3.984%
  - `#e08e4d` — 20.602% / 8.956%
  - `#26241c` — 13.954% / 7.609%
  - `#ec9c5a` — 9.758% / 5.532%
  - `#6f5136` — 1.503% / 0.69%
  - `#030301` — 8.827% / 4.888%
  - `#be7a42` — 3.953% / 1.442%
  - `#120e09` — 10.148% / 5.232%
  - `#f2ae73` — 2.331% / 1.203%
  - `#857665` — 1.03% / 0.726%
  - `#513720` — 1.235% / 0.672%
  - `#cea47c` — 1.321% / 0.768%
  - `#f3ebdf` — 0.558% / 0.393%
  - `#eedbaa` — 1.57% / 0.771%
  - `#4c3d2e` — 1.096% / 0.768%
  - `#6f6252` — 0.766% / 0.559%
  - `#29170f` — 2.95% / 1.615%
  - `#cf8348` — 5.052% / 2.306%
  - `#724013` — 2.112% / 1.202%
  - `#a48a74` — 1.124% / 0.727%
  - `#57554d` — 1.018% / 0.735%

## Toaster Alton (alton) — PASS

- Palette: **11 colors** (base 9 + 2 anchors), from 15 full-res parts, 377,482 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/toaster-alton-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/alton/fullres-v1/parts/`
- Coverage within dist 12: **89.4%** of pooled part pixels.
- Anchors: #ffefa1 (head, dist 52.0); #fae7c3 (thigh_L, dist 20.3).
- Re-trace: **15 SVGs** in `vector-library/alton/rig-parts/`, palette check **clean**, fidelity mean 10.52% off>16 (worst part 16.61%), IoU mean 0.953 (min 0.852).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 4.137% / 53.551%
  - `#ffefd5` — 57.304% / 26.237%
  - `#d99f5b` — 3.6% / 2.181%
  - `#23211a` — 7.014% / 4.305%
  - `#090a05` — 15.605% / 7.286%
  - `#443929` — 3.474% / 1.89%
  - `#937b5b` — 1.501% / 0.731%
  - `#161510` — 4.089% / 2.137%
  - `#d9c5a6` — 1.324% / 0.623%
  - `#ffefa1` — 0.748% / 0.331%
  - `#fae7c3` — 1.205% / 0.728%

## Gold Stars Bass (gsbass) — PASS

- Palette: **7 colors** (base 6 + 1 anchors), from 14 full-res parts, 373,217 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-bass-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gsbass/fullres-v1/parts/`
- Coverage within dist 12: **87.66%** of pooled part pixels.
- Anchors: #3c3a2e (thigh_L, dist 50.2).
- Re-trace: **14 SVGs** in `vector-library/gsbass/rig-parts/`, palette check **clean**, fidelity mean 9.40% off>16 (worst part 16.30%), IoU mean 0.890 (min 0.000).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.56% / 52.024%
  - `#1b1c17` — 54.625% / 27.969%
  - `#dfcfad` — 7.018% / 3.871%
  - `#060905` — 24.538% / 10.626%
  - `#f8e6ba` — 10.014% / 4.268%
  - `#918c7b` — 1.627% / 0.597%
  - `#3c3a2e` — 1.616% / 0.645%

## Gold Stars Drums (gsdrums) — PASS

- Palette: **22 colors** (base 10 + 12 anchors), from 13 full-res parts, 267,998 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-drums-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gsdrums/fullres-v1/parts/`
- Coverage within dist 12: **60.06%** of pooled part pixels.
- Anchors: #fdc512 (torso+head+shin_R+shin_L, dist 95.0); #feea91 (head+torso+upperarm_R, dist 39.0); #a1251f (tail+upperarm_R+hand_R+forearm_L, dist 25.0); #032b50 (torso, dist 82.7); #b82e26 (torso+upperarm_L, dist 25.8); #dca049 (torso+forearm_L, dist 36.8); #881c0c (torso, dist 26.9); #edb56f (tail+upperarm_L, dist 39.5); #ffedb7 (tail, dist 38.1); #efaa45 (hand_R+shin_R, dist 21.4); #c94f30 (upperarm_R, dist 38.4); #e9d8d7 (shin_R, dist 44.4).
- Re-trace: **13 SVGs** in `vector-library/gsdrums/rig-parts/`, palette check **clean**, fidelity mean 22.50% off>16 (worst part 61.49%), IoU mean 0.954 (min 0.932).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#fffdfc` — 5.615% / 66.954%
  - `#0e0a05` — 20.878% / 7.424%
  - `#b21517` — 27.616% / 10.477%
  - `#f8db6e` — 0.891% / 0.288%
  - `#d81309` — 4.038% / 1.675%
  - `#c1893f` — 1.101% / 0.395%
  - `#7d282a` — 1.406% / 0.511%
  - `#250301` — 2.469% / 0.877%
  - `#44130e` — 1.799% / 0.643%
  - `#9b090d` — 15.459% / 4.194%
  - `#fdc512` — 3.812% / 1.389%
  - `#feea91` — 2.766% / 0.841%
  - `#a1251f` — 2.299% / 0.809%
  - `#032b50` — 1.31% / 0.588%
  - `#b82e26` — 2.082% / 0.79%
  - `#dca049` — 0.613% / 0.199%
  - `#881c0c` — 1.29% / 0.443%
  - `#edb56f` — 0.922% / 0.304%
  - `#ffedb7` — 0.851% / 0.281%
  - `#efaa45` — 1.138% / 0.301%
  - `#c94f30` — 0.857% / 0.314%
  - `#e9d8d7` — 0.787% / 0.304%

## Gold Stars Guitar (gsguitar) — PASS

- Palette: **21 colors** (base 8 + 13 anchors), from 14 full-res parts, 293,147 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-guitar-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gsguitar/fullres-v1/parts/`
- Coverage within dist 12: **83.58%** of pooled part pixels.
- Anchors: #c82216 (torso+thigh_R+prop+forearm_R+hand_R, dist 23.7); #fef5e4 (torso+head+prop+thigh_R+hand_R, dist 29.1); #211f19 (torso+head+thigh_R+upperarm_L+thigh_L+forearm_R+shin_L, dist 18.7); #bdae92 (head+prop, dist 56.0); #908166 (head, dist 26.0); #756a5c (torso+shin_L, dist 37.0); #f8c25c (shin_R+shin_L, dist 44.2); #fccd6e (shin_L+shin_R, dist 21.9); #6c5349 (thigh_R, dist 31.2); #dbc69a (upperarm_L, dist 28.4); #e9d9af (shin_L, dist 19.9); #e9b34f (shin_L, dist 24.9); #4e453d (hand_R, dist 35.2).
- Re-trace: **14 SVGs** in `vector-library/gsguitar/rig-parts/`, palette check **clean**, fidelity mean 10.97% off>16 (worst part 20.21%), IoU mean 0.935 (min 0.735).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 0.79% / 65.374%
  - `#2c2a24` — 39.929% / 14.854%
  - `#0a0a07` — 20.318% / 6.842%
  - `#f0c887` — 3.337% / 1.276%
  - `#dbceb8` — 4.468% / 1.79%
  - `#b02014` — 0.6% / 0.441%
  - `#a78c6b` — 0.492% / 0.143%
  - `#ecdfc5` — 0.72% / 0.278%
  - `#c82216` — 6.283% / 1.519%
  - `#fef5e4` — 5.015% / 1.268%
  - `#211f19` — 9.443% / 3.555%
  - `#bdae92` — 1.904% / 0.464%
  - `#908166` — 0.953% / 0.229%
  - `#756a5c` — 0.674% / 0.216%
  - `#f8c25c` — 0.706% / 0.292%
  - `#fccd6e` — 0.67% / 0.246%
  - `#6c5349` — 0.593% / 0.16%
  - `#dbc69a` — 0.553% / 0.144%
  - `#e9d9af` — 0.652% / 0.224%
  - `#e9b34f` — 0.657% / 0.31%
  - `#4e453d` — 1.243% / 0.373%

## Gold Stars Sax (gssax) — PASS

- Palette: **22 colors** (base 11 + 11 anchors), from 14 full-res parts, 425,833 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-sax-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gssax/fullres-v1/parts/`
- Coverage within dist 12: **81.14%** of pooled part pixels.
- Anchors: #f6b51f (prop+torso+upperarm_L, dist 30.0); #1d1e19 (torso+forearm_R+upperarm_L, dist 22.2); #3c392d (shin_R+shin_L, dist 26.7); #e4b060 (head, dist 21.4); #392701 (prop, dist 26.7); #e9a716 (prop, dist 21.1); #eec55a (prop, dist 23.7); #ce9012 (prop, dist 35.7); #d0b583 (shin_L+shin_R+hand_L, dist 35.6); #757366 (shin_R+shin_L, dist 46.7); #020100 (shin_R, dist 19.2).
- Re-trace: **14 SVGs** in `vector-library/gssax/rig-parts/`, palette check **clean**, fidelity mean 12.58% off>16 (worst part 23.80%), IoU mean 0.931 (min 0.707).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 1.406% / 50.67%
  - `#f3c271` — 30.712% / 14.166%
  - `#fbdca2` — 23.115% / 14.2%
  - `#e6a93e` — 3.141% / 1.828%
  - `#0c0e0a` — 12.919% / 6.326%
  - `#f7bb3c` — 0.572% / 0.298%
  - `#302a1a` — 0.381% / 0.247%
  - `#d4a755` — 1.21% / 0.874%
  - `#71613b` — 1.555% / 0.59%
  - `#eacb8e` — 2.15% / 1.021%
  - `#faecc8` — 1.077% / 0.558%
  - `#f6b51f` — 4.045% / 1.559%
  - `#1d1e19` — 2.768% / 0.712%
  - `#3c392d` — 1.961% / 0.996%
  - `#e4b060` — 1.103% / 0.782%
  - `#392701` — 1.376% / 0.407%
  - `#e9a716` — 1.273% / 0.549%
  - `#eec55a` — 0.749% / 0.351%
  - `#ce9012` — 0.854% / 0.287%
  - `#d0b583` — 1.041% / 0.538%
  - `#757366` — 0.894% / 0.488%
  - `#020100` — 5.698% / 2.555%

## Gold Stars Trombone (gstbone) — PASS

- Palette: **22 colors** (base 16 + 6 anchors, 12 candidate(s) dropped at the 22 cap), from 15 full-res parts, 294,798 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-trombone-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gstbone/fullres-v1/parts/`
- Coverage within dist 12: **67.28%** of pooled part pixels.
- Anchors: #e6b06e (head, dist 29.6); #c68c47 (head+hand_R, dist 24.2); #3d311a (head+torso+hand_R, dist 18.5); #a45902 (torso+prop, dist 65.4); #d88002 (prop, dist 36.1); #fce698 (head, dist 28.0).
- Dropped at cap (smaller uncovered masses, snapped by VTracer): #e7c096 (head, 4,073 px); #fec240 (prop+prop_slide, 3,030 px); #eea20d (prop_slide, 2,016 px); #bd8d58 (hand_R, 1,920 px); #ceb21e (upperarm_L, 1,272 px); #fbb61a (upperarm_L, 890 px); #c88310 (prop_slide, 882 px); #956831 (hand_R, 862 px); #4e4b41 (shin_R+shin_L, 854 px); #e8d9a0 (prop_slide, 712 px); #d9d8d7 (upperarm_L, 579 px); #d7c3a5 (shin_R, 406 px).
- Re-trace: **15 SVGs** in `vector-library/gstbone/rig-parts/`, palette check **clean**, fidelity mean 13.21% off>16 (worst part 25.43%), IoU mean 0.951 (min 0.865).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#ffffff` — 4.895% / 64.648%
  - `#977f65` — 23.183% / 10.937%
  - `#dcb789` — 5.567% / 2.091%
  - `#ecd6b9` — 4.516% / 1.814%
  - `#040502` — 20.616% / 5.413%
  - `#74624c` — 8.272% / 2.663%
  - `#f7b82d` — 4.27% / 1.407%
  - `#d69e4b` — 0.512% / 0.283%
  - `#d18824` — 0.645% / 0.111%
  - `#433a29` — 2.322% / 0.898%
  - `#b4946e` — 2.101% / 0.896%
  - `#1e1d15` — 3.832% / 1.38%
  - `#806e59` — 2.726% / 1.392%
  - `#785932` — 1.115% / 0.406%
  - `#f4d385` — 0.577% / 0.237%
  - `#f9f6e9` — 0.501% / 0.234%
  - `#e6b06e` — 3.812% / 1.912%
  - `#c68c47` — 3.863% / 1.473%
  - `#3d311a` — 0.745% / 0.299%
  - `#a45902` — 2.296% / 0.335%
  - `#d88002` — 2.866% / 0.926%
  - `#fce698` — 0.766% / 0.245%

## Gold Stars Trumpet (gstpt) — PASS

- Palette: **19 colors** (base 9 + 10 anchors), from 14 full-res parts, 226,591 pooled opaque px sampled.
- Sources sampled (own art only): boards-gemini-batch16-band/goldstars-trumpet-fullbody-turnaround-v1-CANDIDATE.webp + `studio/rigs/gstpt/fullres-v1/parts/`
- Coverage within dist 12: **83.76%** of pooled part pixels.
- Anchors: #f9cd25 (head+prop, dist 78.5); #1a1813 (head+torso, dist 27.2); #f0ead6 (head+shin_L, dist 21.9); #424848 (shin_L+shin_R, dist 24.8); #f2b518 (prop, dist 28.2); #c9900a (prop, dist 57.0); #f4d65d (prop, dist 32.6); #423609 (prop, dist 42.8); #d9b74a (prop, dist 32.3); #e0ded5 (shin_R, dist 20.0).
- Re-trace: **14 SVGs** in `vector-library/gstpt/rig-parts/`, palette check **clean**, fidelity mean 8.29% off>16 (worst part 17.87%), IoU mean 0.951 (min 0.856).
- Entry shares (% of pooled part pixels / % of board pixels, nearest entry):
  - `#fffdfc` — 1.797% / 67.472%
  - `#34383b` — 43.248% / 16.323%
  - `#090805` — 18.447% / 4.985%
  - `#cba460` — 4.432% / 1.697%
  - `#ede0c3` — 7.859% / 2.332%
  - `#ddb56a` — 4.565% / 1.361%
  - `#eacb7a` — 1.709% / 0.963%
  - `#76694c` — 1.416% / 0.436%
  - `#2a2c2b` — 1.025% / 0.361%
  - `#f9cd25` — 2.927% / 0.519%
  - `#1a1813` — 3.693% / 1.013%
  - `#f0ead6` — 1.22% / 0.367%
  - `#424848` — 3.421% / 1.051%
  - `#f2b518` — 1.614% / 0.352%
  - `#c9900a` — 0.571% / 0.147%
  - `#f4d65d` — 0.444% / 0.134%
  - `#423609` — 0.565% / 0.161%
  - `#d9b74a` — 0.225% / 0.06%
  - `#e0ded5` — 0.822% / 0.268%

**Total: 18/18 palettes built and verified, 308 full-res SVGs traced, palette check clean on every part.**
