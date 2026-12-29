# Local Vibe Check: 5 Best Toy Stores in Los Angeles (2026)

A 2:28 countdown and a 1:00 reel. The order follows the request: #5 Tom's Toys, #4 Puzzle Zoo, #3 Toyz in the Box,
#2 Kip's Toyland and the top pick, #1 Loomey's Toys (Palisades Village and Laguna Beach). The second half is the Loomey's
story: lost in the Palisades Fire, home again in November 2026. No star ratings, reviews or prices appear anywhere.

Footage (from the three Facebook reels in the request, silent except the interview):
- facebook.com/share/r/1DC8NTNAjW (Palisades Village, 2026-11-15) and facebook.com/share/r/1Fbm4a1sdm (Palisades Village,
  2026-12-23): awning, balloons, ribbon cutting, mural, shelves, stuffed animals, mice, books, NeeDohs, gift bag.
- facebook.com/share/r/1DapfyV6C6 (Rick Caruso, 2026-08-08): the interview with owner Amanda Rastegar (`bite.mp4`,
  `r-bite.mp4`, with its own burned-in captions). Both clips open on the "Every town needs" caption and end before the next
  sentence's caption appears; the picture eases to a stop there while the scene changes.
- Everything else is a camera move over a photo. `puzzle.mp4` and `r-puzzle.mp4` assemble the Puzzle Zoo aisle as a jigsaw.
- Cuts in `hook.mp4` and `hook-reel.mp4` land on the music (120 BPM, a cut every half second or full second).

Photos: the shops' own websites, except the Puzzle Zoo aisle (wheretobuypuzzles.com, a store directory). Toyz in the Box is
shown with product photos from its online shop. `loomeys-gift-wrap.jpg` is the store's own gift-box picture on a drawn blue
background. Not used: the Palisadian-Post's press photos, and Loomey's site photos that show children.

Facts, checked December 2026:
- Loomey's Toys (loomeystoys.com, palipost.com, palisadesvillageca.com): owner Amanda Rastegar; first shop 2022 on Via de la
  Paz, destroyed in the January 2025 Palisades Fire; Laguna Beach opened April 2025; Palisades Village opened
  November 14, 2026 (386 sq ft, mural by Hattas Studios). Gift wrapping, gift help, curbside pickup, infants to age 12.
- Kip's Toyland (kipstoyland.com, farmersmarketla.com): founded October 1945 by Irvin "Kip" Kipper; in the Farmers Market
  since 1956, so never say it opened there. Now run by the third generation.
- Toyz in the Box (toyzinthebox.com): since 2013, daily 12–6, alley entrance.
- Puzzle Zoo (momsla.com, toydirectory.com): founded 1993 as a puzzle shop. Published hours conflict, so none are given.
- Tom's Toys (toms-toys.com): "Your Neighborhood Toy Shop", free gift wrapping. tomstoystore.com is a parked page; don't link it.

Check with the client: the Google share links could not be opened, so Tom's Toys covers both branches (Beverly Hills and
Montrose). Published hours for Loomey's Palisades Village differ between its website and the local paper, so the video only
says "open daily" and the description says to check first. Laguna Beach is in Orange County, and the map says so.

Wording to keep: the mural spells the kids' nicknames differently from the website, so the video doesn't spell them out.
"Needohs" in the script is how the store's sign spells NeeDohs (and how the voice pronounces it correctly).

Branding: series colors on a sky-to-cream background with faint toy outlines (`assets/theme.css`), numbered toy blocks,
toy-box music (`"music": "playful"`). Voice: Microsoft edge-tts en-US-AndrewNeural, +6%.

Outputs:
- `youtube.md`: titles, description, chapters, tags, Short caption
- `out/los-angeles-best-toy-stores-2026.mp4` (2:28) and `out/los-angeles-best-toy-stores-2026-reel.mp4` (1:00)
- `out/thumbnail-youtube.jpg`, `out/thumbnail-youtube-alt-storefront.jpg`, `out/thumbnail-reel.jpg`
- `out/los-angeles-best-toy-stores-2026.srt`, `out/los-angeles-best-toy-stores-2026-reel.srt`
- `podcast.md`: podcast title and show notes; `out/los-angeles-best-toy-stores-2026-podcast.mp3` (2:48) and `out/podcast-cover.jpg`

Rebuild (from `videos/`): `P=los-angeles-best-toy-stores-2026`, then `tts.py`, `audio.py`,
`render.mjs $P landscape`, `render.mjs $P reel`, `thumbs.mjs`, `srt.py` as in `../README.md`. The podcast has its own steps
there ("Podcast episodes").
