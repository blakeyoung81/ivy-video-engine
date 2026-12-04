"""Episode 4 s02: Cozy Rainbow Treehouse — Ruby sparks materialize a glossy 3D Red Apple (Color RED + A for Apple!)."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.ivy import move
from engine.world import world_bg, draw_item, item_points

RED  = (1.00, 0.32, 0.36)
GOLD = (1.00, 0.84, 0.30)
MINT = (0.45, 0.95, 0.56)


class S(Scene):
    chrome = True
    energy = 0.72
    lead = 0.5
    tail = 0.8
    trail = 0.56

    def setup(self, sw):
        t_pts = SW.ring(1140, 560, 340, SW.NS, thick=110, seed=31)
        t_col = np.zeros((SW.NS, 3), "f4")
        t_col[::2] = (1.85, 0.55, 0.45)
        t_col[1::2] = (1.75, 1.45, 0.40)
        sw.key(self.at(0.0), 0.6, stars=t_pts, scol=t_col * 0.55, ssize=2.5,
               dust=SW.cloud(SW.ND, 32), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=11)

        # c1 -> c2: sparks swirl tightly into the 3D Glossy Red Apple, then open into a halo!
        a_pts, a_cols = item_points("apple", 1140, 565, 390, SW.NS, seed=33)
        sw.key(self.at("c1", 0.3), 2.3, stars=a_pts, scol=a_cols, ssize=3.8, wob=2.0, stag=0.5, curve=0.55)
        sw.key(self.at("c2", -0.1), 0.25, ssize=5.0, scol=np.clip(a_cols * 1.25, 0, 1.9), wob=1.0)
        sw.key(self.at("c2", 0.25), 0.9, stars=SW.ring(1140, 565, 350, SW.NS, thick=80, seed=34),
               scol=a_cols * 0.55, ssize=2.3, wob=12.0)

        # c4: Ruby-red + gold celebration perimeter halo!
        sw.key(self.at("c4", 0.0), 1.2, stars=SW.ring(1140, 540, 470, SW.NS, thick=95, seed=35),
               scol=a_cols * 0.75, ssize=2.6, wob=14.0)

    def ivy(self, t):
        c2, c3, c4 = self.c("c2"), self.c("c3"), self.c("c4")
        return move(t, [
            (0.0, 430, 995, 420, "ivy_explain", True),
            (c2,  480, 995, 430, "ivy_point",   True),
            (c3,  430, 995, 425, "ivy_explain", True),
            (c4,  520, 995, 440, "ivy_thumb",   True),
        ], dur=0.75, hop_h=60.0, a=1.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = self.c("c1"), self.c("c2"), self.c("c3"), self.c("c4")
        world_bg(ui, "treehouse", t, zoom=1.06, pan_x=22.0, pan_y=10.0, dim=0.07)

        ui.panel(660, 44, 600, 68, tint=GOLD, a=0.88, r=34)
        glow.rrect(660, 44, 600, 68, 34, stroke=GOLD, sw=2.5, a=0.6)
        ui.text("COZY RAINBOW TREEHOUSE", 960, 89, 32, WHITE, a=1.0, weight=800, align="c")

        # Living 3D Apple materializes at c2 with bouncy squash & stretch!
        ka = sm(t, c2 - 0.08, c2 + 0.42)
        if ka > 0.01:
            phase = math.sin(t * 4.4)
            bob = abs(phase) * 26.0
            sx = 1.0 + 0.05 * (1 - abs(phase))
            sy = 1.0 - 0.05 * (1 - abs(phase))
            draw_item(ui, "apple", 1140, 565, 390 * (0.72 + 0.28 * ka), a=ka,
                      bob=bob, tilt=math.sin(t * 2.5) * 4.0, sx=sx, sy=sy, shadow=True, shadow_y=775)
            pop = pulse(t, c2 + 0.15, 0.55)
            if pop > 0.02:
                glow.circle(1140, 565, 160 + (1 - pop) * 190, stroke=RED, sw=6.0, a=pop * 0.8)

        # c3 -> c4: Interactive "What color?" prompt + countdown
        if c3 < t < c4 + 0.1:
            k3 = sm(t, c3, c3 + 0.4) * (1 - sm(t, c4 - 0.15, c4 + 0.1))
            ui.panel(820, 140, 640, 110, tint=GOLD, a=k3 * 0.90, r=28)
            glow.rrect(820, 140, 640, 110, 28, stroke=GOLD, sw=3.0, a=k3 * 0.75)
            ui.text("What color is this apple?", 1140, 190, 38, WHITE, a=k3, weight=800, align="c")
            ui.text("Shout it out!  3... 2... 1...", 1140, 232, 26, GOLD, a=k3, weight=700, align="c")

        # c4: RED! + A for APPLE! celebration card
        k4 = app(t, c4, 0.5)
        if k4 > 0.01:
            px, py, pw, ph = 790, 800, 720, 148
            ui.panel(px, py, pw, ph, tint=RED, a=k4 * 0.92, r=32)
            glow.rrect(px, py, pw, ph, 32, stroke=RED, sw=4.0, a=k4 * 0.85)
            ui.circle(px + 92, py + 74, 54, fill=RED, a=k4)
            ui.text("A", px + 92, py + 98, 72, WHITE, a=k4, weight=800, align="c")
            ui.text("RED APPLE!", px + 420, py + 74, 56, WHITE, a=k4, weight=800, align="c")
            ui.text("Bright ruby RED  -  Ah, ah, apple!", px + 420, py + 122, 28, GOLD, a=k4, weight=700, align="c")
