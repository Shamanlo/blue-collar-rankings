"""Mix voiceover + a synthesized music bed + scene whooshes into {project}/out/{format}-mix.wav.

    python3 _engine/audio.py <project> [landscape] [reel] [podcast]

The music is generated here (no licensed tracks): soft keys, bass, light kick and shaker,
ducked under the voice. "music": "news" in script.json switches to a calmer minor-key bed
(D minor, i-VI-iv-V, pulsing keys, no shaker) for news stories. "music": "playful" is a toy-box
bed (C major at 120 BPM: music-box melody, plucked chords, finger snaps) for family topics; cuts
land on it every half second. A scene's "tok": [0.5, ...] adds a wooden block knock at those seconds.
The podcast mix has no whooshes, and its music stays well under the voice, coming up only at the start and end.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]).resolve()
OUT = HERE / "out"
SR = 48000
LEAD = 0.35  # matches tts.py
BPM = 96


def read_wav(path):
    with wave.open(str(path)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return x


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def tone(freq, dur, decay=2.5, harmonics=(1, .35, .12, .05)):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * decay) * np.minimum(1, t / 0.01)
    sig = sum(a * np.sin(2 * np.pi * freq * (k + 1) * t) for k, a in enumerate(harmonics))
    return sig * env


def add(buf, o, x):
    e = min(len(buf), o + len(x))
    if e > o:
        buf[o:e] += x[:e - o]


def playful(total, rng):
    """Toy-box bed: C - Am - F - G, then C - Am - Dm - G, 2 s a bar."""
    n = int(total * SR) + SR
    left, right = np.zeros(n), np.zeros(n)
    beat = 0.5

    def put(x, t, pan=0.5):
        add(left, int(t * SR), x * (1 - pan) * 2)
        add(right, int(t * SR), x * pan * 2)

    def bell(midi, dur=1.3):  # music box: a struck bar, so the upper partials are not whole multiples
        t = np.arange(int(dur * SR)) / SR
        x = sum(a * np.sin(2 * np.pi * hz(midi) * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 3.2), (2.76, .28, 7), (5.4, .1, 14)))
        return x * np.minimum(1, t / 0.003)

    def pluck(midi, decay=8.0, dur=0.5):
        return tone(hz(midi), dur, decay=decay, harmonics=(1, .5, .28, .14, .07))

    chords = [(60, 64, 67), (57, 60, 64), (57, 60, 65), (59, 62, 67), (60, 64, 67), (57, 60, 64), (57, 62, 65), (59, 62, 67)]
    roots = [(48, 43), (45, 52), (41, 48), (43, 50), (48, 43), (45, 52), (50, 45), (43, 47)]
    # Melody in eighth notes, one string of eight per bar ("." = rest).
    tune = ["76 . 79 . 84 . 79 .", "76 . 81 . 84 . 81 .", "77 . 81 . 84 . 81 77", "74 . 79 . 83 . 86 .",
            "84 83 84 . 79 . 76 .", "81 80 81 . 76 . 72 .", "74 . 77 . 81 . 86 .", "83 . 81 . 79 . . ."]
    snap_env = np.exp(-np.arange(int(0.09 * SR)) / SR * 55)
    t, i = 0.0, 0
    while t < total:
        k = i % 8
        for j, note in enumerate(tune[k].split()):
            if note != ".":
                put(bell(int(note)) * (0.062 if j % 4 == 0 else 0.048), t + j * beat / 2, 0.5 + 0.22 * np.sin(j + i))
        for b in range(4):
            tb = t + b * beat
            if b % 2 == 0:  # bass and a soft kick on 1 and 3
                put(tone(hz(roots[k][b // 2]), beat * 1.5, decay=3.4, harmonics=(1, .55, .22, .08)) * 0.15, tb)
                kt = np.arange(int(0.2 * SR)) / SR
                put(np.sin(2 * np.pi * (52 + 70 * np.exp(-kt * 34)) * kt) * np.exp(-kt * 17) * 0.17, tb)
            else:           # plucked chord and a finger snap on 2 and 4
                for m, pan in zip(chords[k], (0.3, 0.5, 0.7)):
                    put(pluck(m) * 0.055, tb, pan)
                sn = np.diff(rng.standard_normal(len(snap_env)), prepend=0) * snap_env
                put(np.convolve(sn, np.ones(3) / 3, mode="same") * 0.075, tb, 0.58)
            put(np.diff(rng.standard_normal(int(0.035 * SR)), prepend=0) * np.exp(-np.arange(int(0.035 * SR)) / SR * 95) * 0.014, tb + beat / 2, 0.36)
        t += beat * 4
        i += 1
    return np.stack([left, right], 1)[: int(total * SR)]


def tok():
    """A wooden block landing."""
    t = np.arange(int(0.13 * SR)) / SR
    return (np.sin(2 * np.pi * 760 * t) * np.exp(-t * 55) + 0.6 * np.sin(2 * np.pi * 1290 * t) * np.exp(-t * 85) + 0.3 * np.sin(2 * np.pi * 310 * t) * np.exp(-t * 40)) * np.minimum(1, t / 0.0015) * 0.13


def music(total, rng, mood="bright"):
    if mood == "playful":
        return playful(total, rng)
    n = int(total * SR) + SR
    left = np.zeros(n)
    right = np.zeros(n)
    news = mood == "news"
    beat = 60 / (84 if news else BPM)
    bar = beat * 4
    if news:
        # D minor: i - VI - iv - V  (Dm, Bb, Gm, A)
        chords = [[62, 65, 69, 74], [58, 62, 65, 70], [55, 58, 62, 67], [57, 61, 64, 69]]
        roots = [38, 34, 43, 45]
    else:
        # D major: I - vi - IV - V  (D, Bm, G, A)
        chords = [[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]]
        roots = [38, 35, 43, 45]
    t = 0.0
    i = 0
    while t < total:
        ch = chords[i % 4]
        s = int(t * SR)
        # keys: arpeggiated eighths, panned gently
        for k in range(8):
            if news:  # steady low pulse on the root and fifth
                note = ch[[0, 2, 0, 2, 0, 2, 1, 2][k]] - 12
                x = tone(hz(note), beat * 0.9, decay=5.5, harmonics=(1, .25, .08)) * 0.08
            else:
                note = ch[[0, 1, 2, 3, 2, 1, 2, 3][k]] + (12 if k == 4 else 0)
                x = tone(hz(note), beat * 1.5, decay=3.2) * 0.07
            o = s + int(k * beat / 2 * SR)
            pan = 0.5 + 0.3 * np.sin(k)
            add(left, o, x * (1 - pan) * 2)
            add(right, o, x * pan * 2)
        # pad
        pad = sum(tone(hz(m), bar, decay=0.6, harmonics=(1, .2)) for m in ch[:3]) * (0.035 if news else 0.025)
        add(left, s, pad)
        add(right, s, pad)
        # bass on beats 1 and 3
        for b in (0, 2):
            x = tone(hz(roots[i % 4]), beat * 1.8, decay=2.2, harmonics=(1, .5, .2)) * 0.16
            o = s + int(b * beat * SR)
            add(left, o, x)
            add(right, o, x)
        # kick on 1 and 3, shaker on eighths
        for b in range(8):
            o = s + int(b * beat / 2 * SR)
            if b == 0 or (b == 4 and not news):
                kt = np.arange(int(0.25 * SR)) / SR
                kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 14) * 0.22
                add(left, o, kick)
                add(right, o, kick)
            sh = rng.standard_normal(int(0.06 * SR))
            if news and b % 2 == 0:
                continue
            sh = np.diff(sh, prepend=0) * np.exp(-np.arange(len(sh)) / SR * 60) * (0.018 if b % 2 else 0.028)
            add(left, o, sh * 0.8)
            add(right, o, sh)
        t += bar
        i += 1
    return np.stack([left, right], 1)[: int(total * SR)]


def whoosh(rng, dur=0.45):
    x = rng.standard_normal(int(dur * SR))
    x = np.convolve(x, np.ones(24) / 24, mode="same")
    t = np.linspace(0, 1, len(x))
    return x * np.sin(np.pi * t) ** 2 * 0.06


def scenes_of(spec, fmt):
    """A format's scenes. "podcast" lists the video's scenes by id ("n5", or {"use": "hook", "lead": 1} to change a setting)
    plus lines of its own ({"id", "say"})."""
    video = {s["id"]: s for s in spec["landscape"]}
    items = ({"use": s} if isinstance(s, str) else s for s in spec[fmt])
    return [{**video.get(s.get("use"), {}), **s} for s in items]


def main(fmt):
    timings = json.loads((OUT / "timings.json").read_text())[fmt]
    spec = json.loads((HERE / "script.json").read_text())
    scenes = scenes_of(spec, fmt)
    total = timings[-1]["start"] + timings[-1]["dur"]
    rng = np.random.default_rng(7)
    vo = np.zeros(int(total * SR) + SR)
    fx = np.zeros_like(vo)
    for i, s in enumerate(timings):
        x = read_wav(HERE / s["audio"])
        o = int((s["start"] + LEAD + scenes[i].get("lead", 0)) * SR)
        add(vo, o, x)
        if i and fmt != "podcast":
            w = whoosh(rng)
            o = int(s["start"] * SR) - len(w) // 2
            add(fx, o, w)
        for t in scenes[i].get("tok", []):
            add(fx, int((s["start"] + t) * SR), tok())
    vo = vo[: int(total * SR)]
    fx = fx[: int(total * SR)]
    mood = spec.get("music", "bright")
    m = music(total, rng, mood)
    # duck the music under the voice (smoothed envelope)
    env = np.abs(vo)
    k = int(0.25 * SR)
    c = np.concatenate([[0], np.cumsum(env)])
    idx = np.arange(len(env))
    env = (c[np.clip(idx + k // 2, 0, len(env))] - c[np.clip(idx - k // 2, 0, len(env))]) / k
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    if fmt == "podcast":
        talk = np.flatnonzero(np.abs(vo) > 0.01)
        first, last = talk[0], talk[-1]
        duck *= np.interp(idx, [first - 0.6 * SR, first, last, last + 0.8 * SR], [1, 0.4, 0.4, 1])
    fade = np.minimum(1, np.minimum(np.arange(len(vo)) / (1.0 * SR), (len(vo) - np.arange(len(vo))) / (2.5 * SR)))
    mus = m * (duck * fade)[:, None] * 0.9
    mix = mus + np.stack([vo, vo], 1) + np.stack([fx, fx], 1)
    raw = OUT / f"{fmt}-raw.wav"
    write_wav(raw, mix)
    final = OUT / f"{fmt}-mix.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), str(final)], check=True)
    print(f"{fmt}: {total:.1f}s -> {final.name}")


if __name__ == "__main__":
    for f in sys.argv[2:] or ["landscape", "reel"]:
        main(f)
