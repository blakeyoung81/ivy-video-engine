"""3D Living World & Spark-Materialized Item helpers for IvySprouts Episode 4.
Composites 1920x1080 3D Pixar/game environments with smooth parallax drift, draws matted 3D RGBA items
with realistic contact shadows & squash-and-stretch bounce, and samples item_points() so GPU particle
sparks literally swirl into each 3D item to bring it to life."""
import math
import os
import numpy as np
import skia
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_WORLDS = {}
_ITEMS = {}
_ITEM_PIL = {}


def _load_world(name):
    if name not in _WORLDS:
        p = os.path.join(HERE, "assets", "worlds", f"{name}.png")
        _WORLDS[name] = skia.Image.open(p)
    return _WORLDS[name]


def _load_item(name):
    if name not in _ITEMS:
        p = os.path.join(HERE, "assets", "items", f"{name}.png")
        _ITEMS[name] = skia.Image.open(p)
        _ITEM_PIL[name] = Image.open(p).convert("RGBA")
    return _ITEMS[name]


def world_bg(ui, name, t, zoom=1.06, pan_x=28.0, pan_y=12.0, dim=0.10, a=1.0):
    """Draw a lush 1920x1080 3D storybook world with gentle game-like camera drift & soft depth."""
    if a <= 0.005:
        return
    img = _load_world(name)
    ox = math.sin(t * 0.28) * pan_x
    oy = math.cos(t * 0.22) * pan_y
    z = zoom + 0.018 * math.sin(t * 0.19)
    w, h = 1920.0 * z, 1080.0 * z
    x0 = (1920.0 - w) * 0.5 + ox
    y0 = (1080.0 - h) * 0.5 + oy
    paint = skia.Paint(Alphaf=float(a))
    ui.c.drawImageRect(
        img,
        skia.Rect.MakeXYWH(x0, y0, w, h),
        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
        paint,
    )
    if dim > 0.001:
        ui.c.drawRect(
            skia.Rect.MakeWH(1920, 1080),
            skia.Paint(Color=skia.Color(6, 10, 22, int(255 * dim * a))),
        )


def draw_item(ui, name, cx, cy, h, a=1.0, bob=0.0, tilt=0.0, flip=False, sx=1.0, sy=1.0, shadow=True, shadow_y=None):
    """Draw a matted 3D Pixar item with realistic ground contact shadow & lively squash/stretch."""
    if a <= 0.005:
        return
    img = _load_item(name)
    iw, ih = img.width(), img.height()
    scale = h / max(1.0, float(ih))
    dw, dh = iw * scale, ih * scale

    if shadow:
        sy_pos = shadow_y if shadow_y is not None else (cy + dh * 0.48)
        sh_w = dw * (0.42 - 0.08 * min(1.0, abs(bob) / 80.0))
        sh_h = max(12.0, dh * 0.09)
        sh_a = max(0.0, min(0.45, 0.36 * a * (1.0 - min(0.55, abs(bob) / 140.0))))
        ui.c.drawOval(
            skia.Rect.MakeXYWH(cx - sh_w, sy_pos - sh_h, sh_w * 2, sh_h * 2),
            skia.Paint(Color=skia.Color(8, 14, 24, int(255 * sh_a)),
                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0)),
        )

    c = ui.c
    c.save()
    c.translate(cx, cy - bob)
    if tilt:
        c.rotate(tilt)
    c.scale((-1.0 if flip else 1.0) * sx, sy)
    paint = skia.Paint(Alphaf=float(max(0.0, min(1.0, a))))
    c.drawImageRect(
        img,
        skia.Rect.MakeXYWH(-dw * 0.5, -dh * 0.5, dw, dh),
        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
        paint,
    )
    c.restore()


def item_points(name, cx, cy, h, n, seed=17):
    """Sample (n,2) screen positions & (n,3) vibrant HDR RGB colors from a 3D item's silhouette
    so OpenGL GPU sparks literally swirl into the exact 3D item and bring it to life!"""
    _load_item(name)
    im = _ITEM_PIL[name]
    arr = np.array(im, dtype=np.float32)
    ih, iw, _ = arr.shape
    mask = arr[..., 3] > 90
    ys, xs = np.where(mask)
    rng = np.random.default_rng(seed)
    if len(ys) == 0:
        pts = rng.normal([cx, cy], h * 0.25, (n, 2)).astype("f4")
        cols = np.ones((n, 3), "f4") * 1.6
        return pts, cols
    idx = rng.choice(len(ys), size=n, replace=(len(ys) < n))
    py = ys[idx]
    px = xs[idx]
    scale = h / max(1.0, float(ih))
    sx = cx + (px - iw * 0.5) * scale + rng.normal(0, 1.5, n)
    sy = cy + (py - ih * 0.5) * scale + rng.normal(0, 1.5, n)
    pts = np.stack([sx, sy], axis=1).astype("f4")
    rgb = (arr[py, px, :3] / 255.0) ** 1.25
    # Keep sparks vibrant and saturated without clipping into white glare
    cols = np.clip(rgb * 1.05 + 0.08, 0.0, 1.55).astype("f4")
    return pts, cols
