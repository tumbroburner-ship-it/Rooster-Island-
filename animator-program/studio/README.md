# Studio folder

Everything the animation pipeline reads lives here, on relative paths,
so a clone of the repo is enough to run.

| Path | What goes here |
|---|---|
| `rigs/` | Rig JSON, part PNG folders, PSDs. Flat layout: `iau.rig.v2.json` next to `iau-parts-v2/`. |
| `props/` | Held objects and set dressing. |
| `backgrounds/` | Location plates. |
| `poses/` | Authored action library, one YAML per rig. |
| `cast.yaml` | Screenplay names → rigs, aliases, shared rigs. Medium Rare is voice only. |
| `locations.yaml` | Known locations. Unknown ones are reported, not invented. |
| `BOARD.md` | Shared studio job board. |
| `productions/<name>/` | Screenplay, beat sheets, optional audio. |

Empty folders keep a README that says what belongs there. Render
caches stay out of git.
