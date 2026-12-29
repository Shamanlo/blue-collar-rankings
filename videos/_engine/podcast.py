"""Turn {project}/out/podcast-raw.wav into an episode ready to upload: {project}/out/{project}-podcast.mp3.

    python3 _engine/podcast.py <project>      (after tts.py and audio.py with "podcast", and thumbs.mjs)

Stereo MP3 at 192 kbps and 44.1 kHz, -16 LUFS with peaks under -1 dBTP (what Apple Podcasts asks for). The title,
show name, cover (out/podcast-cover.jpg) and chapters are stored in the file. They come from "podcastInfo" in
script.json: {title, show, date, comment, chapters: {scene id: chapter title}}. Prints the chapter times for the
show notes; Spotify needs at least 3 chapters, 30 seconds apart, the first at 00:00.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve()
OUT = HERE / "out"
LOUD = -16.0
FFMPEG = ["ffmpeg", "-hide_banner", "-nostats", "-y"]


def measure(path):
    """Integrated loudness (LUFS) and true peak (dBTP)."""
    log = subprocess.run([*FFMPEG, "-i", str(path), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr.split("Summary:")[-1]
    return [float(re.search(rf"{k}:\s+(-?[\d.]+)", log)[1]) for k in ("I", "Peak")]


def escape(text):
    return re.sub(r"([=;#\\\n])", r"\\\1", text)


def main():
    info = json.loads((HERE / "script.json").read_text())["podcastInfo"]
    scenes = json.loads((OUT / "timings.json").read_text())["podcast"]
    total = scenes[-1]["start"] + scenes[-1]["dur"]
    marks = [(s["start"], info["chapters"][s["id"]]) for s in scenes if s["id"] in info["chapters"]]
    ends = [t for t, _ in marks[1:]] + [total]

    tags = {"title": info["title"], "artist": info["show"], "album": info["show"], "genre": "Podcast",
            "date": info["date"], "comment": info["comment"]}
    meta = ";FFMETADATA1\n" + "".join(f"{k}={escape(v)}\n" for k, v in tags.items())
    for (start, title), end in zip(marks, ends):
        meta += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={start * 1000:.0f}\nEND={end * 1000:.0f}\ntitle={escape(title)}\n"
    (OUT / "podcast-meta.txt").write_text(meta)

    raw = OUT / "podcast-raw.wav"
    mp3 = OUT / f"{HERE.name}-podcast.mp3"
    gain = LOUD - measure(raw)[0]
    for _ in range(3):
        limit = f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.794:attack=5:release=60:level=disabled,aresample=44100"
        subprocess.run([*FFMPEG, "-loglevel", "error", "-i", str(raw), "-i", str(OUT / "podcast-meta.txt"), "-i", str(OUT / "podcast-cover.jpg"),
                        "-map", "0:a", "-map", "2:v", "-map_metadata", "1", "-map_chapters", "1",
                        "-af", limit, "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                        "-vf", "scale=1400:1400:flags=lanczos", "-c:v", "mjpeg", "-q:v", "3", "-pix_fmt", "yuvj420p",
                        "-metadata:s:v", "title=Cover", "-metadata:s:v", "comment=Cover (front)", "-disposition:v", "attached_pic",
                        "-id3v2_version", "3", str(mp3)], check=True)
        loud, peak = measure(mp3)
        if abs(LOUD - loud) < 0.1:
            break
        gain += LOUD - loud  # the MP3 encoder turns the level down a little
    print(f"{mp3.name}: {total:.1f}s, {mp3.stat().st_size / 1e6:.1f} MB, {loud:.1f} LUFS, peak {peak:.1f} dBTP")
    for (start, title), end in zip(marks, ends):
        print(f"{round(start) // 60:02d}:{round(start) % 60:02d} {title}" + ("   (under 30 seconds)" if end - start < 30 else ""))


if __name__ == "__main__":
    main()
