"""Record narration per scene with character timestamps -> vo/<id>.mp3 + vo/<id>.json
(words with start/end, cue times, duration). Skips scenes whose text is unchanged."""
import base64, hashlib, json, os, re, subprocess, sys
import requests
from script import SCENES, clean

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.environ.get("POIA_ENV", os.path.expanduser(
    "~/Desktop/Coding/YouTube-Classes/Peds-Shelf-Masterclass/research/brick-videos/.env"))
KEY = os.environ.get("ELEVENLABS_API_KEY") or [l.split("=", 1)[1].strip().strip('"') for l in open(ENV)
                                                if l.startswith("ELEVENLABS_API_KEY")][0]
VOICE = "ZW7OilF9Tv0XmUNjCE9z"
MODEL = os.environ.get("TTS_MODEL", "eleven_v4")
os.makedirs(f"{HERE}/vo", exist_ok=True)


def cue_times(raw, words):
    """Time of each [cN] mark = start of the first spoken word after it. Needs only the word list, so a mark can be
    moved or added without recording the scene again."""
    idx, pos, text = [], 0, clean(raw)
    for w in words:                      # character index of every word in the clean text
        j = text.find(w["w"], pos)
        j = pos if j < 0 else j
        idx.append(j); pos = j + len(w["w"])
    cues, out = {}, ""
    for p in re.split(r"(\[c\d+\])", raw):
        if re.fullmatch(r"\[c\d+\]", p):
            cues[p[1:-1]] = len(re.sub(r"\s+", " ", out).lstrip()) + 1 if out.strip() else 0
        else:
            out += p
    ct = {}
    for k, ci in cues.items():
        n = next((n for n, j in enumerate(idx) if j >= ci - 1), len(words) - 1)
        ct[k] = round(words[n]["s"], 3)
    return ct


def record(sid, raw):
    text = clean(raw)
    h = hashlib.sha1((MODEL + text).encode()).hexdigest()[:12]
    meta_p = f"{HERE}/vo/{sid}.json"
    if os.path.exists(meta_p) and json.load(open(meta_p)).get("hash") == h:
        meta = json.load(open(meta_p))
        ct = cue_times(raw, meta["words"])   # the words are unchanged, but a [cN] mark may have moved or been added
        if ct != meta.get("cues"):
            meta["cues"] = ct
            json.dump(meta, open(meta_p, "w"))
        return meta
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192",
        headers={"xi-api-key": KEY},
        json={"text": text, "model_id": MODEL,
              "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.15, "speed": 0.96}},
        timeout=600)
    if r.status_code != 200:
        print(sid, r.status_code, r.text[:400]); sys.exit(1)
    j = r.json()
    open(f"{HERE}/vo/{sid}.mp3", "wb").write(base64.b64decode(j["audio_base64"]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{HERE}/vo/{sid}.mp3", "-ar", "48000", "-ac", "1",
                    f"{HERE}/vo/{sid}.wav"], check=True)
    al = j.get("alignment") or j.get("normalized_alignment")
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # the returned characters should equal the text; map char index -> time
    joined = "".join(chars)
    words, i = [], 0
    for m in re.finditer(r"\S+", joined):
        words.append({"w": m.group(), "s": st[m.start()], "e": en[m.end() - 1], "i": m.start()})
    ct = cue_times(raw, words)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", f"{HERE}/vo/{sid}.wav"]))
    meta = {"hash": h, "dur": dur, "cues": ct, "words": [{k: v for k, v in w.items() if k != "i"} for w in words],
            "match": joined.strip() == text}
    json.dump(meta, open(meta_p, "w"))
    return meta


if __name__ == "__main__":
    only = sys.argv[1:]
    tot = 0
    for sid, ch, raw in SCENES:
        if only and sid not in only:
            continue
        m = record(sid, raw)
        tot += m["dur"]
        print(sid, f"{m['dur']:.1f}s", "match" if m["match"] else "TEXT-MISMATCH", m["cues"])
    print("total", round(tot, 1), "s")
