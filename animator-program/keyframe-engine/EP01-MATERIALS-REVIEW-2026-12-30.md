# EP01 — Paka's Gambit: production materials review (handed to Muse by Ryan, 2026-12-30)

Scope: beats file (ep01-claude-beats.json), keyframe script (ep01-keyframe-script.json), format spec, camera-mapping audit (CAMERA-MAPPING-50.md). NOTE: this review covers the 161-block keyframe script; the chain being fixed runs the POSED3 script (176 blocks) derived from it.

## Summary of record
- Beats: 152 beats, scenes 0–7. Cameras mostly valid (hold ×102); 50 generic values outside the renderer closed set (push ×27, pan ×23).
- Keyframe script: rooster-island/keyframe-script@1, 161 blocks; 151 gap blocks (~851s) at the time of the review — pre-POSED3 state.
- Format: beats@1 → keyframe-script@1. Timing = dialogue words ÷ 2.5 w/s + action seconds (floor 3s). Pose inference keyword-based, additive.
- Camera audit: the 50 generic cameras are a Python-pass mapping TODO, not a beats failure. Mapping already applied in the keyframe script: push → push_in (no beat calls for push_in_deep); pan → pan_left/pan_right per staging/travel/eyeline (predominantly pan_right in chase/flotilla). Renderer closed set: push_in / push_in_deep / pan_left / pan_right / hold. Full 50-beat mapping table is in the original review text (chat, 2026-12-30 11:09 HST) and in CAMERA-MAPPING-50.md.

## Open items (Ryan's calls — unchanged, already tracked)
- Morning vs. evening (beat 0.2 + cross-ref 2.2).
- Eleven vs. midnight (2.29, 3.9, 3.10). V3 text kept.
- Unmarked findings: beat 4.17 exercises optional P4-3 without marker; beat 7.4 hook wording question lacks the [OPEN — Ryan] marker.

## Claude staging fixes (reversible, inside V3)
3.15, 3.18, 3.19, 3.22, 3.23, 4.21, 4.22, 4.26, 5.9, 5.10 — slapstick/chase elaborations only.

## Muse's note on receipt
Folded into the fix-all work: the new vector-chained renderer speaks the closed camera vocabulary and reuses this mapping — it does not re-derive it. The review's closing offer of still-generation prompts is not taken up: no stills past the sync draft (MAIN RULE).
