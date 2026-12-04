"""Episode 3 s01: Shape Hunt Express! Animated Choo-Choo Train, 4 giant smiling
cartoon shapes (Circle, Triangle, Square, Star), interactive countdown game, and
rainbow confetti celebration!"""
import math
import numpy as np
import skia
from render import Scene
from engine.ui import W, H, sm, app, back, pulse, clamp, col, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

SKY = (0.28, 0.78, 1.00)
SUN = (1.00, 0.84, 0.22)
MINT = (0.45, 0.95, 0.56)
PINK = (1.00, 0.48, 0.78)
ORANGE = (1.00, 0.56, 0.16)
RED = (1.00, 0.32, 0.34)
PURPLE = (0.72, 0.56, 1.00)
CRUST = (0.86, 0.58, 0.24)
DARK = (0.06, 0.08, 0.14)
RAINBOW = [ORANGE, SUN, SKY, PINK, MINT, PURPLE]


def _star_pts(cx, cy, r_out, r_in, n=5, rot=0.0):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        ang = rot - math.pi / 2 + i * math.pi / n
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _draw_sparkle(ui, glow, cx, cy, r, color, a=1.0, rot=0.0, n=5):
    if a <= 0.005 or r <= 1.0:
        return
    pts = _star_pts(cx, cy, r, r * 0.44, n=n, rot=rot)
    glow.poly(pts, color=color, a=a * 0.55, sw=3.5, closed=True, fill=color, fa=a * 0.35)
    ui.poly(pts, color=WHITE, a=a * 0.9, sw=2.0, closed=True, fill=color, fa=a)


def _draw_cute_face(ui, cx, cy, sc, t, seed=0.0, a=1.0, excited=False):
    """Adorable kawaii blinking eyes, rosy cheeks, and big happy smile."""
    if a <= 0.01:
        return
    bp = 3.1 + (seed % 1.3)
    bt = (t + seed) % bp
    blink = math.sin(math.pi * bt / 0.14) if bt < 0.14 else 0.0
    for sgn in (-1, 1):
        ex = cx + sgn * 32 * sc
        ey = cy - 10 * sc
        er = 13.5 * sc
        if blink > 0.65:
            ui.arc(ex, ey + 3 * sc, er, 200, 340, DARK, a=a, sw=5.0 * sc)
        else:
            ui.circle(ex, ey, er, fill=DARK, a=a)
            ui.circle(ex - 4.0 * sc, ey - 4.5 * sc, 4.6 * sc, fill=WHITE, a=a)
            ui.circle(ex + 3.5 * sc, ey + 4.0 * sc, 2.2 * sc, fill=WHITE, a=a * 0.85)
        # Rosy pink cheeks
        ui.circle(cx + sgn * 50 * sc, cy + 12 * sc, 11.5 * sc, fill=PINK, a=a * 0.6)

    if excited:
        # Big open D-smile!
        c = ui.c
        p = skia.Path()
        p.moveTo(cx - 24 * sc, cy + 12 * sc)
        p.lineTo(cx + 24 * sc, cy + 12 * sc)
        p.quadTo(cx, cy + 52 * sc, cx - 24 * sc, cy + 12 * sc)
        p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col((0.42, 0.10, 0.16), a)))
        c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(DARK, a), Style=skia.Paint.kStroke_Style, StrokeWidth=4.5 * sc))
        ui.circle(cx, cy + 28 * sc, 9 * sc, fill=PINK, a=a * 0.85)
    else:
        ui.arc(cx, cy + 8 * sc, 22 * sc, 18, 162, DARK, a=a, sw=5.2 * sc)


def _draw_circle_hero(ui, glow, cx, cy, r, t, a=1.0, excited=False):
    """Spinning bright orange CIRCLE like a sunny beach ball with a smiling face!"""
    if a <= 0.01 or r <= 1.0:
        return
    glow.circle(cx, cy, r + 8, fill=ORANGE, a=a * 0.35, stroke=SUN, sw=5.0)
    # Clip rotating beach-ball stripes inside the circle
    c = ui.c
    c.save()
    clip = skia.Path()
    clip.addCircle(cx, cy, r)
    c.clipPath(clip, True)
    ui.circle(cx, cy, r, fill=ORANGE, a=a)

    # 6 rotating beach-ball wedges
    rot = t * 1.6
    wedge_cols = [ORANGE, SUN, WHITE, ORANGE, (1.0, 0.42, 0.30), SUN]
    for i in range(6):
        a0 = rot + i * (math.pi / 3)
        a1 = a0 + math.pi / 3
        p = skia.Path()
        p.moveTo(cx, cy)
        for step in range(9):
            ang = a0 + (a1 - a0) * step / 8
            p.lineTo(cx + (r + 6) * math.cos(ang), cy + (r + 6) * math.sin(ang))
        p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(wedge_cols[i], a * 0.82)))
    # Warm orange center sheen so the cute face reads with crisp contrast
    ui.circle(cx, cy, r * 0.62, fill=ORANGE, a=a * 0.86)
    ui.circle(cx - r * 0.28, cy - r * 0.30, r * 0.16, fill=WHITE, a=a * 0.45)
    c.restore()

    ui.circle(cx, cy, r, stroke=WHITE, sw=5.5, a=a)
    _draw_cute_face(ui, cx, cy + r * 0.04, r / 135.0, t, seed=0.4, a=a, excited=excited)


def _draw_triangle_hero(ui, glow, cx, cy, r, t, a=1.0, show_corners=False, corner_t=None, excited=False):
    """Pointy sunny yellow TRIANGLE like a yummy pizza slice with 3 pulsing numbered corners!"""
    if a <= 0.01 or r <= 1.0:
        return
    top = (cx, cy - r * 1.02)
    bl = (cx - r * 1.06, cy + r * 0.78)
    br = (cx + r * 1.06, cy + r * 0.78)
    pts = [top, br, bl]

    glow.poly(pts, color=SUN, a=a * 0.65, sw=8.0, closed=True, fill=SUN, fa=a * 0.32)
    ui.poly(pts, color=WHITE, a=a, sw=6.0, closed=True, fill=SUN, fa=a)

    # Golden pizza crust along bottom edge + cute pepperoni slices!
    ui.line(bl[0] + 10, bl[1] - 4, br[0] - 10, br[1] - 4, CRUST, a=a, sw=max(12.0, r * 0.14))
    pep = [
        (cx - r * 0.42, cy + r * 0.44, r * 0.11),
        (cx + r * 0.45, cy + r * 0.42, r * 0.11),
        (cx, cy - r * 0.44, r * 0.10),
    ]
    for px, py, pr in pep:
        ui.circle(px, py, pr, fill=RED, a=a * 0.85, stroke=(0.75, 0.18, 0.18), sw=2.0)

    # Smiling face in the cheesy center
    _draw_cute_face(ui, cx, cy + r * 0.12, r / 145.0, t, seed=1.7, a=a, excited=excited)

    # 3 pulsing numbered corner badges (1, 2, 3)!
    if show_corners:
        verts = [
            (top[0], top[1] - 16, "1", PINK,   0),
            (br[0] + 18, br[1] + 10, "2", SKY,  1),
            (bl[0] - 18, bl[1] + 10, "3", MINT, 2),
        ]
        for vx, vy, num, vc, idx in verts:
            # Pulse in sequence when corner_t is provided (e.g. "one, two, three")
            p_boost = 0.0
            vis = 1.0
            if corner_t is not None:
                ct = corner_t[idx]
                vis = sm(t, ct - 0.15, ct + 0.15)
                p_boost = pulse(t, ct, 0.65)
            else:
                p_boost = 0.5 + 0.5 * math.sin(t * 5.0 + idx * 2.0)
            if vis <= 0.01:
                continue
            cr = (28 + 12 * p_boost) * clamp(r / 150.0, 0.65, 1.3)
            glow.circle(vx, vy, cr + 8, stroke=vc, sw=5.0, a=a * vis * 0.85)
            ui.circle(vx, vy, cr, fill=vc, a=a * vis, stroke=WHITE, sw=3.5)
            ui.text(num, vx, vy + cr * 0.42, cr * 1.15, DARK, a=a * vis, weight=800, align="c")


def _draw_square_hero(ui, glow, cx, cy, r, t, a=1.0, glow_sides=False, excited=False):
    """Bouncy sky-blue SQUARE like a birthday gift box with ribbon bow & 4 glowing sides!"""
    if a <= 0.01 or r <= 1.0:
        return
    s = r * 1.78
    x0, y0 = cx - s / 2, cy - s / 2
    glow.rrect(x0 - 4, y0 - 4, s + 8, s + 8, 22, stroke=SKY, sw=7.0, a=a * 0.65)
    ui.rrect(x0, y0, s, s, 20, fill=SKY, a=a, stroke=WHITE, sw=5.5)

    # Pink gift ribbon stripes (vertical & horizontal)
    rw = s * 0.17
    ui.rrect(cx - rw / 2, y0 + 3, rw, s - 6, 4, fill=PINK, a=a * 0.88)
    ui.rrect(x0 + 3, cy - rw / 2, s - 6, rw, 4, fill=PINK, a=a * 0.88)

    # Cute puffy pink ribbon bow on top!
    bow_y = y0 - r * 0.08
    ui.circle(cx - r * 0.30, bow_y - r * 0.14, r * 0.24, fill=PINK, a=a, stroke=WHITE, sw=3.5)
    ui.circle(cx + r * 0.30, bow_y - r * 0.14, r * 0.24, fill=PINK, a=a, stroke=WHITE, sw=3.5)
    ui.circle(cx, bow_y - r * 0.06, r * 0.15, fill=SUN, a=a, stroke=WHITE, sw=3.0)

    # Clean sky-blue face medallion in center so cute face is super legible!
    ui.circle(cx, cy + r * 0.05, r * 0.58, fill=SKY, a=a * 0.94)
    _draw_cute_face(ui, cx, cy + r * 0.05, r / 145.0, t, seed=2.9, a=a, excited=excited)

    # 4 glowing equal sides pulsing sequentially!
    if glow_sides:
        sides = [
            ((x0, y0), (x0 + s, y0)),
            ((x0 + s, y0), (x0 + s, y0 + s)),
            ((x0 + s, y0 + s), (x0, y0 + s)),
            ((x0, y0 + s), (x0, y0)),
        ]
        for idx, (p0, p1) in enumerate(sides):
            ph = 0.5 + 0.5 * math.sin(t * 4.5 - idx * 1.57)
            glow.line(p0[0], p0[1], p1[0], p1[1], SUN, a=a * (0.4 + 0.6 * ph), sw=8.0 + 5.0 * ph)
            ui.line(p0[0], p0[1], p1[0], p1[1], WHITE, a=a * (0.6 + 0.4 * ph), sw=4.0)


def _draw_star_hero(ui, glow, cx, cy, r, t, a=1.0, excited=False):
    """Sparkly golden STAR with twinkling rays & adorable smiling face!"""
    if a <= 0.01 or r <= 1.0:
        return
    # Twinkling golden rays behind the star
    ray_rot = t * 0.7
    for i in range(10):
        ang = ray_rot + i * (math.pi / 5)
        r0 = r * 0.85
        r1 = r * (1.28 + 0.18 * math.sin(t * 6.0 + i * 1.1))
        glow.line(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                  cx + r1 * math.cos(ang), cy + r1 * math.sin(ang),
                  SUN, a=a * 0.75, sw=6.0)
        ui.line(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                cx + r1 * math.cos(ang), cy + r1 * math.sin(ang),
                WHITE, a=a * 0.7, sw=2.5)

    wiggle = math.sin(t * 3.8) * 0.08
    pts = _star_pts(cx, cy, r * 1.12, r * 0.54, n=5, rot=wiggle)
    glow.poly(pts, color=SUN, a=a * 0.75, sw=8.0, closed=True, fill=SUN, fa=a * 0.42)
    ui.poly(pts, color=WHITE, a=a, sw=5.5, closed=True, fill=SUN, fa=a)

    _draw_cute_face(ui, cx, cy + r * 0.08, r / 155.0, t, seed=4.2, a=a, excited=excited)

    # Orbiting mini twinkle sparkles
    for i in range(4):
        ang = -t * 1.4 + i * math.pi / 2 + 0.4
        sx = cx + math.cos(ang) * r * 1.18
        sy = cy + math.sin(ang) * r * 1.02
        _draw_sparkle(ui, glow, sx, sy, r * 0.14, WHITE, a=a * 0.9, rot=t * 3.0 + i, n=4)


def _draw_wheel(ui, cx, cy, r, angle, a=1.0):
    ui.circle(cx, cy, r, fill=(0.20, 0.24, 0.34), a=a, stroke=SUN, sw=5.0)
    for i in range(4):
        ang = angle + i * math.pi / 2
        ui.line(cx - (r - 4) * math.cos(ang), cy - (r - 4) * math.sin(ang),
                cx + (r - 4) * math.cos(ang), cy + (r - 4) * math.sin(ang),
                WHITE, a=a * 0.85, sw=3.0)
    ui.circle(cx, cy, r * 0.28, fill=RED, a=a, stroke=WHITE, sw=2.0)


def _draw_train(ui, glow, lead_x, track_y, t, a=1.0, active_idx=-1):
    """Draw the animated Choo-Choo Shape Express train rolling along tracks!
    lead_x is the front nose of the locomotive (faces RIGHT)."""
    if a <= 0.01:
        return
    # Wooden railroad track + scrolling ties!
    ui.line(40, track_y, 1880, track_y, (0.58, 0.64, 0.76), a=a * 0.85, sw=7.0)
    ui.line(40, track_y + 12, 1880, track_y + 12, (0.42, 0.30, 0.20), a=a * 0.8, sw=6.0)
    tie_off = (t * 140.0) % 56.0
    for tx in range(int(40 - tie_off), 1890, 56):
        if 40 <= tx <= 1880:
            ui.rrect(tx, track_y + 4, 22, 14, 3, fill=(0.50, 0.34, 0.20), a=a * 0.85)

    chug = abs(math.sin(t * 9.5)) * 4.5
    wheel_ang = t * 6.5
    base_y = track_y - 24 - chug

    # 4 colorful flatbed train cars behind the locomotive (right-to-left: Circle, Triangle, Square, Star)
    car_w = 152
    car_gap = 20
    car_cols = [ORANGE, SUN, SKY, PURPLE]
    for i in range(4):
        cx_car = lead_x - 220 - car_gap - car_w - i * (car_w + car_gap)
        if cx_car + car_w < -60 or cx_car > W + 80:
            continue
        # Coupling bar
        ui.line(cx_car + car_w, base_y - 14, cx_car + car_w + car_gap + 8, base_y - 14, SUN, a=a, sw=6.0)
        # Car bed
        cc = car_cols[i]
        hi = 1.0 if i == active_idx else 0.0
        if hi > 0.5:
            glow.rrect(cx_car - 4, base_y - 42, car_w + 8, 42, 12, stroke=SUN, sw=5.0, a=a * 0.8)
        ui.rrect(cx_car, base_y - 38, car_w, 36, 10, fill=cc, a=a, stroke=WHITE, sw=3.0)
        # Wheels
        _draw_wheel(ui, cx_car + 36, track_y - 18, 20, wheel_ang, a=a)
        _draw_wheel(ui, cx_car + car_w - 36, track_y - 18, 20, wheel_ang, a=a)
        # Cute mini shape passenger riding in each car!
        mx = cx_car + car_w / 2
        my = base_y - 68 - abs(math.sin(t * 5.0 + i * 1.4)) * 7
        if i == 0:
            ui.circle(mx, my, 28, fill=ORANGE, a=a, stroke=WHITE, sw=2.5)
        elif i == 1:
            ui.poly([(mx, my - 30), (mx + 30, my + 24), (mx - 30, my + 24)],
                    color=WHITE, a=a, sw=2.5, closed=True, fill=SUN, fa=a)
        elif i == 2:
            ui.rrect(mx - 25, my - 25, 50, 50, 7, fill=SKY, a=a, stroke=WHITE, sw=2.5)
        else:
            ui.poly(_star_pts(mx, my, 32, 15, 5, t * 1.2), color=WHITE, a=a, sw=2.5, closed=True, fill=SUN, fa=a)
        _draw_cute_face(ui, mx, my + 2, 0.26, t, seed=i * 1.3, a=a)

    # Locomotive Engine (front right, x = lead_x - 220 .. lead_x)
    lx = lead_x - 220
    if lx < W + 240 and lead_x > -80:
        # Puffing white steam clouds from smokestack!
        stack_x = lx + 166
        stack_y = base_y - 134
        for p_i in range(6):
            age = ((t * 1.35 + p_i * 0.167) % 1.0)
            px = stack_x - age * 145 - math.sin(t * 4.0 + p_i) * 8
            py = stack_y - 16 - age * 105
            pr = 14 + age * 28
            pa = (1.0 - age) * 0.78 * a
            ui.circle(px, py, pr, fill=WHITE, a=pa)

        # Smokestack
        ui.rrect(stack_x - 16, stack_y, 32, 48, 8, fill=(0.24, 0.28, 0.40), a=a, stroke=WHITE, sw=3.0)
        ui.rrect(stack_x - 24, stack_y - 10, 48, 16, 7, fill=SUN, a=a, stroke=WHITE, sw=2.5)

        # Cab (back left of engine)
        ui.rrect(lx + 4, base_y - 132, 92, 126, 14, fill=SKY, a=a, stroke=WHITE, sw=3.5)
        ui.rrect(lx - 4, base_y - 144, 108, 18, 9, fill=RED, a=a, stroke=WHITE, sw=2.5)
        # Cab window
        ui.rrect(lx + 22, base_y - 114, 56, 48, 10, fill=SUN, a=a * 0.9, stroke=WHITE, sw=2.5)

        # Boiler body (front right)
        ui.rrect(lx + 86, base_y - 96, 124, 90, 20, fill=RED, a=a, stroke=WHITE, sw=3.5)
        ui.rrect(lx + 92, base_y - 62, 112, 14, 6, fill=SUN, a=a)

        # Cowcatcher at nose
        cow = [(lx + 206, base_y - 36), (lx + 244, base_y - 4), (lx + 206, base_y - 4)]
        ui.poly(cow, color=WHITE, a=a, sw=3.0, closed=True, fill=SUN, fa=a)

        # Glowing headlight beam!
        glow.circle(lx + 214, base_y - 68, 22, fill=SUN, a=a * 0.75)
        ui.circle(lx + 212, base_y - 68, 12, fill=WHITE, a=a)

        # Cute smiling face on engine boiler!
        _draw_cute_face(ui, lx + 150, base_y - 52, 0.34, t, seed=5.5, a=a)

        # Engine wheels (one big drive wheel + two front wheels)
        _draw_wheel(ui, lx + 46, track_y - 24, 28, wheel_ang, a=a)
        _draw_wheel(ui, lx + 124, track_y - 19, 22, wheel_ang * 1.25, a=a)
        _draw_wheel(ui, lx + 184, track_y - 19, 22, wheel_ang * 1.25, a=a)


class S(Scene):
    tail = 1.2
    trail = 0.45
    energy = 0.88
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate(RAINBOW):
            cols[i::len(RAINBOW)] = np.array(c) * 1.45

        sw.key(self.at(0.0), 1.0, stars=SW.ring(960, 520, 760, SW.NS, thick=65, seed=10),
               dust=SW.cloud(SW.ND, 11), scol=cols * 0.75, ssize=2.4,
               dcol=(0.05, 0.10, 0.18), dsize=1.1, wob=7.0)
        sw.key(self.at("c1", 0.0), 0.9, stars=SW.ring(960, 480, 680, SW.NS, thick=60, seed=12),
               scol=(1.25, 0.75, 0.30), ssize=2.6, wob=8.0)
        sw.key(self.at("c2", 0.0), 0.9, stars=SW.ring(960, 480, 680, SW.NS, thick=60, seed=13),
               scol=(1.30, 1.05, 0.32), ssize=2.6, wob=8.0)
        sw.key(self.at("c3", 0.0), 0.9, stars=SW.ring(960, 480, 680, SW.NS, thick=60, seed=14),
               scol=(0.40, 0.95, 1.30), ssize=2.6, wob=8.0)
        sw.key(self.at("c4", 0.0), 0.9, stars=SW.ring(960, 460, 590, SW.NS, thick=85, seed=15),
               scol=(1.35, 1.15, 0.40), ssize=3.0, wob=9.5)
        sw.key(self.at("c5", 0.0), 0.9, stars=SW.ring(960, 540, 780, SW.NS, thick=65, seed=16),
               scol=cols * 0.80, ssize=2.5, wob=7.5)
        sw.key(self.at("c6", 0.0), 0.8, stars=SW.cloud(SW.NS, 18, 40),
               scol=cols * 1.25, ssize=3.5, wob=16.0, stag=0.25)

    def ivy(self, t):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        st = move(t, [
            (0.0,       180,  995, 340, "ivy_explain", False),
            (c1 - 0.15, 200,  735, 355, "ivy_point",   False),
            (c2 - 0.15, 1720, 735, 355, "ivy_point",   True),
            (c3 - 0.15, 200,  735, 355, "ivy_peace",   False),
            (c4 - 0.15, 1720, 735, 355, "ivy_explain", True),
            (c5 - 0.15, 175,  1030, 305, "ivy_explain", False),
            (c6 - 0.10, 1590, 985, 420, "ivy_thumb",   True),
        ], dur=0.82, hop_h=66.0)
        # Extra joyful hop during c6 celebration!
        if t > c6:
            st["hop"] = st.get("hop", 0.0) + abs(math.sin((t - c6) * 6.5)) * 42.0 * sm(t, c6, c6 + 0.35)
        return st

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # ---------- Top Prompt Banner (y = 108..188, cleanly below chapter chrome) ----------
        prompt, pcol = "Choo-Choo! Here Comes the Shape Express!", SUN
        if t >= c6:
            prompt, pcol = "TRIANGLE! Woohoo! You Found It!", MINT
        elif t >= c5:
            prompt, pcol = "Quick Game! Which shape has 3 pointy corners?", SUN
        elif t >= c4:
            prompt, pcol = "Sparkly Golden STAR!", SUN
        elif t >= c3:
            prompt, pcol = "Bouncy Blue SQUARE - 4 Equal Sides!", SKY
        elif t >= c2:
            prompt, pcol = "Pointy Yellow TRIANGLE - 3 Corners!", SUN
        elif t >= c1:
            prompt, pcol = "Round Orange CIRCLE - Spinning Beach Ball!", ORANGE

        ka = app(t, 0.2, 0.45)
        ui.panel(210, 108, 1500, 82, tint=pcol, a=ka * 0.92, r=28)
        glow.rrect(210, 108, 1500, 82, 28, stroke=pcol, sw=3.5, a=ka * 0.55)
        ui.text(prompt, 960, 165, 42, pcol, a=ka, weight=800, align="c", max_w=1440)

        # ---------- Animated Choo-Choo Train along bottom (0..c5, rolls off right at c5) ----------
        train_a = app(t, 0.1, 0.4) * (1.0 - sm(t, c5 + 0.5, c5 + 1.0))
        if train_a > 0.01:
            # Roll in from left (0..c1), chug along station (c1..c5), then roll smoothly off right!
            roll_in = sm(t, 0.0, c1 - 0.1)
            roll_out = sm(t, c5 - 0.15, c5 + 0.9)
            lead_x = 420 + 1020 * roll_in + math.sin(t * 1.4) * 28 + 1450 * roll_out
            active_car = 0 if c1 <= t < c2 else 1 if c2 <= t < c3 else 2 if c3 <= t < c4 else 3 if c4 <= t < c5 else -1
            _draw_train(ui, glow, lead_x, 965, t, a=train_a, active_idx=active_car)

            # Big welcome train title during intro (0..c1)
            k_intro = app(t, 0.3, 0.45) * (1.0 - sm(t, c1 - 0.2, c1 + 0.15))
            if k_intro > 0.01:
                yb = 450 + math.sin(t * 4.5) * 10
                glow.rrect(510, yb - 95, 900, 190, 48, stroke=SUN, sw=6.0, a=k_intro * 0.75)
                ui.panel(510, yb - 95, 900, 190, tint=ORANGE, a=k_intro * 0.92, r=48)
                ui.text("SHAPE EXPRESS!", 960, yb + 12, 92, SUN, a=k_intro, weight=800, align="c")
                ui.text("Choo-Choo! All Aboard!", 960, yb + 72, 42, WHITE, a=k_intro, weight=700, align="c")

        # ---------- c1..c4: Giant Cartoon Shape Spotlight Showcase (center stage x=430..1490, y=215..735) ----------
        def _draw_spotlight_card(t0, t1, accent, title, sub, draw_fn):
            k_in = app(t, t0, 0.42)
            k_out = 1.0 - sm(t, t1 - 0.18, t1 + 0.18)
            k = k_in * k_out
            if k <= 0.01:
                return
            sc = back(k_in)
            cx, cy = 960, 472
            cw, ch = 1040 * sc, 500 * sc
            ui.panel(cx - cw / 2, cy - ch / 2, cw, ch, tint=accent, a=k * 0.92, r=42)
            glow.rrect(cx - cw / 2, cy - ch / 2, cw, ch, 42, stroke=accent, sw=5.5, a=k * 0.75)

            # Giant shape on the left-center of card (cx - 210)
            bob = math.sin(t * 4.2) * 10
            draw_fn(cx - 215, cy + bob, 168 * sc, k)

            # Big bold shape name + fun descriptor on right-center of card (cx + 225)
            ui.text(title, cx + 220, cy - 10, 86 * sc, accent, a=k, weight=800, align="c")
            ui.rrect(cx + 35, cy + 28, 370 * sc, 64 * sc, 32, fill=accent, a=k * 0.22, stroke=accent, sw=2.5)
            ui.text(sub, cx + 220, cy + 72, 34 * sc, WHITE, a=k, weight=700, align="c")

        # c1: CIRCLE
        _draw_spotlight_card(
            c1, c2, ORANGE, "CIRCLE", "Sunny Beach Ball!",
            lambda x, y, r, k: _draw_circle_hero(ui, glow, x, y, r, t, a=k)
        )

        # c2: TRIANGLE (with 3 pulsing numbered corners synced to "one, two, three"!)
        _draw_spotlight_card(
            c2, c3, SUN, "TRIANGLE", "3 Pointy Corners!",
            lambda x, y, r, k: _draw_triangle_hero(
                ui, glow, x, y + 12, r * 0.94, t, a=k,
                show_corners=True, corner_t=(c2 + 2.25, c2 + 2.85, c2 + 3.30)
            )
        )

        # c3: SQUARE (birthday gift box with 4 glowing sides!)
        _draw_spotlight_card(
            c3, c4, SKY, "SQUARE", "4 Equal Sides!",
            lambda x, y, r, k: _draw_square_hero(ui, glow, x, y + 12, r * 0.88, t, a=k, glow_sides=True)
        )

        # c4: STAR (twinkling rays!)
        _draw_spotlight_card(
            c4, c5, SUN, "STAR", "Twinkling in the Sky!",
            lambda x, y, r, k: _draw_star_hero(ui, glow, x, y, r * 0.94, t, a=k)
        )

        # ---------- c5: Interactive Game! All 4 shapes wiggle side-by-side + 3..2..1 countdown ----------
        k5_in = app(t, c5, 0.45)
        k5_out = 1.0 - sm(t, c6 - 0.12, c6 + 0.25)
        k5 = k5_in * k5_out
        if k5 > 0.01:
            cards = [
                ("CIRCLE",   ORANGE, 375,  "circle"),
                ("TRIANGLE", SUN,    765,  "triangle"),
                ("SQUARE",   SKY,    1155, "square"),
                ("STAR",     SUN,    1545, "star"),
            ]
            for idx, (lbl, cc, cx, kind) in enumerate(cards):
                kc = app(t, c5 + idx * 0.12, 0.40)
                if kc <= 0.01:
                    continue
                sc = back(kc)
                wiggle_y = math.sin(t * 5.2 + idx * 1.6) * 12
                cw, ch = 345 * sc, 385 * sc
                cy = 445 + wiggle_y

                ui.panel(cx - cw / 2, cy - ch / 2, cw, ch, tint=cc, a=k5 * kc * 0.92, r=34)
                glow.rrect(cx - cw / 2, cy - ch / 2, cw, ch, 34, stroke=cc, sw=4.0, a=k5 * kc * 0.65)

                sy = cy - 35
                sr = 104 * sc
                if kind == "circle":
                    _draw_circle_hero(ui, glow, cx, sy, sr, t, a=k5 * kc)
                elif kind == "triangle":
                    _draw_triangle_hero(ui, glow, cx, sy + 10, sr * 0.96, t, a=k5 * kc, show_corners=False)
                elif kind == "square":
                    _draw_square_hero(ui, glow, cx, sy + 12, sr * 0.88, t, a=k5 * kc, glow_sides=False)
                else:
                    _draw_star_hero(ui, glow, cx, sy, sr * 0.92, t, a=k5 * kc)

                ui.text(lbl, cx, cy + 150 * sc, 38 * sc, WHITE, a=k5 * kc, weight=800, align="c")

            # Big bouncing 3... 2... 1... countdown circle at bottom center (cx=960, cy=835)
            # Word timings relative to c5: "Three..." +4.24, "two..." +5.28, "one..." +6.12
            cd_cx, cd_cy = 960, 835
            if t < c5 + 4.15:
                # "Point to it!" bouncy prompt pill before countdown starts
                kp = app(t, c5 + 1.8, 0.4)
                if kp > 0.01:
                    yb = cd_cy + math.sin(t * 6.0) * 8
                    ui.rrect(cd_cx - 240, yb - 46, 480, 92, 46, fill=PINK, a=k5 * kp)
                    glow.rrect(cd_cx - 240, yb - 46, 480, 92, 46, stroke=PINK, sw=5.0, a=k5 * kp * 0.8)
                    ui.text("POINT TO IT!", cd_cx, yb + 18, 52, DARK, a=k5 * kp, weight=800, align="c")
            else:
                if t >= c5 + 6.05:
                    cnum, ct0, ccol = "1", c5 + 6.05, MINT
                    frac = 1.0 - clamp((t - ct0) / 0.75)
                elif t >= c5 + 5.20:
                    cnum, ct0, ccol = "2", c5 + 5.20, PINK
                    frac = 1.0 - clamp((t - ct0) / 0.85)
                else:
                    cnum, ct0, ccol = "3", c5 + 4.15, SUN
                    frac = 1.0 - clamp((t - ct0) / 1.05)

                sc_c = back(app(t, ct0, 0.22)) * (1.0 + 0.08 * math.sin((t - ct0) * 12.0))
                cr = 92 * sc_c
                glow.circle(cd_cx, cd_cy, cr + 10, stroke=ccol, sw=7.0, a=k5 * 0.8)
                ui.circle(cd_cx, cd_cy, cr, fill=(0.06, 0.09, 0.16), a=k5 * 0.94, stroke=(0.25, 0.30, 0.45), sw=10.0)
                ui.arc(cd_cx, cd_cy, cr, -90, -90 + 360 * frac, ccol, a=k5, sw=12.0)
                ui.text(cnum, cd_cx, cd_cy + 42 * sc_c, 118 * sc_c, ccol, a=k5, weight=800, align="c")

        # ---------- c6: CONFETTI CELEBRATION! Triangle zooms up glowing gold! ----------
        k6 = app(t, c6, 0.42)
        if k6 > 0.01:
            sc6 = back(k6)
            bob6 = math.sin((t - c6) * 6.0) * 14

            # Golden radiant aura behind winning Triangle
            tri_cx, tri_cy = 840, 470 + bob6
            glow.circle(tri_cx, tri_cy, 265 * sc6, fill=SUN, a=k6 * 0.30)
            for i in range(12):
                ang = t * 1.1 + i * (math.pi / 6)
                glow.line(tri_cx + 150 * math.cos(ang), tri_cy + 150 * math.sin(ang),
                          tri_cx + 285 * math.cos(ang), tri_cy + 285 * math.sin(ang),
                          SUN, a=k6 * 0.65, sw=7.0)

            # Exploding rainbow confetti stars & ribbons behind banners (keeps text 100% crisp!)
            dt6 = t - c6
            for i in range(36):
                ang = (i * 2.39996) + 0.3
                speed = 240 + (i % 5) * 115
                cx_p = 840 + math.cos(ang) * speed * min(dt6, 1.35) + math.sin(t * 3.5 + i) * 24
                cy_p = 470 + math.sin(ang) * speed * min(dt6, 1.35) + 120 * (dt6 ** 1.6)
                cy_p = ((cy_p - 210) % 830) + 210
                if 20 < cx_p < 1900:
                    cc = RAINBOW[i % len(RAINBOW)]
                    if i % 2 == 0:
                        _draw_sparkle(ui, glow, cx_p, cy_p, 16 + (i % 3) * 6, cc,
                                      a=k6 * 0.92, rot=t * 4.0 + i, n=5)
                    else:
                        ui.rrect(cx_p - 12, cy_p - 6, 24, 12, 4, fill=cc, a=k6 * 0.92)

            # Giant celebrating Triangle with pulsing 1, 2, 3 corners & excited smile!
            _draw_triangle_hero(ui, glow, tri_cx, tri_cy + 12, 205 * sc6, t, a=k6,
                                show_corners=True, corner_t=None, excited=True)

            # Giant golden "TRIANGLE!" celebration banner below
            by = 825 + math.sin((t - c6) * 5.0) * 8
            glow.rrect(410, by - 78, 860, 156, 48, stroke=SUN, sw=7.0, a=k6 * 0.9)
            ui.panel(410, by - 78, 860, 156, tint=SUN, a=k6 * 0.95, r=48)
            ui.text("TRIANGLE!", 840, by + 18, 96 * sc6, SUN, a=k6, weight=800, align="c")
            ui.text("1, 2, 3 Pointy Corners!", 840, by + 64, 34, WHITE, a=k6, weight=700, align="c")
