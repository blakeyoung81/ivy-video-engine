"""Episode 4 s01: Sparkling Crystal Pond — Golden sparks materialize 1, 2, 3 living 3D Yellow Ducklings!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.ivy import move
from engine.world import world_bg, draw_item, item_points

SKY  = (0.35, 0.88, 1.00)
GOLD = (1.00, 0.86, 0.28)
MINT = (0.45, 0.95, 0.56)


class S(Scene):
    chrome = True
    energy = 0.72
    lead = 0.5
    tail = 0.8
    trail = 0.55

    def setup(self, sw):
        # Shimmering pond water sparkles
        w_pts = SW.ring(1120, 560, 320, SW.NS, thick=120, seed=21)
        w_col = np.zeros((SW.NS, 3), "f4")
        w_col[::2] = (0.45, 1.55, 1.95)
        w_col[1::2] = (1.75, 1.45, 0.45)
        sw.key(self.at(0.0), 0.6, stars=w_pts, scol=w_col * 0.65, ssize=2.6,
               dust=SW.cloud(SW.ND, 22), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=12)

        # c1 -> c2: swirl golden sparks into Duckling #1, then disperse cleanly into water sparkles!
        d1_pts, d1_cols = item_points("duck", 1120, 555, 340, SW.NS, seed=23)
        sw.key(self.at("c1", 0.3), 2.2, stars=d1_pts, scol=d1_cols, ssize=3.8, wob=2.0, stag=0.5, curve=0.5)
        sw.key(self.at("c2", -0.1), 0.25, ssize=5.2, scol=np.clip(d1_cols * 1.25, 0, 1.9), wob=1.0)
        sw.key(self.at("c2", 0.35), 1.0, stars=SW.ring(1120, 555, 310, SW.NS, thick=90, seed=28),
               scol=w_col * 0.55, ssize=2.2, wob=12.0)

        # c3: brief golden shimmer around all 3 ducklings, then frame cleanly around pond perimeter
        n1 = SW.NS // 3
        n2 = SW.NS // 3
        n3 = SW.NS - n1 - n2
        p1, c1_ = item_points("duck", 820, 575, 290, n1, seed=24)
        p2, c2_ = item_points("duck", 1160, 545, 310, n2, seed=25)
        p3, c3_ = item_points("duck", 1500, 575, 290, n3, seed=26)
        sw.key(self.at("c3", 0.8), 1.6, stars=np.vstack([p1, p2, p3]), scol=np.vstack([c1_, c2_, c3_]) * 0.85,
               ssize=3.0, wob=3.0, stag=0.45, curve=0.4)
        sw.key(self.at("c3", 3.6), 1.2, stars=SW.ring(1160, 540, 480, SW.NS, thick=95, seed=27),
               scol=w_col * 0.52, ssize=2.2, wob=12.0)

    def ivy(self, t):
        c2, c3, c4 = self.c("c2"), self.c("c3"), self.c("c4")
        return move(t, [
            (0.0, 340, 995, 410, "ivy_explain", True),
            (c2,  390, 995, 425, "ivy_point",   True),
            (c3,  320, 995, 420, "ivy_peace",   True),
            (c4,  370, 995, 430, "ivy_thumb",   True),
        ], dur=0.75, hop_h=55.0, a=1.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = self.c("c1"), self.c("c2"), self.c("c3"), self.c("c4")
        world_bg(ui, "pond", t, zoom=1.06, pan_x=22.0, pan_y=10.0, dim=0.06)

        # Top playful banner
        ui.panel(660, 44, 600, 68, tint=SKY, a=0.88, r=34)
        glow.rrect(660, 44, 600, 68, 34, stroke=SKY, sw=2.5, a=0.6)
        ui.text("SPARKLING CRYSTAL POND", 960, 89, 32, WHITE, a=1.0, weight=800, align="c")

        # Duckling #1 appears at c2 (moves smoothly left when Ducklings #2 and #3 arrive at c3!)
        kd1 = sm(t, c2 - 0.08, c2 + 0.4)
        shift = sm(t, c3 + 0.2, c3 + 1.1)
        if kd1 > 0.01:
            x1 = 1120 + (820 - 1120) * shift
            y1 = 555 + (575 - 555) * shift
            h1 = 340 + (290 - 340) * shift
            bob1 = math.sin(t * 4.2) * 14
            # Animated water ripple rings under duck
            r_wave = 95 + ((t * 55) % 65)
            glow.circle(x1, y1 + h1 * 0.42, r_wave, stroke=SKY, sw=2.5, a=kd1 * (1 - ((t * 55) % 65) / 65) * 0.55)
            draw_item(ui, "duck", x1, y1, h1 * (0.7 + 0.3 * kd1), a=kd1, bob=bob1,
                      tilt=math.sin(t * 3.1) * 5.0, shadow=True, shadow_y=y1 + h1 * 0.44)
            # Number 1 badge
            ui.circle(x1, y1 - h1 * 0.62, 46, fill=GOLD, a=kd1)
            ui.text("1", x1, y1 - h1 * 0.62 + 21, 56, (0.08, 0.06, 0.14), a=kd1, weight=800, align="c")

        # Duckling #2 arrives on exact spoken word "TWO" (L + 18.92s)
        L = self.lead
        t_d2 = L + 18.85
        kd2 = sm(t, t_d2, t_d2 + 0.40)
        if kd2 > 0.01:
            x2, y2, h2 = 1160, 545, 310
            bob2 = math.sin(t * 4.5 + 1.2) * 15
            glow.circle(x2, y2 + h2 * 0.42, 90 + ((t * 55 + 22) % 65), stroke=SKY, sw=2.5, a=kd2 * 0.45)
            draw_item(ui, "duck", x2, y2, h2 * (0.7 + 0.3 * kd2), a=kd2, bob=bob2,
                      tilt=math.sin(t * 3.4 + 1.0) * 5.0, flip=True, shadow=True, shadow_y=y2 + h2 * 0.44)
            ui.circle(x2, y2 - h2 * 0.62, 46, fill=SKY, a=kd2)
            ui.text("2", x2, y2 - h2 * 0.62 + 21, 56, (0.06, 0.08, 0.16), a=kd2, weight=800, align="c")

        # Duckling #3 arrives on exact spoken word "THREE" (L + 20.12s)
        t_d3 = L + 20.05
        kd3 = sm(t, t_d3, t_d3 + 0.40)
        if kd3 > 0.01:
            x3, y3, h3 = 1500, 575, 290
            bob3 = math.sin(t * 4.8 + 2.4) * 14
            glow.circle(x3, y3 + h3 * 0.42, 90 + ((t * 55 + 44) % 65), stroke=SKY, sw=2.5, a=kd3 * 0.45)
            draw_item(ui, "duck", x3, y3, h3 * (0.7 + 0.3 * kd3), a=kd3, bob=bob3,
                      tilt=math.sin(t * 3.0 + 2.1) * 5.0, flip=True, shadow=True, shadow_y=y3 + h3 * 0.44)
            ui.circle(x3, y3 - h3 * 0.62, 46, fill=MINT, a=kd3)
            ui.text("3", x3, y3 - h3 * 0.62 + 21, 56, (0.06, 0.08, 0.16), a=kd3, weight=800, align="c")

        # c4: Celebration count bar
        k4 = app(t, c4, 0.5)
        if k4 > 0.01:
            ui.panel(760, 810, 760, 125, tint=GOLD, a=k4 * 0.90, r=30)
            glow.rrect(760, 810, 760, 125, 30, stroke=GOLD, sw=3.5, a=k4 * 0.75)
            ui.text("1 - 2 - 3  HAPPY DUCKLINGS!", 1140, 868, 44, WHITE, a=k4, weight=800, align="c")
            ui.text("Quack, quack, quack!", 1140, 912, 28, GOLD, a=k4, weight=700, align="c")
