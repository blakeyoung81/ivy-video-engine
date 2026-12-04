"""Episode 2 s00: Meet Little Sprout! Rainbow stars gather into Little Sprout,
introducing the two magic words: BEFORE and AFTER."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK
from engine import swarm as SW
from engine.ivy import portrait_points

IX, IB, IH = 960, 910, 600
SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)


class S(Scene):
    chrome = False
    energy = 0.85
    lead = 2.2
    tail = 1.0
    trail = 0.5

    def setup(self, sw):
        sp, _ = portrait_points("ivy_explain", IX, IB, IH, SW.NS, seed=7, edge=0.9)
        sw.key(self.at(0.0), 0.01, stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32),
               ssize=0.0, dsize=0.0, wob=14)
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([MINT, SKY, SUN, PINK]):
            cols[i::4] = np.array(c) * 1.55
        sw.key(self.at(0.1), 1.3, stars=sp, scol=cols, ssize=3.2,
               dcol=(0.07, 0.14, 0.20), dsize=1.2, wob=2.5, stag=0.5, curve=0.35)
        sw.key(self.at("c1", 0.0), 1.5, stars=SW.ring(1310, 520, 360, SW.NS, thick=65, seed=9),
               scol=cols * 0.65, ssize=2.2, dcol=(0.06, 0.11, 0.18), wob=8.0, stag=0.45)

    def ivy(self, t):
        c1 = self.c("c1")
        k = sm(t, c1 - 0.1, c1 + 0.9)
        hop = abs(math.sin(t * 4.8)) * 22 * sm(t, self.c("c4"), self.c("c4") + 0.4)
        return dict(x=IX + (380 - IX) * k, bottom=IB, h=IH, a=sm(t, 1.1, 1.9),
                    pose="ivy_explain" if t < self.c("c2") else "ivy_point", hop=hop)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        k1 = app(t, c1, 0.6)
        if k1 > 0.01:
            bx, by, bw, bh = 940, 130, 740, 88
            ui.panel(bx, by, bw, bh, tint=MINT, a=k1 * 0.92, r=44)
            glow.rrect(bx, by, bw, bh, 44, stroke=MINT, sw=3.0, a=k1 * 0.6)
            ui.text("IVY SPROUTS", 1310, by + 60, 48, MINT, a=k1, weight=800, align="c")

        k2 = app(t, c2, 0.6)
        if k2 > 0.01:
            ui.rise("Before & After!", 1310, 330, k2, size=86, color=WHITE, weight=800, align="c", a=k2)

        # Two giant bouncy cards: BEFORE (left) & AFTER (right)
        kb = app(t, c3, 0.55)
        if kb > 0.01:
            yb = 450 + math.sin(t * 3.5) * 8
            ui.panel(860, yb, 410, 260, tint=SKY, a=kb, r=32)
            glow.rrect(860, yb, 410, 260, 32, stroke=SKY, sw=4.5, a=kb * 0.7)
            ui.text("BEFORE", 1065, yb + 108, 60, SKY, a=kb, weight=800, align="c")
            ui.text("Happens Earlier!", 1065, yb + 185, 34, WHITE, a=kb, weight=700, align="c")
            # Arrow pointing right between cards
            glow.arrow(1285, yb + 130, 1355, yb + 130, SUN, a=kb, sw=7.0, head=22)

        ka = app(t, c3 + 1.8, 0.55)
        if ka > 0.01:
            ya = 450 + math.sin(t * 3.5 + 1.8) * 8
            ui.panel(1370, ya, 410, 260, tint=PINK, a=ka, r=32)
            glow.rrect(1370, ya, 410, 260, 32, stroke=PINK, sw=4.5, a=ka * 0.7)
            ui.text("AFTER", 1575, ya + 108, 60, PINK, a=ka, weight=800, align="c")
            ui.text("Happens Later!", 1575, ya + 185, 34, WHITE, a=ka, weight=700, align="c")

        k4 = app(t, c4, 0.6)
        if k4 > 0.01:
            ui.rise("Let's Play Together!", 1310, 865, k4, size=56, color=SUN, weight=800, align="c", a=k4)
