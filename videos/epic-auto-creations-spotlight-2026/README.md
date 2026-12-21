# Local Vibe Check: Business Spotlight, Epic Auto Creations, Marion, Iowa (2026)

A 2:28 spotlight and a 48-second reel: owner Craig Johnson and the crew, their three services (full restoration,
custom body & paint, classic & custom service), a 1958 El Camino from bare shell to custom blue, laser rust removal,
AC Cobra and Trans Am before & afters, a Lamborghini, a wall of ten projects and the "vibe check passed" call to action.
Per the request, no star ratings, reviews or testimonials appear anywhere (video, thumbnails or copy).

Clips (`assets/*.mp4`, all silent, 30 fps):
- `el-camino.mp4`, `el-camino-vert.mp4`: the shop's own 1958 El Camino build video from epicautocreations.com. The
  source is HLG HDR phone footage, so it was tone-mapped to standard range (zscale + Mobius) and color-matched to the
  site's photos of the same car. The vertical version opens on the shell, primer and paint photos.
- `laser-rust.mp4`, `laser-rust-vert.mp4`: from the shop's Facebook reel (facebook.com/share/r/1RdNf3ciq1). The wide
  version ends on Firebird, El Camino and hot rod photos that match the narration.
- `hero*.mp4`, `shop-tour.mp4`, `craig.mp4`, `lamborghini*.mp4`: camera moves over still photos. Cuts in the hero clips
  land on the music's beat (1.25 s = two beats at 96 BPM). The Lamborghini photos came with the request; the shop floor
  photo (also `shop-floor.jpg`, dimmed behind the stats scene) is from the Google Business Profile; the rest are from
  the website.
- Customer license plates and a house number were softened, and Craig's photo is cropped above the address on the sign.

Facts (epicautocreations.com): opened 2020 by Craig Johnson (Kirkwood Automotive graduate, 25 years in local collision
centers, "numerous national awards" for his custom creations); Brad Johnson (U.S. Army veteran, ran his own custom car
shop), Noah Porter (paint), Mary Johnson (accountant & bookkeeper); 30+ years of specialized experience; licensed &
insured; (319) 360-2861. Hours (Mon–Fri 8–5) are from the Google listing.

Address: the website says 995 2nd St; the Google listing and the shop's own sign say 981 2nd St. The video only says
"2nd St, Marion" and `youtube.md` uses 981. Confirm with the shop and change `youtube.md` if 995 is right.

Wording to keep: the El Camino still had no lights or grille in the build video, so it's "with the paint and trim on",
not "finished". The engine, shifter and chassis photos aren't labeled with a car, because the site's captions and the
photos don't clearly agree on which one it is.

Branding: near-black #0b0c0e / #141518, blue #004a91 / #1366c2, light blue #6fa8e8, Poppins headlines + Figtree body
(`assets/theme.css`, fonts in `assets/fonts/`).
Voice: Microsoft edge-tts en-US-AndrewNeural, +6%.

Outputs:
- `youtube.md`: titles, description, chapters, tags, Short caption
- `out/epic-auto-creations-spotlight-2026.mp4` (2:28) and `out/epic-auto-creations-spotlight-2026-reel.mp4` (0:48)
- `out/thumbnail-youtube.jpg`, `out/thumbnail-youtube-alt-lamborghini.jpg`, `out/thumbnail-reel.jpg`
- `out/epic-auto-creations-spotlight-2026.srt`, `out/epic-auto-creations-spotlight-2026-reel.srt`

Rebuild (from `videos/`): `P=epic-auto-creations-spotlight-2026`, then `tts.py`, `audio.py`,
`render.mjs $P landscape`, `render.mjs $P reel`, `thumbs.mjs`, `srt.py` as in `../README.md`.
