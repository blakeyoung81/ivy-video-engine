"""Preschool s02: Interactive Detective Game — Socks (FIRST), Red Sneakers (NEXT), Playground Slide (LAST)!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE, INK
from engine import swarm as SW

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.52, 0.78)
RED = (1.00, 0.38, 0.38)


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_point"

    def setup(self, sw):
        sw.key(self.at(0.0), 1.4, stars=SW.ring(960, 520, 540, SW.NS, thick=60, seed=20),
               dust=SW.cloud(SW.ND, 21), scol=(1.05, 0.85, 0.35), ssize=2.2, dcol=(0.06, 0.09, 0.16), dsize=1.1, wob=7)
        sw.key(self.at("c3", 0.0), 1.0, stars=SW.ring(370, 520, 260, SW.NS, thick=35, seed=22),
               scol=(0.40, 0.90, 1.15), ssize=2.5, wob=5)
        sw.key(self.at("c5", 0.0), 1.0, stars=SW.ring(920, 520, 260, SW.NS, thick=35, seed=23),
               scol=(1.15, 0.85, 0.35), ssize=2.5, wob=5)
        sw.key(self.at("c7", 0.0), 1.0, stars=SW.ring(1470, 520, 260, SW.NS, thick=35, seed=24),
               scol=(0.45, 1.05, 0.60), ssize=2.6, wob=5)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))

        # Top question prompt banner
        prompt = "Which one comes FIRST?"
        pcol = SKY
        if t >= c7:
            prompt, pcol = "FIRST Socks  ·  NEXT Shoes  ·  LAST Playtime!", MINT
        elif t >= c6:
            prompt, pcol = "And what comes LAST?", PINK
        elif t >= c4:
            prompt, pcol = "Great job! What comes NEXT?", SUN
        elif t >= c3:
            prompt, pcol = "YES! Socks come FIRST!", SKY
        ui.panel(220, 118, 1480, 88, tint=pcol, a=app(t, 0.4, 0.5), r=24)
        ui.text(prompt, 960, 178, 46, pcol, a=app(t, 0.4, 0.5), weight=800, align="c")

        # Card 1: Cozy Striped Socks (FIRST at c3)
        k1 = app(t, c1, 0.55)
        win1 = sm(t, c3, c3 + 0.5)
        if k1 > 0.01:
            x, y, w, h = 130, 250 - 18 * win1, 480, 620
            col = SKY if win1 > 0.2 else INK
            ui.panel(x, y, w, h, tint=col, a=k1, r=32)
            if win1 > 0.05:
                glow.rrect(x, y, w, h, 32, stroke=SKY, sw=5.0, a=win1 * 0.85)
                ui.rrect(x + 120, y + 26, 240, 62, 31, fill=SKY, a=win1)
                ui.text("1 · FIRST", x + 240, y + 71, 38, (0.04, 0.08, 0.14), a=win1, weight=800, align="c")
            # Cute striped socks illustration
            for dx in (-58, 58):
                sx, sy = x + 240 + dx, y + 240
                ui.rrect(sx - 28, sy, 56, 130, 18, fill=SKY, a=k1)
                ui.rrect(sx - 28, sy + 96, 92, 48, 22, fill=SKY, a=k1)
                ui.rrect(sx - 28, sy + 28, 56, 16, 4, fill=SUN, a=k1)
                ui.rrect(sx - 28, sy + 62, 56, 16, 4, fill=PINK, a=k1)
            ui.text("Cozy Socks", x + 240, y + 540, 44, WHITE, a=k1, weight=800, align="c")

        # Card 2: Bright Red Sneakers (NEXT at c5)
        k2 = app(t, c1 + 1.4, 0.55)
        win2 = sm(t, c5, c5 + 0.5)
        if k2 > 0.01:
            x, y, w, h = 680, 250 - 18 * win2, 480, 620
            col = SUN if win2 > 0.2 else INK
            ui.panel(x, y, w, h, tint=col, a=k2, r=32)
            if win2 > 0.05:
                glow.rrect(x, y, w, h, 32, stroke=SUN, sw=5.0, a=win2 * 0.85)
                ui.rrect(x + 120, y + 26, 240, 62, 31, fill=SUN, a=win2)
                ui.text("2 · NEXT", x + 240, y + 71, 38, (0.04, 0.08, 0.14), a=win2, weight=800, align="c")
            # Bright red sneaker illustration
            sx, sy = x + 240, y + 320
            ui.rrect(sx - 110, sy - 40, 220, 95, 36, fill=RED, a=k2)
            ui.rrect(sx - 115, sy + 40, 230, 26, 12, fill=WHITE, a=k2)
            ui.circle(sx + 80, sy + 18, 24, fill=WHITE, a=k2)
            for li in range(3):
                ui.line(sx - 45 + li * 26, sy - 34, sx - 30 + li * 26, sy - 8, WHITE, a=k2, sw=6.0)
            ui.text("Red Sneakers", x + 240, y + 540, 44, WHITE, a=k2, weight=800, align="c")

        # Card 3: Sunny Playground Slide (LAST at c7)
        k3 = app(t, c1 + 2.8, 0.55)
        win3 = sm(t, c7, c7 + 0.5)
        if k3 > 0.01:
            x, y, w, h = 1230, 250 - 18 * win3, 480, 620
            col = MINT if win3 > 0.2 else INK
            ui.panel(x, y, w, h, tint=col, a=k3, r=32)
            if win3 > 0.05:
                glow.rrect(x, y, w, h, 32, stroke=MINT, sw=5.0, a=win3 * 0.85)
                ui.rrect(x + 120, y + 26, 240, 62, 31, fill=MINT, a=win3)
                ui.text("3 · LAST", x + 240, y + 71, 38, (0.04, 0.08, 0.14), a=win3, weight=800, align="c")
            # Sunny playground slide illustration
            sx, sy = x + 240, y + 310
            ui.circle(sx + 105, sy - 110, 34, fill=SUN, a=k3)
            # Ladder + curved yellow/green slide
            ui.line(sx - 95, sy - 75, sx - 95, sy + 85, SKY, a=k3, sw=10.0)
            ui.line(sx - 55, sy - 75, sx - 55, sy + 85, SKY, a=k3, sw=10.0)
            for ry in range(-50, 70, 34):
                ui.line(sx - 95, sy + ry, sx - 55, sy + ry, WHITE, a=k3, sw=6.0)
            ui.poly([(sx - 60, sy - 75), (sx + 10, sy - 50), (sx + 75, sy + 55), (sx + 125, sy + 75)],
                    MINT, a=k3, sw=18.0)
            ui.rrect(sx - 130, sy + 80, 270, 24, 12, fill=MINT, a=k3 * 0.75)
            ui.text("Playground!", x + 240, y + 540, 44, WHITE, a=k3, weight=800, align="c")
