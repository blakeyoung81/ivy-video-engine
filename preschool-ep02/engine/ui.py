"""Skia drawing helpers. Two layers per frame: `ui` (crisp) and `glow` (emissive, blooms).
All coordinates are 1920x1080 pixels, top-left origin. Colours are (r,g,b) 0..1 sRGB."""
import math
import numpy as np
import skia

W, H = 1920, 1080
WHITE = (1.0, 1.0, 1.0)
INK = (0.90, 0.93, 1.0)       # default body text
DIM = (0.60, 0.66, 0.80)      # secondary text
GOOD = (0.45, 1.0, 0.65)
BAD = (1.0, 0.40, 0.40)
WARN = (1.0, 0.78, 0.35)

FAMS = {"sans": "Avenir Next", "serif": "Baskerville", "mono": "Menlo", "disp": "Didot"}
_tf, _font = {}, {}


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def sm(t, a, b):
    """smoothstep of t from a to b (0 before a, 1 after b)."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x)


def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def back(x, s=1.6):
    x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)


def app(t, t0, d=0.5):
    """0..1 ease-out appearance starting at t0."""
    return ease((t - t0) / d)


def pulse(t, t0, d=0.6):
    """0 -> 1 -> 0 flash centred shortly after t0."""
    x = (t - t0) / d
    return math.sin(math.pi * x) if 0 < x < 1 else 0.0


def mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))


def col(c, a=1.0):
    return skia.Color4f(c[0], c[1], c[2], clamp(a))


def typeface(fam="sans", weight=500, italic=False):
    k = (fam, weight, italic)
    if k not in _tf:
        slant = skia.FontStyle.kItalic_Slant if italic else skia.FontStyle.kUpright_Slant
        _tf[k] = skia.Typeface(FAMS.get(fam, fam), skia.FontStyle(weight, 5, slant))
    return _tf[k]


def font(size, fam="sans", weight=500, italic=False):
    k = (round(size, 2), fam, weight, italic)
    if k not in _font:
        f = skia.Font(typeface(fam, weight, italic), size)
        f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setLinearMetrics(True)
        _font[k] = f
    return _font[k]


def measure(s, size, fam="sans", weight=500, italic=False, track=0.0):
    return font(size, fam, weight, italic).measureText(s) + track * max(len(s) - 1, 0)


class Layer:
    """One RGBA premultiplied surface backed by a numpy array."""

    def __init__(self):
        self.arr = np.zeros((H, W, 4), dtype=np.uint8)
        info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.surface = skia.Surface.MakeRasterDirect(info, self.arr)
        self.c = self.surface.getCanvas()

    def clear(self):
        self.arr[:] = 0

    # ---------- text ----------
    def text(self, s, x, y, size=40, color=INK, a=1.0, fam="sans", weight=500, italic=False, align="l",
             track=0.0, max_w=None, dy=0.0):
        """Draw one line; y is the baseline. Shrinks to max_w if given. Returns drawn width."""
        if a <= 0.003 or not s:
            return 0.0
        w = measure(s, size, fam, weight, italic, track)
        if max_w and w > max_w:
            size *= max_w / w; w = measure(s, size, fam, weight, italic, track)
        f = font(size, fam, weight, italic)
        if align == "c":
            x -= w / 2
        elif align == "r":
            x -= w
        p = skia.Paint(AntiAlias=True, Color4f=col(color, a))
        if track:
            for ch in s:
                self.c.drawString(ch, x, y + dy, f, p); x += f.measureText(ch) + track
        else:
            self.c.drawString(s, x, y + dy, f, p)
        return w

    def rise(self, s, x, y, k, **kw):
        """Text that fades in while rising 18px; k = 0..1."""
        a = kw.pop("a", 1.0)
        return self.text(s, x, y, a=a * clamp(k), dy=(1 - clamp(k)) * 18, **kw)

    def para(self, s, x, y, w, size=36, lh=1.32, color=INK, a=1.0, fam="sans", weight=500, italic=False,
             align="l", reveal=1.0, hi=None, hi_color=None):
        """Word-wrapped paragraph; y = first baseline. reveal 0..1 fades words in in order.
        hi = set of words (lowercase, stripped of punctuation) drawn in hi_color. Returns height."""
        f = font(size, fam, weight, italic); sp = f.measureText(" ")
        words = s.split(); lines, cur, cw = [], [], 0.0
        for wd in words:
            ww = f.measureText(wd)
            if cur and cw + sp + ww > w:
                lines.append((cur, cw)); cur, cw = [wd], ww
            else:
                cw = cw + sp + ww if cur else ww; cur.append(wd)
        if cur:
            lines.append((cur, cw))
        n = len(words); i = 0
        for li, (ws, lw) in enumerate(lines):
            xx = x if align == "l" else x + (w - lw) / 2 if align == "c" else x + w - lw
            for wd in ws:
                k = clamp(reveal * (n + 3) - i) if reveal < 1 else 1.0
                c = color
                if hi and wd.strip(".,:;!?").lower() in hi:
                    c = hi_color or WARN
                if k > 0:
                    self.c.drawString(wd, xx, y + li * size * lh + (1 - k) * 10, f,
                                      skia.Paint(AntiAlias=True, Color4f=col(c, a * k)))
                xx += f.measureText(wd) + sp; i += 1
        return len(lines) * size * lh

    # ---------- shapes ----------
    def rrect(self, x, y, w, h, r=18, fill=None, a=1.0, stroke=None, sw=2.0, sa=None):
        if fill is not None and a > 0.003:
            self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, skia.Paint(AntiAlias=True, Color4f=col(fill, a)))
        if stroke is not None:
            p = skia.Paint(AntiAlias=True, Color4f=col(stroke, a if sa is None else sa), Style=skia.Paint.kStroke_Style,
                           StrokeWidth=sw)
            self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)

    def panel(self, x, y, w, h, a=1.0, tint=None, r=22, strength=0.62):
        """Dark glass card with hairline border (tint colours the border)."""
        if a <= 0.003:
            return
        self.rrect(x, y, w, h, r, fill=(0.035, 0.045, 0.085), a=strength * a)
        self.rrect(x + 0.5, y + 0.5, w - 1, h - 1, r, stroke=tint or (0.6, 0.7, 1.0), sw=1.5, sa=0.38 * a)

    def circle(self, x, y, r, fill=None, a=1.0, stroke=None, sw=2.0):
        if a <= 0.003:
            return
        if fill is not None:
            self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color4f=col(fill, a)))
        if stroke is not None:
            self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color4f=col(stroke, a), Style=skia.Paint.kStroke_Style,
                                                  StrokeWidth=sw))

    def line(self, x0, y0, x1, y1, color=INK, a=1.0, sw=2.0, k=1.0, cap=True):
        """Line drawn from (x0,y0) toward (x1,y1); k = fraction drawn."""
        if a <= 0.003 or k <= 0:
            return
        k = clamp(k)
        p = skia.Paint(AntiAlias=True, Color4f=col(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=sw,
                       StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
        self.c.drawLine(x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, p)

    def poly(self, pts, color=INK, a=1.0, sw=3.0, k=1.0, closed=False, fill=None, fa=1.0):
        """Polyline through pts [(x,y)...]; k = fraction of its length drawn (draw-on effect)."""
        if len(pts) < 2 or (a <= 0.003 and fill is None):
            return
        path = skia.Path(); path.moveTo(*pts[0])
        for q in pts[1:]:
            path.lineTo(*q)
        if closed:
            path.close()
        self.path(path, color, a, sw, k, fill, fa)

    def path(self, path, color=INK, a=1.0, sw=3.0, k=1.0, fill=None, fa=1.0):
        if fill is not None and fa > 0.003:
            self.c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=col(fill, fa)))
        if a <= 0.003 or k <= 0 or color is None:
            return
        p = skia.Paint(AntiAlias=True, Color4f=col(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=sw,
                       StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        if k < 1:
            L = skia.PathMeasure(path, False).getLength()
            p.setPathEffect(skia.DashPathEffect.Make([L * clamp(k), L * 2 + 10], 0))
        self.c.drawPath(path, p)

    def arc(self, cx, cy, r, a0, a1, color=INK, a=1.0, sw=6.0):
        """Arc in degrees, clockwise from 3 o'clock (-90 = top)."""
        if a <= 0.003 or abs(a1 - a0) < 0.01:
            return
        p = skia.Paint(AntiAlias=True, Color4f=col(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=sw,
                       StrokeCap=skia.Paint.kRound_Cap)
        self.c.drawArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, a1 - a0, False, p)

    def arrow(self, x0, y0, x1, y1, color=INK, a=1.0, sw=3.0, k=1.0, head=14):
        self.line(x0, y0, x1, y1, color, a, sw, k)
        if k >= 0.98 and a > 0.003:
            ang = math.atan2(y1 - y0, x1 - x0)
            for s in (-1, 1):
                self.line(x1, y1, x1 - head * math.cos(ang + s * 0.45), y1 - head * math.sin(ang + s * 0.45), color, a, sw)

    def bar(self, x, y, w, h, frac, color, a=1.0, bg=0.10, r=None):
        r = h / 2 if r is None else r
        self.rrect(x, y, w, h, r, fill=(1, 1, 1), a=bg * a)
        if frac > 0.001:
            self.rrect(x, y, max(w * clamp(frac), h if r else 1), h, r, fill=color, a=a)

    def chip(self, s, x, y, color, a=1.0, size=24, pad=16, align="l", filled=False):
        """Pill label; (x,y) = left/centre of pill, vertical centre. Returns pill width."""
        w = measure(s, size, "sans", 600) + pad * 2; h = size * 1.75
        if align == "c":
            x -= w / 2
        elif align == "r":
            x -= w
        self.rrect(x, y - h / 2, w, h, h / 2, fill=color, a=(0.95 if filled else 0.16) * a, stroke=color, sw=1.5, sa=0.8 * a)
        self.text(s, x + pad, y + size * 0.34, size, (0.03, 0.04, 0.08) if filled else color, a, weight=600)
        return w

    def kicker(self, s, x, y, color, a=1.0, size=22, align="l"):
        """Small tracked uppercase label."""
        return self.text(s.upper(), x, y, size, color, a, weight=600, track=size * 0.22, align=align)


def counter(v, k, dec=0):
    """Number counting up to v as k goes 0..1."""
    x = v * ease(k)
    return f"{x:.{dec}f}"
