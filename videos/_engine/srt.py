"""Write YouTube-ready .srt captions from out/timings.json (narration and on-camera soundbites).

    python3 _engine/srt.py <project>

Writes out/<project>.srt and out/<project>-reel.srt next to the videos.
"""
import json
import re
import sys
from pathlib import Path

P = Path(sys.argv[1]).resolve()
T = json.loads((P / "out" / "timings.json").read_text())
SPEC = json.loads((P / "script.json").read_text())
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def punctuate(words, say):
    """Swap each timed word for the matching token from the script, which keeps its punctuation."""
    toks, j, out = say.split(), 0, []
    for t, w in words:
        # A timed word can span several script tokens ("North Liberty, Iowa" for "North Liberty, Iowa.").
        hit = next(((k, n) for k in range(j, min(j + 4, len(toks))) for n in (1, 2, 3, 4)
                    if k + n <= len(toks) and norm("".join(toks[k:k + n])) == norm(w)), None)
        if hit:
            k, n = hit
            out.append((t, " ".join(toks[k:k + n]).strip('"“”')))
            j = k + n
        else:
            out.append((t, w))
    return out


MAX_CHARS, MAX_SECS = 42, 4.0
# A line shouldn't end on these words (or a number), and reads well when the next one starts with a link word.
HANGING = set("a an the and or of in on at to for from by with his her their its is are was this these custom more".split())
LINKS = set("and or but who that which from with in on for to like into when where while".split())
# Phrases listed in script.json's "captionKeep" (["toy store"]) stay on one line.
KEEP = {(a, b) for p in SPEC.get("captionKeep", []) for a, b in zip(p.lower().split(), p.lower().split()[1:])}


def done(word, nxt=""):
    """Does this word end a sentence? "U.S." never does; another abbreviation does when a capital follows ("in L.A. This one...")."""
    if not word.endswith((".", "?", "!")):
        return False
    return not re.fullmatch(r"([A-Za-z]\.)+", word) or (word != "U.S." and nxt[:1].isupper())


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def breaks(words, end):
    """Pick the line breaks for one scene: sentences first, then commas, then before a link word."""
    n = len(words)
    ends = [done(words[i][1], words[i + 1][1] if i + 1 < n else "") for i in range(n)]
    best = [(0.0, 0)] + [(float("inf"), 0)] * n
    for a in range(n):
        for b in range(a + 1, n + 1):
            text = " ".join(w for _, w in words[a:b])
            if b - a > 1 and (ends[b - 2] or len(text) > MAX_CHARS):
                break
            last, nxt = words[b - 1][1], words[b][1] if b < n else ""
            stop = not nxt or ends[b - 1]
            secs = (words[b][0] if nxt else min(end, words[-1][0] + 0.6)) - words[a][0]
            cost = 1 + 3 * max(0, secs - MAX_SECS)
            if not stop:
                cost += 0.2 if last.endswith((",", ":")) else 0.6 if norm(nxt) in LINKS and nxt[-1].isalnum() else 1
                cost += 0.8 * (norm(last) in HANGING or norm(last).isdigit()) + 0.3 * nxt.endswith(",")
                cost += (norm(last), norm(nxt)) in KEEP
            if not (stop and (a == 0 or ends[a - 1])):  # part of a longer sentence: avoid very short lines
                cost += max(0, 18 - len(text)) / 6
            if best[a][0] + cost < best[b][0]:
                best[b] = (best[a][0] + cost, a)
    cuts = [n]
    while cuts[-1] > 0:
        cuts.append(best[cuts[-1]][1])
    return cuts[::-1]


def cues(scenes, fmt):
    say = {x["id"]: x["say"] for x in SPEC[fmt]}
    out = []
    for sc in scenes:
        words = [(sc["start"] + t, w) for t, w in punctuate(sc["words"], say.get(sc["id"], "")) if w.strip()]
        end_of_scene = sc["start"] + sc["dur"] - 0.3
        cuts = breaks(words, end_of_scene)
        for a, b in zip(cuts, cuts[1:]):
            t0, nxt = words[a][0], words[b][0] if b < len(words) else None
            end = max(min(nxt if nxt is not None else end_of_scene, t0 + 4.5), t0 + 0.6)
            if nxt is not None:
                end = min(end, nxt)  # never overlap the next cue
            out.append((t0, end, " ".join(w for _, w in words[a:b])))
    return out


for fmt, suffix in (("landscape", ""), ("reel", "-reel")):
    if fmt not in T:
        continue
    lines = []
    for i, (a, b, text) in enumerate(cues(T[fmt], fmt), 1):
        lines += [str(i), f"{stamp(a)} --> {stamp(b)}", text, ""]
    f = P / "out" / f"{P.name}{suffix}.srt"
    f.write_text("\n".join(lines))
    print("wrote", f.relative_to(P.parent))
