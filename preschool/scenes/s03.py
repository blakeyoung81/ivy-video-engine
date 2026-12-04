"""Preschool s03: 2-Step Direction Challenge (Touch your nose -> Big clap!) & Rainbow Celebration Loop."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK
from engine import swarm as SW

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)


class S(Scene):
    tail = 2.0
    trail = 0.55
    ivy_pose = "ivy_peace"

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([SKY, SUN, MINT, PINK]):
            cols[i::4] = np.array(c) * 1.5
        sw.key(self.at(0.0), 1.2, stars=SW.ring(960, 520, 520, SW.NS, thick=60, seed=30),
               dust=SW.cloud(SW.ND, 31), scol=cols * 0.65, ssize=2.2, dcol=(0.06, 0.09, 0.16), dsize=1.1, wob=8)
        # Rainbow firework burst on c3!
        sw.key(self.at("c3", 0.0), 1.4, stars=SW.ring(960, 480, 390, SW.NS, thick=140, seed=33),
               scol=cols * 1.35, ssize=3.2, wob=14, stag=0.35)
        # Seamless loop back to s00 cloud!
        sw.key(self.at("c4", 1.8), 2.0, stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32),
               scol=cols * 0.8, ssize=2.2, dcol=(0.06, 0.09, 0.16), wob=12)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))

        # Two big joyful action cards
        k1 = app(t, c1, 0.5)
        if k1 > 0.01:
            x, y, w, h = 190, 210, 680, 460
            ui.panel(x, y, w, h, tint=SKY, a=k1, r=36)
            glow.rrect(x, y, w, h, 36, stroke=SKY, sw=4.0, a=k1 * (0.4 + 0.5 * pulse(t, c1 + 1.2, 0.8)))
            ui.text("STEP 1  ·  FIRST", x + 340, y + 72, 34, SKY, a=k1, weight=800, align="c")
            # Cute smiling face with bouncing boop nose!
            cx, cy = x + 340, y + 255
            ui.circle(cx, cy, 98, fill=SUN, a=k1)
            ui.circle(cx - 34, cy - 22, 13, fill=(0.12, 0.08, 0.04), a=k1)
            ui.circle(cx + 34, cy - 22, 13, fill=(0.12, 0.08, 0.04), a=k1)
            nr = 18 + 8 * pulse(t, c1 + 1.3, 0.7)
            glow.circle(cx, cy + 8, nr + 8, fill=PINK, a=k1 * 0.7)
            ui.circle(cx, cy + 8, nr, fill=PINK, a=k1)
            ui.text("Touch Your Nose! Boop!", x + 340, y + 418, 42, WHITE, a=k1, weight=800, align="c")

        k2 = app(t, c2, 0.5)
        if k2 > 0.01:
            x, y, w, h = 940, 210, 680, 460
            ui.panel(x, y, w, h, tint=PINK, a=k2, r=36)
            glow.rrect(x, y, w, h, 36, stroke=PINK, sw=4.0, a=k2 * (0.4 + 0.5 * pulse(t, c2 + 1.2, 0.8)))
            ui.text("STEP 2  ·  NEXT", x + 340, y + 72, 34, PINK, a=k2, weight=800, align="c")
            # Animated clapping sparkle bursts!
            cx, cy = x + 340, y + 255
            clap = abs(math.sin(t * 7.0))
            for s in (-1, 1):
                hx = cx + s * (26 + 44 * clap)
                ui.circle(hx, cy, 46, fill=MINT, a=k2, stroke=WHITE, sw=3.0)
            for i in range(6):
                ang = i * math.pi / 3
                r0 = 62 + 24 * (1 - clap)
                glow.line(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                          cx + (r0 + 28) * math.cos(ang), cy + (r0 + 28) * math.sin(ang),
                          SUN, a=k2 * (1 - clap * 0.6), sw=6.0)
            ui.text("Give a Big Clap!", x + 340, y + 418, 42, WHITE, a=k2, weight=800, align="c")

        # Celebration banner
        k3 = app(t, c3, 0.55)
        if k3 > 0.01:
            ui.panel(300, 730, 1220, 170, tint=MINT, a=k3, r=34)
            glow.rrect(300, 730, 1220, 170, 34, stroke=MINT, sw=4.0, a=k3 * 0.7)
            ui.text("YAY! YOU ARE A SUPER LEARNER!", 910, 812, 54, SUN, a=k3, weight=800, align="c")
            ui.text("Ivy Sprouts  ·  First, Next & Last", 910, 868, 34, MINT, a=k3, weight=700, align="c")
