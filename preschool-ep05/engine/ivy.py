"""Ivy, the narrator. The approved drawing (assets/ivy_<pose>.png) is never redrawn: it is cut along three lines
(waist, chin, base of the sprout) and each piece leans about its line, so he breathes, sways and nods; his mouth is
one parametric shape that morphs between the sounds of the narration (mouth track), and his eyes blink.
A port of the brick-videos rig (master/ivy/README.md there) to Skia, so both pipelines draw the same Ivy.

  track = build_track(scenes, total)      # one mouth shape + loudness per 1/30 s for the whole film
  ivy = Ivy(track); ivy.draw(canvas, T, x, bottom, h, pose="ivy_point", a=1.0)
"""
import json, math, os, re, subprocess, wave
import numpy as np
import skia

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = f"{HERE}/assets"
MAN = json.load(open(f"{ASSETS}/ivy_manifest.json"))
TFPS = 30

# ---------------------------------------------------------------- mouth track
V2 = {'aI': 'AE', 'aU': 'AW', 'eI': 'HE', 'oU': 'OW', 'OI': 'OE', 'i@': 'EU', 'e@': 'HU', 'U@': 'WU', 'aI@': 'AE',
      'aI3': 'AE', 'o@': 'OU', 'A@': 'AU'}


def _shapes(p):
    """espeak phoneme -> (mouth shapes, relative length)"""
    q = p.rstrip(':').rstrip('2').rstrip('#') if len(p) > 1 else p; long_ = p.endswith(':')
    if q in V2: return V2[q], 1.7
    if q in ('p', 'b', 'm'): return 'M', 0.55
    if q in ('f', 'v'): return 'F', 0.7
    if q in ('T', 'D'): return 'T', 0.7
    if q in ('l', '@L', 'L'): return 'L', 0.7
    if q in ('w', 'r', 'R', '3', 'u', 'U', 'r-'): return 'W', 1.5 if long_ or q in ('u', '3') else 0.75
    if q in ('S', 'Z', 'tS', 'dZ'): return 'C', 0.8
    if q in ('s', 'z', 't', 'd', 'n', 'k', 'g', 'N', 'h', 'j', 'x', '?', 't#', 'n-', 'z#'):
        return 'S', 0.55 if q in ('t', 'd', 'k', 'g', '?') else 0.7
    if q in ('i', 'I', 'I2', 'I#', 'i@3'): return 'E', 1.5 if long_ or q == 'i' else 1.0
    if q in ('E', 'a', 'a#', 'E2'): return 'H', 1.1
    if q in ('A', 'V', '0', 'aa', 'A@'): return 'A', 1.5 if long_ else 1.15
    if q in ('O', 'o', 'O2', 'oo'): return 'O', 1.5 if long_ else 1.1
    if q in ('@', '@2', '@5', '3:', 'I2', 'a2'): return 'U', 0.8
    return ('U' if re.search(r'[aeiouAEIOU@3]', q) else 'S'), 0.8


def build_track(scenes, total, cache_dir=None):
    """scenes: objects with sid, t0, lead, words [{'w','s','e'}] (scene-relative, lead included)."""
    cache_dir = cache_dir or f"{HERE}/out"
    os.makedirs(cache_dir, exist_ok=True)
    key = json.dumps([(s.sid, round(s.t0, 3), len(s.words), round(s.words[-1]["e"], 3)) for s in scenes])
    cp = f"{cache_dir}/mouth.json"
    if os.path.exists(cp):
        j = json.load(open(cp))
        if j.get("key") == key:
            return j
    pc = f"{HERE}/vo/phon_cache.json"; CACHE = json.load(open(pc)) if os.path.exists(pc) else {}

    def phon(word):
        w = re.sub(r"[^A-Za-z0-9'+.\-]", '', word).strip('.-') or 'a'
        if w not in CACHE:
            o = subprocess.run(['espeak-ng', '-q', '-x', '-v', 'en-us', '--sep= ', w.replace('+', ' plus ').replace('-', ' ')],
                               capture_output=True, text=True).stdout
            CACHE[w] = [re.sub(r"[',%=_|:]*", '', p) + (':' if ':' in p else '') for p in o.split() if re.sub(r"[',%=_|]", '', p)]
        return CACHE[w]

    n = int(total * TFPS) + 2
    rms = np.zeros(n); segs = []; XP = ['.'] * n
    for s in scenes:
        w = wave.open(f"{HERE}/vo/{s.sid}.wav"); sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        hop = sr / TFPS; f0 = int(round((s.t0 + s.lead) * TFPS))
        for i in range(int(len(x) / hop)):
            if f0 + i < n:
                rms[f0 + i] = math.sqrt(float((x[int(i * hop):int((i + 1) * hop)] ** 2).mean()))
        ws = [[d["w"], d["s"], d["e"]] for d in s.words]
        for i in range(len(ws) - 1):                 # speech does not close the mouth between words
            if ws[i + 1][1] - ws[i][2] < 0.2: ws[i][2] = ws[i + 1][1]
        for word, a, b in ws:
            mk = '?' if word.rstrip('"\')').endswith('?') else '!' if word.rstrip('"\')').endswith('!') else ''
            if mk:
                for f_ in range(max(0, int((s.t0 + a - 0.35) * TFPS)), min(n, int((s.t0 + b + 0.3) * TFPS))): XP[f_] = mk
            ph = [_shapes(p) for p in phon(word)] or [('U', 1)]
            parts = [(c, wt / len(sh)) for sh, wt in ph for c in sh]; tot = sum(wt for _, wt in parts); acc = a
            for c, wt in parts:
                d = (b - a) * wt / tot; segs.append((s.t0 + acc, s.t0 + acc + d, c)); acc += d
    json.dump(CACHE, open(pc, "w"))
    ref = np.percentile(rms[rms > 0], 90) if (rms > 0).any() else 1; amp = rms / (ref + 1e-6)
    out = ['X'] * n; LEADF = 1.0 / TFPS
    for a, b, c in segs:
        f0, f1 = int(round((a - LEADF) * TFPS)), int(round((b - LEADF) * TFPS))
        if f1 <= f0 and c in 'MF': f1 = f0 + 1
        for f in range(max(0, f0), min(n, f1)): out[f] = c
    for f in range(n):
        if amp[min(n - 1, f + 1)] < 0.05 and amp[f] < 0.05 and out[f] not in 'MF': out[f] = 'X'
        if out[f] == 'A' and amp[f] < 0.3: out[f] = 'H'
    smo = np.convolve(np.sqrt(np.clip(amp, 0, 1.2) / 1.2), [0.25, 0.5, 0.25], mode='same')
    A = ''.join(str(int(round(min(1.0, v) * 9))) for v in np.roll(smo, -1))
    j = {"key": key, "fps": TFPS, "s": ''.join(out), "a": A, "x": ''.join(XP)}
    json.dump(j, open(cp, "w"))
    return j


# ---------------------------------------------------------------- drawing
VS = {'X': [24, 0, 7, 0, 0, 0], 'M': [21, 0, 1, 0, 0, 0], 'F': [19, 6, 0, 1, 0, 0], 'T': [21, 12, 0, 1, 0, 1],
      'L': [20, 18, 0, .8, 0, 1], 'W': [9, 11, 0, 0, 0, 0], 'C': [13, 14, 0, 1, 1, 0], 'S': [23, 8, 2, 1, 1, 0],
      'U': [18, 13, 1, .5, 0, .3], 'E': [28, 14, 3, 1, 0, .2], 'H': [25, 24, 1, 1, 0, .6], 'A': [24, 34, 0, .7, 0, 1],
      'O': [14, 27, 0, 0, 0, .4]}
INKC = 0xFF3B2A12


def _hex(h, a=1.0):
    h = h.lstrip('#'); return skia.Color4f(int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def _hsh(n):
    v = math.sin(n * 127.1 + 311.7) * 43758.5453; return v - math.floor(v)


def _seg(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def _back(x, s=1.6):
    x = min(max(x, 0.0), 1.0) - 1; return 1 + x * x * ((s + 1) * x + s)


class Ivy:
    def __init__(self, track=None, assets_dir=None):
        self.mt = track
        adir = assets_dir or os.environ.get("IVY_ASSETS") or ASSETS
        self.man = json.load(open(f"{adir}/ivy_manifest.json"))
        self.img = {p: skia.Image.open(f"{adir}/{p}.png") for p in self.man}
        self.samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        self.img = {p: im.withDefaultMipmaps() if hasattr(im, "withDefaultMipmaps") else im for p, im in self.img.items()}

    # track helpers
    def _shp(self, i):
        mt = self.mt
        return mt["s"][i] if mt and 0 <= i < len(mt["s"]) else 'X'

    def _amp(self, i):
        mt = self.mt
        if not mt: return 0.0
        return int(mt["a"][max(0, min(len(mt["a"]) - 1, i))]) / 9

    def _x(self, i):
        mt = self.mt
        return mt["x"][max(0, min(len(mt["x"]) - 1, i))] if mt else '.'

    def draw(self, c, T, x, bottom, h, pose="ivy_point", a=1.0, flip=False, pop=1.0, hop=0.0, talk_gate=1.0):
        """c: skia canvas. T: film time (s). (x, bottom): where his feet are centred. h: height in px."""
        if a <= 0.003 or pop <= 0.01:
            return
        M = self.man[pose]; img = self.img[pose]; IW, IH = M["size"]; k = h / IH
        ft = T * TFPS; f = int(math.floor(ft)); fr = ft - f
        shp = (lambda i: self._shp(i)) if talk_gate > 0.5 else (lambda i: 'X')
        ampAt = self._amp
        amp = ampAt(f) * (1 - fr) + ampAt(f + 1) * fr; cur = shp(f)

        def smooth(fn, n):
            s = w = 0.0
            for d in range(-n, n + 1):
                g = 1 - abs(d) / (n + 1); s += fn(f + d) * g; w += g
            return s / w
        talk = smooth(lambda i: 1.0 if shp(i) != 'X' else 0.0, 6); energy = smooth(ampAt, 5) * talk
        punch = max(0.0, amp - smooth(ampAt, 12)) * 2.2 * talk
        ask = smooth(lambda i: 1.0 if self._x(i) == '?' else 0.0, 5); wow = smooth(lambda i: 1.0 if self._x(i) == '!' else 0.0, 5)

        def drift(rate, seed, TT=T):
            u = TT * rate; i = math.floor(u); e = u - i; s = e * e * (3 - 2 * e)
            return (_hsh(i + seed) * (1 - s) + _hsh(i + 1 + seed) * s) * 2 - 1
        # mouth: blend of the shapes around this frame
        q = [0.0] * 6; wsum = 0.0
        for d in range(-3, 4):
            wgt = max(0.0, 1 - abs(f + d + 0.5 - ft) / 1.9)
            if not wgt: continue
            v = VS.get(shp(f + d), VS['X'])
            for i in range(6): q[i] += v[i] * wgt
            wsum += wgt
        mw, mo, mc, tu, tl, tg = [v / (wsum or 1) for v in q]
        mo *= 0.7 + 0.45 * min(1.1, amp)
        if cur == 'M': mo = 0; mw = min(mw, 21)
        elif cur == 'F': mo = min(mo, 5.5)
        mx, my, sc = M["cx"], M["cy"] + 5, 1.75
        sw = lambda v: v * 1.25 / sc
        smile = 1 - talk; dip = (mc + 3 * smile) * max(0.0, 1 - mo / 9)
        cu = 2 * (dip - 0.3 * mo); cl = 2 * (dip + 0.7 * mo); top = my + cu / 2; bot = my + cl / 2
        lift = 2.5 * smile + 1.5 * wow
        # body motion
        chin = M["face"][3]; waist = min(IH * 0.86, chin + 105); sprout = M.get("top", 0) + 62
        breathe = math.sin(T * 1.7)
        kb = 0.012 * math.sin(T * 0.9) + 0.016 * drift(0.7, 3) * (0.4 + energy); sb = 1 + 0.006 * breathe + 0.006 * energy
        fl = -1 if flip else 1
        kh = (0.03 * drift(1.15, 11) + 0.018 * drift(2.6, 23)) * (0.25 + 0.75 * talk) + 0.04 * ask * fl + 0.008 * math.sin(T * 0.6)
        nod = min(0.05, punch * 0.045 + wow * 0.012); sh = 1 - nod + 0.012 * (mo / 34) * talk + 0.008 * ask
        kprev = 0.045 * drift(1.15, 11, T - 0.12) * (0.25 + 0.75 * talk)
        ks = (kprev * 0.03 / 0.045 - 0.03 * drift(1.15, 11) * (0.25 + 0.75 * talk)) * 2.6 + 0.03 * math.sin(T * 3.1)
        bob = math.sin(T * 2.4) * 2 - energy * 3 - punch * 3; sway = math.sin(T * 1.3) * 0.8
        # blink
        bp = 3.1 + _hsh(math.floor(T / 3.1) + 2) * 1.3; bt = T % bp
        blink = math.sin(math.pi * bt / 0.15) if bt < 0.15 else (
            math.sin(math.pi * (bt - 0.28) / 0.14) if (_hsh(math.floor(T / bp) + 40) > 0.75 and 0.28 < bt < 0.42) else 0.0)
        brow = min(1.0, max(0.0, ask * 1.1 + wow + punch * 0.7 - 0.25))

        c.save()
        if a < 0.999:
            c.saveLayerAlpha(None, int(255 * a))
        c.translate(x, bottom - hop * (h / 640) + bob * k)
        c.rotate(sway); c.scale(pop * fl, pop); c.scale(k, k); c.translate(-IW / 2, -IH)
        paint = skia.Paint(AntiAlias=True)

        def piece(y0, y1):
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-IW * 0.5, y0, IW * 1.5, y1 + 1.2), True)
            c.drawImage(img, 0, 0, self.samp, paint); c.restore()

        def lean(line, kk, ss):
            m = skia.Matrix(); m.setAll(1, -kk, kk * line, 0, ss, line - ss * line, 0, 0, 1); c.concat(m)
        piece(waist, IH)
        c.save(); lean(waist, kb, sb)
        piece(chin, waist)
        c.save(); lean(chin, kh, sh)
        piece(sprout, chin)
        c.save(); lean(sprout, ks, 1.0); piece(-IH * 0.2, sprout); c.restore()
        self._face(c, M, blink, brow, ask, mx, my, sc, sw, mw, mo, cu, cl, top, bot, lift, dip, cur, tu, tl, tg)
        c.restore(); c.restore()
        if a < 0.999:
            c.restore()
        c.restore()

    def _face(self, c, M, blink, brow, ask, x, y, sc, sw, mw, mo, cu, cl, top, bot, lift, dip, cur, tu, tl, tg):
        colr = _hex(M["col"]); dark = _hex('#1d1408')
        brow_c = _hex(M.get("brow_col", "#2f2410"))
        lid_cols = M.get("lid_cols")
        P = lambda col_, **kw: skia.Paint(AntiAlias=True, Color4f=col_, **kw)
        ST = lambda col_, w: skia.Paint(AntiAlias=True, Color4f=col_, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                                        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        ov = lambda cx, cy, rx, ry: skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)
        eyes_on = blink > 0.02
        for n, E in enumerate(M.get("eyes", [])):
            ex, ey = E["c"]; erx, ery = E["r"]
            rx, ry = erx - 2.0, ery - 2.0
            lidU = min(1.0, blink * 1.15)
            ec = _hex(lid_cols[n]) if (lid_cols and n < len(lid_cols)) else colr
            # Seamless eyelid curtain over the original drawn eye (preserves 2D & 3D eye art cleanly!)
            if eyes_on and lidU > 0.02:
                c.save()
                cp = skia.Path(); cp.addOval(ov(ex, ey, erx + 3.0, ery + 3.0))
                c.clipPath(cp, True)
                # Softly shaded eyelid descending from top of eye socket
                lid_h = (2.0 * (ery + 4.0)) * lidU
                c.drawRect(skia.Rect.MakeXYWH(ex - erx - 6, ey - ery - 6, 2 * erx + 12, lid_h + 2), P(ec))
                c.restore()
                # Crisp curved lash line along descending eyelid, resting cleanly at lower-mid eye when shut
                ly = ey - ery * 0.85 + ery * 1.15 * lidU
                curve_dip = 8.0 * lidU if lidU < 0.75 else 15.0 * lidU
                lp = skia.Path()
                lp.moveTo(ex - rx * 0.86, ly - 3.0 * lidU)
                lp.quadTo(ex, ly + curve_dip, ex + rx * 0.86, ly - 3.0 * lidU)
                c.drawPath(lp, ST(dark, 5.8 * min(1.0, lidU * 2.5)))
            # Always-on expressive eyebrows (never pop in/out; smoothly arch on emphasis/questions)
            side = -1 if n == 0 else 1
            by = ey - ery - 11.0 - 9.0 * brow - (5.0 * ask if n == 1 else 0.0)
            tilt = side * (2.0 + 2.2 * brow)
            arch = 8.0 + 6.0 * brow
            bpth = skia.Path()
            bpth.moveTo(ex - rx * 0.62, by - tilt)
            bpth.quadTo(ex, by - arch, ex + rx * 0.62, by + tilt)
            c.drawPath(bpth, ST(skia.Color4f(brow_c.fR, brow_c.fG, brow_c.fB, 0.82 + 0.18 * brow), 4.8))
        # paint out the drawn smile
        c.save(); c.translate(M["cx"], M["cy"] + 3); c.scale(48, 26)
        sh = skia.GradientShader.MakeRadial((0, 0), 1.0, [colr.toColor(), colr.toColor(), skia.Color4f(colr.fR, colr.fG, colr.fB, 0).toColor()],
                                            [0.0, 0.7, 1.0])
        c.drawCircle(0, 0, 1.0, skia.Paint(AntiAlias=True, Shader=sh)); c.restore()
        # the mouth
        c.save(); c.translate(x, y); c.scale(sc, sc); c.translate(-x, -y)
        ink = skia.Color4f.FromColor(INKC)
        if mo < 1.6:
            p = skia.Path(); p.moveTo(x - mw, y - lift); p.quadTo(x, y + 2 * dip + (1 if cur == 'M' else 0), x + mw, y - lift)
            c.drawPath(p, ST(ink, sw(6 if cur == 'M' else 5)))
        else:
            mp = skia.Path(); mp.moveTo(x - mw, y - lift); mp.quadTo(x, y + cu, x + mw, y - lift); mp.quadTo(x, y + cl, x - mw, y - lift); mp.close()
            c.drawPath(mp, P(_hex('#5a1420')))
            c.save(); c.clipPath(mp, True)
            th = min(8, mo * 0.42) * min(1, tu); bh = min(5.5, mo * 0.26) * min(1, tl); tgy = bot - min(mo * 0.3, 7)
            if tg > 0.08:
                c.drawOval(ov(x, tgy + (1 - min(1, tg)) * 6, mw * 0.62, max(3, mo * 0.36)), P(_hex('#ff7d8e')))
                c.drawLine(x, tgy - mo * 0.2, x, bot, ST(_hex('#e45d72'), 1.6))
            if th > 0.6:
                c.drawRoundRect(skia.Rect.MakeXYWH(x - mw, top - 6, 2 * mw, th + 6 + max(0, -cu / 2) * 0.5), 3, 3, P(skia.Color4f(1, 1, 1, 1)))
            if bh > 0.6:
                c.drawRoundRect(skia.Rect.MakeXYWH(x - mw * 0.8, bot - bh, 1.6 * mw, bh + 6), 3, 3, P(skia.Color4f(1, 1, 1, 1)))
            c.restore()
            c.drawPath(mp, ST(ink, sw(4.5)))
            if mo > 9:
                lp = skia.Path(); lp.moveTo(x - mw * 0.45, bot + 6); lp.quadTo(x, bot + 9, x + mw * 0.45, bot + 6)
                c.drawPath(lp, ST(skia.Color4f(ink.fR, ink.fG, ink.fB, 0.35), sw(2.4)))
        c.restore()


def portrait_points(pose, cx, bottom, h, n, seed=1, edge=0.0):
    """n points sampled from the drawing's opaque pixels (optionally weighted toward outlines) + their colours.
    -> (pts [n,2] float32 in screen px, cols [n,3] 0..1)"""
    from PIL import Image, ImageFilter
    im = Image.open(f"{ASSETS}/{pose}.png").convert("RGBA"); arr = np.asarray(im).astype("f4") / 255
    al = arr[..., 3]; w = (al > 0.5).astype("f8")
    if edge > 0:
        g = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype("f8") / 255
        ae = np.asarray(im.getchannel("A").filter(ImageFilter.FIND_EDGES)).astype("f8") / 255
        w = w * (1 - edge) * 0.15 + np.clip(g * (al > 0.5) + ae, 0, 1) * edge
    r = np.random.default_rng(seed); p = w.ravel() / w.sum()
    idx = r.choice(p.size, size=n, p=p); IH, IW = al.shape; k = h / IH
    px = idx % IW; py = idx // IW
    pts = np.stack([cx + (px - IW / 2) * k, bottom + (py - IH) * k], 1).astype("f4") + r.normal(0, 0.6, (n, 2)).astype("f4")
    return pts, arr[py, px, :3].astype("f4")


def move(t, waypoints, dur=0.95, hop_h=46.0, a=1.0):
    """Smoothly glide & hop the mascot between staged positions on screen.
    waypoints: list of (t_start, x, bottom, h, pose[, flip]) sorted by t_start.
    Returns dict(x, bottom, h, a, pose, flip, hop) ready for Scene.ivy(self, t)."""
    def _unpack(w):
        return (w[0], w[1], w[2], w[3], w[4], bool(w[5]) if len(w) > 5 else False)
    cur = _unpack(waypoints[0])
    hop = 0.0
    for nxt_raw in waypoints[1:]:
        nxt = _unpack(nxt_raw)
        if t < nxt[0]:
            break
        k = (t - nxt[0]) / dur
        if k < 1.0:
            s = k * k * (3.0 - 2.0 * k)
            x = cur[1] + (nxt[1] - cur[1]) * s
            b = cur[2] + (nxt[2] - cur[2]) * s
            h = cur[3] + (nxt[3] - cur[3]) * s
            pose = nxt[4] if k >= 0.45 else cur[4]
            flip = nxt[5] if k >= 0.45 else cur[5]
            dist = math.hypot(nxt[1] - cur[1], nxt[2] - cur[2])
            hop = (hop_h if dist > 30 else 16.0) * math.sin(math.pi * k)
            cur = (nxt[0], x, b, h, pose, flip)
            break
        cur = nxt
    return dict(x=cur[1], bottom=cur[2], h=cur[3], a=a, pose=cur[4], flip=cur[5], hop=hop)
