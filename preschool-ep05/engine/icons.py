"""Small line-art pictures drawn with Skia paths (no emoji, no fonts, no image files).

    from engine import icons as IC
    IC.icon(layer, "kidney", cx, cy, size, color, a=1.0, k=1.0, t=0.0)

layer  a U.Layer or a Fix proxy (scenes s03-s06); colour is scaled the way the layer wants.
size   edge of the square the picture is drawn in, in px (reads at 36-44 px, holds up at 160+).
k      0..1 draws the picture on: strokes run on first, details follow, fills and moving parts fade in last.
t      seconds; drives a small idle motion that belongs to the picture (a drop falls, lungs breathe, a trace sweeps).
       Give each row its own phase (t + i * 0.37) so a column of icons does not move in step.

NAMES lists every picture, has(name) says whether a name (or alias) can be drawn. Static geometry is built once on
first use and cached; one icon costs roughly 0.05-0.15 ms per frame.
Every picture is designed in a unit square: x right, y down, both -0.5..0.5, centre (0, 0)."""
import math
import skia

_C = {}        # cached paths:   name -> dict of skia.Path
_LEN = {}      # cached lengths: id(path) -> longest contour


def _clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def _seg(k, a, b):
    """progress of a part that draws while the icon's k runs from a to b (eased)."""
    x = _clamp((k - a) / (b - a)); return 1 - (1 - x) ** 2


def _spline(pts, closed=False):
    """Smooth curve through pts (Catmull-Rom as cubics)."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])

    def g(i):
        return pts[i % n] if closed else pts[min(max(i, 0), n - 1)]
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                  p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if closed:
        p.close()
    return p


def _poly(pts, closed=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def _circ(x, y, r):
    p = skia.Path(); p.addCircle(x, y, r); return p


def _join(*paths):
    p = skia.Path()
    for q in paths:
        p.addPath(q)
    return p


def _length(path, cache=True):
    """Longest contour of a path (so every contour finishes drawing on together)."""
    key = id(path)
    if cache and key in _LEN:
        return _LEN[key]
    pm = skia.PathMeasure(path, False); L = 0.0
    while True:
        L = max(L, pm.getLength())
        if not pm.nextContour():
            break
    if cache:
        _LEN[key] = L
    return L


def _ecg(x0, x1, y, h, beat=0.5):
    """One-beat trace from x0 to x1 on baseline y; h = height of the R wave; beat = where the QRS sits (0..1)."""
    w = x1 - x0; c = x0 + w * beat; u = w * 0.05
    return _poly([(x0, y), (c - 4.4 * u, y), (c - 3.6 * u, y - 0.16 * h), (c - 2.8 * u, y), (c - 1.5 * u, y),
                  (c - 0.9 * u, y + 0.22 * h), (c, y - h), (c + 1.0 * u, y + 0.5 * h), (c + 1.7 * u, y), (c + 2.8 * u, y),
                  (c + 3.9 * u, y - 0.26 * h), (c + 5.0 * u, y), (x1, y)])


class _Pen:
    """Drawing context for one icon: canvas already moved to the icon centre and scaled to the unit square."""

    def __init__(self, layer, size, color, a, k, t):
        self.cv = layer.c; self.size = size; self.col = color; self.k = k; self.t = t
        self.a = a * _clamp(k / 0.22)
        self.w = (1.05 + size * 0.03) / size                 # stroke width in unit coordinates
        self.fix = getattr(layer, "_c", None)                # Fix proxy: colour is scaled by alpha where needed

    def c4(self, color, a):
        color = color or self.col; a = _clamp(a * self.a)
        if self.fix is not None:
            color = self.fix(color, a)
        return skia.Color4f(color[0], color[1], color[2], a)

    def stroke(self, path, d0=0.0, d1=0.75, w=1.0, a=1.0, color=None, static=True, butt=False):
        """Stroke a path; it draws on while k runs d0..d1."""
        kk = _seg(self.k, d0, d1)
        if kk <= 0 or a * self.a <= 0.003:
            return
        p = skia.Paint(AntiAlias=True, Color4f=self.c4(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=self.w * w,
                       StrokeCap=skia.Paint.kButt_Cap if butt else skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        if kk < 0.999:
            L = _length(path, static)
            p.setPathEffect(skia.DashPathEffect.Make([L * kk, L + 1.0], 0))
        self.cv.drawPath(path, p)

    def run(self, path, pos, span, a=1.0, w=1.0, color=None, d0=0.7, d1=1.0):
        """A bright stretch of a cached path: from pos to pos+span (fractions of its length). The moving part of a trace."""
        kk = _seg(self.k, d0, d1)
        if kk <= 0 or a * self.a <= 0.003:
            return
        L = _length(path)
        p = skia.Paint(AntiAlias=True, Color4f=self.c4(color, a * kk), Style=skia.Paint.kStroke_Style,
                       StrokeWidth=self.w * w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        p.setPathEffect(skia.DashPathEffect.Make([L * span, L * 3.0], -L * pos))
        self.cv.drawPath(path, p)

    def fill(self, path, a=0.16, d0=0.5, d1=1.0, color=None):
        kk = _seg(self.k, d0, d1)
        if kk > 0 and a * self.a > 0.003:
            self.cv.drawPath(path, skia.Paint(AntiAlias=True, Color4f=self.c4(color, a * kk)))

    def dot(self, x, y, r, a=1.0, d0=0.6, d1=1.0, color=None):
        kk = _seg(self.k, d0, d1)
        if kk > 0 and a * self.a > 0.003 and r > 0:
            self.cv.drawCircle(x, y, r * (0.5 + 0.5 * kk), skia.Paint(AntiAlias=True, Color4f=self.c4(color, a * kk)))

    def ring(self, x, y, r, a=1.0, w=1.0, d0=0.6, d1=1.0, color=None):
        kk = _seg(self.k, d0, d1)
        if kk > 0 and a * self.a > 0.003 and r > 0:
            self.cv.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color4f=self.c4(color, a * kk),
                                                   Style=skia.Paint.kStroke_Style, StrokeWidth=self.w * w))

    def line(self, x0, y0, x1, y1, d0=0.0, d1=0.75, w=1.0, a=1.0, color=None):
        kk = _seg(self.k, d0, d1)
        if kk > 0 and a * self.a > 0.003:
            self.cv.drawLine(x0, y0, x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk,
                             skia.Paint(AntiAlias=True, Color4f=self.c4(color, a), Style=skia.Paint.kStroke_Style,
                                        StrokeWidth=self.w * w, StrokeCap=skia.Paint.kRound_Cap))

    def bright(self, m=0.55):
        """the icon colour pushed toward white: for the part that moves."""
        c = self.col; return (c[0] + (1 - c[0]) * m, c[1] + (1 - c[1]) * m, c[2] + (1 - c[2]) * m)


def _beat(t, rate=1.15):
    """lub-dub: two quick swells per cycle, 0..1."""
    x = (t * rate) % 1.0
    return math.exp(-((x - 0.10) / 0.055) ** 2) + 0.6 * math.exp(-((x - 0.32) / 0.06) ** 2)


# ------------------------------------------------------------------ the pictures
def _bacterium(P):
    g = _C.get("bacterium")
    if g is None:
        body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.19, -0.175, 0.47, 0.175), 0.175, 0.175))
        pili = skia.Path()
        for x in (-0.02, 0.14, 0.30):
            pili.moveTo(x, -0.175); pili.lineTo(x + 0.03, -0.27); pili.moveTo(x, 0.175); pili.lineTo(x + 0.03, 0.27)
        dna = _spline([(0.0, 0.02), (0.07, -0.05), (0.14, 0.04), (0.21, -0.04), (0.28, 0.03)])
        g = _C["bacterium"] = dict(body=body, pili=pili, dna=dna)
    cv, t = P.cv, P.t
    cv.save(); cv.rotate(-24 + 3.0 * math.sin(t * 1.3)); cv.translate(-0.045, 0.0)
    P.fill(g["body"], 0.15)
    P.stroke(g["body"])
    P.stroke(g["pili"], 0.3, 0.9, w=0.8, a=0.8)
    P.stroke(g["dna"], 0.35, 0.95, w=0.8, a=0.85)
    for j in (-1, 0, 1):                                     # flagella whip from the back end
        pts = []
        for i in range(9):
            s = i / 8.0
            pts.append((-0.19 - 0.26 * s, j * 0.085 * (1 + 0.5 * s) + 0.055 * s ** 0.7 * math.sin(7.5 * s - t * 7.0 + j * 1.9)))
        P.stroke(_spline(pts), 0.25, 0.95, w=0.85, static=False)
    cv.restore()


def _kidney(P):
    g = _C.get("kidney")
    if g is None:
        bean = _spline([(-0.02, -0.43), (-0.25, -0.37), (-0.40, -0.16), (-0.40, 0.08), (-0.26, 0.29), (-0.04, 0.35),
                        (0.10, 0.27), (0.11, 0.12), (0.03, -0.04), (0.11, -0.20), (0.12, -0.34)], closed=True)
        inner = _spline([(-0.03, -0.29), (-0.21, -0.20), (-0.25, -0.04), (-0.19, 0.13), (-0.04, 0.21)])
        ureter = skia.Path(); ureter.moveTo(0.05, -0.04); ureter.cubicTo(0.24, -0.04, 0.29, 0.06, 0.29, 0.22); ureter.lineTo(0.29, 0.31)
        g = _C["kidney"] = dict(bean=bean, inner=inner, ureter=ureter)
    P.fill(g["bean"], 0.16)
    P.stroke(g["bean"])
    P.stroke(g["inner"], 0.3, 0.9, w=0.8, a=0.75)
    P.stroke(g["ureter"], 0.35, 0.95)
    x = (P.t * 0.62) % 1.0                                   # a drop gathers at the end of the ureter, then falls
    grow = _clamp(x / 0.45); fall = _clamp((x - 0.45) / 0.55)
    y = 0.345 + 0.15 * fall * fall
    P.dot(0.29, y, 0.050 * (0.35 + 0.65 * grow), a=1 - fall ** 3, color=P.bright())


def _gut_liver(P):
    g = _C.get("gut_liver")
    if g is None:
        liver = _spline([(-0.44, -0.24), (-0.33, -0.40), (-0.06, -0.44), (0.22, -0.39), (0.43, -0.29), (0.38, -0.20),
                         (0.14, -0.13), (-0.10, -0.05), (-0.33, -0.04), (-0.44, -0.12)], closed=True)
        lig = _spline([(0.05, -0.42), (0.02, -0.28), (0.04, -0.12)])
        gut = skia.Path(); r = 0.07; xl, xr = -0.27, 0.27
        gut.moveTo(0.34, -0.06); gut.cubicTo(0.36, 0.02, 0.34, 0.06, xr, 0.06)
        ys = [0.06, 0.20, 0.34]
        for i, y in enumerate(ys):
            if i % 2 == 0:
                gut.lineTo(xl, y)
                if i < 2:
                    gut.arcTo(skia.Rect.MakeLTRB(xl - r, y, xl + r, y + 2 * r), -90, -180, False)
            else:
                gut.lineTo(xr, y)
                gut.arcTo(skia.Rect.MakeLTRB(xr - r, y, xr + r, y + 2 * r), -90, 180, False)
        gut.lineTo(xl - 0.02, 0.34); gut.cubicTo(xl - 0.12, 0.34, xl - 0.12, 0.44, xl - 0.02, 0.45)
        g = _C["gut_liver"] = dict(liver=liver, lig=lig, gut=gut)
    P.fill(g["liver"], 0.20)
    P.stroke(g["liver"])
    P.stroke(g["lig"], 0.3, 0.85, w=0.8, a=0.75)
    P.stroke(g["gut"], 0.2, 0.95, w=1.15)
    P.run(g["gut"], (P.t * 0.28) % 1.25 - 0.12, 0.12, w=1.25, color=P.bright(0.75))     # a wave moves down the bowel


def _lungs(P):
    g = _C.get("lungs")
    if g is None:
        L = _spline([(-0.085, -0.25), (-0.20, -0.34), (-0.33, -0.20), (-0.43, 0.08), (-0.43, 0.32), (-0.32, 0.40),
                     (-0.13, 0.31), (-0.075, 0.16), (-0.075, -0.08)], closed=True)
        R = _spline([(0.085, -0.25), (0.20, -0.34), (0.33, -0.20), (0.43, 0.08), (0.43, 0.32), (0.32, 0.40),
                     (0.20, 0.36), (0.16, 0.22), (0.075, 0.14), (0.075, -0.08)], closed=True)
        air = skia.Path(); air.moveTo(0, -0.46); air.lineTo(0, -0.20)
        air.moveTo(0, -0.20); air.cubicTo(-0.04, -0.10, -0.12, -0.08, -0.20, 0.0); air.lineTo(-0.27, 0.14)
        air.moveTo(-0.20, 0.0); air.lineTo(-0.31, -0.03)
        air.moveTo(0, -0.20); air.cubicTo(0.04, -0.10, 0.12, -0.08, 0.20, 0.0); air.lineTo(0.27, 0.14)
        air.moveTo(0.20, 0.0); air.lineTo(0.31, -0.03)
        g = _C["lungs"] = dict(L=L, R=R, air=air)
    b = math.sin(P.t * 1.5)                                  # breathe: in fills the lobes, out empties them
    cv = P.cv
    for key, hx in (("L", -0.075), ("R", 0.075)):
        cv.save(); cv.translate(hx, -0.2); cv.scale(1 + 0.05 * b, 1 + 0.035 * b); cv.translate(-hx, 0.2)
        P.fill(g[key], 0.15 + 0.09 * b)
        P.stroke(g[key])
        cv.restore()
    P.stroke(g["air"], 0.2, 0.95, w=0.95)


def _thyroid(P):
    g = _C.get("thyroid")
    if g is None:
        half = [(0.0, 0.05), (0.10, 0.03), (0.17, -0.13), (0.25, -0.36), (0.35, -0.31), (0.42, -0.05), (0.36, 0.21),
                (0.23, 0.34), (0.10, 0.27), (0.0, 0.24)]
        pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
        gland = _spline(pts, closed=True)
        tr = skia.Path()
        for sx in (-1, 1):
            tr.moveTo(sx * 0.085, -0.47); tr.lineTo(sx * 0.085, -0.01)
            tr.moveTo(sx * 0.085, 0.31); tr.lineTo(sx * 0.085, 0.47)
        for y in (-0.39, -0.28, -0.17, 0.40):
            tr.moveTo(-0.085, y); tr.quadTo(0, y + 0.045, 0.085, y)
        g = _C["thyroid"] = dict(gland=gland, tr=tr)
    P.stroke(g["tr"], 0.25, 0.9, w=0.8, a=0.7)
    P.fill(g["gland"], 0.20)
    P.stroke(g["gland"])
    for j, (x0, y0, dx, dy) in enumerate(((0.27, -0.02, 0.17, -0.17), (-0.27, -0.02, -0.17, -0.17), (0.25, 0.14, 0.19, 0.10),
                                         (-0.25, 0.14, -0.19, 0.10))):
        x = (P.t * 0.42 + j * 0.25) % 1.0                    # hormone leaves the gland
        P.dot(x0 + dx * x, y0 + dy * x, 0.034 * (1 - 0.4 * x), a=math.sin(math.pi * x) ** 0.8 * (0.9 if x > 0.25 else x * 3.6),
              color=P.bright())


def _heart_path():
    p = skia.Path(); p.moveTo(0, 0.40)
    p.cubicTo(-0.56, 0.04, -0.36, -0.46, 0, -0.17); p.cubicTo(0.36, -0.46, 0.56, 0.04, 0, 0.40); p.close()
    return p


def _heart_ecg(P):
    g = _C.get("heart_ecg")
    if g is None:
        g = _C["heart_ecg"] = dict(heart=_heart_path(), trace=_ecg(-0.5, 0.5, 0.045, 0.27, 0.5))
    cv = P.cv; s = 1.06 + 0.055 * _beat(P.t)
    cv.save(); cv.scale(s, s)
    P.fill(g["heart"], 0.15)
    P.stroke(g["heart"], a=0.9)
    cv.restore()
    P.stroke(g["trace"], 0.25, 0.95, w=1.0, color=P.bright(0.5))
    x = (P.t * 1.15 * 0.5) % 1.0
    P.run(g["trace"], x * 1.3 - 0.15, 0.14, w=1.5, color=(1, 1, 1))


def _heart_valve(P):
    g = _C.get("heart_valve")
    if g is None:
        g = _C["heart_valve"] = dict(heart=_heart_path(), ring=_circ(0.0, 0.035, 0.165))
    cv = P.cv; x = (P.t * 0.9) % 1.0                         # the valve opens, blood passes, the leaflets snap shut
    op = _clamp(x / 0.16) * (1 - _clamp((x - 0.50) / 0.10))
    s = 1.04 + 0.04 * _beat(P.t - 0.05, 0.9)
    cv.save(); cv.scale(s, s)
    P.fill(g["heart"], 0.15)
    P.stroke(g["heart"], a=0.9)
    cv.restore()
    br = P.bright(0.6)
    P.fill(g["ring"], 0.30 * op, color=br)
    P.stroke(g["ring"], 0.35, 0.9, w=1.15, color=br)
    kk = _seg(P.k, 0.5, 0.95)
    if kk > 0:
        r = 0.165; reach = (1.0 - 0.62 * op) * kk            # three leaflets meet in the middle when shut
        for ang in (-90, 30, 150):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            P.line(r * ca, 0.035 + r * sa, r * (1 - reach) * ca, 0.035 + r * (1 - reach) * sa, 0.0, 0.01, w=1.0, color=br)


def _shield(P):
    g = _C.get("shield")
    if g is None:
        sh = skia.Path(); sh.moveTo(0, -0.45); sh.cubicTo(0.12, -0.37, 0.24, -0.34, 0.37, -0.33); sh.lineTo(0.37, -0.02)
        sh.cubicTo(0.37, 0.22, 0.20, 0.37, 0, 0.46); sh.cubicTo(-0.20, 0.37, -0.37, 0.22, -0.37, -0.02); sh.lineTo(-0.37, -0.33)
        sh.cubicTo(-0.24, -0.34, -0.12, -0.37, 0, -0.45); sh.close()
        g = _C["shield"] = dict(sh=sh, tick=_poly([(-0.17, 0.01), (-0.045, 0.14), (0.19, -0.13)]))
    cv = P.cv
    P.fill(g["sh"], 0.15)
    P.stroke(g["sh"])
    x = (P.t * 0.45) % 1.0                                   # the tick writes itself again; a ripple leaves the shield
    if P.k >= 1:
        P.stroke(g["tick"], w=1.4, a=0.35, color=P.bright(0.6))
        kk = _clamp(x / 0.22); L = _length(g["tick"])
        p = skia.Paint(AntiAlias=True, Color4f=P.c4(P.bright(0.6), 1.0), Style=skia.Paint.kStroke_Style, StrokeWidth=P.w * 1.4,
                       StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        if kk < 1:
            p.setPathEffect(skia.DashPathEffect.Make([L * (1 - (1 - kk) ** 2), L + 1], 0))
        cv.drawPath(g["tick"], p)
        r = _clamp((x - 0.2) / 0.6)
        if 0 < r < 1:
            cv.save(); cv.scale(1 + 0.2 * r, 1 + 0.2 * r)
            P.stroke(g["sh"], w=0.7 / (1 + 0.2 * r), a=0.5 * (1 - r))
            cv.restore()
    else:
        P.stroke(g["tick"], 0.45, 1.0, w=1.4, color=P.bright(0.6))


def _joint(P):
    g = _C.get("joint")
    if g is None:
        up = skia.Path(); up.moveTo(-0.085, -0.47); up.lineTo(-0.085, -0.25); up.cubicTo(-0.10, -0.15, -0.26, -0.15, -0.24, -0.03)
        up.cubicTo(-0.22, 0.06, -0.05, 0.06, 0.0, -0.02); up.cubicTo(0.05, 0.06, 0.22, 0.06, 0.24, -0.03)
        up.cubicTo(0.26, -0.15, 0.10, -0.15, 0.085, -0.25); up.lineTo(0.085, -0.47)
        lo = skia.Path(); lo.moveTo(-0.075, 0.47); lo.lineTo(-0.075, 0.30); lo.cubicTo(-0.08, 0.21, -0.25, 0.21, -0.22, 0.13)
        lo.cubicTo(-0.20, 0.09, -0.06, 0.10, 0.0, 0.125); lo.cubicTo(0.06, 0.10, 0.20, 0.09, 0.22, 0.13)
        lo.cubicTo(0.25, 0.21, 0.08, 0.21, 0.075, 0.30); lo.lineTo(0.075, 0.47)
        flare = skia.Path()
        for a0 in (-28, 0, 28):
            r0, r1 = 0.31, 0.42; ca, sa = math.cos(math.radians(a0)), math.sin(math.radians(a0))
            flare.moveTo(r0 * ca, 0.05 + r0 * sa); flare.lineTo(r1 * ca, 0.05 + r1 * sa)
        g = _C["joint"] = dict(up=up, lo=lo, flare=flare)
    cv = P.cv; b = 0.5 - 0.5 * math.cos(P.t * 1.7)           # the joint bends and straightens; the sore side flares
    P.fill(g["up"], 0.13)
    P.stroke(g["up"])
    cv.save(); cv.rotate(-13 * b, 0.0, 0.05)
    P.fill(g["lo"], 0.13)
    P.stroke(g["lo"], 0.15, 0.9)
    cv.restore()
    P.stroke(g["flare"], 0.5, 1.0, w=0.9, a=0.35 + 0.65 * b, color=P.bright(0.6))


def _brain(P):
    g = _C.get("brain")
    if g is None:
        out = _spline([(-0.44, 0.0), (-0.40, -0.21), (-0.24, -0.37), (0.0, -0.43), (0.24, -0.37), (0.40, -0.20), (0.44, 0.0),
                       (0.36, 0.14), (0.18, 0.17), (0.04, 0.13), (-0.10, 0.20), (-0.26, 0.19), (-0.39, 0.12)], closed=True)
        folds = [_spline([(0.0, -0.43), (0.05, -0.30), (-0.03, -0.20), (0.03, -0.08)]),
                 _spline([(-0.33, 0.03), (-0.20, -0.04), (-0.06, 0.0), (0.10, -0.07), (0.22, -0.03)]),
                 _spline([(-0.30, -0.19), (-0.20, -0.24), (-0.14, -0.15), (-0.20, -0.08)]),
                 _spline([(0.17, -0.30), (0.25, -0.22), (0.20, -0.13), (0.30, -0.08)])]
        cb = _spline([(0.15, 0.21), (0.28, 0.18), (0.41, 0.21), (0.42, 0.31), (0.30, 0.38), (0.16, 0.33)], closed=True)
        cb.moveTo(0.21, 0.255); cb.lineTo(0.37, 0.255); cb.moveTo(0.21, 0.315); cb.lineTo(0.36, 0.315)
        stem = skia.Path(); stem.moveTo(-0.04, 0.17); stem.cubicTo(-0.03, 0.30, 0.0, 0.38, 0.02, 0.47)
        stem.moveTo(0.08, 0.15); stem.cubicTo(0.09, 0.30, 0.11, 0.38, 0.13, 0.47)
        g = _C["brain"] = dict(out=out, folds=folds, cb=cb, stem=stem)
    P.fill(g["out"], 0.15)
    P.stroke(g["out"])
    P.stroke(g["cb"], 0.3, 0.9, w=0.85)
    P.stroke(g["stem"], 0.35, 0.95, w=0.85)
    for j, f in enumerate(g["folds"]):                       # activity moves from fold to fold
        P.stroke(f, 0.3 + 0.08 * j, 0.95, w=0.85, a=0.72)
        x = (P.t * 0.55 - j * 0.25) % 1.0
        if x < 0.5:
            P.run(f, x * 2.4 - 0.2, 0.3, w=1.3, color=(1, 1, 1), a=math.sin(math.pi * x * 2))


def _head(P):
    g = _C.get("head")
    if g is None:
        prof = _spline([(-0.17, 0.47), (-0.19, 0.30), (-0.33, 0.12), (-0.37, -0.12), (-0.26, -0.34), (-0.04, -0.44),
                        (0.18, -0.39), (0.30, -0.24), (0.31, -0.07), (0.36, 0.0), (0.43, 0.10), (0.33, 0.14), (0.35, 0.21),
                        (0.31, 0.25), (0.31, 0.33), (0.21, 0.38), (0.11, 0.38), (0.10, 0.47)])
        g = _C["head"] = dict(prof=prof, eye=_spline([(0.17, -0.06), (0.21, -0.085), (0.25, -0.06)]))
    P.stroke(g["prof"])
    P.stroke(g["eye"], 0.5, 0.95, w=0.85)
    for j, (x, y) in enumerate(((-0.17, -0.11), (-0.04, -0.19), (0.09, -0.21))):      # a thought forms, dot by dot
        x1 = (P.t * 0.6 - j * 0.16) % 1.0
        up = math.sin(math.pi * _clamp(x1 / 0.5)) if x1 < 0.5 else 0.0
        P.dot(x, y - 0.03 * up, 0.036 + 0.014 * up, a=0.45 + 0.55 * up, color=P.bright(0.5 * up + 0.1))


def _blood(P):
    g = _C.get("blood")
    if g is None:
        d = skia.Path(); d.moveTo(0, -0.47); d.cubicTo(0.10, -0.24, 0.35, -0.03, 0.35, 0.15); d.cubicTo(0.35, 0.35, 0.19, 0.47, 0, 0.47)
        d.cubicTo(-0.19, 0.47, -0.35, 0.35, -0.35, 0.15); d.cubicTo(-0.35, -0.03, -0.10, -0.24, 0, -0.47); d.close()
        g = _C["blood"] = dict(drop=d)
    P.fill(g["drop"], 0.15)
    P.stroke(g["drop"])
    t = P.t; br = P.bright(0.45)
    for j, (x, y, r) in enumerate(((-0.11, 0.10, 0.098), (0.12, 0.26, 0.085), (0.03, -0.12, 0.062))):   # red cells tumble
        ph = t * 1.1 + j * 2.1
        cx, cy = x + 0.022 * math.cos(ph), y + 0.022 * math.sin(ph * 1.3)
        sq = 0.80 + 0.20 * math.cos(ph * 0.9)                # a disc seen turning: it narrows and widens
        P.cv.save(); P.cv.translate(cx, cy); P.cv.rotate(20 * math.sin(ph * 0.5) + j * 40); P.cv.scale(1.0, sq)
        P.ring(0, 0, r, w=0.85, d0=0.45 + 0.08 * j, d1=0.95, color=br)
        P.dot(0, 0, r * 0.42, a=0.55, d0=0.6, color=br)
        P.cv.restore()


def _cancer(P):
    t = P.t; pts = []
    for i in range(24):                                      # a membrane that will not hold its shape
        th = 2 * math.pi * i / 24
        r = 0.33 + 0.05 * math.sin(3 * th + 0.6) + 0.04 * math.sin(5 * th - 1.2 * t) + 0.026 * math.sin(8 * th + 0.9 * t)
        pts.append((-0.03 + r * 1.10 * math.cos(th), 0.04 + r * 0.92 * math.sin(th)))
    mem = _spline(pts, closed=True)
    P.fill(mem, 0.15)
    P.stroke(mem, static=False)
    br = P.bright(0.45); cv = P.cv
    d = 0.125 + 0.04 * math.sin(t * 1.25)                    # two dark nuclei pull apart on a spindle: it is dividing
    cv.save(); cv.translate(-0.03, 0.04); cv.rotate(-32)
    for bow in (-0.07, 0.0, 0.07):
        sp = skia.Path(); sp.moveTo(-d, 0); sp.quadTo(0, bow * 2, d, 0)
        P.stroke(sp, 0.5, 0.95, w=0.55, a=0.75, static=False)
    for sx, rx, ry in ((-1, 0.085, 0.105), (1, 0.075, 0.095)):
        cv.save(); cv.translate(sx * d, 0); cv.scale(rx, ry)
        P.dot(0, 0, 1.0, a=0.92, d0=0.4, d1=0.9, color=br)
        cv.restore()
    cv.restore()
    x = (t * 0.33) % 1.0                                     # a daughter cell buds off and drifts away
    P.ring(0.31 + 0.09 * x, -0.29 - 0.09 * x, 0.04 + 0.035 * _clamp(x * 3), w=0.85, a=1 - x ** 3, d0=0.6, color=br)


def _monitor(P):
    g = _C.get("monitor")
    if g is None:
        scr = skia.Path(); scr.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.45, -0.38, 0.45, 0.22), 0.07, 0.07))
        stand = _poly([(0, 0.22), (0, 0.38)]); stand.moveTo(-0.21, 0.40); stand.lineTo(0.21, 0.40)
        g = _C["monitor"] = dict(scr=scr, stand=stand, trace=_ecg(-0.36, 0.36, -0.045, 0.21, 0.46))
    P.fill(g["scr"], 0.14)
    P.stroke(g["scr"])
    P.stroke(g["stand"], 0.3, 0.9)
    P.stroke(g["trace"], 0.35, 0.95, w=0.9, a=0.45)
    x = (P.t * 0.62) % 1.0                                   # the trace is written across the screen, again and again
    P.run(g["trace"], -0.02, x * 1.04, w=1.15, color=P.bright(0.7), a=1.0 if x < 0.9 else (1 - x) * 10)
    P.dot(0.33, -0.27, 0.036, a=0.35 + 0.65 * _beat(P.t * 0.62 - 0.18, 1.0), color=P.bright(0.7))


def _pill(P):
    g = _C.get("pill")
    if g is None:
        cap = skia.Path(); cap.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.44, -0.17, 0.44, 0.17), 0.17, 0.17))
        half = skia.Path(); half.moveTo(0, -0.17); half.lineTo(0.27, -0.17)
        half.arcTo(skia.Rect.MakeLTRB(0.10, -0.17, 0.44, 0.17), -90, 180, False); half.lineTo(0, 0.17); half.close()
        g = _C["pill"] = dict(cap=cap, half=half, seam=_poly([(0, -0.17), (0, 0.17)]), shine=_poly([(-0.30, -0.07), (-0.13, -0.07)]))
    cv = P.cv
    cv.save(); cv.rotate(-38 + 7 * math.sin(P.t * 1.5))      # it rocks on its long axis
    P.fill(g["half"], 0.42, color=P.bright(0.2))
    P.stroke(g["cap"])
    P.stroke(g["seam"], 0.4, 0.9)
    P.stroke(g["shine"], 0.5, 1.0, w=0.8, a=0.5 + 0.5 * math.sin(P.t * 1.5 + 1.0), color=P.bright(0.7))
    cv.restore()


def _syringe(P):
    g = _C.get("syringe")
    if g is None:
        bar = skia.Path(); bar.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.20, -0.10, 0.22, 0.10), 0.02, 0.02))
        bar.moveTo(-0.20, -0.17); bar.lineTo(-0.20, 0.17)                                    # finger flange
        bar.moveTo(0.22, -0.045); bar.lineTo(0.29, -0.045); bar.lineTo(0.29, 0.045); bar.lineTo(0.22, 0.045)   # hub
        marks = skia.Path()
        for x in (-0.06, 0.04, 0.14):
            marks.moveTo(x, -0.10); marks.lineTo(x, -0.04)
        g = _C["syringe"] = dict(bar=bar, marks=marks, needle=_poly([(0.29, 0), (0.50, 0)]))
    cv = P.cv; x = (P.t * 0.4) % 1.0
    push = _clamp((x - 0.15) / 0.55); push = push * push * (3 - 2 * push)       # the plunger goes in, a drop leaves the needle
    sx = -0.13 + 0.26 * push
    cv.save(); cv.rotate(-42); cv.translate(-0.03, 0)
    liq = skia.Path(); liq.addRect(skia.Rect.MakeLTRB(sx, -0.10, 0.22, 0.10))
    P.fill(liq, 0.36, color=P.bright(0.2))
    P.stroke(g["bar"])
    P.stroke(g["marks"], 0.4, 0.9, w=0.7, a=0.8)
    P.stroke(g["needle"], 0.45, 0.95, w=0.7)
    P.line(sx, -0.085, sx, 0.085, 0.4, 0.9, w=1.5)
    P.line(sx, 0, sx - 0.25, 0, 0.4, 0.9)
    P.line(sx - 0.25, -0.10, sx - 0.25, 0.10, 0.5, 0.95, w=1.3)
    f = _clamp((x - 0.55) / 0.4)
    P.dot(0.52 + 0.05 * f, 0.02 * f, 0.036 * _clamp(push * 2) * (1 - 0.3 * f), a=1 - f ** 3, color=P.bright())
    cv.restore()


def _test_tube(P):
    g = _C.get("test_tube")
    if g is None:
        tube = skia.Path(); tube.moveTo(-0.14, -0.43); tube.lineTo(-0.14, 0.30)
        tube.arcTo(skia.Rect.MakeLTRB(-0.14, 0.16, 0.14, 0.44), 180, -180, False); tube.lineTo(0.14, -0.43)
        tube.moveTo(-0.20, -0.44); tube.lineTo(0.20, -0.44)
        g = _C["test_tube"] = dict(tube=tube)
    cv = P.cv; t = P.t
    cv.save(); cv.rotate(14 + 2 * math.sin(t * 1.1))
    lv = -0.04; s = 0.022 * math.sin(t * 2.3)                 # the liquid swirls, bubbles rise
    liq = skia.Path(); liq.moveTo(-0.14, lv + s); liq.quadTo(0, lv - s * 2, 0.14, lv - s); liq.lineTo(0.14, 0.30)
    liq.arcTo(skia.Rect.MakeLTRB(-0.14, 0.16, 0.14, 0.44), 0, 180, False); liq.close()
    P.fill(liq, 0.36, color=P.bright(0.2))
    P.stroke(g["tube"])
    top = skia.Path(); top.moveTo(-0.14, lv + s); top.quadTo(0, lv - s * 2, 0.14, lv - s)
    P.stroke(top, 0.4, 0.9, w=0.8, static=False)
    for j, bx in enumerate((-0.05, 0.05, 0.0)):
        x = (t * 0.5 + j * 0.37) % 1.0
        P.ring(bx + 0.02 * math.sin(x * 9 + j), 0.34 - 0.36 * x, 0.022 + 0.014 * x, w=0.7, a=math.sin(math.pi * x) ** 0.5, color=P.bright())
    cv.restore()


def _stethoscope(P):
    g = _C.get("stethoscope")
    if g is None:
        tube = skia.Path()
        tube.moveTo(-0.22, -0.44); tube.cubicTo(-0.30, -0.20, -0.24, 0.02, -0.06, 0.06)
        tube.moveTo(0.10, -0.44); tube.cubicTo(0.18, -0.20, 0.12, 0.02, -0.06, 0.06)
        tube.moveTo(-0.06, 0.06); tube.cubicTo(-0.06, 0.30, 0.02, 0.44, 0.14, 0.44); tube.cubicTo(0.26, 0.44, 0.30, 0.36, 0.30, 0.27)
        g = _C["stethoscope"] = dict(tube=tube)
    P.stroke(g["tube"], w=1.1)
    P.dot(-0.22, -0.44, 0.045, d0=0.3); P.dot(0.10, -0.44, 0.045, d0=0.3)
    P.ring(0.30, 0.16, 0.11, w=1.1, d0=0.45, d1=0.95)
    b = _beat(P.t)                                           # the chest piece hears a heartbeat
    P.dot(0.30, 0.16, 0.04 + 0.022 * b, color=P.bright(0.6))
    x = (P.t * 1.15) % 1.0
    P.ring(0.30, 0.16, 0.12 + 0.09 * x, w=0.7, a=0.7 * (1 - x) ** 1.5, d0=0.8, color=P.bright(0.6))


def _magnifier(P):
    g = _C.get("magnifier")
    if g is None:
        g = _C["magnifier"] = dict(lens=_circ(-0.08, -0.08, 0.29), handle=_poly([(0.135, 0.135), (0.42, 0.42)]))
    cv = P.cv; t = P.t
    cv.save(); cv.translate(0.025 * math.sin(t * 1.2), 0.025 * math.cos(t * 0.9))     # it searches, the glint slides round the lens
    P.fill(g["lens"], 0.13)
    P.stroke(g["lens"])
    P.stroke(g["handle"], 0.35, 0.9, w=2.0)
    a0 = 200 + 40 * math.sin(t * 1.2)
    kk = _seg(P.k, 0.6, 1.0)
    if kk > 0:
        cv.drawArc(skia.Rect.MakeLTRB(-0.08 - 0.19, -0.08 - 0.19, -0.08 + 0.19, -0.08 + 0.19), a0, 62, False,
                   skia.Paint(AntiAlias=True, Color4f=P.c4(P.bright(0.7), kk), Style=skia.Paint.kStroke_Style,
                              StrokeWidth=P.w * 0.9, StrokeCap=skia.Paint.kRound_Cap))
    cv.restore()


_DRAW = {"bacterium": _bacterium, "kidney": _kidney, "gut_liver": _gut_liver, "lungs": _lungs, "thyroid": _thyroid,
         "heart_ecg": _heart_ecg, "head": _head, "blood": _blood, "heart_valve": _heart_valve, "shield": _shield,
         "joint": _joint, "brain": _brain, "cancer": _cancer, "monitor": _monitor,
         "pill": _pill, "syringe": _syringe, "test_tube": _test_tube, "stethoscope": _stethoscope, "magnifier": _magnifier}
NAMES = list(_DRAW)
ALIASES = {"infection": "bacterium", "bug": "bacterium", "renal": "kidney", "gut": "gut_liver", "liver": "gut_liver",
           "lung": "lungs", "endocrine": "thyroid", "heart": "heart_ecg", "ecg": "heart_ecg", "coronary": "heart_ecg",
           "valve": "heart_valve", "heart_failure": "heart_valve", "prevention": "shield", "psychiatry": "head",
           "person": "head", "drop": "blood", "neuro": "brain", "cell": "cancer", "icu": "monitor", "drug": "pill",
           "lab": "test_tube", "exam": "stethoscope", "search": "magnifier"}


def has(name):
    return name in _DRAW or name in ALIASES


def warm():
    """Build every cached path now (call from setup() so the first frame that shows an icon is not the slow one)."""
    class _L:
        c = skia.Surface(8, 8).getCanvas()
    for n in NAMES:
        icon(_L, n, 4, 4, 8, (1, 1, 1), k=0.5); icon(_L, n, 4, 4, 8, (1, 1, 1))


def icon(layer, name, cx, cy, size, color, a=1.0, k=1.0, t=0.0):
    """Draw picture `name` centred on (cx, cy) inside a size x size square. See the module docstring."""
    fn = _DRAW.get(name) or _DRAW.get(ALIASES.get(name, ""))
    if fn is None:
        raise KeyError(f"icons: no picture named {name!r} (have: {', '.join(NAMES)})")
    k = _clamp(k)
    if a <= 0.003 or k <= 0.0 or size <= 0:
        return
    cv = layer.c
    cv.save(); cv.translate(cx, cy); cv.scale(size, size)
    try:
        fn(_Pen(layer, size, color, a, k, t))
    finally:
        cv.restore()
