"""s08b: Mid-Film Pass Plan Break — Clean cinematic interlude featuring Ivy centered-left,
Stevenson's 3,854 stars in a rotating orbital ring, animated Harvard CS -> IvyMed -> Pass Plan
precision-targeting visual, and glowing ivytutoring.net/step1 badge."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

CYAN = (0.36, 0.86, 1.00)
CRIMSON = (0.96, 0.42, 0.48)
GOLD = (1.00, 0.82, 0.44)
EMERALD = (0.48, 0.94, 0.56)


def _orbital_ring(cx, cy, r_x, r_y, n, speed=0.12, thick=18.0, seed=851):
    """Returns f(t) -> [n,2] for n stars orbiting smoothly on a clean elliptical/circular ring."""
    g = np.random.default_rng(seed)
    a0 = np.linspace(0, 2 * math.pi, n, endpoint=False) + g.uniform(-0.02, 0.02, n)
    dr = g.normal(0, thick, n)
    sp = speed * g.uniform(0.85, 1.15, n)

    def f(t):
        a = a0 + sp * t
        return np.stack([cx + (r_x + dr) * np.cos(a), cy + (r_y + dr) * np.sin(a)], 1).astype("f4")
    return f


def _draw_code_node_icon(ui, glow, cx, cy, r, col, k, t, a):
    """Custom Skia vector icon for Harvard CS: '</>' code brackets + orbiting algorithmic nodes."""
    if a <= 0.005 or k <= 0.01:
        return
    ui.circle(cx, cy, r, fill=col, a=0.14 * a * k, stroke=col, sw=2.0)
    glow.circle(cx, cy, r, stroke=col, sw=2.6, a=0.40 * a * k)
    # '<' bracket
    s = r * 0.44
    ui.poly([(cx - s * 0.45, cy - s * 0.65), (cx - s * 1.10, cy), (cx - s * 0.45, cy + s * 0.65)],
            color=WHITE, a=0.95 * a * k, sw=3.0, k=clamp(k * 1.2))
    # '>' bracket
    ui.poly([(cx + s * 0.45, cy - s * 0.65), (cx + s * 1.10, cy), (cx + s * 0.45, cy + s * 0.65)],
            color=WHITE, a=0.95 * a * k, sw=3.0, k=clamp(k * 1.2))
    # '/' slash
    ui.line(cx + s * 0.18, cy - s * 0.72, cx - s * 0.18, cy + s * 0.72, col, a=0.95 * a * k, sw=2.8, k=clamp(k * 1.2))
    # Orbiting mini data dot
    ang = t * 1.6
    ui.circle(cx + (r + 5) * math.cos(ang), cy + (r + 5) * math.sin(ang), 3.6, fill=GOLD, a=0.90 * a * k)


def _draw_target_icon(ui, glow, cx, cy, r, col, k, t, a):
    """Custom Skia vector icon for Pass Plan precision targeting: concentric reticle + crosshair."""
    if a <= 0.005 or k <= 0.01:
        return
    ui.circle(cx, cy, r, fill=col, a=0.14 * a * k, stroke=col, sw=2.0)
    glow.circle(cx, cy, r, stroke=col, sw=2.8, a=0.48 * a * k)
    ui.circle(cx, cy, r * 0.62, stroke=WHITE, sw=1.8, a=0.80 * a * k)
    ui.circle(cx, cy, r * 0.24, fill=col, a=0.92 * a * k)
    # Rotating subtle reticle ticks
    rot = t * 0.6
    for i in range(4):
        ang = rot + i * math.pi / 2
        x0 = cx + r * 0.42 * math.cos(ang)
        y0 = cy + r * 0.42 * math.sin(ang)
        x1 = cx + r * 0.92 * math.cos(ang)
        y1 = cy + r * 0.92 * math.sin(ang)
        ui.line(x0, y0, x1, y1, WHITE, a=0.88 * a * k, sw=2.2)


class S(Scene):
    tail = 1.2
    trail = 0.50
    energy = 0.72

    def setup(self, sw):
        # Stevenson's 3,854 stars form a clean rotating orbital ring framing the entire right-center showcase
        ring_wide = _orbital_ring(1250, 535, 515, 420, SW.NS, speed=0.10, thick=11.0, seed=851)
        ring_tight = _orbital_ring(1250, 535, 520, 415, SW.NS, speed=0.14, thick=9.5, seed=852)

        # Color gradient along the ring: cyan -> emerald -> warm gold (clean HDR balance)
        u = np.linspace(0, 1, SW.NS)
        ring_col = np.zeros((SW.NS, 3), "f4")
        ring_col[:, 0] = 0.30 + 0.65 * (0.5 + 0.5 * np.sin(u * 2 * math.pi))
        ring_col[:, 1] = 0.80 + 0.35 * (0.5 + 0.5 * np.cos(u * 2 * math.pi))
        ring_col[:, 2] = 0.92 + 0.40 * (0.5 - 0.5 * np.sin(u * 2 * math.pi))

        sw.key(
            self.at(0.0), 1.6,
            stars=ring_wide,
            dust=SW.cloud(SW.ND, 853),
            scol=ring_col, ssize=2.2,
            dcol=(0.035, 0.06, 0.095), dsize=1.0, wob=2.5, stag=0.4,
        )
        # c1: brighten subtly for Harvard CS -> IvyMed -> Pass Plan
        sw.key(
            self.at("c1", 0.0), 1.6,
            stars=ring_tight,
            scol=np.clip(ring_col * 1.10, 0, 1.8), ssize=2.3,
            dcol=(0.035, 0.055, 0.09), wob=2.2,
        )
        # c2: radiant gold-emerald glow for ivytutoring.net/step1 CTA
        sw.key(
            self.at("c2", 0.0), 1.5,
            scol=(0.82, 1.35, 0.90), ssize=2.5, wob=2.0,
        )

    def ivy(self, t):
        c2 = self.c("c2")
        pose = "ivy_point" if t >= c2 - 0.1 else "ivy_explain"
        hop = 12 * math.sin(math.pi * clamp((t - c2) / 0.35)) if c2 <= t <= c2 + 0.35 else 0.0
        return dict(x=395, bottom=955, h=590, a=app(t, 0.15, 0.6), pose=pose, hop=hop)

    def draw(self, t, ui, glow):
        c1, c2 = self.c("c1"), self.c("c2")
        cx = 1250  # center of right showcase (inside the 3,854-star orbital ring)

        # Subtle orbital guide ellipse inside the star ring
        k0 = app(t, 0.2, 0.7)
        if k0 > 0.01:
            ov = skia.Path()
            ov.addOval(skia.Rect.MakeXYWH(cx - 515, 535 - 420, 1030, 840))
            ui.path(ov, CYAN, a=0.14 * k0, sw=1.4)
            glow.path(ov, CYAN, a=0.16 * k0, sw=2.2)

        # ---- Top Kicker & Headline (cleanly inside upper orbital ring) ----
        ui.kicker("IVY MED  ·  STEP 1 PASS PLAN ENGINE", cx, 224, CYAN, a=k0, size=22, align="c")
        ui.rise("Built From Your 3,854 Attempts", cx, 280, k0, size=44, color=WHITE, weight=700, align="c", max_w=760)

        # ---- Phase 0 (0..c1): Precision Targeting Radar Preview (then smoothly transitions at c1) ----
        p0_a = app(t, 0.6, 0.6) * (1.0 - sm(t, c1 - 0.15, c1 + 0.45))
        if p0_a > 0.01:
            rcy = 505
            # Concentric targeting rings
            for ri, rr in enumerate((155, 108, 62)):
                ui.circle(cx, rcy, rr, stroke=CYAN if ri == 0 else DIM, sw=1.8 if ri == 0 else 1.2,
                          a=(0.55 - ri * 0.10) * p0_a)
            # Rotating radar sweep arm
            sweep = t * 1.45
            sx = cx + 155 * math.cos(sweep)
            sy = rcy + 155 * math.sin(sweep)
            glow.line(cx, rcy, sx, sy, EMERALD, a=0.75 * p0_a, sw=3.2)
            ui.line(cx, rcy, sx, sy, WHITE, a=0.85 * p0_a, sw=1.8)
            # 7 locked weakness blips around radar
            for bi in range(7):
                ang = bi * (2 * math.pi / 7.0) - 0.4
                br = 78 + (bi % 3) * 26
                bx = cx + br * math.cos(ang)
                by = rcy + br * math.sin(ang)
                bp = 1.0 + 0.25 * math.sin(t * 3.0 + bi)
                glow.circle(bx, by, 7.5 * bp, fill=WARN, a=0.55 * p0_a)
                ui.circle(bx, by, 4.5, fill=WARN, a=0.95 * p0_a, stroke=WHITE, sw=1.0)
            # Center stat
            cnt = int(round(3854 * sm(t, 0.8, 3.2)))
            ui.text(f"{cnt:,}", cx, rcy + 14, 40, WHITE, a=p0_a, fam="mono", weight=700, align="c")
            ui.text("history analyzed  ·  7 high-yield targets locked", cx, rcy + 205, 25, INK,
                    a=p0_a * app(t, 2.2, 0.6), align="c")

        # ---- Phase 1 (c1..end): Harvard CS -> IvyMed -> Pass Plan 3-Node Pipeline ----
        k1 = app(t, c1 + 0.2, 0.6)
        if k1 > 0.01:
            ny = 415
            nodes = [
                (cx - 265, "Harvard CS", "Algorithms & Data", CRIMSON, c1 + 0.8, "code"),
                (cx,       "IvyMed",     "Medical School",    EMERALD, c1 + 3.0, "med"),
                (cx + 265, "Pass Plan",  "Precision Engine",  CYAN,    c1 + 4.8, "target"),
            ]
            # Connecting animated arrows between nodes
            for ai, (x_from, x_to, t_arr) in enumerate(((cx - 190, cx - 76, c1 + 2.4), (cx + 76, cx + 190, c1 + 4.2))):
                ka = sm(t, t_arr, t_arr + 0.7)
                if ka > 0.01:
                    ui.arrow(x_from, ny, x_to, ny, GOLD, a=0.88 * k1 * ka, sw=2.8, k=ka, head=11)
                    # Traveling light pulse along arrow
                    if ka > 0.95:
                        prog = (t * 0.9 + ai * 0.5) % 1.0
                        px = x_from + (x_to - x_from) * prog
                        glow.circle(px, ny, 5.5, fill=GOLD, a=0.80 * k1)
                        ui.circle(px, ny, 3.0, fill=WHITE, a=0.95 * k1)

            for nx, title, sub, col, tn, kind in nodes:
                kn = app(t, tn, 0.55)
                if kn <= 0.01:
                    continue
                if kind == "code":
                    _draw_code_node_icon(ui, glow, nx, ny, 48, col, kn, t, k1)
                elif kind == "med":
                    ui.circle(nx, ny, 48, fill=col, a=0.14 * k1 * kn, stroke=col, sw=2.0)
                    glow.circle(nx, ny, 48, stroke=col, sw=2.6, a=0.40 * k1 * kn)
                    icon(ui, "stethoscope", nx, ny, 54, WHITE, a=k1 * kn, k=kn, t=t)
                else:
                    _draw_target_icon(ui, glow, nx, ny, 48, col, kn, t, k1)
                ui.text(title, nx, ny + 82, 26, WHITE, a=k1 * kn, weight=700, align="c")
                ui.text(sub, nx, ny + 109, 20, col, a=k1 * kn, weight=600, align="c")

            # ---- Zero-Waste Precision Filter Bar ("no student wastes an hour studying what they already know") ----
            kf = app(t, c1 + 6.0, 0.6)
            if kf > 0.01:
                fy = 564
                fw = 680
                fx0 = cx - fw / 2
                ui.panel(fx0, fy, fw, 102, tint=EMERALD, a=kf * 0.92, r=16)
                ui.text("SMART TOPIC FILTER  ·  ZERO WASTED HOURS", cx, fy + 29, 18, DIM, a=kf, weight=700, align="c")
                # 10 topic pills: 7 dimmed ("Known"), 3 glowing ("Targeted")
                n_blk = 10
                bw = 54
                bgap = 10
                bx_start = cx - (n_blk * bw + (n_blk - 1) * bgap) / 2
                target_idx = {2, 5, 8}
                for bi in range(n_blk):
                    bx = bx_start + bi * (bw + bgap)
                    is_tgt = bi in target_idx
                    if is_tgt:
                        p = 0.85 + 0.15 * math.sin(t * 3.5 + bi)
                        ui.rrect(bx, fy + 47, bw, 36, 8, fill=EMERALD, a=0.35 * kf * p, stroke=EMERALD, sw=1.8, sa=0.95 * kf)
                        glow.rrect(bx, fy + 47, bw, 36, 8, stroke=EMERALD, sw=2.2, sa=0.55 * kf * p)
                        ui.text("FIX", bx + bw / 2, fy + 71, 16, WHITE, a=kf, fam="mono", weight=700, align="c")
                    else:
                        ui.rrect(bx, fy + 47, bw, 36, 8, fill=DIM, a=0.10 * kf, stroke=DIM, sw=1.0, sa=0.25 * kf)
                        ui.text("OK", bx + bw / 2, fy + 71, 15, DIM, a=kf * 0.45, fam="mono", align="c")

        # ---- Phase 2 (c2..end): Glowing ivytutoring.net/step1 CTA Badge ----
        k2 = app(t, c2 + 0.15, 0.6)
        if k2 > 0.01:
            bx, by, bw, bh = cx - 310, 696, 620, 86
            ui.panel(bx, by, bw, bh, tint=GOLD, a=k2 * 0.96, r=20)
            p_glow = 0.55 + 0.35 * math.sin(t * 3.0) + 0.35 * pulse(t, c2 + 3.8, 1.2)
            glow.rrect(bx, by, bw, bh, 20, stroke=GOLD, sw=3.0, sa=k2 * min(1.0, p_glow))
            ui.rrect(bx, by, bw, bh, 20, stroke=GOLD, sw=2.0, sa=k2 * 0.92)
            ui.text("ivytutoring.net/step1", cx, by + 55, 40, WHITE, a=k2, weight=700, align="c")
            ui.rise("Your own personalized Step 1 Pass Plan", cx, by + 126, app(t, c2 + 0.8, 0.6),
                    size=29, fam="serif", italic=True, color=INK, align="c")
