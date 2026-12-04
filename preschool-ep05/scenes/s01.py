"""Episode 5 s01: Jump the 3 Rolling 3D Red Apples & Duck under Swooping 3D Rainbow Butterflies!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.world import draw_item
from engine.corridor import project, draw_corridor_orbs, draw_runner, draw_action_banner

RED  = (1.00, 0.30, 0.36)
GOLD = (1.00, 0.82, 0.22)
PINK = (1.00, 0.42, 0.78)
SKY  = (0.30, 0.86, 1.00)
MINT = (0.42, 0.96, 0.58)


class S(Scene):
    chrome = True
    ivy_show = 0
    energy = 1.05
    lead = 0.2
    tail = 0.4
    trail = 0.58

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([GOLD, RED, PINK, SKY]):
            cols[i::4] = np.array(c) * 1.1
        sw.key(self.at(0.0), 0.6, stars=SW.ring(960, 540, 720, SW.NS, thick=150, seed=201),
               scol=cols * 0.78, ssize=2.6, dust=SW.cloud(SW.ND, 202), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=16)
        sw.key(self.at("c4", 0.0), 1.0, stars=SW.ring(960, 420, 680, SW.NS, thick=140, seed=203),
               scol=np.tile(np.array(PINK) * 1.05, (SW.NS, 1)), ssize=2.8, wob=18)

    def draw(self, t, ui, glow):
        tg = self.t0 + t
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # Exact word-synced Jump arcs: "JUMP!" at L+5.96, L+7.40, L+8.84!
        L = self.lead
        j_times = [L + 5.88, L + 7.32, L + 8.76]
        jump_h = 0.0
        for jt in j_times:
            u = (t - jt) / 0.72
            if 0.0 < u < 1.0:
                jump_h = max(jump_h, math.sin(u * math.pi) * 235.0)

        # Duck low synced to c5 ("DUCK! Duck down low!") -> c6 ("Pop back up!")
        duck_k = sm(t, c5 - 0.1, c5 + 0.35) * (1.0 - sm(t, c6 - 0.2, c6 + 0.25))

        # Far corridor orbs
        draw_corridor_orbs(ui, glow, tg, speed=1.05, accent=GOLD, z_min=3.2, z_max=15.0)

        # Helper to draw 3 rolling 3D Red Apples & 2 swooping 3D Butterflies split by depth (behind vs in front of runner)
        def draw_obstacles(in_front):
            # 3 Giant Rolling 3D Red Apples rushing straight down the floor toward Little Sprout!
            for idx, jt in enumerate(j_times):
                # Passes runner (z=3.2) right at peak of jump (jt + 0.36)!
                z = 3.2 - (t - (jt + 0.36)) * 5.8
                if not (0.75 < z < 14.5):
                    continue
                if (z < 3.2) != in_front:
                    continue
                sx, sy, sc = project(0.0, -0.72, z)
                ah = 0.56 * sc
                a = min(1.0, (14.5 - z) / 2.5) * min(1.0, (z - 0.75) / 0.45)
                roll_deg = (t * 240.0 + idx * 90.0) % 360.0
                draw_item(ui, "apple", sx, sy, ah, a=a, tilt=roll_deg, shadow=True, shadow_y=sy + ah * 0.44)
                # Number badge on approaching apple
                if z > 2.4:
                    ui.circle(sx, sy - ah * 0.62, max(16, 0.14 * sc), fill=GOLD, a=a)
                    ui.text(str(idx + 1), sx, sy - ah * 0.62 + max(8, 0.06 * sc),
                            max(18, int(0.17 * sc)), (0.08, 0.06, 0.14), a=a, weight=800, align="c")

            # 2 Swooping 3D Rainbow Butterflies flying overhead during c4..c6!
            bf_times = [c5 + 0.35, c5 + 1.35]
            for bi, bt in enumerate(bf_times):
                z = 3.2 - (t - bt) * 4.8
                if not (0.75 < z < 14.5):
                    continue
                if (z < 3.2) != in_front:
                    continue
                bx3 = (-0.28 if bi == 0 else 0.28) * math.sin(t * 2.5 + bi)
                sx, sy, sc = project(bx3, 0.32, z)
                bh = 0.72 * sc
                a = min(1.0, (14.5 - z) / 2.5) * min(1.0, (z - 0.75) / 0.45)
                flap = 0.82 + 0.20 * math.sin(t * 11.0 + bi)
                # Rainbow flight glow behind butterfly
                glow.circle(sx, sy, bh * 0.45, fill=PINK, a=a * 0.25)
                draw_item(ui, "butterfly", sx, sy, bh, a=a, sx=flap, shadow=False)

        draw_obstacles(in_front=False)

        # Running / Jumping / Ducking Little Sprout!
        draw_runner(ui, glow, tg, x=960.0, y_floor=955.0, h=440.0, jump_h=jump_h, duck_k=duck_k, speed=1.05)

        draw_obstacles(in_front=True)

        # Near corridor orbs flying past camera
        draw_corridor_orbs(ui, glow, tg, speed=1.05, accent=GOLD, z_min=0.75, z_max=3.2)

        # Punchy action banners
        k_ap = app(t, 0.1, 0.35) * (1 - sm(t, c1 - 0.1, c1 + 0.1))
        draw_action_banner(ui, glow, "GIANT RED APPLES!", RED, k_ap, y=126, size=56, sub="Get ready to count and JUMP!")

        for idx, (ci, jt) in enumerate([(c1, j_times[0]), (c2, j_times[1]), (c3, j_times[2])]):
            t_end = (c2 if idx == 0 else c3 if idx == 1 else c4)
            kj = app(t, ci, 0.25) * (1 - sm(t, t_end - 0.15, t_end + 0.1))
            if kj > 0.01:
                lbl = f"{idx + 1}... JUMP!" if t >= jt - 0.1 else f"APPLE #{idx + 1}!"
                draw_action_banner(ui, glow, lbl, GOLD if t >= jt - 0.1 else RED, kj, y=126, size=66)

        k_bf = app(t, c4, 0.35) * (1 - sm(t, c5 - 0.1, c5 + 0.1))
        draw_action_banner(ui, glow, "B - BUTTERFLIES!", PINK, k_bf, y=126, size=58, sub="Look UP! Get ready to DUCK LOW!")

        k_dk = app(t, c5 - 0.1, 0.25) * (1 - sm(t, c6 - 0.1, c6 + 0.15))
        draw_action_banner(ui, glow, "DUCK DOWN LOW!", SKY, k_dk, y=126, size=66, sub="Whoosh! Right over your head!")

        k_up = app(t, c6, 0.3)
        draw_action_banner(ui, glow, "POP UP & KEEP RUNNING!", MINT, k_up, y=126, size=54)
