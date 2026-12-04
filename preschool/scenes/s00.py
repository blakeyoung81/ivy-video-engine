"""Preschool s00: Meet Ivy! Rainbow stars gather into Ivy, welcome to Ivy Sprouts,
and giant bouncy 1st / 2nd / 3rd badges for First, Next & Last."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK, GOOD, WARN
from engine import swarm as SW
from engine.ivy import portrait_points

IX, IB, IH = 960, 920, 620
SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)


class S(Scene):
    chrome = False
    energy = 0.85
    lead = 2.4
    tail = 1.0
    trail = 0.5

    def setup(self, sw):
        sp, sc = portrait_points("ivy_explain", IX, IB, IH, SW.NS, seed=7, edge=0.9)
        sw.key(self.at(0.0), 0.01, stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32),
               ssize=0.0, dsize=0.0, wob=14)
        # Rainbow star colors
        cols = np.zeros((SW.NS, 3), "f4")
        pal = [SKY, SUN, MINT, PINK]
        for i, c in enumerate(pal):
            cols[i::4] = np.array(c) * 1.6
        sw.key(self.at(0.1), 1.4, stars=sp, scol=cols, ssize=3.4,
               dcol=(0.08, 0.14, 0.22), dsize=1.2, wob=2.5, stag=0.5, curve=0.35)
        sw.key(self.at("c1", 0.0), 1.6, stars=SW.ring(1320, 520, 360, SW.NS, thick=65, seed=9),
               scol=cols * 0.7, ssize=2.4, dcol=(0.06, 0.11, 0.19), wob=8.0, stag=0.45)

    def ivy(self, t):
        c1 = self.c("c1")
        k = sm(t, c1 - 0.1, c1 + 0.9)
        hop = abs(math.sin(t * 4.5)) * 18 * sm(t, self.c("c4"), self.c("c4") + 0.4)
        return dict(x=IX + (380 - IX) * k, bottom=IB, h=IH, a=sm(t, 1.2, 2.0),
                    pose="ivy_explain" if t < self.c("c2") else "ivy_point", hop=hop)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        # Ivy Sprouts badge
        k1 = app(t, c1, 0.6)
        if k1 > 0.01:
            bx, by, bw, bh = 950, 140, 740, 88
            ui.panel(bx, by, bw, bh, tint=MINT, a=k1 * 0.92, r=44)
            glow.rrect(bx, by, bw, bh, 44, stroke=MINT, sw=3.0, a=k1 * 0.6)
            ui.text("IVY SPROUTS", 1320, by + 60, 48, MINT, a=k1, weight=800, align="c")

        # Title: First, Next & Last
        k2 = app(t, c2, 0.6)
        if k2 > 0.01:
            ui.rise("First, Next & Last!", 1320, 340, k2, size=82, color=WHITE, weight=800, align="c", a=k2)

        # 3 giant colorful bouncy order circles: 1 FIRST, 2 NEXT, 3 LAST
        items = [
            ("1", "FIRST", SKY,  c3 + 0.2),
            ("2", "NEXT",  SUN,  c3 + 1.6),
            ("3", "LAST",  PINK, c3 + 3.0),
        ]
        for i, (num, lab, col, t0) in enumerate(items):
            ki = app(t, t0, 0.55)
            if ki <= 0:
                continue
            cx = 970 + i * 350
            cy = 575 + math.sin(t * 3.5 + i * 1.4) * 10
            pu = pulse(t, t0, 0.9)
            glow.circle(cx, cy, 108 + 10 * pu, stroke=col, sw=5.0, a=ki * 0.75)
            ui.circle(cx, cy, 102, fill=(0.06, 0.09, 0.16), a=ki * 0.92, stroke=col, sw=4.0)
            ui.text(num, cx, cy + 16, 86, col, a=ki, weight=800, align="c")
            ui.rise(lab, cx, cy + 165, ki, size=44, color=WHITE, weight=800, align="c", a=ki)

        # Let's grow!
        k4 = app(t, c4, 0.6)
        if k4 > 0.01:
            ui.rise("Let's Grow Together!", 1320, 880, k4, size=56, color=SUN, weight=800, align="c", a=k4)
