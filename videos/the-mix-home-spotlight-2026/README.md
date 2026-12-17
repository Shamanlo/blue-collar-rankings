# Local Vibe Check: Business Spotlight, The Mix Home, North Liberty, Iowa (2026)

A 2:13 spotlight and a 37-second reel: owners Emily Hughes and Scott Marks, the North Liberty showroom,
services, a home tour, a before & after, a Sarasota, Florida project (they also serve Arizona and Florida),
Best of the Corridor awards, client stories and the "vibe check passed" call to action.

- `assets/owners-showroom.mp4`: from The Mix Home's Facebook reel (facebook.com/share/r/1TF2AHxQBU, 8.6 s,
  1080x1920). The first shot (Emily & Scott on a couch) has a burned-in Small Business Saturday caption, so
  it is cropped to the area below the text (720x1280 from x=330, y=625), scaled to 1080x1920 and slowed to
  half speed; the showroom styling shots after it run at 0.75x. 13 s total.
- `assets/home-tour.mp4`: the 30 s home-tour video on the themixhome.com homepage (silent, 1080p).
- `assets/sarasota-tour.mp4`: a vertical Ken Burns tour of six photos from their Sarasota Waterfront
  Residence project page. It stands in for their YouTube reveal (youtube.com/watch?v=1ge61RnkeZU), which
  YouTube wouldn't let this environment download (bot check); the description links the reveal instead.
- Photos, logo, team, before/after (`before-sunroom.jpg` / `after-sunroom.jpg`, the same Solon sunroom) and
  client stories: themixhome.com. The stars on the review cards are hidden in `theme.css` because these are
  the site's own client stories, not star ratings.
- Facts (themixhome.com): opened 2019 by Emily Hughes (principal designer, NCIDQ certified, 24 years of design
  experience) and Scott Marks (30+ years in furnishings); 565 Cameron Way, Suite 106, North Liberty;
  (319) 626-2160; Mon–Fri 10–5, Sat 10–4; Best of the Corridor, Best Residential Interior Designer 2024 and 2025.
  Service area per the request: all of Iowa (Iowa City, Cedar Rapids, Des Moines, the Quad Cities) plus Arizona and
  Florida (the site says "designing nationwide").
- Branding: charcoal #444342 / #171717, taupe gold #C2AF92, greige #DBD8CD, cream #FCFBF6, Noto Serif Display
  headlines + Montserrat body (`assets/theme.css`, fonts in `assets/fonts/`).
- Voice: Microsoft edge-tts en-US-AndrewNeural, +6%. The CTA says "TheMixHome.com" because the voice reads
  the all-lowercase domain as "them-nine-home".

Outputs:
- `youtube.md`: titles, description, chapters, tags, Short caption
- `out/the-mix-home-spotlight-2026.mp4` (2:13) and `out/the-mix-home-spotlight-2026-reel.mp4` (0:37)
- `out/thumbnail-youtube.jpg`, `out/thumbnail-reel.jpg`
- `out/the-mix-home-spotlight-2026.srt`, `out/the-mix-home-spotlight-2026-reel.srt`

Rebuild (from `videos/`): `P=the-mix-home-spotlight-2026`, then `tts.py`, `audio.py`,
`render.mjs $P landscape`, `render.mjs $P reel`, `thumbs.mjs`, `srt.py` as in `../README.md`.
