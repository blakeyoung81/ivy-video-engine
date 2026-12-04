"""The particle system: 497 'stars' (one per practice question) + dust, driven by keyframes so
any time can be evaluated directly. Scenes add keyframes in time order with Swarm.key()."""
import math
import numpy as np
import skia

W, H = 1920, 1080
NS = 3854
ND = 22000
N = NS + ND
S = slice(0, NS)          # stars
D = slice(NS, N)          # dust


def _ease(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)


# ---------------- shape generators (all return float32 [n,2]) ----------------
def cloud(n, seed=1, margin=-60):
    r = np.random.default_rng(seed)
    return np.stack([r.uniform(margin, W - margin, n), r.uniform(margin, H - margin, n)], 1).astype("f4")


def from_mask(draw, n, seed=1, jitter=1.2):
    """draw(canvas) paints white where particles should sit; returns n points sampled from it."""
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    c = skia.Surface(arr).getCanvas(); draw(c)
    a = arr[..., 3].astype("f8").ravel(); tot = a.sum()
    r = np.random.default_rng(seed)
    if tot <= 0:
        return cloud(n, seed)
    idx = r.choice(a.size, size=n, p=a / tot)
    pts = np.stack([idx % W, idx // W], 1).astype("f4") + r.normal(0, jitter, (n, 2)).astype("f4")
    return pts


def text_pts(s, size, cx, cy, n, fam="Avenir Next", weight=700, seed=1, italic=False):
    tf = skia.Typeface(fam, skia.FontStyle(weight, 5, skia.FontStyle.kItalic_Slant if italic else skia.FontStyle.kUpright_Slant))
    f = skia.Font(tf, size); w = f.measureText(s)

    def draw(c):
        c.drawString(s, cx - w / 2, cy + size * 0.35, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    return from_mask(draw, n, seed, 0.8)


def ring(cx, cy, r, n, thick=0.0, seed=1, a0=0.0, a1=2 * math.pi):
    g = np.random.default_rng(seed)
    a = np.linspace(a0, a1, n, endpoint=False) + g.uniform(0, 0.002, n)
    rr = r + g.normal(0, thick, n)
    return np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a)], 1).astype("f4")


def disc(cx, cy, r, n, seed=1, power=0.5):
    g = np.random.default_rng(seed)
    a = g.uniform(0, 2 * math.pi, n); rr = r * g.uniform(0, 1, n) ** power
    return np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a)], 1).astype("f4")


def rect_pts(x, y, w, h, n, seed=1):
    g = np.random.default_rng(seed)
    return np.stack([g.uniform(x, x + w, n), g.uniform(y, y + h, n)], 1).astype("f4")


def grid_pts(x, y, w, h, n, cols=None):
    """n points on a tidy lattice filling the rect row by row (left->right, top->bottom)."""
    if n <= 0:
        return np.zeros((0, 2), "f4")
    if cols is None:
        cols = max(1, int(round(math.sqrt(n * w / max(h, 1e-6)))))
    rows = int(math.ceil(n / cols))
    i = np.arange(n)
    gx = x + (i % cols + 0.5) * (w / cols); gy = y + (i // cols + 0.5) * (h / rows)
    return np.stack([gx, gy], 1).astype("f4")


def blocks(counts, rects, cols=None):
    """Stars sorted into groups: counts[i] points on a lattice inside rects[i]=(x,y,w,h). Returns [sum,2]."""
    out = [grid_pts(*r, c, cols[i] if cols else None) for i, (c, r) in enumerate(zip(counts, rects))]
    return np.concatenate(out, 0)


def path_pts(pts, n, thick=0.0, seed=1, closed=False, phase=None):
    """n points spread evenly along a polyline (optionally closed)."""
    p = np.asarray(pts, "f8")
    if closed:
        p = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]
    g = np.random.default_rng(seed)
    u = (np.arange(n) + 0.5) / n if phase is None else np.mod(phase, 1.0)
    d = u * L
    i = np.clip(np.searchsorted(cum, d, side="right") - 1, 0, len(seg) - 1)
    f = ((d - cum[i]) / np.maximum(seg[i], 1e-9))[:, None]
    out = p[i] * (1 - f) + p[i + 1] * f
    if thick:
        out = out + g.normal(0, thick, (n, 2))
    return out.astype("f4")


def flow(pts, n, speed=0.05, thick=4.0, seed=1, closed=True):
    """Returns f(t) -> [n,2]: particles streaming along a path. speed = loops per second."""
    g = np.random.default_rng(seed)
    ph = g.uniform(0, 1, n); off = g.normal(0, thick, (n, 2)).astype("f4"); sp = speed * g.uniform(0.8, 1.2, n)

    def f(t):
        return path_pts(pts, n, closed=closed, phase=ph + sp * t) + off
    return f


def galaxy(cx, cy, r, n, arms=3, seed=1, twist=3.2, flat=0.55):
    g = np.random.default_rng(seed)
    rr = r * g.uniform(0, 1, n) ** 0.7
    arm = g.integers(0, arms, n)
    a = arm * 2 * math.pi / arms + twist * rr / r + g.normal(0, 0.28, n)
    return np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a) * flat], 1).astype("f4")


def person_draw(cx, cy, h):
    """Skia draw function for a calm standing human silhouette of height h centred at (cx,cy)."""
    def draw(c):
        p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        u = h / 8.0; top = cy - h / 2
        c.drawOval(skia.Rect.MakeXYWH(cx - 0.52 * u, top, 1.04 * u, 1.25 * u), p)                 # head
        c.drawRoundRect(skia.Rect.MakeXYWH(cx - 0.2 * u, top + 1.15 * u, 0.4 * u, 0.4 * u), 4, 4, p)   # neck
        body = skia.Path()
        body.moveTo(cx - 1.25 * u, top + 1.75 * u); body.quadTo(cx, top + 1.3 * u, cx + 1.25 * u, top + 1.75 * u)
        body.lineTo(cx + 0.85 * u, top + 4.3 * u); body.lineTo(cx - 0.85 * u, top + 4.3 * u); body.close()
        c.drawPath(body, p)
        for s in (-1, 1):
            arm = skia.Path(); arm.moveTo(cx + s * 1.25 * u, top + 1.75 * u)
            arm.lineTo(cx + s * 1.62 * u, top + 4.5 * u); arm.lineTo(cx + s * 1.3 * u, top + 4.55 * u)
            arm.lineTo(cx + s * 0.9 * u, top + 2.2 * u); arm.close(); c.drawPath(arm, p)
            leg = skia.Path(); leg.moveTo(cx + s * 0.85 * u, top + 4.2 * u); leg.lineTo(cx + s * 0.72 * u, top + 8 * u)
            leg.lineTo(cx + s * 0.25 * u, top + 8 * u); leg.lineTo(cx + s * 0.04 * u, top + 4.2 * u); leg.close()
            c.drawPath(leg, p)
    return draw


# ---------------- the swarm ----------------
class Swarm:
    def __init__(self, seed=11):
        g = np.random.default_rng(seed)
        self.rnd = g.uniform(0, 1, (N, 4)).astype("f4")
        self.kfs = []
        home = np.concatenate([cloud(NS, 3, 80), cloud(ND, 4)], 0)
        colr = np.concatenate([np.tile([[1.6, 1.7, 2.2]], (NS, 1)), np.tile([[0.10, 0.13, 0.22]], (ND, 1))], 0).astype("f4")
        size = np.concatenate([np.full(NS, 6.0), 1.0 + 1.3 * self.rnd[NS:, 2]]).astype("f4")
        self.kfs.append(dict(t=-10.0, dur=0.01, pos=home, col=colr, size=size, stag=0.0, order=self.rnd[:, 0], wob=10.0,
                             flows=[], curve=0.0))

    def key(self, t, dur=1.6, stars=None, dust=None, scol=None, dcol=None, ssize=None, dsize=None, stag=0.5,
            order=None, wob=None, curve=0.12):
        """Add a keyframe at absolute time t. stars/dust: [n,2] arrays or f(t)->array (flowing) or None (hold).
        scol/dcol: (r,g,b) HDR tuple or [n,3]; ssize/dsize: float or [n]. stag: fraction of dur used to
        stagger particles; order: [N] 0..1 per-particle launch order (default random). wob: float px."""
        prev = self.kfs[-1]
        assert t >= prev["t"], "keyframes must be added in time order"
        pos, colr, size = prev["pos"].copy(), prev["col"].copy(), prev["size"].copy()
        flows = []
        for sl, v in ((S, stars), (D, dust)):
            if v is None:
                flows += [f for f in prev["flows"] if f[0] == sl]
            elif callable(v):
                flows.append((sl, v)); pos[sl] = v(t)
            else:
                pos[sl] = np.asarray(v, "f4")
        for sl, v in ((S, scol), (D, dcol)):
            if v is not None:
                colr[sl] = np.asarray(v, "f4")
        for sl, v in ((S, ssize), (D, dsize)):
            if v is not None:
                size[sl] = np.asarray(v, "f4")
        self.kfs.append(dict(t=float(t), dur=float(dur), pos=pos, col=colr, size=size, stag=stag,
                             order=self.rnd[:, 0] if order is None else np.asarray(order, "f4"),
                             wob=prev["wob"] if wob is None else float(wob), flows=flows, curve=curve))

    def _target(self, k, t):
        if not k["flows"]:
            return k["pos"]
        p = k["pos"].copy()
        for sl, f in k["flows"]:
            p[sl] = f(t)
        return p

    def eval(self, t):
        """-> float32 [N,6] x,y,size,r,g,b at time t."""
        kfs = self.kfs
        L = 0
        for i, k in enumerate(kfs):
            if k["t"] <= t:
                L = i
            else:
                break
        j = max(1, L - 3)
        b = kfs[j - 1]
        pos, colr, size, wob = self._target(b, t).copy(), b["col"].copy(), b["size"].copy(), b["wob"]
        for k in kfs[j:L + 1]:
            x = (t - k["t"]) / k["dur"]
            pr = _ease((x - k["stag"] * k["order"]) / max(1e-6, 1 - k["stag"]))[:, None]
            tgt = self._target(k, t)
            d = tgt - pos
            perp = np.stack([-d[:, 1], d[:, 0]], 1) * (self.rnd[:, 1:2] - 0.5) * 2 * k["curve"]
            pos = pos + d * pr + perp * np.sin(np.pi * pr)
            colr = colr + (k["col"] - colr) * pr
            size = size + (k["size"] - size) * pr[:, 0]
            wob = wob + (k["wob"] - wob) * float(_ease(np.array(x)))
        r = self.rnd
        dep = 0.4 + 0.6 * r[:, 3]
        pos[:, 0] += wob * dep * np.sin(t * (0.25 + 0.5 * r[:, 1]) + 6.283 * r[:, 2])
        pos[:, 1] += wob * dep * np.cos(t * (0.22 + 0.5 * r[:, 2]) + 6.283 * r[:, 3])
        tw = 0.82 + 0.18 * np.sin(t * (1.0 + 2.5 * r[:, 3]) + 40 * r[:, 0])
        out = np.empty((N, 6), "f4")
        out[:, :2] = pos; out[:, 2] = size; out[:, 3:] = colr * tw[:, None]
        return out
