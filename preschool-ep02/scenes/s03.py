"""Episode 2 s03: Bedtime! Brush Teeth (BEFORE Bed) -> Sweet Dreams Under the Stars (AFTER) + Celebration Loop."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)
PURP = (0.72, 0.54, 1.00)


class S(Scene):
    tail = 2.0
    trail = 0.55
    ivy_pose = "ivy_peace"

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([MINT, SKY, SUN, PINK]):
            cols[i::4] = np.array(c) * 1.5
        sw.key(self.at(0.0), 1.2, stars=SW.ring(960, 520, 540, SW.NS, thick=60, seed=30),
               dust=SW.cloud(SW.ND, 31), scol=cols * 0.65, ssize=2.2, dcol=(0.05, 0.08, 0.16), dsize=1.1, wob=8)
        sw.key(self.at("c4", 0.0), 1.4, stars=SW.ring(960, 480, 400, SW.NS, thick=140, seed=33),
               scol=cols * 1.3, ssize=3.0, wob=14, stag=0.35)
        sw.key(self.at("c4", 3.5), 2.0, stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32),
               scol=cols * 0.8, ssize=2.2, dcol=(0.06, 0.09, 0.16), wob=12)

    def ivy(self, t):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        d = move(t, [
            (0.0,      145,  1005, 270, "ivy_explain", False),
            (c2,       145,  1005, 290, "ivy_point",   False),
            (c3 - 0.2, 1755, 1005, 275, "ivy_point",   True),
            (c4 - 0.2, 1710, 1010, 305, "ivy_peace",   False),
        ], dur=0.95, hop_h=60.0)
        if t >= c4:
            d["hop"] += abs(math.sin((t - c4) * 5.2)) * 22.0
        return d

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))

        # Left card: Brush Teeth (BEFORE Bed)
        k1 = app(t, c1, 0.5)
        if k1 > 0.01:
            x, y, w, h = 180, 190, 680, 480
            ui.panel(x, y, w, h, tint=SKY, a=k1, r=36)
            glow.rrect(x, y, w, h, 36, stroke=SKY, sw=4.0, a=k1 * (0.4 + 0.5 * sm(t, c2, c2 + 0.6)))
            ui.text("BEFORE BED", x + 340, y + 72, 38, SKY, a=k1, weight=800, align="c")
            # Cute toothbrush scrubbing back and forth!
            cx, cy = x + 340, y + 260
            sh = math.sin(t * 9.0) * 28 * sm(t, c2, c2 + 0.4)
            ui.rrect(cx - 140 + sh, cy - 12, 230, 32, 16, fill=SKY, a=k1)
            ui.rrect(cx + 60 + sh, cy - 42, 72, 34, 8, fill=WHITE, a=k1)
            for i in range(6):
                bx = cx + 68 + sh + i * 11
                ui.circle(bx, cy - 55 - abs(math.sin(t * 5 + i)) * 18, 9, fill=(0.8, 0.96, 1.0), a=k1 * 0.85)
            ui.text("Brush Your Teeth!", x + 340, y + 430, 44, WHITE, a=k1, weight=800, align="c")

        # Right card: Sweet Dreams (AFTER Brushing)
        k2 = app(t, c3, 0.5)
        if k2 > 0.01:
            x, y, w, h = 930, 190, 680, 480
            ui.panel(x, y, w, h, tint=PURP, a=k2, r=36)
            glow.rrect(x, y, w, h, 36, stroke=PURP, sw=4.0, a=k2 * 0.75)
            ui.text("AFTER BRUSHING", x + 340, y + 72, 38, PINK, a=k2, weight=800, align="c")
            # Glowing crescent moon + twinkling stars!
            cx, cy = x + 340, y + 245
            glow.circle(cx, cy, 85, fill=SUN, a=k2 * 0.35)
            ui.circle(cx, cy, 68, fill=SUN, a=k2)
            ui.circle(cx + 26, cy - 14, 58, fill=(0.05, 0.07, 0.13), a=k2)
            for sx, sy, sr in [(-110, -45, 10), (95, -55, 12), (115, 35, 9), (-95, 55, 8)]:
                tw = 0.6 + 0.4 * math.sin(t * 5.0 + sx)
                glow.circle(cx + sx, cy + sy, sr + 4, fill=SUN, a=k2 * tw * 0.5)
                ui.circle(cx + sx, cy + sy, sr, fill=WHITE, a=k2 * tw)
            ui.text("Sweet Dreams!", x + 340, y + 430, 44, WHITE, a=k2, weight=800, align="c")

        # Celebration banner
        k4 = app(t, c4, 0.55)
        if k4 > 0.01:
            ui.panel(290, 725, 1220, 175, tint=MINT, a=k4, r=34)
            glow.rrect(290, 725, 1220, 175, 34, stroke=MINT, sw=4.0, a=k4 * 0.7)
            ui.text("YAY! YOU MASTERED BEFORE & AFTER!", 900, 808, 50, SUN, a=k4, weight=800, align="c")
            ui.text("Ivy Sprouts  ·  With Little Sprout", 900, 865, 34, MINT, a=k4, weight=700, align="c")
