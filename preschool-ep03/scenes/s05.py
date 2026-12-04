"""Episode 3 s05: Feelings Freeze Dance (HAPPY, SILLY, CALM), Celebration Dance Party & Seamless Loop Finale!"""
import math
import numpy as np
import skia
from render import Scene
from engine.ui import W, H, sm, app, pulse, mix, col, clamp, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

SKY = (0.35, 0.86, 1.00)
SUN = (1.00, 0.84, 0.26)
ORANGE = (1.00, 0.56, 0.20)
RED = (1.00, 0.36, 0.42)
MINT = (0.44, 0.95, 0.56)
PINK = (1.00, 0.50, 0.78)
PURP = (0.74, 0.54, 1.00)
DARK = (0.12, 0.10, 0.16)
RAINBOW = [RED, ORANGE, SUN, MINT, SKY, PURP, PINK]


def _perimeter_ring(n, seed=50):
    g = np.random.default_rng(seed)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + g.uniform(-0.01, 0.01, n)
    rx = 900 + g.normal(0, 62, n)
    ry = 500 + g.normal(0, 48, n)
    return np.stack([960 + rx * np.cos(a), 540 + ry * np.sin(a)], 1).astype("f4")


def _star_poly(cx, cy, r_out, r_in, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot - math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _draw_happy_face(ui, glow, cx, cy, t, k):
    """Giant sunny smiling yellow face with radiating sunbeams & jumping stars."""
    bounce = abs(math.sin(t * 5.6)) * 22.0
    fy = cy - bounce

    # Rotating sunbeams!
    for i in range(12):
        ang = i * (math.pi / 6.0) + t * 0.7
        r0 = 180 + 6 * math.sin(t * 4.0 + i)
        r1 = 228 + 10 * math.sin(t * 4.0 + i)
        ui.line(cx + r0 * math.cos(ang), fy + r0 * math.sin(ang),
                cx + r1 * math.cos(ang), fy + r1 * math.sin(ang),
                SUN if i % 2 == 0 else ORANGE, a=k * 0.85, sw=12.0)
        glow.line(cx + r0 * math.cos(ang), fy + r0 * math.sin(ang),
                  cx + r1 * math.cos(ang), fy + r1 * math.sin(ang),
                  SUN, a=k * 0.45, sw=18.0)

    # Big sunny glow + yellow face
    glow.circle(cx, fy, 195, fill=SUN, a=k * 0.35)
    ui.circle(cx, fy, 165, fill=SUN, a=k, stroke=WHITE, sw=5.0)
    # Soft warm highlight
    ui.circle(cx - 52, fy - 58, 34, fill=WHITE, a=k * 0.25)

    # Rosy coral cheeks
    ui.circle(cx - 88, fy + 16, 26, fill=PINK, a=k * 0.65)
    ui.circle(cx + 88, fy + 16, 26, fill=PINK, a=k * 0.65)

    # Happy sparkling eyes
    for side in (-1, 1):
        ex = cx + side * 56
        ey = fy - 34
        ui.circle(ex, ey, 24, fill=DARK, a=k)
        ui.circle(ex + 7, ey - 8, 9, fill=WHITE, a=k)
        ui.circle(ex - 6, ey + 6, 4.5, fill=WHITE, a=k * 0.85)

    # Giant joyful open smile!
    smile = skia.Path()
    smile.moveTo(cx - 84, fy + 26)
    smile.quadTo(cx, fy + 142, cx + 84, fy + 26)
    smile.close()
    ui.path(smile, color=DARK, sw=5.5, a=k, fill=(0.45, 0.12, 0.18), fa=k)
    # Cute pink tongue inside smile
    ui.c.save()
    ui.c.clipPath(smile, True)
    ui.circle(cx, fy + 92, 36, fill=PINK, a=k)
    ui.c.restore()

    # 6 Jumping colorful stars around the face!
    star_pos = [(-330, -90), (330, -90), (-370, 55), (370, 55), (-260, -175), (260, -175)]
    for i, (dx, dy) in enumerate(star_pos):
        jh = abs(math.sin(t * 5.2 + i * 1.1)) * 32.0
        sc = RAINBOW[i % len(RAINBOW)]
        pts = _star_poly(cx + dx, cy + dy - jh, 28, 13, rot=t * 1.6 + i)
        ui.poly(pts, color=WHITE, sw=2.0, a=k * 0.8, closed=True, fill=sc, fa=k)
        glow.circle(cx + dx, cy + dy - jh, 30, fill=sc, a=k * 0.3)


def _draw_silly_face(ui, glow, cx, cy, t, k):
    """Giant goofy wiggling purple face with crooked smile, tongue out & spinning confetti."""
    wx = cx + math.sin(t * 9.5) * 26.0
    wy = cy + math.cos(t * 7.2) * 14.0

    # Spinning colorful confetti & stars around the face
    for i in range(14):
        ang = i * (2 * math.pi / 14.0) + t * 0.9
        rad = 245 + 65 * math.sin(t * 2.4 + i * 1.7)
        px = cx + rad * math.cos(ang) * 1.35
        py = cy + rad * math.sin(ang) * 0.82
        sc = RAINBOW[i % len(RAINBOW)]
        if i % 2 == 0:
            pts = _star_poly(px, py, 20, 9, rot=t * 3.5 + i)
            ui.poly(pts, color=None, closed=True, fill=sc, fa=k * 0.92)
        else:
            ui.rrect(px - 10, py - 10, 20, 20, 5, fill=sc, a=k * 0.9)

    glow.circle(wx, wy, 192, fill=PURP, a=k * 0.38)

    # Funny bouncy hair tufts on top!
    for dx, h in [(-32, 52), (0, 66), (32, 48)]:
        sway = math.sin(t * 11.0 + dx) * 12.0
        ui.line(wx + dx, wy - 150, wx + dx + sway, wy - 150 - h, SUN, a=k, sw=12.0)
        ui.circle(wx + dx + sway, wy - 150 - h, 10, fill=PINK, a=k)

    # Big purple face
    ui.circle(wx, wy, 162, fill=PURP, a=k, stroke=WHITE, sw=5.0)
    ui.circle(wx - 88, wy + 22, 24, fill=PINK, a=k * 0.65)
    ui.circle(wx + 88, wy + 22, 24, fill=PINK, a=k * 0.65)

    # Goofy mismatched eyes (one huge spinning googly eye + one tiny high eye!)
    # Left huge eye
    ui.circle(wx - 58, wy - 36, 40, fill=WHITE, a=k, stroke=DARK, sw=4.0)
    pa = t * 5.2
    ui.circle(wx - 58 + 14 * math.cos(pa), wy - 36 + 14 * math.sin(pa), 16, fill=DARK, a=k)
    ui.circle(wx - 52 + 14 * math.cos(pa), wy - 42 + 14 * math.sin(pa), 5.5, fill=WHITE, a=k)
    # Right small cheeky eye
    ui.circle(wx + 58, wy - 44, 26, fill=WHITE, a=k, stroke=DARK, sw=4.0)
    ui.circle(wx + 58 - 8 * math.cos(pa), wy - 44 + 8 * math.sin(pa), 11, fill=DARK, a=k)
    ui.circle(wx + 62 - 8 * math.cos(pa), wy - 48 + 8 * math.sin(pa), 4.0, fill=WHITE, a=k)

    # Crooked wavy silly smile!
    wpts = []
    for i in range(19):
        u = i / 18.0
        sx = wx - 84 + u * 168
        sy = wy + 46 + math.sin(u * math.pi) * 28 + math.sin(u * 4 * math.pi + t * 8.0) * 9
        wpts.append((sx, sy))
    ui.poly(wpts, color=DARK, sw=7.0, a=k)

    # Playful pink tongue sticking out the side!
    tp = skia.Path()
    tp.moveTo(wx + 24, wy + 60)
    tp.cubicTo(wx + 22, wy + 132, wx + 82, wy + 132, wx + 74, wy + 56)
    tp.close()
    ui.path(tp, color=DARK, sw=4.0, a=k, fill=PINK, fa=k)
    ui.line(wx + 49, wy + 68, wx + 51, wy + 106, (0.85, 0.25, 0.50), a=k, sw=3.5)


def _draw_calm_bubble(ui, glow, cx, cy, t, k, t_in):
    """Giant glowing Rainbow Breathing Bubble smoothly expanding and shrinking."""
    # Smooth 4.4s breathing wave: 0..1..0 (starts expanding right at c3!)
    phase = ((t - t_in) % 4.6) / 4.6
    # 0..0.5 breathe in (0 -> 1), 0.5..1.0 breathe out (1 -> 0)
    if phase < 0.5:
        u = phase / 0.5
        breath = u * u * (3 - 2 * u)
        inhaling = True
    else:
        u = (phase - 0.5) / 0.5
        breath = 1.0 - (u * u * (3 - 2 * u))
        inhaling = False

    r_main = 115.0 + breath * 105.0

    # Soothing soft outward ripples
    for j in range(3):
        rp = ((t - t_in) * 0.35 + j * 0.33) % 1.0
        rr = r_main + rp * 125.0
        ra = (1.0 - rp) * k * 0.42
        rc = RAINBOW[j * 2 % len(RAINBOW)]
        ui.circle(cx, cy, rr, stroke=rc, sw=3.5, a=ra)
        glow.circle(cx, cy, rr, stroke=rc, sw=6.0, a=ra * 0.5)

    # Rainbow translucent bubble layers with deep luminous center for crisp text contrast
    glow.circle(cx, cy, r_main + 24, fill=SKY, a=k * 0.30)
    ui.circle(cx, cy, r_main, fill=(0.06, 0.14, 0.28), a=k * 0.65)
    for i, rc in enumerate([PURP, SKY, MINT, PINK, SUN]):
        ri = r_main - i * 14.0
        if ri > 10:
            ui.circle(cx, cy, ri, fill=rc, a=k * 0.08, stroke=rc, sw=7.5)
            glow.circle(cx, cy, ri, stroke=rc, sw=10.0, a=k * 0.32)

    # Crisp outer iridescent rim & glossy bubble shine arc
    ui.circle(cx, cy, r_main, stroke=WHITE, sw=4.5, a=k * 0.82)
    ui.arc(cx, cy, r_main * 0.78, 205, 255, WHITE, a=k * 0.85, sw=10.0)
    ui.circle(cx - r_main * 0.48, cy - r_main * 0.52, 12, fill=WHITE, a=k * 0.8)

    # Clear breathing prompt inside/below bubble
    label = "BREATHE IN..." if inhaling else "BREATHE OUT..."
    lcol = MINT if inhaling else SKY
    ui.text(label, cx, cy + 16, 46, WHITE, a=k, weight=800, align="c")
    ui.text("CALM & PEACEFUL", cx, 825, 62, lcol, a=k, weight=800, align="c")


def _draw_fireworks(ui, glow, t, k):
    """Joyful rainbow fireworks exploding in the background!"""
    bursts = [
        (240, 220, 0.0, SUN),
        (1680, 210, 0.45, PINK),
        (460, 145, 0.90, SKY),
        (1460, 155, 1.35, MINT),
        (960, 165, 1.80, PURP),
        (210, 560, 1.15, ORANGE),
        (1710, 540, 0.65, SKY),
    ]
    for bx, by, off, bc in bursts:
        ph = ((t * 0.85 + off) % 1.4) / 1.4
        if ph > 0.95:
            continue
        rad = ph * 115.0
        fade = (1.0 - ph) * k
        glow.circle(bx, by, 26 + rad * 0.5, fill=bc, a=fade * 0.25)
        for j in range(12):
            ang = j * (math.pi / 6.0) + off
            x0 = bx + (rad * 0.55) * math.cos(ang)
            y0 = by + (rad * 0.55) * math.sin(ang)
            x1 = bx + rad * math.cos(ang)
            y1 = by + rad * math.sin(ang)
            ui.line(x0, y0, x1, y1, bc, a=fade * 0.85, sw=4.0)
            ui.circle(x1, y1, 4.5 * (1.0 - ph * 0.4), fill=WHITE, a=fade)


def _draw_badge_icon(ui, idx, cx, cy, t, k):
    """Cute mini vector icon for each of the 5 adventure badges."""
    if idx == 0:  # Shapes
        ui.circle(cx - 24, cy + 4, 22, fill=ORANGE, a=k)
        tri = [(cx + 22, cy - 22), (cx + 46, cy + 22), (cx - 2, cy + 22)]
        ui.poly(tri, color=WHITE, sw=2.0, a=k * 0.7, closed=True, fill=SUN, fa=k)
    elif idx == 1:  # 1-2-3-4-5
        ui.text("1 2 3", cx, cy + 16, 42, SKY, a=k, weight=800, align="c")
    elif idx == 2:  # Colors
        for dx, dy, rc in [(-24, 6, RED), (0, -14, SUN), (24, 6, SKY)]:
            ui.circle(cx + dx, cy + dy, 18, fill=rc, a=k * 0.92)
    elif idx == 3:  # Opposites (up/down arrows)
        ui.arrow(cx - 20, cy + 22, cx - 20, cy - 24, SKY, a=k, sw=5.5, head=14)
        ui.arrow(cx + 20, cy - 22, cx + 20, cy + 24, PINK, a=k, sw=5.5, head=14)
    else:  # Feelings (mini smiley)
        ui.circle(cx, cy, 26, fill=SUN, a=k)
        ui.circle(cx - 9, cy - 6, 4, fill=DARK, a=k)
        ui.circle(cx + 9, cy - 6, 4, fill=DARK, a=k)
        ui.arc(cx, cy + 2, 13, 20, 160, DARK, a=k, sw=3.5)


class S(Scene):
    tail = 2.6
    trail = 0.50
    ivy_pose = "ivy_peace"

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([SUN, PINK, SKY, MINT, PURP]):
            cols[i::5] = np.array(c) * 1.5
        sw.key(self.at(0.0), 1.0,
               stars=_perimeter_ring(SW.NS, seed=51),
               dust=SW.cloud(SW.ND, 52),
               scol=cols * 0.9, ssize=2.5,
               dcol=(0.06, 0.08, 0.16), dsize=1.1, wob=10)
        sw.key(self.at("c3", 0.0), 1.2,
               stars=SW.ring(960, 465, 420, SW.NS, thick=95, seed=53),
               dust=SW.cloud(SW.ND, 54),
               scol=cols * 0.75, ssize=2.2, wob=6)
        sw.key(self.at("c4", 0.0), 1.2,
               stars=_perimeter_ring(SW.NS, seed=55),
               dust=SW.cloud(SW.ND, 56),
               scol=cols * 1.35, ssize=3.0, wob=15, stag=0.3)
        # Final ~2s seamless loop back into s00.py!
        sw.key(self.at(self.dur - 2.2), 2.0,
               stars=SW.cloud(SW.NS, 31, 60),
               dust=SW.cloud(SW.ND, 32),
               scol=cols * 0.85, ssize=2.3,
               dcol=(0.06, 0.09, 0.16), dsize=1.1, wob=14)

    def ivy(self, t):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        mid_dance = (c4 + c5) * 0.5
        d = move(t, [
            (0.0,       960,  1000, 290, "ivy_peace",   False),
            (c1,        1710, 1015, 280, "ivy_peace",   True),
            (c2,        210,  1015, 280, "ivy_explain", False),
            (c3,        1710, 1015, 270, "ivy_explain", True),
            (c4,        480,  1005, 305, "ivy_peace",   False),
            (mid_dance, 960,  1005, 315, "ivy_thumb",   False),
            (c5,        1440, 1005, 305, "ivy_peace",   True),
            (c6,        960,  1020, 295, "ivy_peace",   False),
        ], dur=0.75, hop_h=65.0)
        # Continuous joyful motion matched to each beat!
        if c1 <= t < c2:
            d["hop"] += abs(math.sin((t - c1) * 5.8)) * 46.0
        elif c2 <= t < c3:
            d["x"] += math.sin((t - c2) * 9.0) * 18.0
            d["hop"] += abs(math.sin((t - c2) * 6.5)) * 20.0
        elif c4 <= t < c6:
            d["hop"] += abs(math.sin((t - c4) * 5.5)) * 34.0
        elif t >= c6:
            d["hop"] += abs(math.sin((t - c6) * 4.2)) * 22.0
        # Smooth seamless-loop fade out in the final ~2 seconds
        fade = 1.0 - sm(t, self.dur - 2.0, self.dur - 0.15)
        d["a"] = fade
        return d

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        loop_fade = 1.0 - sm(t, self.dur - 2.0, self.dur - 0.15)

        # ================= INTRO BANNER (0 -> c1) =================
        k_intro = app(t, 0.0, 0.45) * (1.0 - sm(t, c1 - 0.2, c1 + 0.15))
        if k_intro > 0.01:
            ui.panel(360, 160, 1200, 180, tint=SUN, a=k_intro, r=42, strength=0.74)
            glow.rrect(360, 160, 1200, 180, 42, stroke=SUN, sw=4.5, a=k_intro * 0.75)
            ui.text("FEELINGS FREEZE DANCE!", 960, 258, 66, SUN, a=k_intro, weight=800, align="c")
            ui.text("GET READY TO MOVE WITH LITTLE SPROUT!", 960, 312, 30, MINT, a=k_intro, weight=700, align="c")

        # ================= BEAT 1: HAPPY! (c1 -> c2) =================
        k1 = app(t, c1, 0.4) * (1.0 - sm(t, c2 - 0.25, c2 + 0.1))
        if k1 > 0.01:
            ui.panel(380, 125, 1160, 765, tint=SUN, a=k1, r=42, strength=0.72)
            glow.rrect(380, 125, 1160, 765, 42, stroke=SUN, sw=4.5, a=k1 * 0.8)
            ui.chip("JUMP, JUMP, JUMP!", 960, 185, SUN, a=k1, size=28, align="c")
            _draw_happy_face(ui, glow, 960, 492, t, k1)
            ui.text("HAPPY!", 960, 835, 86, SUN, a=k1, weight=800, align="c")

        # ================= BEAT 2: SILLY! (c2 -> c3) =================
        k2 = app(t, c2, 0.4) * (1.0 - sm(t, c3 - 0.25, c3 + 0.1))
        if k2 > 0.01:
            ui.panel(380, 125, 1160, 765, tint=PURP, a=k2, r=42, strength=0.72)
            glow.rrect(380, 125, 1160, 765, 42, stroke=PURP, sw=4.5, a=k2 * 0.8)
            ui.chip("WIGGLE, WIGGLE, WIGGLE!", 960, 185, PINK, a=k2, size=28, align="c")
            _draw_silly_face(ui, glow, 960, 470, t, k2)
            ui.text("SILLY!", 960, 835, 86, PURP, a=k2, weight=800, align="c")

        # ================= BEAT 3: CALM! (c3 -> c4) =================
        k3 = app(t, c3, 0.45) * (1.0 - sm(t, c4 - 0.25, c4 + 0.1))
        if k3 > 0.01:
            ui.panel(380, 125, 1160, 765, tint=SKY, a=k3, r=42, strength=0.72)
            glow.rrect(380, 125, 1160, 765, 42, stroke=SKY, sw=4.5, a=k3 * 0.75)
            ui.chip("MAGIC RAINBOW BUBBLE", 960, 185, SKY, a=k3, size=28, align="c")
            _draw_calm_bubble(ui, glow, 960, 475, t, k3, c3)

        # ================= BEAT 4 & 5: CELEBRATION DANCE PARTY! (c4 -> end) =================
        k4 = app(t, c4, 0.45) * loop_fade
        if k4 > 0.01:
            _draw_fireworks(ui, glow, t, k4)

            # Top party header
            ui.panel(410, 56, 1100, 86, tint=SUN, a=k4, r=43, strength=0.74)
            glow.rrect(410, 56, 1100, 86, 43, stroke=SUN, sw=4.0, a=k4 * 0.75)
            ui.text("CELEBRATION DANCE PARTY!", 960, 115, 50, SUN, a=k4, weight=800, align="c")

            # 5 Glowing Adventure Badges across top-mid stage (y=178..388, well above Little Sprout!)
            badges = [
                ("Shapes",    ORANGE),
                ("1-2-3-4-5", SKY),
                ("Colors",    PINK),
                ("Opposites", PURP),
                ("Feelings",  SUN),
            ]
            bw, bh = 286, 196
            gap = 32
            total_w = 5 * bw + 4 * gap
            x0 = (W - total_w) / 2.0
            for i, (label, bc) in enumerate(badges):
                # Pop in nicely at c4+0.4 and glow extra brightly in sequence at c5!
                kb = app(t, c4 + 0.35 + i * 0.14, 0.45) * loop_fade
                if kb <= 0.01:
                    continue
                hi = pulse(t, c5 + i * 0.65, 1.1)
                bx = x0 + i * (bw + gap)
                by = 185 - abs(math.sin(t * 3.8 + i * 0.9)) * 12.0 - hi * 16.0
                ui.panel(bx, by, bw, bh, tint=bc, a=kb, r=30, strength=0.76)
                glow.rrect(bx, by, bw, bh, 30, stroke=bc, sw=4.0 + hi * 3.0, a=kb * (0.55 + 0.45 * hi))
                _draw_badge_icon(ui, i, bx + bw / 2, by + 76, t, kb)
                ui.text(label, bx + bw / 2, by + 162, 34, WHITE, a=kb, weight=800, align="c")

        # ================= BEAT 6: SUPER EXPLORER FINALE BANNER (c6 -> end) =================
        k6 = app(t, c6, 0.5) * loop_fade
        if k6 > 0.01:
            bx, by, bw, bh = 240, 445, 1440, 210
            ui.panel(bx, by, bw, bh, tint=MINT, a=k6, r=42, strength=0.80)
            glow.rrect(bx, by, bw, bh, 42, stroke=MINT, sw=5.0, a=k6 * 0.85)
            ui.text("IVY SPROUTS - SUPER EXPLORER!", 960, by + 104, 62, SUN, a=k6, weight=800, align="c")
            ui.text("See You Next Adventure! Bye-Bye!", 960, by + 168, 38, MINT, a=k6, weight=700, align="c")
