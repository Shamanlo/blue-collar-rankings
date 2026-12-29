# Local Vibe Check videos

Pricing-guide videos for the Local Vibe Check YouTube channel. Each folder is one video:
`script.json` (narration + on-screen data for the 16:9 video and the 9:16 Reel/Short),
`assets/` (photos and logos), `youtube.md` (titles, descriptions, chapters, tags) and the
finished files in `out/`.

`_engine/` holds the shared renderer, voiceover, music and thumbnail scripts plus the
brand fonts and pin logo.

## Build a video

Needs Python 3 with `edge-tts` and `numpy`, Node with Playwright + Chromium, and ffmpeg.

Voice: by default the Microsoft neural voice set by `"voice"`/`"rate"` in `script.json`.
For Google Gemini TTS, set `"tts": "gemini"` and `"gemini": {"model": "gemini-3.8-flash-tts",
"voice": "Charon"}`, provide `GEMINI_API_KEY` as an environment secret (never commit it), and
`pip install faster-whisper` (a local Whisper model times the captions against Gemini's audio and
flags any take that doesn't match the script). A scene's optional `"speak"` text is what
Gemini reads (e.g. numbers spelled out) while `"say"` stays the caption text.
Run from this folder, with `P` set to the project folder:

```sh
python3 _engine/tts.py $P                  # voiceover + word timings -> out/timings.json
python3 _engine/audio.py $P                # music bed + voice mix -> out/{format}-mix.wav
node _engine/render.mjs $P landscape       # frames + mux -> out/$P.mp4
node _engine/render.mjs $P reel            # -> out/$P-reel.mp4
node _engine/thumbs.mjs $P                 # out/thumbnail-youtube.jpg, out/thumbnail-reel.jpg
python3 _engine/srt.py $P                  # YouTube captions -> out/$P.srt, out/$P-reel.srt
```

`node _engine/render.mjs $P landscape --still 12,40` writes preview frames at those times.
When only the ending changed, `--from 110` re-renders from about that second on and keeps the earlier part of the last render.
`tts.py` caches each scene's take, so only edited lines are re-recorded (up to four new lines at once).

## Scene kinds

`title`, `define`, `list`, `bars`, `ranges`, `price`, `mini`, `stats`, `deposit`, `table`, `reviews`,
`factors`, `steps`, `quote`, `winner`, `hunts`, `chat`, `versus`, `footage`, `beforeafter`, `site`, `story`, `map`, `rank`, `panels`, `cta`. See the existing `script.json`
files for the fields each one takes. `data-cue`-style fields (`cue`, `priceCue`, `urlCue`,
`nameCue`) time an element to the first spoken word that starts with that text.

`table` takes `"big": true` for larger rows when the table is short. `factors` cards take an `icon`:
`pin`, `star`, `page`, `code`, `mega`, `drop`, `flame`, `roof`, `bolt`, `clock`, `map`, `shield`,
`search`, `chart`, `snow`, `wind`, `hail`, `sun`, `tool`. In `ranges`, a price label sits inside its
bar when the bar is wide enough to hold it.

Video footage: any scene with a photo can take `"clip"` instead of `"image"`: a file name in the
assets folder, or `{"file", "from", "to", "rate", "hold"}`. Frames are extracted once to
`out/clips/` and stepped in sync with the render; `hold` freezes the last frame instead of looping, and `"sync": [[sceneTime, clipTime], ...]` lines clip moments up with the narration.
Clips play at 15 frames a second; `"fps": 30` is smoother (use it for camera moves) and keeps the clip at its own size, so export the file at its panel's size.
The `footage` kind shows a clip in a big rounded panel with `kicker`, `title` and `chips` as a
lower third; with `"side": true` it shows a vertical clip beside a title and cue-timed `bullets`
(`"panelWidth": 900` makes that panel wider in landscape, e.g. for cars or rooms).
`steps` takes `"tall": true` for three large portrait photos.

Lighting up cards: `steps` or `factors` cards with `"focus": "word"` instead of `"cue"` all appear in the first second,
dimmed, and each lights up on its word, so a long list never leaves half the frame empty. `factors` also takes a `sub` line,
and `winner` `points` can be `{"t": "text", "cue": "word"}` to appear on a word
(see `epic-auto-creations-spotlight-2026/script.json`).

On-camera soundbites: a scene with `"soundbite": {"file", "from", "to"}` plays that stretch of the
clip's own audio instead of a voiceover (Whisper times its captions; the scene's `say` gives their wording). Start the scene's `clip` about
0.35 s before the soundbite so lips stay in sync. `"captions": false` hides the burned-in caption
strip for a scene (the source footage often has its own) and gives a `footage` side panel more room
(see `deery-brothers-ford-spotlight-2026/script.json`).

Before/after: the `beforeafter` kind takes a `title` and `pairs` of `{"before", "after", "label", "cue", "pos"}`.
Each "after" photo wipes across its "before" on its cue word (or at `at` seconds), with a light sweep
line and Before/After tags. One pair fills the frame; up to three sit side by side in landscape and
stack in the reel (see `los-angeles-privacy-frost-film-top-3-2026/script.json`).

Website showcase: the `site` kind shows a browser window and a phone, each scrolling a full-page
screenshot top to bottom over the scene, beside `kicker`, `name`, `where` and optional `points`. Fields:
`url` (shown in the address bar), `desktop` and `mobile` (screenshots in the assets folder, about 1100 px
and 600 px wide; tall is fine) and `scrollAt` (when the scroll starts, default 0.7 s). In the reel the
devices sit above the name (see `charipar-web-services-spotlight-2026/script.json`).

News series (Local Vibe Check News, see `los-angeles-holiday-break-ins-news-2026/`):
- `story`: a news story with `tag` (red pill, e.g. "Brentwood · Dec. 11"), `headline` and cue-timed `facts`
  beside a card with `place`, `where`, `when`, a big `stat` (`["4", "armed men"]`, `statCue`), an optional
  `status` line (`statusAt`) and `reported` ("ABC7 Los Angeles · KTLA").
- `map`: pins on a simple map. `bounds` [[latMin, lonMin], [latMax, lonMax]] (keep the panel's ~1.5:1 shape),
  optional `coast` points with the ocean on the lower left and `oceanLabel`, and `pins` of
  `{"name", "note", "lat", "lon", "cue", "side": "left"|"right"|"up"|"below", "kind": "ref"}`.
- `"photoTag": "Dramatization · …"` on any photo or clip scene labels staged footage.
- `"music": "news"` in script.json switches the music bed to a calmer minor key.
- Only put on screen what the cited reports say, credit them in `source` and the description, and don't use
  outlet photos or video. Titles: "🚨 Local News: <story>" (one emoji), with no hashtags and no "Local Vibe Check" (hashtags go in the description).
- Thumbnail extras in `"thumbs"`: `tag2` replaces the year chip, `photoTag` puts a small label on the photo
  (use "Dramatization" for staged footage), `reelNote` adds one line under the reel tag (`reelNotePx`, `reelTagPx`).
  `landscapeImage` gives the YouTube thumbnail its own photo (the reel cover keeps `image`).

Countdown lists (see `los-angeles-best-toy-stores-2026/script.json`):
- `rank`: one pick. `n` is the number on a toy block over the picture; the picture side is `photos`
  (`[{"image", "pos", "cue"}]`, each slides over the last one on its word), `tiles` (six product shots,
  `{"image", "name", "focus"}`, that light up on their words), one `clip`, or `clips` (vertical clips side by side; the reel
  shows the first). Beside it: `logo` (`logoBg`), `name`, `where`, cue-timed `points` and an `address` card (two lines,
  `addressCue`). `stamp` adds a small pill such as "Our top pick". `footage` also takes `n`.
- `panels` (landscape): up to four vertical clips running side by side under a `title`, each `{"clip", "label", "cue"}`.
  A `note` (`noteCue`) adds an orange pill beside the title; `steps` takes it too.
- A title line can be `{"blocks": "TOY", "after": "Stores"}`: the letters drop in on toy blocks. `"open": true` on the
  title scene shows the title and photo from the very first frame (good for reels, where apps use it as the preview).
- `footage` bullets can carry a date label for a timeline: `{"b": "2022", "t": "First shop opens", "cue": "2022"}`.
- `cta` takes `places` (`[{"name", "lines", "cue"}]`, or `"at"` in seconds) instead of `phone` and `hours` for a business with two locations.
- `map` pins with `"kind": "off"` are plain labels for places outside the map.
- `"captionFlow": "even"` in script.json splits captions into even lines without one-word leftovers or cut names;
  `"captionKeep": ["toy store"]` lists other phrases to keep on one line.
- `"music": "playful"` is a toy-box bed at 120 BPM, and a scene's `"tok": [0.94, 1.1]` adds a block knock at those seconds.
- Thumbnails: `"layout": "list"` with `image`, `reelImage`, `title` lines (blocks work here too), `tag` for the city and `alts`.
- In titles and descriptions write ranks as "No. 1", so YouTube doesn't read "#1" as a hashtag.

Business spotlights end on the series sign-off: give the `cta` scene `"verdict": ["Vibe check", "Passed"]`
and `"verdictCue": "pas"` and end the narration with "Vibe check: passed." A stamp in Local Vibe
Check colors (whatever the business theme) slams onto the photo on that word, and the closing caption shows the whole
phrase until the video ends. Give that scene `"hold": 2` so the sign-off stays up for about three seconds. Set the thumbnail
`tag` to "Vibe Check Passed" too (`tagPx` shrinks the landscape tag if it pushes the year onto its own line).
YouTube titles follow the channel format "Business Spotlight: <Business> | Local Vibe Check #<city>"
(add " #shorts" for the reel).

Podcast episodes (see `los-angeles-best-toy-stores-2026/script.json`), an audio version of the 16:9 video:

- `"podcast"` lists the video's scenes by id, plus lines of its own: `"n5"`, `{"use": "hook", "lead": 2}` to change a setting
  (`lead` is extra seconds of music before the first word) or `{"id": "p-show", "say": "..."}`. Say what the picture was
  showing, such as who is speaking in an interview.
- Keep the line that says the voice is AI, and repeat it in the show notes and the show's description: Apple Podcasts requires it.
- `"podcastInfo"` has the `title`, `show`, `date`, `comment` and `chapters` ({scene id: title}). Spotify needs at least three
  chapters, 30 seconds apart.
- With a `"list"` thumbnail, `thumbs.mjs` also makes the square cover (`squareImage`, `squarePos`, `squarePx`, `squareTag`, `squareTagPx`).

```sh
python3 _engine/tts.py $P podcast
python3 _engine/audio.py $P podcast
node _engine/thumbs.mjs $P                 # out/podcast-cover.jpg
python3 _engine/podcast.py $P              # out/$P-podcast.mp3; prints the chapter times
```

Business spotlight thumbnails: `"layout": "passed"` in `"thumbs"` gives the navy panel with the "Vibe check: PASSED" badge,
teal and orange stripes, and the business's logo, place, name and one-line tagline beside a full-height photo (YouTube
and reel cover). Fields: `image`, `logo`, `logoBg`, `place` (one or two lines), `name`, `tagline`; optional
`landscapeImage` (or a list of two photos to stack), `landscapePos`, `reelPos`, `photoX`, and `namePx`, `taglinePx`,
`reelNamePx`, `reelTaglinePx` when a long name needs to be smaller. `"alts": [{"id": "lamborghini", ...}]` renders extra
YouTube options as `out/thumbnail-youtube-alt-<id>.jpg`, each overriding any of those fields
(see `epic-auto-creations-spotlight-2026/script.json`).

Brand themes: `"theme": "theme.css"` in script.json loads that file from the assets folder after
the engine's styles, so a business spotlight can use the business's own colors, fonts and accents
(see `iowa-aeo-spotlight-2026/assets/theme.css`).
