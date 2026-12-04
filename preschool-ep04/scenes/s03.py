"""Episode 4 s03: Starry Firefly Valley at Twilight — Sparks materialize a 3D Toy Rocket Ship,
count down EXACTLY word-synced 5-4-3-2-1 BLAST OFF with vibrant BLUE & RAINBOW trails into twilight fireworks!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.ivy import move
from engine.world import world_bg, draw_item, item_points

VIOLET = (0.78, 0.56, 1.00)
GOLD   = (1.00, 0.86, 0.30)
SKY    = (0.28, 0.86, 1.00)
EBLUE  = (0.18, 0.56, 1.00)
PINK   = (1.00, 0.42, 0.78)
MINT   = (0.36, 0.96, 0.62)


class S(Scene):
    chrome = True
    energy = 0.85
    lead = 0.5
    tail = 1.6
    trail = 0.68

    def setup(self, sw):
        L = self.lead
        t_blast = L + 21.96  # Exact ElevenLabs timestamp for "BLAST OFF!"

        # Twilight fireflies drifting gently
        f_pts = SW.cloud(SW.NS, 51, 50)
        f_col = np.zeros((SW.NS, 3), "f4")
        f_col[::2] = (1.6, 1.35, 0.45)
        f_col[1::2] = (0.35, 1.15, 1.95)
        sw.key(self.at(0.0), 0.6, stars=f_pts, scol=f_col * 0.75, ssize=3.0,
               dust=SW.cloud(SW.ND, 52), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=14)

        # c1 -> c2: sparks swirl into the 3D Toy Rocket Ship, then open into a blue/rainbow halo!
        r_pts, r_cols = item_points("rocket", 1120, 565, 420, SW.NS, seed=53)
        sw.key(self.at("c1", 0.2), 2.2, stars=r_pts, scol=r_cols, ssize=3.8, wob=2.0, stag=0.5, curve=0.55)
        sw.key(self.at("c2", -0.1), 0.25, ssize=5.2, scol=np.clip(r_cols * 1.25, 0, 1.9), wob=1.0)
        sw.key(self.at("c2", 0.25), 0.85, stars=SW.ring(1120, 565, 350, SW.NS, thick=85, seed=57),
               scol=r_cols * 0.55, ssize=2.3, wob=12.0)

        # EXACT BLAST OFF (t_blast): blue + rainbow spark column streaming up & down the rocket path!
        rng = np.random.default_rng(77)
        col_x = 1120.0 + rng.normal(0, 68.0, SW.NS)
        col_y = rng.uniform(40.0, 980.0, SW.NS)
        jet_pts = np.stack([col_x, col_y], axis=1).astype("f4")
        jet_cols = np.zeros((SW.NS, 3), "f4")
        rb_pal = [EBLUE, SKY, SKY, MINT, GOLD, PINK, VIOLET]
        for i, col in enumerate(rb_pal):
            jet_cols[i::len(rb_pal)] = np.array(col) * 1.45
        sw.key(self.at(t_blast - 0.05), 0.9, stars=jet_pts, scol=jet_cols, ssize=3.6, wob=12.0, stag=0.3, curve=0.3)

        # c4: rainbow & electric-blue fireworks framed cleanly around the outer perimeter!
        fw_cols = np.zeros((SW.NS, 3), "f4")
        pal = [EBLUE, SKY, GOLD, PINK, MINT, VIOLET]
        for i, col in enumerate(pal):
            fw_cols[i::len(pal)] = np.array(col) * 1.28
        sw.key(self.at("c4", 0.2), 1.4, stars=SW.ring(960, 460, 690, SW.NS, thick=110, seed=55), scol=fw_cols,
               ssize=2.8, wob=16.0, stag=0.35, curve=0.45)

        # Final 2s: gentle firefly drift matching s00's opening cloud!
        sw.key(self.at(self.dur - 2.2), 1.8, stars=SW.cloud(SW.NS, 41, 40),
               scol=f_col * 0.8, ssize=3.0, wob=16.0)

    def ivy(self, t):
        L = self.lead
        c2, c4, c5 = self.c("c2"), self.c("c4"), self.c("c5")
        t_blast = L + 21.96
        end_fade = 1.0 - sm(t, self.dur - 1.5, self.dur - 0.3)
        return move(t, [
            (0.0,     420, 990, 410, "ivy_explain", True),
            (c2,      470, 990, 425, "ivy_point",   True),
            (t_blast, 960, 995, 440, "ivy_peace",   False),
            (c4 + 0.5, 960, 995, 450, "ivy_thumb",  False),
            (c5,      960, 995, 440, "ivy_peace",   False),
        ], dur=0.75, hop_h=68.0, a=end_fade)

    def draw(self, t, ui, glow):
        L = self.lead
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        # Exact word-level timestamps from vo/s03.json (+ lead offset)
        t5, t4, t3, t2, t1 = L + 17.68, L + 18.76, L + 19.60, L + 20.48, L + 21.24
        t_blast = L + 21.96
        t_blast_end = L + 23.60

        world_bg(ui, "twilight", t, zoom=1.06, pan_x=22.0, pan_y=10.0, dim=0.05)

        # Living 3D Rocket Ship materializes at c2, rumbles during 5-4-3-2-1, blasts UP on exact "BLAST OFF!"
        kr = sm(t, c2 - 0.08, c2 + 0.42)
        blast = sm(t, t_blast, t_blast + 1.65)
        if kr > 0.01 and blast < 0.995:
            rumble_k = sm(t, t5, t_blast) * (1 - blast)
            shake = math.sin(t * 52.0) * (4.0 + 7.0 * rumble_k) * rumble_k
            rx = 1120.0 + shake
            ry = 565.0 - (blast ** 2.0) * 960.0

            # GORGEOUS BLUE & RAINBOW EXHAUST TRAIL streaming behind the rocket!
            if t > t5:
                tk = sm(t, t5, t3) * (1.0 - sm(t, t_blast + 1.25, t_blast + 1.65))
                trail_len = 130.0 + 780.0 * (blast ** 0.75)
                rb_ribbons = [
                    (-44, PINK,   12.0),
                    (-26, GOLD,   13.0),
                    (-10, MINT,   14.0),
                    (  0, EBLUE,  22.0),
                    ( 12, SKY,    18.0),
                    ( 28, VIOLET, 13.0),
                    ( 44, SKY,    11.0),
                ]
                base_y = ry + 185.0
                for off_x, rcol, sw_ in rb_ribbons:
                    segs = 14
                    for s in range(segs):
                        u0, u1 = s / segs, (s + 1) / segs
                        y0_ = base_y + u0 * trail_len
                        y1_ = base_y + u1 * trail_len
                        wob0 = math.sin(t * 18.0 - u0 * 7.5 + off_x * 0.1) * (8.0 + 26.0 * u0)
                        wob1 = math.sin(t * 18.0 - u1 * 7.5 + off_x * 0.1) * (8.0 + 26.0 * u1)
                        x0_ = rx + off_x * (1.0 + 0.65 * u0) + wob0
                        x1_ = rx + off_x * (1.0 + 0.65 * u1) + wob1
                        seg_a = tk * (1.0 - u0) ** 1.05 * 0.95
                        if seg_a > 0.02:
                            ui.line(x0_, y0_, x1_, y1_, rcol, a=seg_a * 0.85, sw=sw_ * 1.15 * (1.0 - 0.3 * u0))
                            glow.line(x0_, y0_, x1_, y1_, rcol, a=seg_a, sw=sw_ * (1.0 - 0.3 * u0))
                # Electric-blue + bright white-gold thruster core right under the nozzle
                glow.circle(rx, base_y + 18, 48 + 24 * blast, fill=EBLUE, a=tk * 0.92)
                glow.circle(rx, base_y + 8, 28 + 14 * blast, fill=SKY, a=tk * 0.95)
                glow.circle(rx, base_y + 4, 16 + 8 * blast, fill=WHITE, a=tk * 0.95)

            draw_item(ui, "rocket", rx, ry, 420 * (0.72 + 0.28 * kr),
                      a=kr * (1 - sm(t, t_blast + 1.15, t_blast + 1.65)),
                      bob=math.sin(t * 3.5) * 10 * (1 - blast), shadow=(blast < 0.2), shadow_y=795)

        # EXACT WORD-SYNCED Countdown Badge: 5... 4... 3... 2... 1... BLAST OFF!
        if t5 - 0.15 < t < t_blast_end + 0.35:
            if t < t4:
                label, tn, col_c = "5", t5, SKY
            elif t < t3:
                label, tn, col_c = "4", t4, MINT
            elif t < t2:
                label, tn, col_c = "3", t3, GOLD
            elif t < t1:
                label, tn, col_c = "2", t2, PINK
            elif t < t_blast:
                label, tn, col_c = "1", t1, VIOLET
            else:
                label, tn, col_c = "BLAST OFF!", t_blast, GOLD
            kc = sm(t, t5 - 0.15, t5 + 0.12) * (1 - sm(t, t_blast_end, t_blast_end + 0.35))
            pop_k = 1.0 + 0.22 * math.exp(-max(0.0, t - tn) * 8.0)
            if label == "BLAST OFF!":
                ui.panel(610, 118, 700, 120, tint=EBLUE, a=kc * 0.88, r=36)
                glow.rrect(610, 118, 700, 120, 36, stroke=SKY, sw=5.0, a=kc * 0.95)
                ui.text(label, 960, 204, int(86 * min(1.12, pop_k)), GOLD, a=kc, weight=800, align="c")
            else:
                ui.circle(960, 200, 78 * pop_k, fill=(0.06, 0.08, 0.22), a=kc * 0.86)
                glow.circle(960, 200, 78 * pop_k, stroke=col_c, sw=5.5, a=kc * 0.95)
                ui.text(label, 960, 230, 88, col_c, a=kc, weight=800, align="c")

        # Sweeping blue & rainbow comet trails across the twilight sky during celebration (c4+)!
        k4 = app(t, c4, 0.6) * (1 - sm(t, self.dur - 1.6, self.dur - 0.4))
        if k4 > 0.01:
            comet_cols = [EBLUE, SKY, PINK, GOLD, MINT]
            for ci in range(3):
                phase = ((t - c4) * 0.45 + ci * 0.33) % 1.0
                cx0 = 180 + phase * 1560
                cy0 = 120 + math.sin(phase * math.pi) * (-55) + ci * 38
                for ri, rcol in enumerate(comet_cols):
                    for s in range(8):
                        u = s / 8.0
                        x_a = cx0 - u * 220
                        y_a = cy0 + u * 55 + (ri - 2) * 5.0
                        x_b = cx0 - (u + 0.13) * 220
                        y_b = cy0 + (u + 0.13) * 55 + (ri - 2) * 5.0
                        glow.line(x_a, y_a, x_b, y_b, rcol, a=k4 * (1 - u) * 0.42, sw=4.2)

            items = [
                ("butterfly", "B - Butterfly", PINK),
                ("duck",      "1-2-3 Ducks",   GOLD),
                ("apple",     "Red Apple",     (1.0, 0.35, 0.38)),
                ("rocket",    "Blue Rocket",   SKY),
            ]
            for i, (nm, lab, col) in enumerate(items):
                ki = app(t, c4 + i * 0.35, 0.45) * (1 - sm(t, self.dur - 1.6, self.dur - 0.4))
                if ki <= 0.01:
                    continue
                x = 345 + i * 410
                y = 265 + math.sin(t * 3.0 + i * 1.4) * 10
                ui.panel(x - 165, y - 130, 330, 275, tint=col, a=ki * 0.82, r=32)
                glow.rrect(x - 165, y - 130, 330, 275, 32, stroke=col, sw=3.2, a=ki * 0.75)
                draw_item(ui, nm, x, y - 18, 165, a=ki, bob=math.sin(t * 4.0 + i) * 6, shadow=False)
                ui.text(lab, x, y + 112, 30, WHITE, a=ki, weight=800, align="c")

        # c5: Finale banner
        k5 = app(t, c5, 0.5) * (1 - sm(t, self.dur - 1.6, self.dur - 0.4))
        if k5 > 0.01:
            ui.panel(460, 455, 1000, 128, tint=GOLD, a=k5 * 0.90, r=36)
            glow.rrect(460, 455, 1000, 128, 36, stroke=GOLD, sw=4.0, a=k5 * 0.85)
            ui.text("IVY SPROUTS  -  MAGIC EXPLORER!", 960, 515, 48, GOLD, a=k5, weight=800, align="c")
            ui.text("See you on our next 3D adventure! Bye-bye!", 960, 560, 30, WHITE, a=k5, weight=700, align="c")
