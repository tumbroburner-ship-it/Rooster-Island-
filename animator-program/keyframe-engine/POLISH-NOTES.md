# Polish pass notes — for the next round (Ryan, 2026-12-30)

Ryan: "maybe we can get a polish on it using our tools the next time around."
Reference he forwarded (standard bulk-editing workflows) mapped to our renderer:

## 1. Shifting values/positions together (animation in the wrong spot or scale)
- Their way: parent null / master peg; select-all in the graph editor and offset the curve; multi-frame editing across a range.
- Our equivalent: per-character placement + scale live in the chain data (vec_chain_data.json placements) and pose tracks — a whole character or block can be offset/scaled by editing the track data once, not frame by frame. The camera guard already adjusts the camera WINDOW only, never the puppet.

## 2. Timing and pacing (too fast / too slow / uneven)
- Their way: scale time in the dope sheet (stretch/compress keyframes proportionally); decimate/simplify curves to strip redundant keys.
- Our equivalent: block durations in POSED3 are data; a scene's timing can be stretched or compressed by scaling its pose-track key times proportionally. Keyframe density in pose tracks can be simplified where a track is over-keyed.

## 3. Smoothing jerky motion (robotic/stuttering between frames)
- Their way: batch-change interpolation from Linear to Bezier/Auto-Bezier (Easy Ease); align curve handles to Auto Clamped/Continuous.
- Our equivalent: the renderer's interpolation between pose keys — switch selected tracks from linear to eased (cubic/Bezier-style) interpolation so velocity flows through keys instead of spiking. Candidate first targets: walk cycles, camera moves, and any block Ryan flags as stiff.

## Standing constraints for the polish round
- Polish happens in the tools (renderer + chain data), not by hand-editing frames.
- FINISH-ON-FINAL-ONLY still holds: the finish pass runs on the Final, not on roughs.
- Ryan sees the current cut first; polish targets come from his notes on it.
