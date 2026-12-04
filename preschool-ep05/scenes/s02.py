"""Episode 5 s02: Dodge Left & Right around Silly 3D Yellow Ducklings + Grab Glowing Color Orbs!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.world import draw_item
from engine.corridor import project, draw_corridor_orbs, draw_runner, draw_action_banner, _draw_glossy_orb

GOLD = (1.00, 0.84, 0.22)
SKY  = (0.28, 0.86, 1.00)
PINK = (1.00, 0.42, 0.78)
MINT = (0.42, 0.96, 0.58)


class S(Scene):
    chrome = True
    ivy_show = 0
    energy = 1.08
    lead = 0.2
    tail = 0.4
    trail = 0.60

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([GOLD, SKY, PINK, MINT]):
            cols[i::4] = np.array(c) * 1.15
        sw.key(self.at(0.0), 0.6, stars=SW.ring(960, 540, 720, SW.NS, thick=150, seed=301),
               scol=cols * 0.78, ssize=2.6, dust=SW.cloud(SW.ND, 302), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=16)
        # Spark burst when grabbing the 3 glowing color orbs at c5 -> c6
        sw.key(self.at("c5", 0.5), 1.4, stars=SW.ring(960, 480, 520, SW.NS, thick=160, seed=303),
               scol=cols * 1.15, ssize=3.4, wob=20)
        sw.key(self.at("c6", 0.0), 1.0, stars=SW.ring(960, 540, 740, SW.NS, thick=150, seed=304),
               scol=cols * 0.85, ssize=2.8, wob=16)

    def draw(self, t, ui, glow):
        tg = self.t0 + t
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # Exact word-synced Runner X weaving: LEFT (L+5.52), RIGHT (L+6.72), LEFT (L+8.48), YELLOW (13.84), BLUE (14.88), PINK (16.00)
        L = self.lead
        tL1, tR1, tL2 = L + 5.45, L + 6.65, L + 8.40
        tY, tB, tP = L + 13.84, L + 14.88, L + 16.00

        def runner_x(tt):
            x = 960.0
            x += (-310.0) * sm(tt, tL1 - 0.25, tL1 + 0.15)
            x += ( 620.0) * sm(tt, tR1 - 0.25, tR1 + 0.15)
            x += (-620.0) * sm(tt, tL2 - 0.25, tL2 + 0.15)
            x += ( 310.0) * sm(tt, c4 - 0.25, c4 + 0.25)
            x += (-240.0) * sm(tt, tY - 0.30, tY + 0.05)
            x += ( 480.0) * sm(tt, tB - 0.30, tB + 0.05)
            x += (-240.0) * sm(tt, tP - 0.30, tP + 0.05)
            return x

        rx = runner_x(t)
        vx = (runner_x(t + 0.04) - rx) / 0.04
        lean = max(-16.0, min(16.0, vx * 0.015))

        # Far corridor orbs
        draw_corridor_orbs(ui, glow, tg, speed=1.08, accent=SKY, z_min=3.2, z_max=15.0)

        # 3 Silly 3D Ducklings + 3 Collectible Glowing Color Orbs synced to exact spoken words!
        duck_events = [
            (tL1 + 0.30, +0.55),  # duck on right -> Sprout dodges LEFT!
            (tR1 + 0.30, -0.55),  # duck on left  -> Sprout dodges RIGHT!
            (tL2 + 0.30, +0.55),  # duck on right -> Sprout dodges LEFT!
        ]
        orb_events = [
            (tY + 0.15, -0.52, GOLD, "YELLOW!"),
            (tB + 0.15, +0.52, SKY,  "BLUE!"),
            (tP + 0.15,  0.00, PINK, "PINK!"),
        ]

        def draw_encounters(in_front):
            for di, (dt_pass, lane_x) in enumerate(duck_events):
                z = 3.2 - (t - dt_pass) * 5.2
                if not (0.75 < z < 14.5):
                    continue
                if (z < 3.2) != in_front:
                    continue
                sx, sy, sc = project(lane_x, -0.66, z)
                dh = 0.68 * sc
                a = min(1.0, (14.5 - z) / 2.5) * min(1.0, (z - 0.75) / 0.45)
                waddle = math.sin(t * 10.0 + di) * 8.0
                draw_item(ui, "duck", sx, sy, dh, a=a, bob=abs(math.sin(t * 10.0)) * 12,
                          tilt=waddle, flip=(lane_x > 0), shadow=True, shadow_y=sy + dh * 0.44)

            for oi, (ot_grab, lane_x, ocol, _) in enumerate(orb_events):
                z = 3.2 - (t - ot_grab) * 5.5
                if t > ot_grab + 0.05:
                    # Sparkle POP ring right where Little Sprout grabbed it!
                    if in_front:
                        pop = pulse(t, ot_grab + 0.18, 0.45)
                        if pop > 0.02:
                            px_, py_, _ = project(lane_x, -0.15, 3.2)
                            glow.circle(px_, py_, 90 + (1 - pop) * 180, stroke=ocol, sw=8.0, a=pop * 0.95)
                    continue
                if not (0.75 < z < 14.5):
                    continue
                if (z < 3.2) != in_front:
                    continue
                sx, sy, sc = project(lane_x, -0.15, z)
                a = min(1.0, (14.5 - z) / 2.5)
                _draw_glossy_orb(ui, glow, sx, sy, 0.28 * sc, ocol, a)
                glow.circle(sx, sy, 0.36 * sc, stroke=ocol, sw=4.0, a=a * 0.7)

        draw_encounters(in_front=False)

        # Weaving, running Little Sprout!
        draw_runner(ui, glow, tg, x=rx, y_floor=955.0, h=440.0, lean=lean, speed=1.08)

        draw_encounters(in_front=True)

        # Near corridor orbs
        draw_corridor_orbs(ui, glow, tg, speed=1.08, accent=SKY, z_min=0.75, z_max=3.2)

        # Action banners
        k0 = app(t, 0.1, 0.3) * (1 - sm(t, c1 - 0.1, c1 + 0.1))
        draw_action_banner(ui, glow, "SILLY DUCKLINGS!", GOLD, k0, y=126, size=58, sub="Quack, quack! Get ready to DODGE!")

        k1 = app(t, c1 - 0.1, 0.2) * (1 - sm(t, c2 - 0.1, c2 + 0.1))
        draw_action_banner(ui, glow, "<<  DODGE LEFT!", SKY, k1, y=126, size=66)

        k2 = app(t, c2 - 0.1, 0.2) * (1 - sm(t, c3 - 0.1, c3 + 0.1))
        draw_action_banner(ui, glow, "DODGE RIGHT!  >>", PINK, k2, y=126, size=66)

        k3 = app(t, c3 - 0.1, 0.2) * (1 - sm(t, c4 - 0.1, c4 + 0.1))
        draw_action_banner(ui, glow, "<<  DODGE LEFT!", MINT, k3, y=126, size=66)

        k4 = app(t, c4, 0.3) * (1 - sm(t, c5 - 0.1, c5 + 0.1))
        draw_action_banner(ui, glow, "GRAB THE COLOR ORBS!", GOLD, k4, y=126, size=56, sub="Reach out as they fly by!")

        k5 = app(t, c5, 0.25) * (1 - sm(t, c6 - 0.1, c6 + 0.1))
        if k5 > 0.01:
            if t < c5 + 1.15:
                draw_action_banner(ui, glow, "GRAB YELLOW!", GOLD, k5, y=126, size=64)
            elif t < c5 + 2.30:
                draw_action_banner(ui, glow, "GRAB BLUE!", SKY, k5, y=126, size=64)
            else:
                draw_action_banner(ui, glow, "GRAB PINK!", PINK, k5, y=126, size=64)

        k6 = app(t, c6, 0.3)
        draw_action_banner(ui, glow, "BOOM! BOOM! BOOM!", MINT, k6, y=126, size=60, sub="Magic sparks everywhere!")
