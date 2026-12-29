# Studio folder

Everything the animation pipeline reads lives here, on relative paths,
so a clone of the repo is enough to run.

| Path | What goes here |
|---|---|
| `bible/` | Home for the bible/codex once it is filed. Empty until then. |
| `rigs/` | Rig JSON, part PNG folders, PSDs. Flat layout: `iau.rig.v2.json` next to `iau-parts-v2/`. |
| `props/` | Held objects and `catalog.yaml`. |
| `backgrounds/` | Location plates. |
| `poses/` | Authored action library, one YAML per rig. |
| `formations.yaml` | Authored slots for four or more performers. |
| `camera-moves.yaml` | Authored camera moves. |
| `split-layouts.yaml` | Split-screen layouts. Each panel frames its own performer. |
| `color-variants.yaml` | Shared-rig color variants. |
| `audit/gpu-layout.yaml` | Audit gate for diffusion over rigged layouts. A plain Godot render does not use it. |
| `cast.yaml` | Screenplay names → rigs, aliases, shared rigs. Medium Rare is voice only. |
| `locations.yaml` | Known locations. Unknown ones are reported, not invented. |
| `BOARD.md` | Shared studio job board. |
| `productions/<name>/` | Screenplay, beat sheets, score, voice takes. |

Empty folders keep a README that says what belongs there. Render
caches stay out of git.
