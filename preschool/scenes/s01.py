"""Preschool s01: Growing a Flower — First (plant seed), Next (water & sun), Last (big blooming flower!)."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK
from engine import swarm as SW

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)
SOIL = (0.55, 0.36, 0.22)
SEED = (0.76, 0.54, 0.32)


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        self.shots = [
            (c2 - 0.1, (100, 140, 540, 740)),
            (c3 - 0.1, (650, 140, 540, 740)),
            (c4 - 0.1, (1200, 140, 540, 740)),
            (c5 - 0.2, None),
        ]
        sw.key(self.at(0.0), 1.4, stars=SW.ring(370, 510, 290, SW.NS, thick=45, seed=10),
               dust=SW.cloud(SW.ND, 11), scol=(0.45, 0.95, 0.60), ssize=2.2, dcol=(0.05, 0.10, 0.14), dsize=1.1, wob=6)
        sw.key(self.at("c3", 0.0), 1.4, stars=SW.ring(920, 510, 290, SW.NS, thick=45, seed=12),
               scol=(0.40, 0.88, 1.15), ssize=2.2, wob=6)
        sw.key(self.at("c4", 0.0), 1.4, stars=SW.ring(1470, 510, 290, SW.NS, thick=45, seed=13),
               scol=(1.15, 0.65, 0.90), ssize=2.4, wob=6)
        sw.key(self.at("c5", 0.0), 1.4, stars=SW.ring(960, 520, 560, SW.NS, thick=55, seed=14),
               scol=(0.95, 0.90, 0.45), ssize=2.1, wob=7)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        recap = sm(t, c5, c5 + 0.8)

        def card_a(t_on, t_off):
            return max(recap, 1.0 - 0.5 * sm(t, t_off, t_off + 0.6)) * app(t, t_on, 0.55)

        # ---- CARD 1: FIRST — Plant the Seed ----
        a1 = card_a(c2 - 0.2, c3)
        if a1 > 0.01:
            x, y, w, h = 120, 160, 500, 700
            ui.panel(x, y, w, h, tint=SKY, a=a1, r=32)
            ui.circle(x + 250, y + 75, 42, fill=SKY, a=a1)
            ui.text("1", x + 250, y + 92, 52, (0.04, 0.08, 0.14), a=a1, weight=800, align="c")
            ui.text("FIRST", x + 250, y + 175, 62, SKY, a=a1, weight=800, align="c")
            # Cozy soil mound
            cx, sy = x + 250, y + 510
            ui.rrect(x + 65, sy, 370, 95, 42, fill=SOIL, a=a1)
            # Dropping brown seed
            drop = sm(t, c2 + 0.4, c2 + 1.8)
            seed_y = (y + 275) + (sy - y - 245) * drop
            glow.circle(cx, seed_y, 34, fill=SEED, a=a1 * 0.45)
            ui.circle(cx, seed_y, 26, fill=SEED, a=a1, stroke=WHITE, sw=3.0)
            ui.text("Plant the seed!", cx, y + 655, 38, WHITE, a=a1, weight=700, align="c")

        # ---- CARD 2: NEXT — Water & Sun ----
        a2 = card_a(c3 - 0.2, c4)
        if a2 > 0.01:
            x, y, w, h = 670, 160, 500, 700
            ui.panel(x, y, w, h, tint=SUN, a=a2, r=32)
            ui.circle(x + 250, y + 75, 42, fill=SUN, a=a2)
            ui.text("2", x + 250, y + 92, 52, (0.04, 0.08, 0.14), a=a2, weight=800, align="c")
            ui.text("NEXT", x + 250, y + 175, 62, SUN, a=a2, weight=800, align="c")
            # Smiling golden sun
            sx, sy = x + 360, y + 290
            glow.circle(sx, sy, 58 + 5 * math.sin(t * 4), fill=SUN, a=a2 * 0.45)
            ui.circle(sx, sy, 44, fill=SUN, a=a2)
            for i in range(8):
                ang = i * math.pi / 4 + t * 0.6
                ui.line(sx + 54 * math.cos(ang), sy + 54 * math.sin(ang),
                        sx + 72 * math.cos(ang), sy + 72 * math.sin(ang), SUN, a=a2, sw=5.0)
            # Blue watering can + falling sparkly drops
            wx, wy = x + 150, y + 320
            ui.rrect(wx - 45, wy - 25, 90, 72, 16, fill=SKY, a=a2)
            ui.line(wx + 45, wy + 5, wx + 95, wy - 18, SKY, a=a2, sw=12.0)
            for i in range(5):
                ph = (t * 2.4 + i * 0.22) % 1.0
                dx = wx + 98 + i * 10
                dy = wy - 10 + ph * 170
                glow.circle(dx, dy, 9, fill=SKY, a=a2 * (1 - ph * 0.5))
                ui.circle(dx, dy, 6, fill=WHITE, a=a2 * (1 - ph * 0.5))
            # Soil + tiny green sprout peeking
            ui.rrect(x + 65, y + 510, 370, 95, 42, fill=SOIL, a=a2)
            ui.line(x + 250, y + 510, x + 250, y + 465, MINT, a=a2, sw=8.0)
            ui.circle(x + 234, y + 465, 14, fill=MINT, a=a2)
            ui.circle(x + 266, y + 465, 14, fill=MINT, a=a2)
            ui.text("Water & Sun!", x + 250, y + 655, 38, WHITE, a=a2, weight=700, align="c")

        # ---- CARD 3: LAST — Giant Blooming Flower ----
        a3 = card_a(c4 - 0.2, c5 + 99)
        if a3 > 0.01:
            x, y, w, h = 1220, 160, 500, 700
            ui.panel(x, y, w, h, tint=PINK, a=a3, r=32)
            ui.circle(x + 250, y + 75, 42, fill=PINK, a=a3)
            ui.text("3", x + 250, y + 92, 52, (0.04, 0.08, 0.14), a=a3, weight=800, align="c")
            ui.text("LAST", x + 250, y + 175, 62, PINK, a=a3, weight=800, align="c")
            cx = x + 250
            grow = sm(t, c4 + 0.2, c4 + 1.6)
            # Soil
            ui.rrect(x + 65, y + 510, 370, 95, 42, fill=SOIL, a=a3)
            # Tall green stem shooting up
            top_y = y + 510 - 175 * grow
            ui.line(cx, y + 510, cx, top_y, MINT, a=a3, sw=12.0)
            if grow > 0.45:
                ui.circle(cx - 28, y + 440, 20 * grow, fill=MINT, a=a3)
                ui.circle(cx + 28, y + 420, 20 * grow, fill=MINT, a=a3)
            # Giant spinning colorful petals!
            if grow > 0.35:
                pr = 52 * grow
                for i in range(6):
                    ang = i * math.pi / 3 + t * 0.7
                    px_ = cx + pr * math.cos(ang)
                    py_ = top_y + pr * math.sin(ang)
                    glow.circle(px_, py_, 36 * grow, fill=PINK, a=a3 * 0.45)
                    ui.circle(px_, py_, 30 * grow, fill=PINK, a=a3, stroke=WHITE, sw=2.5)
                ui.circle(cx, top_y, 32 * grow, fill=SUN, a=a3, stroke=WHITE, sw=3.0)
            ui.text("Flower Blooms!", cx, y + 655, 38, WHITE, a=a3, weight=700, align="c")
