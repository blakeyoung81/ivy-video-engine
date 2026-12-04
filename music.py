"""Audio engine: synthesizes the whole score + sound design from numpy and mixes it with the
narration. Reads out/timeline.json (render.py --timeline). Writes out/music.wav, out/vo.wav, out/audio.wav."""
import json, math, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TL = json.load(open(f"{HERE}/out/timeline.json"))
TOTAL = TL["total"] + 0.5
NS = int(TOTAL * SR)
rng = np.random.default_rng(42)

dry = np.zeros((NS, 2), "f4")      # goes straight to the mix
wet = np.zeros((NS, 2), "f4")      # reverb send
drums = np.zeros((NS, 2), "f4")
sfx = np.zeros((NS, 2), "f4")


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def add(buf, sig, t, amp=1.0, pan=0.0):
    i = int(t * SR)
    if i >= NS or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    n = min(len(sig), NS - i)
    a = (pan + 1) * math.pi / 4
    buf[i:i + n, 0] += sig[:n] * (amp * math.cos(a)); buf[i:i + n, 1] += sig[:n] * (amp * math.sin(a))


_cache = {}


def cached(fn):
    def w(*a):
        k = (fn.__name__,) + tuple(round(x, 3) if isinstance(x, float) else x for x in a)
        if k not in _cache:
            _cache[k] = fn(*a).astype("f4")
        return _cache[k]
    return w


def env(n, a=0.005, r=0.05):
    e = np.ones(n, "f4"); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    na, nr = min(na, n), min(nr, n)
    e[:na] *= np.linspace(0, 1, na) ** 1.5; e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


@cached
def epiano(m, dur, vel):
    """Warm electric-piano / felt tone: decaying partials + a short FM tine."""
    f = mtof(m); n = int((dur + 1.6) * SR); t = np.arange(n) / SR
    bright = 0.35 + 0.65 * vel
    s = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.42 * bright), (3, 0.16 * bright), (4, 0.07 * bright), (5.01, 0.03 * bright)):
        if f * k < 9000:
            s += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.1 + 0.9 * k) * (1.0 + (m - 60) * 0.012))
    s += 0.22 * bright * np.sin(2 * np.pi * f * t + 2.2 * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t * 18)) * np.exp(-t * 6)
    rel = np.ones(n); k0 = int(dur * SR); rel[k0:] = np.exp(-(t[k0:] - dur) * 5.0)
    return s * rel * env(n, 0.006, 0.2) * vel * 0.5


@cached
def pluck(m, dur, vel):
    """Soft kalimba-like pluck."""
    f = mtof(m); n = int((dur + 0.5) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5) + 0.35 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 14) \
        + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30)
    return s * env(n, 0.003, 0.1) * vel * 0.4


@cached
def pad(m, dur, vel):
    """Slow string-like pad: detuned stacks with soft harmonics."""
    f = mtof(m); n = int((dur + 2.5) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for det in (-0.07, 0.0, 0.06):
        ff = f * 2 ** (det / 12)
        ph = rng.uniform(0, 6.28)
        for k in range(1, 7):
            if ff * k < 6000:
                s += np.sin(2 * np.pi * ff * k * t + ph * k) / k ** 1.9
    att = min(1.6, dur * 0.45)
    e = np.minimum(1, t / att) ** 1.4; k0 = int(dur * SR); e[k0:] *= np.exp(-(t[k0:] - dur) * 1.4)
    trem = 1 + 0.08 * np.sin(2 * np.pi * 0.23 * t + f)
    return s * e * trem * vel * 0.12 * env(n, 0.01, 0.4)


@cached
def bass(m, dur, vel):
    f = mtof(m); n = int((dur + 0.3) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3) + 0.08 * np.sin(6 * np.pi * f * t) * np.exp(-t * 6)
    return s * np.exp(-t * 0.9) * env(n, 0.012, 0.18) * vel * 0.5


@cached
def kick(vel):
    n = int(0.5 * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * (42 * t + (105 - 42) / 22 * (1 - np.exp(-22 * t)))
    return np.sin(ph) * np.exp(-t * 9) * env(n, 0.002, 0.1) * vel


def rim(vel):
    n = int(0.09 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1750 * t) + 0.6 * np.sin(2 * np.pi * 430 * t)) * np.exp(-t * 95) + rng.normal(0, 0.25, n) * np.exp(-t * 130)
    return (s * vel * 0.5).astype("f4")


_hp = butter(2, 6500, "hp", fs=SR, output="sos")
_bp = butter(2, [900, 5200], "bp", fs=SR, output="sos")
_lp = butter(2, 7500, "lp", fs=SR, output="sos")


def shaker(vel, long=False):
    n = int((0.11 if long else 0.055) * SR); t = np.arange(n) / SR
    s = sosfilt(_hp, rng.normal(0, 1, n)) * np.exp(-t * (30 if long else 70)) * np.minimum(1, t / 0.004)
    return (s * vel * 0.3).astype("f4")


def whoosh(dur=0.9, up=True):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sosfilt(_bp, rng.normal(0, 1, n))
    sweep = np.sin(2 * np.pi * (300 + (1400 if up else -200) * (t / dur) ** 2) * t)
    e = np.sin(np.pi * t / dur) ** 2
    return ((s * 0.6 + s * sweep * 0.5) * e * 0.3).astype("f4")


def chime(m=91, vel=1.0):
    f = mtof(m); n = int(1.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 11)
    return (s * env(n, 0.002, 0.2) * vel * 0.2).astype("f4")


def boom(vel=1.0):
    n = int(2.6 * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * (34 * t + (70 - 34) / 6 * (1 - np.exp(-6 * t)))
    s = np.sin(ph) * np.exp(-t * 1.8) + sosfilt(butter(2, 220, "lp", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 7) * 0.6
    return (s * env(n, 0.004, 0.6) * vel * 0.8).astype("f4")


def riser(dur=3.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = t / dur
    s = sosfilt(_hp, rng.normal(0, 1, n)) * 0.4 + np.sin(2 * np.pi * (220 * t + 330 * t * x)) * 0.15
    s += np.sin(2 * np.pi * (330 * t + 495 * t * x)) * 0.1
    return (s * x ** 2.5 * env(n, 0.01, 0.03) * 0.3).astype("f4")


def heart(vel=1.0):
    n = int(0.6 * SR); t = np.arange(n) / SR
    lub = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 26)
    d = int(0.2 * SR); dub = np.zeros(n); dub[d:] = np.sin(2 * np.pi * 64 * t[:n - d]) * np.exp(-t[:n - d] * 34) * 0.7
    return ((lub + dub) * vel * 0.9).astype("f4")


# ---------------- harmony ----------------
Q = {"M": [0, 4, 7, 11, 14], "M6": [0, 4, 7, 9, 14], "m": [0, 3, 7, 10, 14], "s": [0, 5, 7, 14], "D": [0, 4, 7, 10, 14], "M5": [0, 7, 12, 16]}
DEG = {"I": (0, "M"), "ii": (2, "m"), "iii": (4, "m"), "IV": (5, "M"), "V": (7, "s"), "vi": (9, "m"), "bVII": (10, "M"),
       "i": (0, "m"), "bIII": (3, "M"), "iv": (5, "m"), "v": (7, "m"), "bVI": (8, "M"), "I6": (0, "M6"), "V/3": (7, "M5")}

# chapter -> key root (midi), bpm, progression (1 bar each), layers
SEC = {
    "pro":      dict(key=50, bpm=66, prog=["I", "IV", "vi", "IV"], pad=1.0, piano="sparse", pluck=0, drums=0, bass=0.4),
    "map":      dict(key=57, bpm=76, prog=["I", "V", "vi", "IV", "I", "iii", "IV", "V"], pad=0.6, piano="arp", pluck=0.7, drums=0.5, bass=0.7),
    "biostats": dict(key=52, bpm=80, prog=["IV", "I", "V", "vi"], pad=0.55, piano="arp", pluck=0.9, drums=0.85, bass=0.8),
    "genetics": dict(key=54, bpm=78, prog=["i", "bVI", "bIII", "bVII"], pad=0.65, piano="mel", pluck=0.85, drums=0.9, bass=0.9),
    "immuno":   dict(key=50, bpm=82, prog=["I", "vi", "IV", "V"], pad=0.5, piano="mel", pluck=0.95, drums=1.0, bass=0.9),
    "micro":    dict(key=53, bpm=80, prog=["I", "iii", "IV", "V", "vi", "IV", "I", "V"], pad=0.6, piano="arp", pluck=0.9, drums=0.9, bass=0.9),
    "neuro":    dict(key=47, bpm=80, prog=["i", "bVII", "bVI", "bVII"], pad=0.6, piano="mel", pluck=0.85, drums=1.0, bass=1.0),
    "cardio":   dict(key=52, bpm=82, prog=["vi", "IV", "I", "V"], pad=0.5, piano="mel", pluck=1.0, drums=1.0, bass=0.95),
    "pulm":     dict(key=48, bpm=78, prog=["I", "V", "vi", "iii", "IV", "I", "ii", "V"], pad=0.55, piano="arp", pluck=0.9, drums=0.85, bass=0.85),
    "repro":    dict(key=55, bpm=80, prog=["I", "IV", "vi", "V"], pad=0.55, piano="arp", pluck=0.95, drums=0.9, bass=0.9),
    "endo":     dict(key=58, bpm=80, prog=["vi", "V", "IV", "I"], pad=0.55, piano="mel", pluck=0.9, drums=0.95, bass=0.9),
    "point":    dict(key=50, bpm=63, prog=["I", "V/3", "vi", "IV", "I", "V", "IV", "IV"], pad=1.0, piano="hymn", pluck=0, drums=0, bass=0.6),
}
MOTIFS = [[4, None, 2, None, 1, 2, None, None], [2, None, None, 4, None, 3, 2, None], [0, 1, 2, None, 4, None, 2, None],
          [4, None, 3, 2, None, None, 1, None]]


def chord(key, name):
    off, q = DEG[name]
    return key + off, [key + off + x for x in Q[q]]


def section(ch, t0, t1, first=False, last=False):
    S = SEC[ch]; beat = 60.0 / S["bpm"]; bar = beat * 4
    nb = int(math.ceil((t1 - t0) / bar))
    key = S["key"]
    for b in range(nb):
        tb = t0 + b * bar
        if tb >= t1 - 0.2:
            break
        root, notes = chord(key, S["prog"][b % len(S["prog"])])
        # intensity arc: quiet first bar, drop the drums for a bar every 8, thin out last bar
        intro = b == 0; fill = (b % 8 == 7); outro = tb + bar >= t1 - 0.3
        up = [n + 12 if n < 55 else n for n in notes]
        # pad
        if S["pad"]:
            for i, n in enumerate(up[:4]):
                add(wet, pad(n, bar * 1.02, 0.8), tb, 0.55 * S["pad"], pan=(-0.6 + 0.4 * i))
            add(wet, pad(root - 12 if root > 52 else root, bar * 1.02, 0.8), tb, 0.35 * S["pad"])
        # bass
        if S["bass"]:
            br = root - 24 if root - 24 >= 28 else root - 12
            add(dry, bass(br, beat * 1.9, 0.9), tb, 0.5 * S["bass"])
            if S["drums"] and not intro:
                add(dry, bass(br, beat * 0.9, 0.7), tb + beat * 2.5, 0.42 * S["bass"])
                if b % 2 == 1:
                    add(dry, bass(br + 7, beat * 0.5, 0.6), tb + beat * 3.5, 0.32 * S["bass"])
        # pluck ostinato (8ths with a lilt)
        if S["pluck"] and not intro:
            pat = [0, 2, 1, 2, 3, 2, 1, 2] if b % 4 != 3 else [0, 1, 2, 3, 4, 3, 2, 1]
            for i, p in enumerate(pat):
                if outro and i > 4:
                    break
                n = up[p % len(up)] + 12
                sw_ = 0.035 * beat if i % 2 else 0.0
                v = (0.75 if i % 2 == 0 else 0.5) * rng.uniform(0.85, 1.0)
                add(dry, pluck(n, beat * 0.5, round(v, 1)), tb + i * beat / 2 + sw_, 0.42 * S["pluck"], pan=0.45 * math.sin(i * 1.7 + b))
                add(wet, pluck(n, beat * 0.5, round(v, 1)), tb + i * beat / 2 + sw_, 0.16 * S["pluck"], pan=-0.4)
        # piano
        mode = S["piano"]
        if mode == "arp" and not intro:
            for i, p in enumerate([0, 2, 4, 2] if b % 2 == 0 else [1, 3, 4, 3]):
                n = up[p % len(up)]
                v = round(rng.uniform(0.45, 0.7), 1)
                add(dry, epiano(n, beat * 1.0, v), tb + i * beat + rng.uniform(0, 0.012), 0.5, pan=-0.25); add(wet, epiano(n, beat, v), tb + i * beat, 0.25)
        elif mode == "mel" and not intro:
            add(dry, epiano(up[0], beat * 3.5, 0.5), tb, 0.42, pan=-0.3); add(dry, epiano(up[1], beat * 3.5, 0.4), tb + 0.02, 0.36, pan=-0.2)
            add(dry, epiano(up[2], beat * 3.5, 0.4), tb + 0.035, 0.36, pan=-0.1)
            mot = MOTIFS[(b // 2 + (key % 4)) % len(MOTIFS)] if b % 2 == 0 else MOTIFS[(b // 2 + 1 + key) % len(MOTIFS)]
            for i, d in enumerate(mot):
                if d is None or (fill and i > 5):
                    continue
                n = up[d % len(up)] + 12
                v = round(rng.uniform(0.5, 0.8), 1)
                add(dry, epiano(n, beat * 0.9, v), tb + i * beat / 2 + rng.uniform(0, 0.015), 0.5, pan=0.3)
                add(wet, epiano(n, beat * 0.9, v), tb + i * beat / 2, 0.3, pan=0.3)
        elif mode == "sparse":
            for i, (d, off) in enumerate([(4, 0.0), (2, 1.5), (3, 3.0)] if b % 2 == 0 else [(1, 0.5), (4, 2.0)]):
                n = up[d % len(up)] + 12
                add(dry, epiano(n, beat * 2.5, 0.5), tb + off * beat, 0.42, pan=0.2 - 0.2 * i); add(wet, epiano(n, beat * 2.5, 0.5), tb + off * beat, 0.5)
        elif mode == "hymn":
            for i, n in enumerate([root - 12] + up[:3]):
                add(dry, epiano(n, bar * 0.95, 0.6), tb + 0.03 * i, 0.5, pan=-0.3 + 0.2 * i); add(wet, epiano(n, bar * 0.95, 0.6), tb + 0.03 * i, 0.45)
            mel = [(4, 0), (3, 2), (2, 3)] if b % 4 in (0, 2) else [(2, 0), (1, 1.5), (0, 3)] if b % 4 == 1 else [(1, 0), (2, 2)]
            for d, off in mel:
                n = up[d % len(up)] + 12
                add(dry, epiano(n, beat * 1.8, 0.7), tb + off * beat, 0.6, pan=0.25); add(wet, epiano(n, beat * 1.8, 0.7), tb + off * beat, 0.6)
        # drums
        if S["drums"] and not intro and not outro:
            g = S["drums"]
            if not fill:
                add(drums, kick(1.0), tb, 0.8 * g); add(drums, kick(0.8), tb + beat * 2.5, 0.6 * g)
                for k in (1, 3):
                    add(drums, rim(0.9), tb + beat * k, 0.5 * g, pan=0.2)
            for i in range(8):
                add(drums, shaker(0.9 if i % 2 == 0 else 0.55, long=(i == 7 and b % 4 == 3)), tb + i * beat / 2 + (0.035 * beat if i % 2 else 0),
                    0.3 * g, pan=-0.35)
            if fill:
                for i in range(4):
                    add(drums, rim(0.5 + 0.12 * i), tb + beat * (3 + i * 0.25), 0.4 * g, pan=-0.2 + 0.15 * i)


def build_music():
    for c in TL["chapters"]:
        section(c["id"], c["t0"], c["t1"])
    sc = {s["id"]: s for s in TL["scenes"]}
    # ---- sound design on the cues ----
    first_of = {c["id"]: c["t0"] for c in TL["chapters"]}
    for cid, t0 in first_of.items():
        if cid != "pro":
            add(sfx, boom(0.9), t0 + 0.05, 0.8); add(wet, boom(0.6), t0 + 0.05, 0.5); add(sfx, whoosh(1.2), t0 - 0.9, 0.9, pan=-0.3)
            add(wet, chime(86, 0.9), t0 + 0.1, 0.9, pan=0.3)
    for s in TL["scenes"]:
        key = SEC[s["chapter"]]["key"]
        for i, (k, t) in enumerate(sorted(s["cues"].items(), key=lambda x: x[1])):
            add(sfx, whoosh(0.6, up=i % 2 == 0), t - 0.42, 0.2, pan=0.5 if i % 2 else -0.5)
            add(wet, chime(key + 36 + [0, 7, 4, 12, 2, 9][i % 6], 0.8), t - 0.02, 0.55, pan=0.4 if i % 2 else -0.4)
    # cold open: the constellation gathers into Ivy
    s00 = sc.get("s00")
    if s00:
        a0 = s00["t0"]
        add(sfx, riser(2.6), a0 + 1.0, 0.6); add(wet, riser(2.6), a0 + 1.0, 0.4)
        for i, mm in enumerate([62, 66, 69, 74, 78, 81]):
            add(wet, chime(mm, 0.9), a0 + 2.9 + i * 0.16, 0.7, pan=-0.6 + 0.24 * i)
        add(wet, boom(0.6), a0 + 4.3, 0.5); add(wet, chime(86, 1.0), a0 + 4.75, 0.9); add(wet, chime(93, 0.8), a0 + 4.9, 0.7, pan=0.3)
    # title: riser into the flash
    t2 = sc["s02"]["t0"]
    add(sfx, riser(3.4), t2 - 2.0, 0.9); add(wet, riser(3.4), t2 - 2.0, 0.5)
    add(sfx, boom(1.0), t2 + 1.55, 1.0); add(wet, boom(1.0), t2 + 1.55, 0.8)
    for i, m in enumerate([62, 66, 69, 74, 78, 81, 86, 90]):
        add(wet, chime(m, 1.0), t2 + 1.6 + i * 0.09, 0.9, pan=-0.7 + 0.2 * i)
    # the switch: rhythmic pulse in s16
    s16 = sc.get("s16")
    if s16:
        t = s16["cues"].get("c1", s16["t0"] + 2.0)
        while t < s16["t0"] + s16["dur"] - 2.0:
            add(sfx, whoosh(1.6, up=True), t, 0.30, pan=-0.3)
            add(sfx, whoosh(1.6, up=False), t + 2.0, 0.25, pan=0.3)
            t += 4.0
        c3 = s16["cues"].get("c3", s16["t0"] + 15.0)
        add(sfx, boom(0.95), c3, 0.9); add(wet, boom(0.8), c3, 0.8)
    # finale: heartbeat + constellation swell + seamless loop chord
    s17 = sc.get("s17")
    if s17:
        t = s17["cues"].get("c3", s17["t0"] + 12.0)
        c5 = s17["cues"].get("c5", s17["t0"] + s17["dur"] - 8.0)
        while t < c5:
            add(sfx, heart(0.85), t, 0.75); t += 1 / 1.1
        c6 = s17["cues"].get("c6", s17["t0"] + s17["dur"] - 4.0)
        add(sfx, riser(3.0), c6, 0.65); add(wet, riser(3.0), c6, 0.45)
        tp = min(TL["total"] - 2.0, c6 + 3.2)
        add(sfx, boom(0.95), tp, 0.85); add(wet, boom(0.95), tp, 0.85)
        for i, m in enumerate([50, 57, 62, 66, 69, 74, 78, 86]):
            add(wet, epiano(m, 5.5, 0.8), tp + 0.05 * i, 0.8, pan=-0.6 + 0.17 * i)
            add(wet, pad(m if m < 80 else m - 12, 6.5, 0.8), tp, 0.5, pan=0.6 - 0.17 * i)
        add(wet, chime(98, 1.0), tp + 0.6, 0.9)


def reverb(x, secs=3.2, seed=1):
    n = int(secs * SR); t = np.arange(n) / SR
    g = np.random.default_rng(seed)
    out = np.zeros((len(x) + n - 1, 2), "f4")
    mono = x  # stereo in
    for c in range(2):
        ir = g.normal(0, 1, n) * np.exp(-t * (6.9 / secs)) * np.minimum(1, t / 0.012)
        ir = sosfilt(butter(1, 5200, "lp", fs=SR, output="sos"), ir); ir /= np.sqrt((ir ** 2).sum())
        out[:, c] = fftconvolve(mono[:, c] * 0.75 + mono[:, 1 - c] * 0.25, ir).astype("f4")
    return out[:len(x)]


def follower(x, att=0.02, rel=0.35):
    a = np.abs(x); blk = 480
    m = a[:len(a) // blk * blk].reshape(-1, blk).max(1)
    e = np.zeros_like(m); v = 0.0; ka, kr = math.exp(-blk / SR / att), math.exp(-blk / SR / rel)
    for i, s in enumerate(m):
        v = ka * v + (1 - ka) * s if s > v else kr * v + (1 - kr) * s; e[i] = v
    return np.interp(np.arange(len(x)), np.arange(len(m)) * blk + blk / 2, e)


def main():
    print("composing..."); build_music()
    print("reverb...")
    music = dry + drums * 0.8 + 0.9 * reverb(wet + dry * 0.12 + drums * 0.06)
    music = sosfilt(_lp, music, axis=0).astype("f4")
    fxs = sfx + 0.5 * reverb(sfx, 2.2, 5)
    # narration
    vo = np.zeros(NS, "f4")
    for s in TL["scenes"]:
        x, sr = sf.read(f"{HERE}/vo/{s['id']}.wav", dtype="float32"); assert sr == SR
        i = int((s["t0"] + s.get("lead", TL["lead"])) * SR); vo[i:i + len(x)] += x[:NS - i]
    vo = sosfilt(butter(2, 70, "hp", fs=SR, output="sos"), vo).astype("f4")
    act = np.abs(vo) > 0.02
    vrms = math.sqrt(float((vo[act] ** 2).mean())); vo *= 0.12 / vrms            # speech RMS ~ -18 dBFS
    e = follower(vo); duck = 1.0 - 0.62 * np.clip(e / 0.06, 0, 1) ** 0.7
    mrms = math.sqrt(float((music ** 2).mean())); music *= 0.060 / mrms          # bed target
    fxs *= 0.06 / max(1e-9, math.sqrt(float((fxs[np.abs(fxs).max(1) > 1e-4] ** 2).mean()))) * 0.6
    # fades
    t = np.arange(NS) / SR
    g = np.clip(t / 2.5, 0, 1) * np.clip((TL["total"] - 0.3 - t) / 3.5, 0, 1)
    bed = (music * duck[:, None] + fxs * (0.55 + 0.45 * duck[:, None])) * g[:, None]
    mix = bed + vo[:, None]
    mix = np.tanh(mix * 1.5) / 1.5 * 1.25
    sf.write(f"{HERE}/out/music.wav", bed, SR); sf.write(f"{HERE}/out/vo.wav", vo, SR)
    sf.write(f"{HERE}/out/audio_raw.wav", mix, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{HERE}/out/audio_raw.wav", "-af",
                    "loudnorm=I=-15:TP=-2.5:LRA=13", "-ar", "48000", f"{HERE}/out/audio.wav"], check=True)
    print("peak", float(np.abs(mix).max()), "len", NS / SR)


if __name__ == "__main__":
    main()
