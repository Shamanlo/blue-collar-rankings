"""Voice every line in <reel_dir>/script.json with Gemini TTS, then transcribe each clip.

Usage: GEMINI_API_KEY=... python3 voice.py <reel_dir> <audio_dir>

Writes <audio_dir>/<id>.wav (24 kHz mono) and <audio_dir>/words.json with word timings from a
transcription pass. Existing WAVs and transcripts are reused; delete a line's WAV (and its entry in
words.json) to re-voice it. Prints each transcript next to the script text so mismatches stand out.
"""
import base64, difflib, json, os, pathlib, re, sys, time, urllib.request, wave

reel = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
cfg = json.loads((reel / "script.json").read_text())
KEY = os.environ.get("GEMINI_API_KEY", "injected-by-proxy")
BASE = "https://generativelanguage.googleapis.com/v1beta/models/"


def call(model, body):
    for attempt in range(5):
        try:
            req = urllib.request.Request(BASE + model + ":generateContent", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:  # retry transient failures
            print(f"  {model}: attempt {attempt + 1} failed: {e}", file=sys.stderr)
            time.sleep(2 ** (attempt + 1))
    sys.exit(f"{model}: giving up")


def tts(text, dest):
    body = {"contents": [{"parts": [{"text": f"{cfg['style']} {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": cfg["voice"]}}}}}
    part = call(cfg["model"], body)["candidates"][0]["content"]["parts"][0]["inlineData"]
    raw = base64.b64decode(part["data"])
    if raw[:4] == b"RIFF":  # some model versions answer with a complete WAV file ("audio/wav")
        dest.write_bytes(raw)
        with wave.open(str(dest)) as w:
            return w.getnframes() / w.getframerate()
    m = re.search(r"rate=(\d+)", part.get("mimeType", ""))  # otherwise raw 16-bit PCM ("audio/L16;rate=24000")
    rate = int(m.group(1)) if m else 24000
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
    return len(raw) / 2 / rate


def transcribe(path):
    data = base64.b64encode(path.read_bytes()).decode()
    body = {"contents": [{"parts": [
        {"inlineData": {"mimeType": "audio/wav", "data": data}},
        {"text": "Transcribe this audio verbatim, every spoken word. Then give word-level timings in seconds. "
                 "Output only JSON: {\"text\": \"...\", \"words\": [[word, start, end], ...]}"}]}],
        "generationConfig": {"responseMimeType": "application/json"}}
    d = call(cfg.get("transcribeModel", "gemini-3.8-flash"), body)
    return json.loads(d["candidates"][0]["content"]["parts"][0]["text"])


def norm(s):
    # drop periods first so spelled-out acronyms like "S.E.O." compare equal to a transcribed "SEO"
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower().replace(".", "").replace("-", " ")).split()


words_path = out / "words.json"
words = json.loads(words_path.read_text()) if words_path.exists() else {}
for line in cfg["lines"]:
    wav = out / f"{line['id']}.wav"
    if not wav.exists():
        print(f"{line['id']}: voiced {tts(line['text'], wav):.2f}s")
        words.pop(line["id"], None)
    if line["id"] not in words:
        words[line["id"]] = transcribe(wav)
        words_path.write_text(json.dumps(words, indent=1))
    heard = words[line["id"]]["text"]
    ratio = difflib.SequenceMatcher(None, norm(line["text"]), norm(heard)).ratio()
    flag = "" if ratio >= 0.8 else "   <-- CHECK"
    print(f"{line['id']} [{ratio:.2f}] {heard}{flag}")
