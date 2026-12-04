"""Episode 3 s00: Blastoff Welcome! Rainbow star-burst into 3D Little Sprout,
3 giant star-claps, 5 adventure preview badges, and a 3-2-1 rocket blastoff!"""
import math
import numpy as np
import skia
from render import Scene
from engine.ui import W, H, sm, app, back, pulse, clamp, col, WHITE, INK
from engine import swarm as SW
from engine.ivy import portrait_points, move

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.28)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.48, 0.78)
ORANGE = (1.00, 0.58, 0.20)
PURPLE = (0.72, 0.56, 1.00)
RED = (1.00, 0.34, 0.36)
DARK = (0.06, 0.08, 0.14)
RAINBOW = [MINT, SKY, SUN, PINK, ORANGE, PURPLE]


def _star_pts(cx, cy, r_out, r_in, n=5, rot=0.0):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        ang = rot - math.pi / 2 + i * math.pi / n
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _draw_sparkle_star(ui, glow, cx, cy, r, color, a=1.0, rot=0.0, n=5):
    if a <= 0.005 or r <= 1.0:
        return
    pts = _star_pts(cx, cy, r, r * 0.45, n=n, rot=rot)
    glow.poly(pts, color=color, a=a * 0.6, sw=4.0, closed=True, fill=color, fa=a * 0.35)
    ui.poly(pts, color=WHITE, a=a * 0.9, sw=2.5, closed=True, fill=color, fa=a)


def _draw_cute_face(ui, cx, cy, sc, t, seed=0.0, a=1.0):
    """Cute blinking kawaii eyes + rosy cheeks + big smile."""
    if a <= 0.01:
        return
    bp = 3.2 + (seed % 1.1)
    bt = (t + seed) % bp
    blink = math.sin(math.pi * bt / 0.14) if bt < 0.14 else 0.0
    for sgn in (-1, 1):
        ex = cx + sgn * 18 * sc
        ey = cy - 4 * sc
        er = 7.5 * sc
        if blink > 0.65:
            ui.arc(ex, ey + 2 * sc, er, 200, 340, DARK, a=a, sw=3.2 * sc)
        else:
            ui.circle(ex, ey, er, fill=DARK, a=a)
            ui.circle(ex - 2.2 * sc, ey - 2.4 * sc, 2.6 * sc, fill=WHITE, a=a)
        ui.circle(cx + sgn * 28 * sc, cy + 8 * sc, 6.5 * sc, fill=PINK, a=a * 0.55)
    ui.arc(cx, cy + 4 * sc, 13 * sc, 20, 160, DARK, a=a, sw=3.4 * sc)


def _draw_badge_icon(ui, glow, kind, cx, cy, r, t, a=1.0):
    """Draw cute custom Skia cartoon icons for the 5 adventure preview badges."""
    if a <= 0.01:
        return
    if kind == "shapes":
        # Mini orange circle, yellow triangle, blue square
        ui.circle(cx - r * 0.34, cy - r * 0.16, r * 0.28, fill=ORANGE, a=a, stroke=WHITE, sw=2.5)
        tri = [(cx + r * 0.28, cy - r * 0.48), (cx + r * 0.60, cy + r * 0.08), (cx - r * 0.04, cy + r * 0.08)]
        ui.poly(tri, color=WHITE, a=a, sw=2.5, closed=True, fill=SUN, fa=a)
        ui.rrect(cx - r * 0.26, cy + r * 0.08, r * 0.48, r * 0.42, 8, fill=SKY, a=a, stroke=WHITE, sw=2.5)
        _draw_cute_face(ui, cx + r * 0.28, cy - r * 0.10, 0.42, t, seed=1.1, a=a)
    elif kind == "animals":
        # Cute smiling yellow duckling!
        ui.circle(cx, cy + r * 0.04, r * 0.50, fill=SUN, a=a, stroke=WHITE, sw=3.0)
        # Cute tuft on top
        ui.circle(cx - r * 0.08, cy - r * 0.48, r * 0.14, fill=SUN, a=a)
        ui.circle(cx + r * 0.08, cy - r * 0.44, r * 0.11, fill=SUN, a=a)
        # Eyes
        for sgn in (-1, 1):
            ui.circle(cx + sgn * r * 0.20, cy - r * 0.05, r * 0.09, fill=DARK, a=a)
            ui.circle(cx + sgn * r * 0.20 - 2, cy - r * 0.05 - 2, r * 0.03, fill=WHITE, a=a)
        # Orange duck beak
        ui.rrect(cx - r * 0.18, cy + r * 0.08, r * 0.36, r * 0.18, 8, fill=ORANGE, a=a)
        ui.arc(cx, cy + r * 0.14, r * 0.12, 20, 160, DARK, a=a, sw=2.2)
    elif kind == "colors":
        # Magic swirling paint drops in RED, SUN, SKY, MINT, PURPLE!
        drops = [
            (0, -0.34, RED), (0.34, -0.06, SUN), (0.22, 0.32, MINT),
            (-0.22, 0.32, SKY), (-0.34, -0.06, PURPLE),
        ]
        rot = t * 0.9
        for dx, dy, dc in drops:
            rx = dx * math.cos(rot) - dy * math.sin(rot)
            ry = dx * math.sin(rot) + dy * math.cos(rot)
            px, py = cx + rx * r, cy + ry * r
            glow.circle(px, py, r * 0.22, fill=dc, a=a * 0.5)
            ui.circle(px, py, r * 0.19, fill=dc, a=a, stroke=WHITE, sw=2.5)
        ui.circle(cx, cy, r * 0.14, fill=WHITE, a=a * 0.9)
    elif kind == "opposites":
        # Big sunny circle + small cute pink star + up/down bounce!
        bob = math.sin(t * 4.0) * 6
        ui.circle(cx - r * 0.22, cy - r * 0.04 + bob, r * 0.36, fill=SUN, a=a, stroke=WHITE, sw=3.0)
        _draw_cute_face(ui, cx - r * 0.22, cy - r * 0.04 + bob, 0.55, t, seed=2.4, a=a)
        ui.circle(cx + r * 0.34, cy + r * 0.22 - bob, r * 0.18, fill=PINK, a=a, stroke=WHITE, sw=2.5)
        ui.circle(cx + r * 0.34, cy - r * 0.30 - bob * 0.6, r * 0.11, fill=SKY, a=a)
    elif kind == "dance":
        # Two bouncy musical notes + disco sparkles!
        bob1 = math.sin(t * 5.2) * 7
        bob2 = math.sin(t * 5.2 + 1.5) * 7
        # Note heads
        ui.circle(cx - r * 0.24, cy + r * 0.24 + bob1, r * 0.16, fill=MINT, a=a, stroke=WHITE, sw=2.5)
        ui.circle(cx + r * 0.24, cy + r * 0.12 + bob2, r * 0.16, fill=PINK, a=a, stroke=WHITE, sw=2.5)
        # Stems & beam
        ui.line(cx - r * 0.10, cy + r * 0.20 + bob1, cx - r * 0.10, cy - r * 0.36 + bob1, WHITE, a=a, sw=5.5)
        ui.line(cx + r * 0.38, cy + r * 0.08 + bob2, cx + r * 0.38, cy - r * 0.44 + bob2, WHITE, a=a, sw=5.5)
        ui.line(cx - r * 0.10, cy - r * 0.36 + bob1, cx + r * 0.38, cy - r * 0.44 + bob2, SUN, a=a, sw=8.0)
        _draw_sparkle_star(ui, glow, cx - r * 0.42, cy - r * 0.30, r * 0.16, SUN, a=a, rot=t * 2.0, n=4)


def _draw_rocket(ui, glow, cx, cy, sc, t, blast_k, a=1.0):
    """Draw a super cute animated cartoon rocket with rainbow exhaust stars!"""
    if a <= 0.01:
        return
    c = ui.c
    # Flame flicker
    fl = 1.0 + 0.28 * math.sin(t * 32.0) + 0.9 * blast_k
    # Outer flame
    flame_out = [
        (cx - 42 * sc, cy + 125 * sc),
        (cx, cy + (215 + 75 * fl) * sc),
        (cx + 42 * sc, cy + 125 * sc),
    ]
    flame_in = [
        (cx - 24 * sc, cy + 125 * sc),
        (cx, cy + (175 + 48 * fl) * sc),
        (cx + 24 * sc, cy + 125 * sc),
    ]
    glow.poly(flame_out, color=ORANGE, a=a * 0.85, sw=4.0, closed=True, fill=ORANGE, fa=a * 0.75)
    ui.poly(flame_out, color=RED, a=a * 0.9, sw=3.0, closed=True, fill=ORANGE, fa=a * 0.95)
    ui.poly(flame_in, color=SUN, a=a, sw=2.0, closed=True, fill=SUN, fa=a)

    # Left and right red fins
    lfin = [
        (cx - 58 * sc, cy + 40 * sc),
        (cx - 115 * sc, cy + 122 * sc),
        (cx - 52 * sc, cy + 112 * sc),
    ]
    rfin = [
        (cx + 58 * sc, cy + 40 * sc),
        (cx + 115 * sc, cy + 122 * sc),
        (cx + 52 * sc, cy + 112 * sc),
    ]
    ui.poly(lfin, color=WHITE, a=a, sw=4.0, closed=True, fill=RED, fa=a)
    ui.poly(rfin, color=WHITE, a=a, sw=4.0, closed=True, fill=RED, fa=a)

    # Nozzle base
    ui.rrect(cx - 40 * sc, cy + 102 * sc, 80 * sc, 28 * sc, 10 * sc, fill=(0.35, 0.42, 0.55), a=a, stroke=WHITE, sw=3.0)

    # Rocket body (rounded capsule)
    ui.rrect(cx - 64 * sc, cy - 95 * sc, 128 * sc, 210 * sc, 58 * sc, fill=(0.95, 0.97, 1.0), a=a, stroke=SKY, sw=4.5)
    # Red nose cone
    nose = [
        (cx, cy - 178 * sc),
        (cx + 62 * sc, cy - 72 * sc),
        (cx - 62 * sc, cy - 72 * sc),
    ]
    glow.poly(nose, color=RED, a=a * 0.5, sw=4.0, closed=True, fill=RED, fa=a * 0.35)
    ui.poly(nose, color=WHITE, a=a, sw=4.0, closed=True, fill=RED, fa=a)
    # Rainbow racing stripes on body
    ui.rrect(cx - 58 * sc, cy + 52 * sc, 116 * sc, 16 * sc, 6 * sc, fill=SUN, a=a)
    ui.rrect(cx - 58 * sc, cy + 74 * sc, 116 * sc, 16 * sc, 6 * sc, fill=MINT, a=a)

    # Cute round porthole window with twinkling star inside!
    ui.circle(cx, cy - 12 * sc, 40 * sc, fill=SKY, a=a, stroke=SUN, sw=7.0)
    ui.circle(cx - 10 * sc, cy - 22 * sc, 10 * sc, fill=WHITE, a=a * 0.65)
    _draw_sparkle_star(ui, glow, cx, cy - 10 * sc, 20 * sc, SUN, a=a, rot=t * 1.8, n=5)


class S(Scene):
    chrome = False
    energy = 0.90
    lead = 2.0
    tail = 1.2
    trail = 0.5

    def setup(self, sw):
        sp, _ = portrait_points("ivy_explain", 960, 920, 580, SW.NS, seed=7, edge=0.9)
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate(RAINBOW):
            cols[i::len(RAINBOW)] = np.array(c) * 1.55

        sw.key(self.at(0.0), 0.01, stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32),
               ssize=0.0, dsize=0.0, wob=14)
        sw.key(self.at(0.1), 1.2, stars=sp, scol=cols, ssize=3.4,
               dcol=(0.06, 0.12, 0.22), dsize=1.2, wob=2.5, stag=0.5, curve=0.35)
        sw.key(self.at("c1", 0.0), 1.3, stars=SW.ring(960, 540, 740, SW.NS, thick=75, seed=19),
               scol=cols * 0.80, ssize=2.6, dcol=(0.05, 0.10, 0.18), wob=8.0, stag=0.45)
        sw.key(self.at("c2", 0.0), 1.1, stars=SW.ring(760, 540, 620, SW.NS, thick=70, seed=21),
               scol=cols * 0.85, ssize=2.8, wob=9.0, stag=0.4)
        sw.key(self.at("c3", 0.0), 1.1, stars=SW.ring(960, 540, 780, SW.NS, thick=75, seed=23),
               scol=cols * 0.80, ssize=2.6, wob=8.0, stag=0.4)
        sw.key(self.at("c4", 0.0), 1.0, stars=SW.ring(1260, 540, 520, SW.NS, thick=80, seed=25),
               scol=cols * 0.95, ssize=3.0, wob=10.0, stag=0.35)
        sw.key(self.at("c4", 4.0), 1.0, stars=SW.cloud(SW.NS, 27, 40),
               scol=cols * 1.25, ssize=3.6, wob=16.0, stag=0.25)

    def ivy(self, t):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        # Actively hop across the screen! Center -> Left -> Right -> Bottom-Left -> Center-Left Blastoff!
        st = move(t, [
            (0.0,       960, 920, 580, "ivy_explain", False),
            (c1 - 0.15, 310, 955, 500, "ivy_point",   False),
            (c2 - 0.15, 1610, 960, 480, "ivy_peace",  True),
            (c3 - 0.15, 250, 995, 420, "ivy_explain", False),
            (c4 - 0.15, 420, 965, 500, "ivy_peace",   False),
        ], dur=0.85, hop_h=72.0, a=sm(t, 0.95, 1.65))

        # Extra celebratory hops synced to claps & blastoff!
        extra_hop = 0.0
        for ct in (c2 + 1.60, c2 + 1.89, c2 + 2.19):
            extra_hop += pulse(t, ct, 0.28) * 48.0
        if t > c4 + 4.0:
            # Giant blastoff jump!
            extra_hop += abs(math.sin((t - (c4 + 4.0)) * 6.5)) * 85.0 * sm(t, c4 + 4.0, c4 + 4.25)
        else:
            extra_hop += abs(math.sin(t * 4.2)) * 14.0 * sm(t, c1, c1 + 0.5)
        st["hop"] = st.get("hop", 0.0) + extra_hop
        return st

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))

        # ---------- c1: Giant bouncy glowing "IVY SPROUTS" badge ----------
        k1 = app(t, c1, 0.55)
        if k1 > 0.01:
            # Morph from big center-right hero badge (c1..c2) up into sleek top header pill (c2+)
            top_m = sm(t, c2 - 0.1, c2 + 0.55)
            bx = 1140 + (960 - 1140) * top_m
            by = 470 + (78 - 470) * top_m
            bw = 860 + (520 - 860) * top_m
            bh = 200 + (76 - 200) * top_m
            sc = back(k1) if top_m < 0.05 else 1.0
            bw *= sc
            bh *= sc
            bob = math.sin(t * 4.2) * (10 * (1 - top_m))

            ui.panel(bx - bw / 2, by - bh / 2 + bob, bw, bh, tint=MINT, a=k1 * 0.92, r=bh * 0.45)
            glow.rrect(bx - bw / 2, by - bh / 2 + bob, bw, bh, bh * 0.45, stroke=MINT, sw=4.5, a=k1 * 0.75)
            glow.rrect(bx - bw / 2 + 6, by - bh / 2 + 6 + bob, bw - 12, bh - 12, bh * 0.42,
                       stroke=SUN, sw=2.5, a=k1 * 0.45 * (1 - top_m * 0.5))

            tsize = 92 + (44 - 92) * top_m
            ui.text("IVY SPROUTS", bx, by + tsize * 0.34 + bob, tsize, MINT, a=k1, weight=800, align="c")

            # Rainbow sparkles orbiting the big c1 badge!
            spark_a = k1 * (1.0 - top_m)
            if spark_a > 0.02:
                ui.rise("Welcome Friends!", 1140, 295, k1, size=62, color=WHITE, weight=800, align="c", a=spark_a)
                ui.rise("Super Adventure Time!", 1140, 680, app(t, c1 + 0.35, 0.5),
                        size=52, color=SUN, weight=800, align="c", a=spark_a)
                for i in range(8):
                    ang = t * 1.4 + i * math.pi / 4
                    sx = bx + math.cos(ang) * (bw * 0.54)
                    sy = by + bob + math.sin(ang) * (bh * 0.72)
                    sr = 18 + 6 * math.sin(t * 6.0 + i)
                    _draw_sparkle_star(ui, glow, sx, sy, sr, RAINBOW[i % len(RAINBOW)], a=spark_a, rot=t * 2.5 + i)

        # ---------- c2: "CLAP, CLAP, CLAP!" + 3 giant pulsing star-claps ----------
        k2_in = app(t, c2, 0.45)
        k2_out = 1.0 - sm(t, c3 - 0.15, c3 + 0.25)
        k2 = k2_in * k2_out
        if k2 > 0.01:
            ui.rise("CLAP, CLAP, CLAP!", 760, 235, k2_in, size=82, color=SUN, weight=800, align="c", a=k2)
            ui.text("Give me three big claps!", 760, 305, 42, WHITE, a=k2 * 0.95, weight=700, align="c")

            clap_times = [c2 + 1.55, c2 + 1.85, c2 + 2.15]
            clap_cols = [PINK, SUN, SKY]
            clap_xs = [340, 760, 1180]
            clap_y = 560

            for idx in range(3):
                ct = clap_times[idx]
                cc = clap_cols[idx]
                cx = clap_xs[idx]
                # Gentle preview silhouette before clap, then HUGE pop on clap!
                hit = sm(t, ct - 0.05, ct + 0.18)
                pop_p = pulse(t, ct, 0.42)
                base_r = 78 + 56 * hit + 34 * pop_p
                rot = math.sin(t * 4.5 + idx * 1.3) * 0.16 + pop_p * 0.25

                # Expanding ripple rings synced to each clap!
                if t >= ct:
                    dt = t - ct
                    for r_i in range(2):
                        rdt = dt - r_i * 0.16
                        if 0.0 < rdt < 1.1:
                            prog = rdt / 1.1
                            rr = 95 + prog * 175
                            ra = (1.0 - prog) ** 1.5 * k2
                            glow.circle(cx, clap_y, rr, stroke=cc, sw=8.0 * (1.0 - prog * 0.6), a=ra * 0.85)
                            ui.circle(cx, clap_y, rr, stroke=WHITE, sw=3.5 * (1.0 - prog * 0.5), a=ra * 0.9)

                # Giant 8-point pulsing clap star
                star_pts = _star_pts(cx, clap_y, base_r, base_r * 0.62, n=8, rot=rot)
                glow.poly(star_pts, color=cc, a=k2 * (0.45 + 0.45 * hit), sw=6.0, closed=True,
                          fill=cc, fa=k2 * (0.25 + 0.45 * hit))
                ui.poly(star_pts, color=WHITE, a=k2, sw=4.5, closed=True,
                        fill=cc, fa=k2 * (0.35 + 0.65 * hit))

                # Bold number inside star: 1! 2! 3!
                num_s = f"{idx + 1}!"
                nsz = 72 + 24 * hit + 18 * pop_p
                ui.text(num_s, cx, clap_y + nsz * 0.35, nsz, DARK if hit > 0.3 else WHITE,
                        a=k2, weight=800, align="c")

                # Label under each star
                if hit > 0.05:
                    ui.text("CLAP!", cx, clap_y + 178, 42, cc, a=k2 * hit, weight=800, align="c")

            # "YAY!" celebration banner at c2 + 2.85
            kyay = app(t, c2 + 2.80, 0.35)
            if kyay > 0.01:
                yb = 845 - math.sin(t * 7.0) * 10
                ui.rrect(580, yb - 50, 360, 86, 43, fill=MINT, a=k2 * kyay)
                glow.rrect(580, yb - 50, 360, 86, 43, stroke=MINT, sw=5.0, a=k2 * kyay * 0.8)
                ui.text("YAY!!", 760, yb + 15, 58, DARK, a=k2 * kyay, weight=800, align="c")

        # ---------- c3: 5 Playful Adventure Preview Badges ----------
        k3_in = app(t, c3, 0.45)
        k3_out = 1.0 - sm(t, c4 - 0.15, c4 + 0.25)
        k3 = k3_in * k3_out
        if k3 > 0.01:
            ui.rise("SUPER ADVENTURE!", 1090, 222, k3_in, size=76, color=WHITE, weight=800, align="c", a=k3)

            badges = [
                ("Shapes",    "shapes",    710,  450, ORANGE, c3 + 0.35, c3 + 3.44),
                ("Animals",   "animals",   1090, 450, SKY,    c3 + 0.55, c3 + 4.20),
                ("Colors",    "colors",    1470, 450, PINK,   c3 + 0.75, c3 + 5.36),
                ("Opposites", "opposites", 900,  765, PURPLE, c3 + 0.95, c3 + 6.32),
                ("Dance!",    "dance",     1280, 765, MINT,   c3 + 1.15, c3 + 7.52),
            ]
            for idx, (label, kind, bx, by, bc, t_in, t_spot) in enumerate(badges):
                kb = app(t, t_in, 0.45)
                if kb <= 0.01:
                    continue
                spot = pulse(t, t_spot, 1.1)
                sc = back(kb) * (1.0 + 0.16 * spot)
                bob = math.sin(t * 3.6 + idx * 1.25) * 10
                cy = by + bob
                rad = 112 * sc

                # Glowing badge circle
                glow.circle(bx, cy, rad + 10, stroke=bc, sw=5.0 + 6.0 * spot, a=k3 * kb * (0.55 + 0.45 * spot))
                ui.circle(bx, cy, rad, fill=(0.06, 0.09, 0.16), a=k3 * kb * 0.92, stroke=bc, sw=6.0)
                if spot > 0.05:
                    ui.circle(bx, cy, rad + 16, stroke=SUN, sw=4.0, a=k3 * spot * 0.9)

                # Custom Skia cartoon icon
                _draw_badge_icon(ui, glow, kind, bx, cy - 12 * sc, 94 * sc, t, a=k3 * kb)

                # Label pill at bottom of badge
                pw, ph = 228 * sc, 50 * sc
                ui.rrect(bx - pw / 2, cy + rad - ph * 0.55, pw, ph, ph / 2, fill=bc, a=k3 * kb)
                ui.text(label, bx, cy + rad + ph * 0.14, 30 * sc, DARK, a=k3 * kb, weight=800, align="c")

        # ---------- c4: "3... 2... 1... BLAST OFF!" + Animated Cartoon Rocket ----------
        k4 = app(t, c4, 0.45)
        if k4 > 0.01:
            t_blast = c4 + 4.04
            blast_prog = clamp((t - t_blast) / 1.8)
            blast_k = blast_prog * blast_prog

            # Rumble before liftoff!
            rumble = 0.0
            if t > c4 + 1.6 and t < t_blast + 0.2:
                intensity = clamp((t - (c4 + 1.6)) / 2.4)
                rumble = math.sin(t * 55.0) * (3.0 + 9.0 * intensity)

            rx = 1520 + rumble
            ry = 610 - blast_k * 920

            # Launchpad & smoke clouds at bottom right
            pad_a = k4 * (1.0 - sm(t, t_blast + 0.9, t_blast + 1.6))
            if pad_a > 0.01:
                ui.rrect(1340, 820, 360, 26, 12, fill=(0.32, 0.38, 0.52), a=pad_a, stroke=WHITE, sw=2.5)
                # Billowing exhaust clouds
                cloud_grow = 1.0 + 1.4 * sm(t, t_blast - 0.1, t_blast + 0.6)
                for i in range(7):
                    cx_c = 1520 + (i - 3) * 58 * cloud_grow + math.sin(t * 5.0 + i) * 10
                    cy_c = 805 + abs(i - 3) * 8 - math.sin(t * 4.0 + i) * 6
                    cr = (36 + (i % 3) * 14) * cloud_grow
                    ui.circle(cx_c, cy_c, cr, fill=WHITE, a=pad_a * 0.65)

            # Rainbow exhaust stars streaming behind ascending rocket!
            if t > c4 + 1.6:
                for i in range(18):
                    age = ((t * 1.9 + i * 0.21) % 1.0)
                    spread = (math.sin(i * 7.3) * 110) * (0.4 + age * 1.4)
                    sx = 1520 + spread
                    sy = ry + 150 + age * (340 + 280 * blast_k)
                    if 40 < sy < 1040:
                        sr = (24 - 14 * age) * (0.7 + 0.6 * sm(t, t_blast, t_blast + 0.3))
                        _draw_sparkle_star(ui, glow, sx, sy, sr, RAINBOW[i % len(RAINBOW)],
                                           a=k4 * (1.0 - age) * 0.95, rot=t * 4.0 + i)

            # Draw the cartoon rocket!
            _draw_rocket(ui, glow, rx, ry, 1.12, t, blast_k, a=k4)

            # Countdown 3... 2... 1... on center (x=920, clear of Ivy at x=420 and rocket at x=1520!)
            if t < t_blast:
                ui.rise("Put on your adventure shoes!", 960, 210, k4, size=50, color=WHITE, weight=800, align="c",
                        a=k4 * (1.0 - sm(t, c4 + 1.5, c4 + 1.8)))
                num = None
                nt0 = c4
                nc = SUN
                if t >= c4 + 3.25:
                    num, nt0, nc = "1!", c4 + 3.25, MINT
                elif t >= c4 + 2.52:
                    num, nt0, nc = "2!", c4 + 2.52, PINK
                elif t >= c4 + 1.65:
                    num, nt0, nc = "3!", c4 + 1.65, SUN
                if num is not None:
                    np_k = app(t, nt0, 0.25)
                    sc_n = back(np_k) * (1.0 + 0.12 * math.sin((t - nt0) * 10.0))
                    glow.circle(920, 500, 125 * sc_n, stroke=nc, sw=9.0, a=k4 * 0.8)
                    ui.circle(920, 500, 112 * sc_n, fill=(0.06, 0.09, 0.16), a=k4 * 0.92, stroke=nc, sw=7.0)
                    ui.text(num, 920, 500 + 52 * sc_n, 145 * sc_n, nc, a=k4, weight=800, align="c")
            else:
                # GIANT "BLAST OFF!" celebration banner centered cleanly between Ivy & Rocket!
                kb_pop = app(t, t_blast, 0.35)
                sc_b = back(kb_pop)
                bx, by = 920, 465 + math.sin(t * 7.0) * 12
                glow.rrect(bx - 340 * sc_b, by - 90 * sc_b, 680 * sc_b, 180 * sc_b, 50,
                           stroke=SUN, sw=8.0, a=kb_pop * 0.9)
                ui.panel(bx - 340 * sc_b, by - 90 * sc_b, 680 * sc_b, 180 * sc_b,
                         tint=ORANGE, a=kb_pop * 0.95, r=50)
                ui.text("BLAST OFF!", bx, by + 36 * sc_b, 102 * sc_b, SUN, a=kb_pop, weight=800, align="c")
                for i in range(10):
                    ang = t * 2.2 + i * math.pi / 5
                    sx = bx + math.cos(ang) * 380 * sc_b
                    sy = by + math.sin(ang) * 135 * sc_b
                    _draw_sparkle_star(ui, glow, sx, sy, 22, RAINBOW[i % len(RAINBOW)], a=kb_pop, rot=t * 3.5 + i)
