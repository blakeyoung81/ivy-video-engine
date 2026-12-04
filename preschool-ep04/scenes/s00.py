"""Episode 4 s00: Sunlit Enchanted Meadow — OpenGL sparks swirl into a living 3D Rainbow Butterfly (B for Butterfly!)."""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.ivy import move
from engine.world import world_bg, draw_item, item_points

MINT = (0.45, 0.95, 0.56)
GOLD = (1.00, 0.86, 0.30)
PINK = (1.00, 0.52, 0.82)
SKY  = (0.38, 0.88, 1.00)


class S(Scene):
    chrome = False
    energy = 0.70
    lead = 1.0
    tail = 0.8
    trail = 0.58

    def setup(self, sw):
        # Gentle floating golden meadow fireflies/pollen at start
        c_pts = SW.cloud(SW.NS, 41, 40)
        c_col = np.zeros((SW.NS, 3), "f4")
        c_col[::2] = (1.6, 1.35, 0.45)
        c_col[1::2] = (0.55, 1.55, 0.95)
        sw.key(self.at(0.0), 0.01, stars=c_pts, scol=c_col, ssize=3.2,
               dust=SW.cloud(SW.ND, 42), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=16)

        # c1 -> c2: sparks swirl tightly into the exact 3D Butterfly silhouette & rainbow colors!
        b_pts, b_cols = item_points("butterfly", 1180, 470, 440, SW.NS, seed=11)
        sw.key(self.at("c1", 0.2), 2.4, stars=b_pts, scol=b_cols, ssize=4.8,
               wob=2.2, stag=0.55, curve=0.55)
        # Flash peak right at c2 as the 3D Butterfly materializes
        sw.key(self.at("c2", -0.15), 0.35, ssize=7.5, scol=np.clip(b_cols * 1.45, 0, 3.2), wob=1.0)
        # Burst outward into shimmering fairy-dust orbit around the living 3D butterfly
        ring_pts = SW.ring(1180, 470, 290, SW.NS, thick=95, seed=12)
        sw.key(self.at("c2", 0.35), 1.6, stars=ring_pts, scol=b_cols * 0.62, ssize=2.6, wob=14.0, stag=0.35)

    def ivy(self, t):
        c1, c2, c3 = self.c("c1"), self.c("c2"), self.c("c3")
        return move(t, [
            (0.0,      420, 985, 420, "ivy_explain", True),
            (c1 - 0.1, 470, 985, 430, "ivy_point",   True),
            (c2,       410, 985, 440, "ivy_peace",   True),
            (c3,       490, 985, 435, "ivy_thumb",   True),
        ], dur=0.75, hop_h=58.0, a=sm(t, 0.1, 0.6))

    def draw(self, t, ui, glow):
        c1, c2, c3 = self.c("c1"), self.c("c2"), self.c("c3")
        world_bg(ui, "meadow", t, zoom=1.06, pan_x=26.0, pan_y=10.0, dim=0.06)

        # Top playful glass title pill
        k0 = app(t, 0.4, 0.5)
        if k0 > 0.01:
            ui.panel(610, 48, 700, 74, tint=MINT, a=k0 * 0.88, r=37)
            glow.rrect(610, 48, 700, 74, 37, stroke=MINT, sw=2.5, a=k0 * 0.55)
            ui.text("IVY SPROUTS  -  LIVING 3D WORLD", 960, 96, 32, WHITE, a=k0, weight=800, align="c")

        # Countdown bubble during c1 -> c2 spark swirl
        if c1 + 1.0 < t < c2 + 0.1:
            rem = max(0.0, c2 - t)
            num = "3" if rem > 2.0 else "2" if rem > 1.0 else "1"
            kc = sm(t, c1 + 1.0, c1 + 1.4) * (1 - sm(t, c2 - 0.15, c2 + 0.1))
            ui.circle(1180, 470, 82, fill=(0.05, 0.08, 0.16), a=kc * 0.65)
            glow.circle(1180, 470, 82, stroke=GOLD, sw=4.5, a=kc * 0.85)
            ui.text(num, 1180, 502, 86, GOLD, a=kc, weight=800, align="c")

        # Living 3D Butterfly materializes at c2 and flutters gently through the flowers!
        kb = sm(t, c2 - 0.08, c2 + 0.45)
        if kb > 0.01:
            flap = 0.86 + 0.16 * math.sin(t * 9.5)
            bx = 1180 + math.sin((t - c2) * 1.4) * 55
            by = 470 + math.sin((t - c2) * 2.6) * 26
            tilt = math.sin((t - c2) * 2.2) * 8.0
            draw_item(ui, "butterfly", bx, by, 440 * (0.75 + 0.25 * kb), a=kb,
                      bob=0, tilt=tilt, sx=flap, sy=1.0, shadow=True, shadow_y=845)
            # Soft sparkle pop ring right on reveal
            pop = pulse(t, c2 + 0.15, 0.55)
            if pop > 0.02:
                glow.circle(1180, 470, 180 + (1 - pop) * 180, stroke=PINK, sw=6.0, a=pop * 0.75)

        # c3: B for BUTTERFLY badge
        k3 = app(t, c3, 0.5)
        if k3 > 0.01:
            px, py, pw, ph = 840, 785, 680, 155
            ui.panel(px, py, pw, ph, tint=PINK, a=k3 * 0.90, r=32)
            glow.rrect(px, py, pw, ph, 32, stroke=GOLD, sw=3.5, a=k3 * 0.75)
            ui.circle(px + 95, py + 78, 56, fill=GOLD, a=k3)
            ui.text("B", px + 95, py + 102, 74, (0.08, 0.06, 0.14), a=k3, weight=800, align="c")
            ui.text("BUTTERFLY!", px + 405, py + 76, 56, WHITE, a=k3, weight=800, align="c")
            ui.text("Buh, buh, butterfly! Flap, flap!", px + 405, py + 126, 28, SKY, a=k3, weight=700, align="c")
