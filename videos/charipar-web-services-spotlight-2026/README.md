# Local Vibe Check: Business Spotlight, Charipar Web Services, North Liberty, Iowa (2026)

A 2:08 spotlight and a 48-second reel built around a client testimonial: Andy, owner of A1 Sewer
Service in Iowa City, on going from zero online presence to a website, a lead system and a name that's
spreading. Between his soundbites: services, five client websites (scrolling desktop + phone mockups),
Google reviews and the "vibe check passed" call to action.

- Testimonial: `assets/a1-andy-testimonial.mp4` (from Charipar's Facebook reel, 360x640, burned-in captions).
  Soundbites play its own audio, and captions are off for those scenes because the clip has its own.
  The first soundbite starts at 0:00 in the clip, so its `clip.sync` holds the first frame for the 0.35 s lead-in.
- Client sites: `assets/sites/<key>-desktop.jpg` (1440px viewport, scaled to 1100 wide) and `-mobile.jpg`
  (390px iPhone viewport), full-page screenshots taken with Playwright. YouTube embeds don't play in headless
  Chromium, so their boxes on the MD Window Films and All Exclusive pages were filled with each video's own
  YouTube thumbnail and a play button, the way a visitor sees them.
- Facts: https://chariparwebservices.com/ (services, 5.0★ from 45 Google reviews). Prices are left out
  of the video and the YouTube copy on purpose (client's request).
- Branding: Charipar blue #0071BC / #005A96, navy #1A2535, star orange #F5A623, Barlow Condensed + Barlow
  (`assets/theme.css`, fonts in `assets/fonts/`); logo `assets/charipar-logo.jpg`; photo `assets/logan-charipar.jpg`
- Voice: Microsoft edge-tts en-US-AndrewNeural, +6%

Outputs:
- `youtube.md`: titles, description (site, phone, services, portfolio links, reviews), chapters, tags, Short caption
- `out/charipar-web-services-spotlight-2026.mp4` (2:08) and `out/charipar-web-services-spotlight-2026-reel.mp4` (0:48)
- `out/thumbnail-youtube.jpg`, `out/thumbnail-reel.jpg`
- `out/charipar-web-services-spotlight-2026.srt`, `out/charipar-web-services-spotlight-2026-reel.srt`

Rebuild (from `videos/`): `P=charipar-web-services-spotlight-2026`, then `tts.py`, `audio.py`,
`render.mjs $P landscape`, `render.mjs $P reel`, `thumbs.mjs`, `srt.py` as in `../README.md`.
