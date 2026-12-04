"""Episode 2 s02: Nature Magic! Caterpillar BEFORE Butterfly, and Rainbow AFTER Rain Cloud."""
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
RED = (1.00, 0.38, 0.38)


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_point"

    def setup(self, sw):
        sw.key(self.at(0.0), 1.2, stars=SW.ring(960, 520, 540, SW.NS, thick=55, seed=20),
               dust=SW.cloud(SW.ND, 21), scol=(0.50, 1.05, 0.65), ssize=2.2, dcol=(0.05, 0.10, 0.14), dsize=1.1, wob=7)
        sw.key(self.at("c3", 0.0), 1.0, stars=SW.ring(500, 520, 290, SW.NS, thick=40, seed=22),
               scol=(0.45, 1.15, 0.55), ssize=2.5, wob=6)
        sw.key(self.at("c6", 0.0), 1.0, stars=SW.ring(1300, 520, 310, SW.NS, thick=45, seed=23),
               scol=(1.15, 0.85, 0.35), ssize=2.6, wob=6)

    def ivy(self, t):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        return move(t, [
            (0.0,      890,  1020, 265, "ivy_explain", False),
            (c2 - 0.2, 130,  1010, 275, "ivy_point",   False),
            (c3,       130,  1010, 295, "ivy_peace",   False),
            (c4 - 0.2, 890,  1020, 265, "ivy_explain", False),
            (c5 - 0.2, 1770, 1010, 275, "ivy_point",   True),
            (c6,       1770, 1010, 300, "ivy_peace",   True),
        ], dur=0.9, hop_h=58.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        phase2 = sm(t, c4 - 0.2, c4 + 0.5)

        # ---- PART A: Caterpillar BEFORE Butterfly (0 .. c4) ----
        aA = (1.0 - phase2) * app(t, c1 - 0.2, 0.5)
        if aA > 0.01:
            prompt = "YES! Caterpillar comes BEFORE Butterfly!" if t >= c3 else "Which comes BEFORE the butterfly?"
            pcol = MINT if t >= c3 else SUN
            ui.panel(220, 115, 1480, 86, tint=pcol, a=aA, r=26)
            ui.text(prompt, 960, 174, 44, pcol, a=aA, weight=800, align="c")

            # Left: Wiggly Green Caterpillar
            win1 = sm(t, c3, c3 + 0.5)
            x, y, w, h = 160, 245 - 16 * win1, 660, 640
            ui.panel(x, y, w, h, tint=MINT if win1 > 0.2 else INK, a=aA, r=36)
            if win1 > 0.05:
                glow.rrect(x, y, w, h, 36, stroke=MINT, sw=5.0, a=aA * win1 * 0.85)
                ui.rrect(x + 180, y + 28, 300, 66, 33, fill=MINT, a=aA * win1)
                ui.text("BEFORE", x + 330, y + 75, 42, (0.04, 0.08, 0.14), a=aA * win1, weight=800, align="c")
            # Cute wiggly segmented caterpillar
            cx, cy = x + 330, y + 365
            for i in range(5):
                bx = cx - 120 + i * 58
                by = cy + math.sin(t * 5.0 + i * 0.9) * 16
                r = 38 if i < 4 else 46
                ui.circle(bx, by, r, fill=MINT if i % 2 == 0 else (0.62, 0.98, 0.45), a=aA, stroke=WHITE, sw=3.0)
                if i == 4:
                    ui.circle(bx + 12, by - 10, 9, fill=(0.08, 0.08, 0.08), a=aA)
                    ui.line(bx + 6, by - 42, bx + 20, by - 78, SUN, a=aA, sw=5.0)
                    ui.circle(bx + 20, by - 78, 8, fill=PINK, a=aA)
            ui.text("Wiggly Caterpillar", cx, y + 575, 46, WHITE, a=aA, weight=800, align="c")

            glow.arrow(845, 560, 935, 560, SUN, a=aA, sw=8.0, head=24)

            # Right: Fluttering Butterfly
            x2, y2 = 960, 245
            ui.panel(x2, y2, 660, 640, tint=PINK, a=aA, r=36)
            cx2, cy2 = x2 + 330, y2 + 355
            flap = 0.65 + 0.35 * abs(math.sin(t * 7.5))
            for s in (-1, 1):
                glow.circle(cx2 + s * 72 * flap, cy2 - 36, 68, fill=PINK, a=aA * 0.35)
                ui.circle(cx2 + s * 68 * flap, cy2 - 36, 60, fill=PINK, a=aA, stroke=SUN, sw=4.0)
                ui.circle(cx2 + s * 52 * flap, cy2 + 44, 44, fill=PURP, a=aA, stroke=SKY, sw=4.0)
            ui.rrect(cx2 - 14, cy2 - 75, 28, 150, 14, fill=SUN, a=aA)
            ui.text("Butterfly!", cx2, y2 + 575, 46, WHITE, a=aA, weight=800, align="c")

        # ---- PART B: Rain Cloud -> Rainbow AFTER Rain (c4 .. end) ----
        aB = phase2
        if aB > 0.01:
            prompt = "HOORAY! The Rainbow comes AFTER the Rain!" if t >= c6 else "What comes AFTER the rain cloud?"
            pcol = SUN if t >= c6 else SKY
            ui.panel(220, 115, 1480, 86, tint=pcol, a=aB, r=26)
            ui.text(prompt, 960, 174, 44, pcol, a=aB, weight=800, align="c")

            # Left: Blue Rain Cloud
            x, y, w, h = 160, 245, 660, 640
            ui.panel(x, y, w, h, tint=SKY, a=aB, r=36)
            ui.rrect(x + 180, y + 28, 300, 66, 33, fill=SKY, a=aB)
            ui.text("BEFORE", x + 330, y + 75, 42, (0.04, 0.08, 0.14), a=aB, weight=800, align="c")
            cx, cy = x + 330, y + 300
            for dx, dy, r in [(-75, 12, 54), (0, -16, 68), (75, 12, 54), (0, 22, 58)]:
                ui.circle(cx + dx, cy + dy, r, fill=(0.52, 0.78, 0.98), a=aB)
            for i in range(6):
                rx = cx - 95 + i * 38
                ry = cy + 85 + ((t * 140 + i * 33) % 115)
                ui.line(rx, ry, rx - 6, ry + 22, SKY, a=aB, sw=6.0)
            ui.text("Rain Cloud", cx, y + 575, 46, WHITE, a=aB, weight=800, align="c")

            glow.arrow(845, 560, 935, 560, SUN, a=aB, sw=8.0, head=24)

            # Right: Giant Glowing Rainbow (AFTER!)
            win2 = sm(t, c6, c6 + 0.5)
            x2, y2 = 960, 245 - 16 * win2
            ui.panel(x2, y2, 660, 640, tint=SUN if win2 > 0.2 else INK, a=aB, r=36)
            if win2 > 0.05:
                glow.rrect(x2, y2, 660, 640, 36, stroke=SUN, sw=5.0, a=aB * win2 * 0.85)
                ui.rrect(x2 + 180, y2 + 28, 300, 66, 33, fill=SUN, a=aB * win2)
                ui.text("AFTER", x2 + 330, y2 + 75, 42, (0.04, 0.08, 0.14), a=aB * win2, weight=800, align="c")
            cx2, cy2 = x2 + 330, y2 + 455
            rb_cols = [RED, SUN, MINT, SKY, PURP]
            for i, col in enumerate(rb_cols):
                rr = 185 - i * 24
                glow.arc(cx2, cy2, rr, 180, 360, col, a=aB * (0.45 + 0.55 * win2), sw=20)
                ui.arc(cx2, cy2, rr, 180, 360, col, a=aB, sw=16)
            ui.text("Shining Rainbow!", cx2, y2 + 575, 46, WHITE, a=aB, weight=800, align="c")
