# Live-band performance method

Lessons from the Showstopper rough cut (Dec 29, 2026). The working example is
`studio/productions/showstopper-v3/build_v5.py`. These steps are not `ri.py` commands yet.

## Order of work
1. Soundtrack breakdown: beat grid, song sections, vocal windows.
2. Shot plan: wide, two-shot, single, and split-screen coverage, with the singers for each shot.
3. Layout: one locked stage layout. Every camera is a crop of that same layout.
4. Key poses for each performer.
5. Animatic or still check. Confirm layer order before rendering.
6. In-betweens and overlap.
7. Mouths.
8. Godot render.
9. Finishing.

A solid rough with correct layers comes before extra polish. Ask Ryan before extra passes.

## Staging and layers
- Back row (drums, keys) sits higher and smaller than the front row (bass, guitar) and draws first.
- Guitar and bass are parented to the torso. The fretting arm draws behind the instrument and stays locked so the hand holds the neck. The strumming arm draws in front.
- The drum kit draws in front of the body and behind the arms. Each stick is parented to its forearm.
- Keys can flank the player, one per hand.
- Microphones are separate props aimed beside each mouth.
- Use Ryan's supplied art for the stage and instruments.

## Motion
- Drive all motion from global song time so it stays continuous across cuts.
- Give each section an energy level and ease between sections.
- Offset each performer's sway, and delay the head and tail slightly for overlap.
- Lock playing motions to the beat grid.

## Mouths and faces
- Faces are swapped as layer states parented to the head, keeping every other prop and its order.
- `vocal_sync.py` estimates the vocal from the mixed track. Use an isolated vocal stem when one exists, because instruments leak into the estimate.
- Warping baked-in mouths with OpenCV gave only subtle changes. Get separately drawn mouths and expressions, registered to the same head.

## Cutting and finishing
- Mostly hard cuts. Save 0.5 s dissolves for major section changes and render the extra tail frames for them.
- Finishing runs in Godot (`godot-rigs/src/main.gd`): light grade, warm light pools per performer, soft vignette. Keep the ambient tint light and check a still first. Turn the vignette off on split-screen panels. Skip shake, hit stop, and smears for music.
- Render new versions beside old ones with their own output names.

## Rigs
Cutting Zero apart from one finished drawing, redrawing him procedurally, and splitting him with See-through were rejected. Prefer parts drawn separately from the start, and prove the approach on one character first. Don't alter approved art without Ryan's OK.
