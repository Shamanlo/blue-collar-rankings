"""Stitch the voiced lines into one track, build the reel timeline, and make a soft music bed.

Usage: python3 build_audio.py <reel_dir> <audio_dir>

Reads <reel_dir>/script.json plus <audio_dir>/<id>.wav and <audio_dir>/words.json (from voice.py). Writes:
  <audio_dir>/voice.wav       the stitched voiceover (24 kHz mono)
  <audio_dir>/music.wav       a quiet synth pad bed for the whole reel incl. the outro (48 kHz stereo)
  <reel_dir>/timeline.json    line start/end times and per-word timings
Optional script.json keys: "outroSeconds" (default 9), "leadIn" (0.35), "gap" (0.16),
"musicRing" (3.5: the final chord lands on the last bar line at least this many seconds before the end).
"""
import json, pathlib, re, subprocess, sys, wave
import numpy as np

reel = pathlib.Path(sys.argv[1]).resolve()
adir = pathlib.Path(sys.argv[2]).resolve()
cfg = json.loads((reel / "script.json").read_text())
words = json.loads((adir / "words.json").read_text())

LEAD_IN = cfg.get("leadIn", 0.35)
GAP = cfg.get("gap", 0.16)
OUTRO = cfg.get("outroSeconds", 9.0)
SR = 24000


def speech_bounds(path, dur):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-42dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    onset = ends[0] if starts and starts[0] < 0.01 and ends else 0.0
    # trailing silence only if the last silence runs to the end of the clip (a short pause before the
    # final word must not be mistaken for it)
    runs_to_end = starts and (len(ends) < len(starts) or ends[-1] >= dur - 0.05)
    tail = starts[-1] if runs_to_end and starts[-1] > onset else dur
    return onset, tail


voice = [np.zeros(int(LEAD_IN * SR), dtype=np.int16)]
t = LEAD_IN
lines, all_words = [], []
for line in cfg["lines"]:
    p = adir / f"{line['id']}.wav"
    with wave.open(str(p)) as w:
        if w.getframerate() != SR:
            sys.exit(f"{p}: expected {SR} Hz")
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    dur = len(pcm) / SR
    onset, tail = speech_bounds(p, dur)
    a, b = max(0.0, onset - 0.05), min(dur, tail + 0.1)
    clip = pcm[int(a * SR):int(b * SR)]
    voice.append(clip)
    # map transcript word times linearly onto the detected speech span
    ws = words[line["id"]]["words"]
    w0, w1 = ws[0][1], ws[-1][2]
    s0, s1 = onset - a, tail - a
    scale = (s1 - s0) / max(1e-6, (w1 - w0))
    for wd, st, en in ws:
        all_words.append({"w": wd, "s": round(t + s0 + (st - w0) * scale, 3),
                          "e": round(t + s0 + (en - w0) * scale, 3), "line": line["id"]})
    lines.append({"id": line["id"], "scene": line["scene"], "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
    t += len(clip) / SR
    voice.append(np.zeros(int(GAP * SR), dtype=np.int16))
    t += GAP

voice_end = t
total = round(voice_end + OUTRO, 3)
lines.append({"id": "outro", "scene": "outro", "start": round(voice_end, 3), "end": total})
with wave.open(str(adir / "voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(voice).tobytes())

# --- music bed: slow warm pad, Am - F - C - G, 2 bars each at 96 bpm, with a soft pulse. Near the end the loop
# and pulse stop on a bar line and a final C chord rings out, so the reel ends on a resolved chord, not mid-bar. ---
MSR = 48000
n = int(total * MSR)
tt = np.arange(n) / MSR
beat = 60 / 96
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]  # MIDI notes
chord_len = beat * 8
bar = beat * 4
ring = max(bar, np.floor((total - cfg.get("musicRing", 3.5)) / bar) * bar)  # final chord lands on this bar line
out = np.zeros((n, 2))
rng = np.random.default_rng(7)


def pad(i0, i1, t0, notes, env):
    """Add a detuned stereo pad chord to out[i0:i1]; the last note in `notes` is the louder bass note."""
    seg = tt[i0:i1] - t0
    for k, note in enumerate(notes):
        f = 440 * 2 ** ((note - 69) / 12)
        for side, det in ((0, -0.12), (1, 0.12)):
            ph = rng.uniform(0, 2 * np.pi)
            wv = (np.sin(2 * np.pi * (f + det) * seg + ph) + 0.25 * np.sin(2 * np.pi * 2 * (f + det) * seg + ph)
                  + 0.1 * np.sin(2 * np.pi * 3 * (f + det) * seg))
            out[i0:i1, side] += wv * env(seg) * (0.55 if k == len(notes) - 1 else 0.32)


for ci in range(int(ring / chord_len) + 1):
    c0 = ci * chord_len
    if c0 >= ring:
        break
    i0, i1 = int(c0 * MSR), min(n, int((c0 + chord_len + 1.0) * MSR))
    pad(i0, i1, c0, chords[ci % 4] + [chords[ci % 4][0] - 12],
        lambda s, c0=c0: (np.minimum(1, s / 0.9) * np.clip((chord_len + 1.0 - s) / 1.2, 0, 1)
                          * np.clip((ring + 0.3 - (s + c0)) / 0.3, 0, 1)))  # loop hands over to the final chord
pad(int(ring * MSR), n, ring, [48, 55, 60, 64, 36],  # final C chord: soft swell, long natural decay
    lambda s: 0.85 * np.minimum(1, s / 0.12) * np.exp(-s / 1.5))
pulse = np.zeros(n)  # soft kick-ish pulse on each beat, last one on the final chord
for bi in range(int(round(ring / beat)) + 1):
    i0 = int(bi * beat * MSR)
    seg = np.arange(min(int(0.25 * MSR), n - i0)) / MSR
    pulse[i0:i0 + len(seg)] += np.sin(2 * np.pi * (55 + 60 * np.exp(-seg * 30)) * seg) * np.exp(-seg * 14)
out += pulse[:, None] * 0.9
fade = np.minimum(1, tt / 1.5) * np.clip((total - tt) / 0.25, 0, 1)
out *= fade[:, None]
out /= np.abs(out).max() + 1e-9
with wave.open(str(adir / "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(MSR); w.writeframes((out * 0.8 * 32767).astype(np.int16).tobytes())

(reel / "timeline.json").write_text(json.dumps({"duration": total, "voiceEnd": round(voice_end, 3),
                                                "scenes": lines, "words": all_words}, indent=1))
print(f"voice {voice_end:.2f}s, total {total:.2f}s, {len(all_words)} words")
