"""Episode 5 s00: Warm-Up Run! Continuous 3D GPU corridor flying past Little Sprout at 128 BPM!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.corridor import draw_corridor_orbs, draw_runner, draw_action_banner

SKY  = (0.30, 0.86, 1.00)
GOLD = (1.00, 0.82, 0.22)
PINK = (1.00, 0.42, 0.78)
MINT = (0.42, 0.96, 0.58)


class S(Scene):
    chrome = True
    ivy_show = 0
    energy = 1.0
    lead = 0.6
    tail = 0.4
    trail = 0.55

    def setup(self, sw):
        # Continuous streaming tunnel speed-sparks flying outward from vanishing point
        rng = np.random.default_rng(101)
        ang = rng.uniform(0, 2 * math.pi, SW.NS)
        rad = rng.uniform(160, 860, SW.NS)
        pts = np.stack([960 + np.cos(ang) * rad, 540 + np.sin(ang) * rad * 0.62], axis=1).astype("f4")
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([GOLD, SKY, PINK, MINT]):
            cols[i::4] = np.array(c) * 1.15
        sw.key(self.at(0.0), 0.1, stars=pts, scol=cols * 0.75, ssize=2.6,
               dust=SW.cloud(SW.ND, 102), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=16)
        sw.key(self.at("c2", 0.0), 2.0, stars=SW.ring(960, 540, 740, SW.NS, thick=150, seed=103),
               scol=cols * 0.85, ssize=2.8, wob=18)

    def draw(self, t, ui, glow):
        tg = self.t0 + t
        c1, c2, c3 = self.c("c1"), self.c("c2"), self.c("c3")

        # Far 3D corridor orbs rushing behind Little Sprout
        draw_corridor_orbs(ui, glow, tg, speed=1.0, accent=PINK, z_min=3.2, z_max=15.0)

        # Little Sprout running non-stop right down the center of the 3D corridor!
        draw_runner(ui, glow, tg, x=960.0, y_floor=955.0, h=440.0, speed=1.0)

        # Near 3D corridor orbs flying past IN FRONT OF Little Sprout!
        draw_corridor_orbs(ui, glow, tg, speed=1.0, accent=PINK, z_min=0.75, z_max=3.2)

        # Action banners synced to VO
        k0 = app(t, 0.2, 0.4) * (1 - sm(t, c1 - 0.15, c1 + 0.15))
        draw_action_banner(ui, glow, "RUN IN PLACE!", MINT, k0, y=126, size=62, sub="Let's GO with Little Sprout!")

        k1 = app(t, c1, 0.4) * (1 - sm(t, c2 - 0.15, c2 + 0.15))
        draw_action_banner(ui, glow, "DON'T-STOP-MOVING!", SKY, k1, y=126, size=56, sub="Pump your arms! Lift your knees!")

        k2 = app(t, c2, 0.4) * (1 - sm(t, c3 - 0.15, c3 + 0.15))
        draw_action_banner(ui, glow, "KEEP RUNNING FAST!", GOLD, k2, y=126, size=58, sub="Ivy Sprouts 3D Energy Tunnel")

        k3 = app(t, c3, 0.4)
        draw_action_banner(ui, glow, "WATCH OUT AHEAD!", PINK, k3, y=126, size=58, sub="Here come our first surprises!")
