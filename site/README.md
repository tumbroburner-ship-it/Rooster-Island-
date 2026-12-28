# Rooster Island — roosterisland.space (static site)

Plain static site. No build step, no framework, no dependencies.
`index.html` + `assets/` is the whole thing — what you see is what ships.

## Deploy on Vercel

**Option A — drag and drop (fastest):**
1. Go to vercel.com → sign in (or create a free account).
2. "Add New…" → "Project" → drag this `site/` folder onto the import screen
   (or use `vercel deploy` from inside this folder with the Vercel CLI).
3. Framework preset: **Other**. Build command: **none**. Output directory: **the folder itself** (root).
4. Deploy. Then in the project: Settings → Domains → add `roosterisland.space`
   (and `www.roosterisland.space`) and point the domain's DNS at Vercel as instructed.

**Option B — Git import:**
1. Push this folder to a GitHub repo (it already lives inside the Rooster Island project tree).
2. Vercel → "Add New…" → "Project" → import the repo.
3. Set the **Root Directory** to `website/site` (if importing the full project repo),
   Framework preset **Other**, no build command, output = root of that directory.
4. Add the custom domain as above.

Any other static host works the same way: upload the folder contents, serve `index.html` at the root.

## What's inside

- `index.html` — the whole front page (hero, signposts, Radio Free Rooster + playable
  jukebox + request line, The Bands, Video Shorts, Bloopers, Mean Roosters, Trading
  Company, Merch, "Which Band Are You?" quiz, footer).
- `assets/audio/` — the masters of record (theme + four YNI Guyz masters), streamed on demand.
- `assets/video/` — web-compressed vertical opener (the 16.8 MB master stays in `social/videos/`).
- `assets/img/` — badge, album covers, band photo, Zero sprite sheet, Trading Company photos.
- `assets/fonts/` — Luckiest Guy (the show's display font), loaded via @font-face.

## Notes

- The Request Line form is front-end only until the station's inbox is wired up;
  submitting shows a holding note rather than sending anything.
- "From the Break" (Gold Stars) and Island Air's audio live on Mixcloud for now —
  the jukebox links out for the Nine Mixes.
- Prices/checkout arrive with the store; the merch shelf carries the three products
  of record with their locked taglines.
