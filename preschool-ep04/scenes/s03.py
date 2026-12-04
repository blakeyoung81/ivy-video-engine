"""Episode 4 s03: Starry Firefly Valley at Twilight — Sparks materialize a 3D Toy Rocket Ship,
count down 5-4-3-2-1 BLAST OFF into rainbow fireworks, and celebrate all 4 living 3D discoveries!"""
import math
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, pulse, WHITE
from engine import swarm as SW
from engine.ivy import move
from engine.world import world_bg, draw_item, item_points

VIOLET = (0.78, 0.56, 1.00)
GOLD   = (1.00, 0.86, 0.30)
SKY    = (0.38, 0.88, 1.00)
PINK   = (1.00, 0.48, 0.78)
MINT   = (0.45, 0.95, 0.56)


class S(Scene):
    chrome = True
    energy = 0.85
    lead = 0.5
    tail = 1.6
    trail = 0.62

    def setup(self, sw):
        # Twilight fireflies drifting gently
        f_pts = SW.cloud(SW.NS, 51, 50)
        f_col = np.zeros((SW.NS, 3), "f4")
        f_col[::2] = (1.8, 1.5, 0.45)
        f_col[1::2] = (0.55, 1.35, 2.0)
        sw.key(self.at(0.0), 0.6, stars=f_pts, scol=f_col * 0.75, ssize=3.0,
               dust=SW.cloud(SW.ND, 52), dcol=(0.0, 0.0, 0.0), dsize=0.0, wob=14)

        # c1 -> c2: sparks swirl into the 3D Toy Rocket Ship, then open into a halo so Rocket is razor-sharp!
        r_pts, r_cols = item_points("rocket", 1120, 565, 420, SW.NS, seed=53)
        sw.key(self.at("c1", 0.2), 2.2, stars=r_pts, scol=r_cols, ssize=3.8, wob=2.0, stag=0.5, curve=0.55)
        sw.key(self.at("c2", -0.1), 0.25, ssize=5.2, scol=np.clip(r_cols * 1.25, 0, 1.9), wob=1.0)
        sw.key(self.at("c2", 0.25), 0.85, stars=SW.ring(1120, 565, 350, SW.NS, thick=85, seed=57),
               scol=r_cols * 0.55, ssize=2.3, wob=12.0)

        # c4: rainbow fireworks framed cleanly around the outer perimeter (leaving finale cards crystal-clear!)
        fw_cols = np.zeros((SW.NS, 3), "f4")
        pal = [GOLD, PINK, SKY, MINT, VIOLET]
        for i, col in enumerate(pal):
            fw_cols[i::len(pal)] = np.array(col) * 1.25
        sw.key(self.at("c4", -0.3), 1.4, stars=SW.ring(960, 460, 690, SW.NS, thick=110, seed=55), scol=fw_cols,
               ssize=2.8, wob=16.0, stag=0.35, curve=0.45)

        # Final 2s: gentle firefly drift matching s00's opening cloud!
        sw.key(self.at(self.dur - 2.2), 1.8, stars=SW.cloud(SW.NS, 41, 40),
               scol=f_col * 0.8, ssize=3.0, wob=16.0)

    def ivy(self, t):
        c2, c3, c4, c5 = self.c("c2"), self.c("c3"), self.c("c4"), self.c("c5")
        end_fade = 1.0 - sm(t, self.dur - 1.5, self.dur - 0.3)
        return move(t, [
            (0.0,      420, 990, 410, "ivy_explain", True),
            (c2,       470, 990, 425, "ivy_point",   True),
            (c3 + 4.0, 960, 995, 440, "ivy_peace",   False),
            (c4,       960, 995, 450, "ivy_thumb",   False),
            (c5,       960, 995, 440, "ivy_peace",   False),
        ], dur=0.80, hop_h=68.0, a=end_fade)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        world_bg(ui, "twilight", t, zoom=1.06, pan_x=22.0, pan_y=10.0, dim=0.05)

        # Living 3D Rocket Ship materializes at c2, shakes during countdown c3, blasts UP at c3+4.2!
        kr = sm(t, c2 - 0.08, c2 + 0.42)
        blast_t = c3 + 4.3
        blast = sm(t, blast_t, blast_t + 1.8)
        if kr > 0.01 and blast < 0.99:
            shake = math.sin(t * 48.0) * 7.0 * sm(t, c3 + 1.0, blast_t) * (1 - blast)
            rx = 1120 + shake
            ry = 565 - (blast ** 2.2) * 920.0
            # Glowing rocket flame jet during countdown & blastoff!
            if t > c3 + 1.5:
                fk = sm(t, c3 + 1.5, c3 + 2.2)
                fl_h = 95 + 85 * blast + 25 * math.sin(t * 36.0)
                glow.circle(rx, ry + 195 + fl_h * 0.3, 52 + 28 * blast, fill=(1.0, 0.55, 0.15), a=fk * 0.9)
                glow.circle(rx, ry + 185, 34 + 14 * blast, fill=(1.0, 0.95, 0.55), a=fk * 0.95)
            draw_item(ui, "rocket", rx, ry, 420 * (0.72 + 0.28 * kr), a=kr * (1 - sm(t, blast_t + 1.2, blast_t + 1.8)),
                      bob=math.sin(t * 3.5) * 10 * (1 - blast), shadow=(blast < 0.3), shadow_y=795)

        # Countdown badge during c3 -> blastoff
        if c3 + 0.4 < t < blast_t + 0.6:
            dt_ = t - (c3 + 0.8)
            label = "5" if dt_ < 0.7 else "4" if dt_ < 1.4 else "3" if dt_ < 2.1 else "2" if dt_ < 2.8 else "1" if dt_ < 3.5 else "BLAST OFF!"
            kc = sm(t, c3 + 0.4, c3 + 0.8) * (1 - sm(t, blast_t + 0.3, blast_t + 0.65))
            if label == "BLAST OFF!":
                ui.text(label, 960, 220, 96, GOLD, a=kc, weight=800, align="c")
            else:
                ui.circle(960, 200, 74, fill=(0.08, 0.06, 0.20), a=kc * 0.82)
                glow.circle(960, 200, 74, stroke=GOLD, sw=4.5, a=kc * 0.9)
                ui.text(label, 960, 228, 84, GOLD, a=kc, weight=800, align="c")

        # c4: Celebration! All 4 living 3D discoveries in glowing medallions across the top sky!
        k4 = app(t, c4, 0.6) * (1 - sm(t, self.dur - 1.6, self.dur - 0.4))
        if k4 > 0.01:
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
