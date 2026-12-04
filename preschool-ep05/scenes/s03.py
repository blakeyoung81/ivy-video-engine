"""Episode 5 s03: TURBO ROCKET BOOST (Blue & Rainbow Hyper-Speed Trails!) + FREEZE + Victory Dance!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.world import draw_item
from engine.corridor import project, draw_corridor_orbs, draw_runner, draw_action_banner

EBLUE  = (0.18, 0.56, 1.00)
SKY    = (0.28, 0.86, 1.00)
GOLD   = (1.00, 0.84, 0.24)
PINK   = (1.00, 0.42, 0.78)
MINT   = (0.42, 0.96, 0.58)
VIOLET = (0.78, 0.56, 1.00)


class S(Scene):
    chrome = True
    ivy_show = 0
    energy = 1.35
    lead = 0.2
    tail = 1.2
    trail = 0.68

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        pal = [EBLUE, SKY, GOLD, PINK, MINT, VIOLET]
        for i, c in enumerate(pal):
            cols[i::len(pal)] = np.array(c) * 1.25
        sw.key(self.at(0.0), 0.6, stars=SW.ring(960, 540, 720, SW.NS, thick=150, seed=401),
               scol=cols * 0.85, ssize=2.8, dust=SW.cloud(SW.ND, 402), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=18)
        # Hyper-rainbow warp burst at c2 ("TURBO BLAST OFF!")
        sw.key(self.at("c2", -0.2), 1.0, stars=SW.ring(960, 540, 620, SW.NS, thick=220, seed=403),
               scol=cols * 1.25, ssize=3.6, wob=24)
        # Dance party celebration ring at c4
        sw.key(self.at("c4", 0.0), 1.2, stars=SW.ring(960, 520, 740, SW.NS, thick=150, seed=404),
               scol=cols * 1.05, ssize=3.0, wob=16)

    def draw(self, t, ui, glow):
        tg = self.t0 + t
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))

        L = self.lead
        t5, t4, t3, t2, t1 = L + 6.48, L + 7.48, L + 8.16, L + 8.92, L + 9.68
        t_turbo = L + 10.28
        t_freeze = L + 16.16
        t_dance = L + 19.20

        # Speed ramps up during TURBO (t_turbo..t_freeze), freezes at t_freeze..t_dance, bounces at t_dance..end!
        is_freeze = (t_freeze <= t < t_dance - 0.1)
        turbo_k = sm(t, t_turbo - 0.15, t_turbo + 0.25) * (1.0 - sm(t, t_freeze - 0.15, t_freeze + 0.15))
        spd = 0.05 if is_freeze else (1.05 + 0.78 * turbo_k)

        # Far corridor orbs (zooming super fast during TURBO!)
        draw_corridor_orbs(ui, glow, tg, speed=spd, accent=MINT, z_min=3.2, z_max=15.0)

        # Blue & Rainbow HYPER-SPEED Tunnel Lines during TURBO (c2..c3)!
        if turbo_k > 0.02:
            rb = [EBLUE, SKY, MINT, GOLD, PINK, VIOLET]
            for i in range(18):
                ang = (i / 18.0) * 2 * math.pi + math.sin(t * 1.8) * 0.1
                r0 = 180 + ((t * 900 + i * 73) % 520)
                r1 = r0 + 260
                x0, y0 = 960 + math.cos(ang) * r0, 540 + math.sin(ang) * r0 * 0.65
                x1, y1 = 960 + math.cos(ang) * r1, 540 + math.sin(ang) * r1 * 0.65
                glow.line(x0, y0, x1, y1, rb[i % len(rb)], a=turbo_k * 0.72, sw=6.5)

        # Shiny 3D Blue Rocket Ship cruising beside Little Sprout and blasting into hyper-speed at c2!
        kr = sm(t, 0.4, 1.1) * (1.0 - sm(t, c3 - 0.3, c3 + 0.2))
        if kr > 0.01:
            blast = sm(t, c2 - 0.15, c2 + 1.4)
            rx = 1420.0 + math.sin(t * 4.0) * 18.0
            ry = 580.0 - (blast ** 1.8) * 860.0
            # Blue & Rainbow Rocket Exhaust Ribbons!
            rb_r = [(-28, PINK, 9.0), (-14, GOLD, 10.0), (0, EBLUE, 16.0), (12, SKY, 13.0), (26, VIOLET, 9.0)]
            tlen = 130.0 + 520.0 * blast
            for ox, rcol, sw_ in rb_r:
                for s in range(10):
                    u0, u1 = s / 10.0, (s + 1) / 10.0
                    y0_, y1_ = ry + 150 + u0 * tlen, ry + 150 + u1 * tlen
                    w0 = math.sin(t * 20.0 - u0 * 7.0 + ox) * (6 + 18 * u0)
                    w1 = math.sin(t * 20.0 - u1 * 7.0 + ox) * (6 + 18 * u1)
                    ui.line(rx + ox + w0, y0_, rx + ox + w1, y1_, rcol, a=kr * (1 - u0) * 0.85, sw=sw_)
                    glow.line(rx + ox + w0, y0_, rx + ox + w1, y1_, rcol, a=kr * (1 - u0) * 0.90, sw=sw_)
            draw_item(ui, "rocket", rx, ry, 340.0, a=kr, bob=math.sin(t * 5.0) * 12, shadow=False)

        # Victory Dance Jumps at c4+
        dance_jump = abs(math.sin((t - c4) * 7.5)) * 75.0 * sm(t, c4, c4 + 0.3) if t >= c4 else 0.0
        dance_x = 960.0 + math.sin((t - c4) * 3.8) * 140.0 * sm(t, c4, c4 + 0.4) if t >= c4 else 960.0

        # Running / Turbo-Sprinting / FREEZING / Victory-Dancing Little Sprout!
        draw_runner(ui, glow, tg, x=dance_x, y_floor=955.0, h=440.0,
                    jump_h=dance_jump, speed=(1.45 if turbo_k > 0.3 else 1.05), freeze=is_freeze)

        # Near corridor orbs
        draw_corridor_orbs(ui, glow, tg, speed=spd, accent=MINT, z_min=0.75, z_max=3.2)

        # Banners
        k0 = app(t, 0.1, 0.3) * (1 - sm(t, c1 - 0.1, c1 + 0.1))
        draw_action_banner(ui, glow, "TURBO TIME!", SKY, k0, y=126, size=62, sub="Run super-duper FAST!")

        # Exact word-synced Countdown 5-4-3-2-1 -> TURBO BLAST OFF!
        if t5 - 0.12 < t < t_turbo + 0.05:
            if t < t4:
                lbl, tn, col_c = "5", t5, SKY
            elif t < t3:
                lbl, tn, col_c = "4", t4, MINT
            elif t < t2:
                lbl, tn, col_c = "3", t3, GOLD
            elif t < t1:
                lbl, tn, col_c = "2", t2, PINK
            else:
                lbl, tn, col_c = "1", t1, VIOLET
            kc = sm(t, t5 - 0.12, t5 + 0.10) * (1 - sm(t, t_turbo - 0.12, t_turbo + 0.05))
            pop_k = 1.0 + 0.22 * math.exp(-max(0.0, t - tn) * 8.0)
            ui.circle(960, 165, 76 * pop_k, fill=(0.06, 0.08, 0.22), a=kc * 0.88)
            glow.circle(960, 165, 76 * pop_k, stroke=col_c, sw=5.5, a=kc * 0.95)
            ui.text(lbl, 960, 195, 86, col_c, a=kc, weight=800, align="c")

        k2 = app(t, t_turbo - 0.05, 0.20) * (1 - sm(t, t_freeze - 0.15, t_freeze + 0.05))
        draw_action_banner(ui, glow, "TURBO BLAST OFF!", GOLD, k2, y=126, size=64, sub="RAINBOW HYPER-SPEED!")

        k3 = app(t, t_freeze - 0.05, 0.15) * (1 - sm(t, t_dance - 0.15, t_dance + 0.05))
        draw_action_banner(ui, glow, "FREEZE!", SKY, k3, y=126, size=72, sub="Hold your silly statue pose!")

        k4 = app(t, c4, 0.3) * (1 - sm(t, c5 - 0.1, c5 + 0.1))
        draw_action_banner(ui, glow, "DANCE IT OUT!", PINK, k4, y=126, size=64, sub="Jump, wiggle, and celebrate!")

        k5 = app(t, c5, 0.35)
        draw_action_banner(ui, glow, "HIGH FIVE, SUPER RUNNER!", MINT, k5, y=126, size=56, sub="Ivy Sprouts  -  See you next run!")
