# Local Vibe Check News: LA Holiday Break-Ins & Security Film (December 2026)

First video in the **Local Vibe Check News** series: a 1:29 news video and a 41-second reel on the
December 2026 Los Angeles break-ins (Brentwood home invasion, Los Feliz $500K jewelry burglary, and
break-ins in Bel Air, the Hollywood Hills and Studio City the same week), then how security film buys
time, with MD Window Films (Santa Monica) as the local installer.

- News facts: ABC7 Los Angeles (Brentwood, Dec. 13; Los Feliz, Dec. 10) and KTLA. Only what those reports
  state is on screen; no outlet photos or footage are used. Sources are on every news scene and in the description.
- Footage: MD Window Films' YouTube Short (hqRM23la9k0). YouTube blocks video downloads from the render
  server, so the two clips are slow push-ins on full-resolution frames of the Short (YouTube's own preview
  frames, with MD's burned-in captions cropped off): `assets/burglar-dramatization.mp4` (labeled
  "Dramatization · MD Window Films" on screen) and `assets/md-owner-glass-door.mp4`. Swap in the real
  Short (same file names, `clip.to` updated) and re-render to use moving footage.
- MD facts and photos: https://www.mdwindowfilms.com/window-security-film/ (Armorcoat® Certified Partner,
  licensed & insured, Greater LA, 730 Arizona Ave, (310) 699-9691, Mon–Fri 7:30–5).
- Voice: edge-tts en-US-AndrewNeural, +4%. Music: `"music": "news"` (minor-key bed).

Outputs:
- `youtube.md`: titles, description (what happened, source links, safety checklist, MD contact), chapters, tags, Short caption
- `out/los-angeles-holiday-break-ins-news-2026.mp4` (1:29) and `out/los-angeles-holiday-break-ins-news-2026-reel.mp4` (0:41)
- `out/thumbnail-youtube.jpg`, `out/thumbnail-reel.jpg`, and `.srt` captions for both

Rebuild (from `videos/`): `P=los-angeles-holiday-break-ins-news-2026`, then `tts.py`, `audio.py`,
`render.mjs $P landscape`, `render.mjs $P reel`, `thumbs.mjs`, `srt.py` as in `../README.md`.
