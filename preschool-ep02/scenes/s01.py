"""Episode 2 s01: Snack Time! Wash Hands with Sparkly Bubbles (BEFORE) -> Crunchy Red Apple (AFTER)."""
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
RED = (1.00, 0.34, 0.36)


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        sw.key(self.at(0.0), 1.2, stars=SW.ring(960, 520, 540, SW.NS, thick=55, seed=10),
               dust=SW.cloud(SW.ND, 11), scol=(0.40, 0.90, 1.15), ssize=2.2, dcol=(0.05, 0.10, 0.16), dsize=1.1, wob=7)
        sw.key(self.at("c3", 0.0), 1.0, stars=SW.ring(500, 520, 290, SW.NS, thick=40, seed=12),
               scol=(0.45, 0.95, 1.25), ssize=2.5, wob=6)
        sw.key(self.at("c5", 0.0), 1.0, stars=SW.ring(1300, 520, 290, SW.NS, thick=40, seed=13),
               scol=(1.20, 0.45, 0.50), ssize=2.5, wob=6)

    def ivy(self, t):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        return move(t, [
            (0.0,      890,  1020, 260, "ivy_explain", False),
            (c2 - 0.2, 130,  1010, 275, "ivy_point",   False),
            (c3,       130,  1010, 290, "ivy_peace",   False),
            (c4 - 0.2, 1770, 1010, 275, "ivy_point",   True),
            (c5,       1770, 1010, 295, "ivy_peace",   True),
            (c5 + 4.5, 890,  1020, 275, "ivy_explain", False),
        ], dur=0.9, hop_h=58.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))

        prompt = "Snack Time: Before & After!"
        pcol = SKY
        if t >= c5:
            prompt, pcol = "BEFORE Eating: Wash Hands  ·  AFTER: Eat Apple!", MINT
        elif t >= c4:
            prompt, pcol = "What do we do AFTER washing our hands?", PINK
        elif t >= c3:
            prompt, pcol = "YES! Wash hands BEFORE we eat!", SKY
        elif t >= c2:
            prompt, pcol = "What do we do BEFORE we eat our apple?", SUN
        ui.panel(200, 115, 1520, 86, tint=pcol, a=app(t, 0.4, 0.5), r=26)
        ui.text(prompt, 960, 174, 42, pcol, a=app(t, 0.4, 0.5), weight=800, align="c")

        # Card 1: Wash Hands with Sparkly Bubbles (BEFORE)
        k1 = app(t, c1, 0.55)
        win1 = sm(t, c3, c3 + 0.5)
        if k1 > 0.01:
            x, y, w, h = 160, 245 - 16 * win1, 660, 640
            ui.panel(x, y, w, h, tint=SKY if win1 > 0.2 else INK, a=k1, r=36)
            if win1 > 0.05:
                glow.rrect(x, y, w, h, 36, stroke=SKY, sw=5.0, a=win1 * 0.85)
                ui.rrect(x + 180, y + 28, 300, 66, 33, fill=SKY, a=win1)
                ui.text("BEFORE", x + 330, y + 75, 42, (0.04, 0.08, 0.14), a=win1, weight=800, align="c")
            # Cute faucet + water stream + floating soap bubbles!
            cx, cy = x + 330, y + 340
            ui.rrect(cx - 120, cy - 140, 130, 32, 14, fill=(0.78, 0.84, 0.92), a=k1)
            ui.rrect(cx - 14, cy - 140, 32, 62, 12, fill=(0.78, 0.84, 0.92), a=k1)
            # Water stream
            ui.rrect(cx - 8, cy - 82, 20, 165, 10, fill=SKY, a=k1 * 0.85)
            # Floating soap bubbles
            for i in range(9):
                bx = cx - 95 + (i % 5) * 48 + math.sin(t * 2.5 + i) * 14
                by = cy + 60 - ((t * 55 + i * 28) % 130)
                br = 16 + (i % 3) * 8
                glow.circle(bx, by, br + 3, stroke=SKY, sw=2.5, a=k1 * 0.65)
                ui.circle(bx, by, br, fill=(0.75, 0.94, 1.0), a=k1 * 0.35, stroke=WHITE, sw=2.5)
                ui.circle(bx - br * 0.3, by - br * 0.3, br * 0.22, fill=WHITE, a=k1 * 0.85)
            ui.text("Wash Hands!", cx, y + 575, 48, WHITE, a=k1, weight=800, align="c")

        # Arrow between cards
        ka = sm(t, c3 + 0.3, c3 + 0.9)
        if ka > 0.01:
            glow.arrow(845, 560, 935, 560, SUN, a=ka, sw=8.0, head=24)

        # Card 2: Crunchy Red Apple (AFTER)
        k2 = app(t, c1 + 1.6, 0.55)
        win2 = sm(t, c5, c5 + 0.5)
        if k2 > 0.01:
            x, y, w, h = 960, 245 - 16 * win2, 660, 640
            ui.panel(x, y, w, h, tint=RED if win2 > 0.2 else INK, a=k2, r=36)
            if win2 > 0.05:
                glow.rrect(x, y, w, h, 36, stroke=RED, sw=5.0, a=win2 * 0.85)
                ui.rrect(x + 180, y + 28, 300, 66, 33, fill=PINK, a=win2)
                ui.text("AFTER", x + 330, y + 75, 42, (0.04, 0.08, 0.14), a=win2, weight=800, align="c")
            # Giant glossy red apple!
            cx, cy = x + 330, y + 365 + math.sin(t * 3.2) * 6 * win2
            glow.circle(cx, cy, 118, fill=RED, a=k2 * 0.3)
            ui.circle(cx - 34, cy, 86, fill=RED, a=k2)
            ui.circle(cx + 34, cy, 86, fill=RED, a=k2)
            # Stem & green leaf
            ui.line(cx, cy - 72, cx + 10, cy - 125, (0.55, 0.36, 0.20), a=k2, sw=12.0)
            ui.circle(cx + 38, cy - 108, 24, fill=MINT, a=k2)
            # Gloss highlight
            ui.circle(cx - 56, cy - 28, 18, fill=WHITE, a=k2 * 0.65)
            ui.text("Eat Yummy Apple!", cx, y + 575, 48, WHITE, a=k2, weight=800, align="c")
