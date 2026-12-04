"""Episode 3 s04: Opposites Playground! BIG Elephant vs SMALL Mouse, FAST Rocket vs SLOW Turtle, UP Balloon vs DOWN Parachute."""
import math
import numpy as np
import skia
from render import Scene
from engine.ui import W, H, sm, app, pulse, mix, col, clamp, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

SKY = (0.35, 0.86, 1.00)
BLUE = (0.28, 0.62, 1.00)
SUN = (1.00, 0.84, 0.26)
ORANGE = (1.00, 0.56, 0.20)
RED = (1.00, 0.34, 0.36)
MINT = (0.42, 0.94, 0.54)
GREEN = (0.26, 0.78, 0.42)
PINK = (1.00, 0.52, 0.78)
PURP = (0.72, 0.56, 1.00)
DARK = (0.10, 0.12, 0.18)


def _perimeter_ring(n, seed=40):
    """Bright perimeter-framed star field so center cartoons & text pop cleanly."""
    g = np.random.default_rng(seed)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + g.uniform(-0.01, 0.01, n)
    rx = 910 + g.normal(0, 55, n)
    ry = 505 + g.normal(0, 42, n)
    return np.stack([960 + rx * np.cos(a), 540 + ry * np.sin(a)], 1).astype("f4")


def _draw_elephant(ui, glow, cx, cy, t, k, stomp_active):
    """Huge stomping blue elephant with flapping ears, swinging trunk & dust puffs."""
    c = ui.c
    stomp = abs(math.sin(t * 5.2)) if stomp_active > 0.1 else 0.0
    bob = -stomp * 14.0
    by = cy + bob
    ear_flap = math.sin(t * 6.5) * 14.0
    trunk_sway = math.sin(t * 4.2) * 26.0

    # Soft blue glow behind elephant
    glow.circle(cx, by - 10, 165, fill=SKY, a=k * 0.22)

    # Stomping dust puffs under feet
    if stomp_active > 0.1:
        puff_k = max(0.0, 1.0 - stomp * 1.4)
        if puff_k > 0.05:
            for side in (-1, 1):
                for j in range(3):
                    px = cx + side * (78 + j * 24 + (1 - puff_k) * 18)
                    py = cy + 128 - j * 5 - (1 - puff_k) * 14
                    ui.circle(px, py, (14 - j * 2) * puff_k, fill=(0.92, 0.96, 1.0), a=k * puff_k * 0.75)

    # Four chunky stomping legs
    leg_l = math.sin(t * 5.2) * 12.0 if stomp_active > 0.1 else 0.0
    leg_r = -leg_l
    for lx, dy, col_l in [
        (cx - 88, max(0.0, leg_l), (0.20, 0.48, 0.86)),
        (cx - 40, max(0.0, leg_r), BLUE),
        (cx + 42, max(0.0, leg_l), BLUE),
        (cx + 88, max(0.0, leg_r), (0.20, 0.48, 0.86)),
    ]:
        ui.rrect(lx - 22, by + 48 - dy, 44, 86, 18, fill=col_l, a=k)
        # Cute toenails
        for tn in (-10, 0, 10):
            ui.circle(lx + tn, by + 128 - dy, 5, fill=(0.88, 0.94, 1.0), a=k * 0.9)

    # Huge round body
    c.drawOval(skia.Rect.MakeXYWH(cx - 122, by - 78, 244, 178),
               skia.Paint(AntiAlias=True, Color4f=col(BLUE, k)))
    # Belly highlight
    c.drawOval(skia.Rect.MakeXYWH(cx - 72, by - 12, 144, 96),
               skia.Paint(AntiAlias=True, Color4f=col(SKY, k * 0.35)))

    # Big flapping ears!
    for side in (-1, 1):
        ex = cx + side * (112 + ear_flap * 0.6)
        ey = by - 56 - ear_flap * 0.25
        c.drawOval(skia.Rect.MakeXYWH(ex - 68, ey - 72, 136, 144),
                   skia.Paint(AntiAlias=True, Color4f=col((0.24, 0.56, 0.96), k)))
        c.drawOval(skia.Rect.MakeXYWH(ex - 42, ey - 46, 84, 92),
                   skia.Paint(AntiAlias=True, Color4f=col(PINK, k * 0.65)))

    # Big round head
    ui.circle(cx, by - 66, 84, fill=SKY, a=k)
    ui.circle(cx, by - 66, 84, stroke=(0.18, 0.42, 0.78), sw=3.5, a=k * 0.8)

    # Cute white tusks
    for side in (-1, 1):
        tp = skia.Path()
        tp.moveTo(cx + side * 28, by - 26)
        tp.quadTo(cx + side * 58, by - 6, cx + side * 46, by + 16)
        tp.quadTo(cx + side * 34, by + 2, cx + side * 20, by - 18)
        tp.close()
        ui.path(tp, color=None, fill=WHITE, fa=k)

    # Swinging curved trunk!
    trunk = skia.Path()
    trunk.moveTo(cx, by - 46)
    trunk.cubicTo(cx + trunk_sway * 0.35, by + 6,
                  cx + trunk_sway * 1.05, by + 56,
                  cx + trunk_sway * 1.25 + 24, by + 24)
    p_trunk = skia.Paint(AntiAlias=True, Color4f=col((0.26, 0.64, 1.0), k),
                         Style=skia.Paint.kStroke_Style, StrokeWidth=32,
                         StrokeCap=skia.Paint.kRound_Cap)
    c.drawPath(trunk, p_trunk)
    # Trunk tip highlight
    ui.circle(cx + trunk_sway * 1.25 + 24, by + 24, 13, fill=SKY, a=k)

    # Rosy cheeks
    ui.circle(cx - 50, by - 44, 14, fill=PINK, a=k * 0.6)
    ui.circle(cx + 50, by - 44, 14, fill=PINK, a=k * 0.6)

    # Big expressive eyes
    for side in (-1, 1):
        ex = cx + side * 34
        ey = by - 80
        ui.circle(ex, ey, 16, fill=WHITE, a=k)
        ui.circle(ex + side * 2, ey + 1, 9, fill=DARK, a=k)
        ui.circle(ex + side * 5, ey - 4, 4, fill=WHITE, a=k)


def _draw_mouse(ui, glow, cx, cy, t, k, squeak_active):
    """Tiny squeaking pink mouse with twitching whiskers, curly tail & squeak arcs."""
    c = ui.c
    hop = abs(math.sin(t * 7.5)) * (26.0 if squeak_active > 0.1 else 8.0)
    my = cy + 36 - hop

    # Tiny green grass pad underneath to emphasize how SMALL the mouse is!
    c.drawOval(skia.Rect.MakeXYWH(cx - 115, cy + 72, 230, 36),
               skia.Paint(AntiAlias=True, Color4f=col(MINT, k * 0.32)))

    glow.circle(cx, my, 78, fill=PINK, a=k * 0.28)

    # Curly wiggling tail to the right
    tpts = []
    for i in range(18):
        u = i / 17.0
        tx = cx + 38 + u * 82
        ty = my + 12 - math.sin(u * 5.4 + t * 7.0) * (16 * u + 4)
        tpts.append((tx, ty))
    ui.poly(tpts, color=(0.95, 0.42, 0.68), sw=5.5, a=k)

    # Tiny pink round ears
    for ex, ey, er in [(cx - 20, my - 34, 24), (cx + 12, my - 36, 22)]:
        ui.circle(ex, ey, er, fill=PINK, a=k)
        ui.circle(ex, ey, er * 0.56, fill=(1.0, 0.78, 0.88), a=k)

    # Small chubby pink body + pointy face (pointing left)
    c.drawOval(skia.Rect.MakeXYWH(cx - 48, my - 26, 96, 62),
               skia.Paint(AntiAlias=True, Color4f=col(PINK, k)))
    # Little pink feet
    ui.circle(cx - 22, my + 34, 9, fill=(0.96, 0.40, 0.66), a=k)
    ui.circle(cx + 18, my + 34, 9, fill=(0.96, 0.40, 0.66), a=k)

    # Pointy snout + shiny nose
    snout = skia.Path()
    snout.moveTo(cx - 32, my - 18)
    snout.lineTo(cx - 66, my + 4)
    snout.lineTo(cx - 28, my + 24)
    snout.close()
    ui.path(snout, color=None, fill=PINK, fa=k)
    ui.circle(cx - 66, my + 4, 8, fill=(0.92, 0.24, 0.52), a=k)

    # Cute shiny eye
    ui.circle(cx - 24, my - 4, 10, fill=DARK, a=k)
    ui.circle(cx - 21, my - 7, 3.5, fill=WHITE, a=k)

    # Twitching whiskers
    tw = math.sin(t * 14.0) * 6.0
    for ang_y in (-14, 0, 14):
        ui.line(cx - 58, my + 4, cx - 98, my + 4 + ang_y + tw * 0.5, WHITE, a=k * 0.85, sw=2.5)

    # Bouncing squeak sound arcs!
    for j in range(3):
        ph = (t * 2.6 + j * 0.33) % 1.0
        r = 18 + ph * 46
        aa = (1.0 - ph) * k * (0.95 if squeak_active > 0.1 else 0.45)
        ui.arc(cx - 72, my - 2, r, 145, 215, SUN, a=aa, sw=4.0)
        glow.arc(cx - 72, my - 2, r, 145, 215, SUN, a=aa * 0.6, sw=6.0)
    if squeak_active > 0.1:
        sq_y = my - 52 - abs(math.sin(t * 7.5)) * 12
        ui.text("SQUEAK!", cx - 95, sq_y, 26, SUN, a=k * 0.95, weight=800, align="c")


def _draw_rocket(ui, glow, cx, cy, t, k):
    """Bright red rocket ship zooming fast with flickering flame jet & speed lines."""
    c = ui.c
    zoom_x = math.sin(t * 4.8) * 42.0
    vib_y = math.sin(t * 24.0) * 3.5
    rx = cx + zoom_x + 25
    ry = cy + vib_y

    # Streaming horizontal speed lines!
    for i in range(9):
        lane = -125 + i * 32
        sx = cx + 230 - ((t * 780 + i * 137) % 540)
        slen = 55 + (i % 3) * 35
        ui.line(sx, cy + lane, sx - slen, cy + lane, SKY if i % 2 == 0 else WHITE, a=k * 0.52, sw=3.5)

    # Flickering orange + yellow + white flame jet!
    fl = 1.0 + 0.30 * math.sin(t * 36.0)
    fl2 = 1.0 + 0.25 * math.cos(t * 42.0)
    glow.circle(rx - 135, ry, 72 * fl, fill=ORANGE, a=k * 0.45)
    for col_f, length, spread in [
        (ORANGE, 145 * fl, 40),
        (SUN, 105 * fl2, 26),
        (WHITE, 62 * fl, 14),
    ]:
        fp = skia.Path()
        fp.moveTo(rx - 95, ry - spread)
        fp.lineTo(rx - 95 - length, ry)
        fp.lineTo(rx - 95, ry + spread)
        fp.close()
        ui.path(fp, color=None, fill=col_f, fa=k)

    # Yellow rocket fins
    for side in (-1, 1):
        fin = skia.Path()
        fin.moveTo(rx - 96, ry + side * 34)
        fin.lineTo(rx - 138, ry + side * 88)
        fin.lineTo(rx - 42, ry + side * 46)
        fin.close()
        ui.path(fin, color=None, fill=SUN, fa=k)

    # Red rocket fuselage
    body = skia.Path()
    body.moveTo(rx - 100, ry - 48)
    body.quadTo(rx + 20, ry - 68, rx + 142, ry)
    body.quadTo(rx + 20, ry + 68, rx - 100, ry + 48)
    body.close()
    ui.path(body, color=WHITE, sw=3.5, a=k * 0.8, fill=RED, fa=k)

    # White stripe on nose cone
    ui.rrect(rx - 98, ry - 44, 24, 88, 6, fill=SUN, a=k * 0.9)

    # Glowing blue porthole window
    ui.circle(rx + 14, ry, 34, fill=WHITE, a=k)
    ui.circle(rx + 14, ry, 25, fill=SKY, a=k)
    ui.circle(rx + 22, ry - 8, 8, fill=WHITE, a=k * 0.9)
    glow.circle(rx + 14, ry, 38, fill=SKY, a=k * 0.3)


def _draw_turtle(ui, glow, cx, cy, t, k):
    """Cute sleepy smiling green turtle creeping slowly along grass."""
    c = ui.c
    creep = math.sin(t * 0.65) * 48.0
    tx = cx + creep
    ty = cy + 28

    # Soft grassy ground
    ui.rrect(cx - 255, ty + 62, 510, 26, 13, fill=GREEN, a=k * 0.45)

    # Little stubby green legs paddling slowly
    step = math.sin(t * 2.2) * 8.0
    ui.circle(tx - 62 + step, ty + 52, 22, fill=MINT, a=k)
    ui.circle(tx + 54 - step, ty + 52, 22, fill=MINT, a=k)
    # Tiny tail on left
    tail = skia.Path()
    tail.moveTo(tx - 106, ty + 28)
    tail.lineTo(tx - 134, ty + 18)
    tail.lineTo(tx - 102, ty + 42)
    tail.close()
    ui.path(tail, color=None, fill=MINT, fa=k)

    # Cute bobbing head on right
    hx = tx + 118
    hy = ty + 10 + math.sin(t * 1.8) * 5.0
    ui.line(tx + 78, ty + 22, hx - 16, hy + 8, MINT, a=k, sw=26)
    ui.circle(hx, hy, 42, fill=MINT, a=k)
    # Rosy cheek
    ui.circle(hx + 10, hy + 12, 10, fill=PINK, a=k * 0.65)
    # Happy sleepy eye (gentle curved arc)
    ui.arc(hx + 12, hy - 6, 13, 195, 345, DARK, a=k, sw=4.5)
    # Gentle smile
    ui.arc(hx + 14, hy + 8, 16, 15, 130, DARK, a=k, sw=4.0)

    # Domed patterned turtle shell!
    shell = skia.Path()
    shell.moveTo(tx - 112, ty + 44)
    shell.cubicTo(tx - 112, ty - 86, tx + 104, ty - 86, tx + 104, ty + 44)
    shell.close()
    ui.path(shell, color=SUN, sw=4.5, a=k * 0.85, fill=GREEN, fa=k)
    glow.circle(tx - 4, ty - 14, 96, fill=MINT, a=k * 0.18)

    # Golden shell spots
    for sx, sy, sr in [(-54, 4, 22), (0, -24, 26), (52, 4, 22), (-26, 22, 16), (26, 22, 16)]:
        ui.circle(tx + sx, ty + sy, sr, fill=SUN, a=k * 0.72)
    # Shell rim
    ui.rrect(tx - 118, ty + 34, 228, 18, 9, fill=SUN, a=k * 0.9)

    # Floating sleepy "z" bubbles
    for j in range(2):
        ph = (t * 0.55 + j * 0.5) % 1.0
        zx = hx + 34 + ph * 26
        zy = hy - 34 - ph * 52
        ui.text("z", zx, zy, 24 + j * 8, SKY, a=k * (1.0 - ph) * 0.9, weight=700, align="c")


def _draw_cloud(ui, x, y, s, a):
    """Fluffy white cartoon cloud (single unified path, zero internal seams)."""
    p = skia.Path()
    for dx, dy, r in [(-38, 6, 24), (-14, -10, 30), (16, -6, 28), (40, 8, 22)]:
        p.addCircle(x + dx * s, y + dy * s, r * s)
    ui.path(p, color=None, fill=WHITE, fa=a)


def _draw_balloon(ui, glow, cx, cy, t, k, t_in):
    """Colorful rainbow hot-air balloon rising high into fluffy clouds."""
    c = ui.c
    rise = sm(t, t_in, t_in + 2.4)
    bob = math.sin(t * 2.6) * 14.0
    bx = cx + math.sin(t * 1.4) * 12.0
    by = cy + 68 - rise * 102 + bob

    # Drifting clouds
    _draw_cloud(ui, cx - 185 + math.sin(t * 0.7) * 18, cy - 110, 1.05, k * 0.82)
    _draw_cloud(ui, cx + 195 + math.cos(t * 0.6) * 16, cy - 85, 0.92, k * 0.78)
    _draw_cloud(ui, cx - 165, cy + 105, 0.82, k * 0.45)

    # Upward animated chevron arrows on sides
    for side in (-1, 1):
        ax = cx + side * 225
        for j in range(3):
            ph = (t * 1.4 + j * 0.33) % 1.0
            ay = cy + 95 - ph * 195
            aa = math.sin(math.pi * ph) * k * 0.85
            ui.line(ax - 16, ay + 14, ax, ay, SUN, a=aa, sw=5.5)
            ui.line(ax + 16, ay + 14, ax, ay, SUN, a=aa, sw=5.5)

    glow.circle(bx, by - 18, 128, fill=SUN, a=k * 0.25)

    # Ropes & basket
    ui.line(bx - 24, by + 76, bx - 18, by + 118, (0.95, 0.88, 0.72), a=k, sw=3.0)
    ui.line(bx + 24, by + 76, bx + 18, by + 118, (0.95, 0.88, 0.72), a=k, sw=3.0)
    # Little burner flame
    fl = 8 + 4 * math.sin(t * 18.0)
    ui.circle(bx, by + 92, fl, fill=ORANGE, a=k * 0.9)
    glow.circle(bx, by + 92, fl + 8, fill=SUN, a=k * 0.55)
    # Wicker basket
    ui.rrect(bx - 28, by + 114, 56, 38, 9, fill=(0.76, 0.52, 0.26), a=k, stroke=SUN, sw=2.5)

    # Rainbow striped balloon envelope (clipped to oval!)
    env = skia.Path()
    env.addOval(skia.Rect.MakeXYWH(bx - 92, by - 118, 184, 198))
    c.save()
    c.clipPath(env, True)
    stripes = [RED, ORANGE, SUN, MINT, SKY, PURP]
    sw_w = 186.0 / len(stripes)
    for i, sc in enumerate(stripes):
        c.drawRect(skia.Rect.MakeXYWH(bx - 93 + i * sw_w, by - 120, sw_w + 1.5, 204),
                   skia.Paint(AntiAlias=True, Color4f=col(sc, k)))
    # Glossy highlight
    c.drawOval(skia.Rect.MakeXYWH(bx - 64, by - 96, 44, 86),
               skia.Paint(AntiAlias=True, Color4f=col(WHITE, k * 0.25)))
    c.restore()
    ui.path(env, color=WHITE, sw=3.5, a=k * 0.8)


def _draw_parachute(ui, glow, cx, cy, t, k, t_in):
    """Cheerful striped parachute gently swaying and floating downward."""
    c = ui.c
    drop = sm(t, t_in, t_in + 2.4)
    sway = math.sin(t * 2.5) * 32.0
    px = cx + sway
    py = cy - 92 + drop * 112

    # Soft clouds
    _draw_cloud(ui, cx - 180, cy - 100, 0.9, k * 0.65)
    _draw_cloud(ui, cx + 185, cy + 75, 0.95, k * 0.72)

    # Downward animated chevron arrows on sides
    for side in (-1, 1):
        ax = cx + side * 225
        for j in range(3):
            ph = (t * 1.3 + j * 0.33) % 1.0
            ay = cy - 95 + ph * 195
            aa = math.sin(math.pi * ph) * k * 0.85
            ui.line(ax - 16, ay - 14, ax, ay, PINK, a=aa, sw=5.5)
            ui.line(ax + 16, ay - 14, ax, ay, PINK, a=aa, sw=5.5)

    # Suspension lines down to smiling star parcel
    star_x = px - sway * 0.18
    star_y = py + 118
    for sx in (-104, -52, 0, 52, 104):
        ui.line(px + sx, py + 6, star_x, star_y - 14, WHITE, a=k * 0.78, sw=2.4)

    # Canopy dome with colorful panels
    canopy = skia.Path()
    canopy.moveTo(px - 112, py + 8)
    canopy.cubicTo(px - 112, py - 108, px + 112, py - 108, px + 112, py + 8)
    # Scalloped bottom edge
    canopy.quadTo(px + 84, py - 12, px + 56, py + 8)
    canopy.quadTo(px + 28, py - 12, px, py + 8)
    canopy.quadTo(px - 28, py - 12, px - 56, py + 8)
    canopy.quadTo(px - 84, py - 12, px - 112, py + 8)
    canopy.close()

    c.save()
    c.clipPath(canopy, True)
    pcols = [PINK, SUN, SKY, MINT]
    pw = 228.0 / len(pcols)
    for i, pc in enumerate(pcols):
        c.drawRect(skia.Rect.MakeXYWH(px - 114 + i * pw, py - 112, pw + 1.5, 126),
                   skia.Paint(AntiAlias=True, Color4f=col(pc, k)))
    c.restore()
    ui.path(canopy, color=WHITE, sw=3.5, a=k * 0.85)
    glow.circle(px, py - 30, 118, fill=PINK, a=k * 0.22)

    # Cute smiling golden star rider underneath!
    ui.circle(star_x, star_y + 12, 32, fill=SUN, a=k, stroke=WHITE, sw=3.0)
    glow.circle(star_x, star_y + 12, 44, fill=SUN, a=k * 0.35)
    ui.circle(star_x - 10, star_y + 6, 4.5, fill=DARK, a=k)
    ui.circle(star_x + 10, star_y + 6, 4.5, fill=DARK, a=k)
    ui.arc(star_x, star_y + 13, 11, 20, 160, DARK, a=k, sw=3.5)


class S(Scene):
    tail = 0.8
    trail = 0.38
    ivy_pose = "ivy_peace"

    def setup(self, sw):
        cols = np.zeros((SW.NS, 3), "f4")
        for i, c in enumerate([PURP, SKY, SUN, PINK, MINT]):
            cols[i::5] = np.array(c) * 1.45
        sw.key(self.at(0.0), 1.0,
               stars=_perimeter_ring(SW.NS, seed=41),
               dust=SW.cloud(SW.ND, 42),
               scol=cols * 0.85, ssize=2.4,
               dcol=(0.06, 0.08, 0.16), dsize=1.1, wob=9)
        sw.key(self.at("c2", 0.0), 1.0,
               stars=_perimeter_ring(SW.NS, seed=43),
               dust=SW.cloud(SW.ND, 44),
               scol=cols * 1.05, ssize=2.6, wob=14)
        sw.key(self.at("c4", 0.0), 1.0,
               stars=_perimeter_ring(SW.NS, seed=45),
               dust=SW.cloud(SW.ND, 46),
               scol=cols * 1.15, ssize=2.7, wob=11)

    def ivy(self, t):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        # Compute mouse moment safely
        t_mouse = c1 + 4.0
        try:
            t_mouse = self.word("mouse", off=-0.4)
        except KeyError:
            pass
        d = move(t, [
            (0.0,     960,  1025, 255, "ivy_peace",   False),
            (c1,      515,  1025, 255, "ivy_explain", False),
            (t_mouse, 1405, 1025, 255, "ivy_point",   True),
            (c2,      515,  1025, 255, "ivy_point",   False),
            (c3,      1405, 1025, 255, "ivy_explain", True),
            (c4,      960,  1025, 255, "ivy_peace",   False),
            (c5,      960,  1025, 265, "ivy_thumb",   False),
        ], dur=0.75, hop_h=55.0)
        # Extra expressive energy!
        if c1 <= t < c2:
            d["hop"] += abs(math.sin((t - c1) * 5.2)) * 18.0
        elif c4 <= t < c5:
            # Reach way UP high!
            d["hop"] += abs(math.sin((t - c4) * 3.8)) * 52.0
        elif t >= c5:
            d["hop"] += abs(math.sin((t - c5) * 4.2)) * 22.0
        return d

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        t_mouse = c1 + 3.8
        try:
            t_mouse = self.word("mouse", off=-0.5)
        except KeyError:
            pass

        # Top playground banner (always visible)
        kh = app(t, 0.0, 0.45)
        ui.panel(440, 56, 1040, 82, tint=PURP, a=kh, r=41, strength=0.72)
        glow.rrect(440, 56, 1040, 82, 41, stroke=PURP, sw=3.5, a=kh * 0.6)
        ui.text("OPPOSITES PLAYGROUND!", 960, 113, 46, SUN, a=kh, weight=800, align="c")

        # Card geometry (leaves clean y=720..1080 lane for Little Sprout!)
        LX, RX, CY, CW, CH = 160, 1050, 165, 710, 555

        # ================= ACT 1: BIG vs SMALL (c1 -> c2) =================
        out1 = 1.0 - sm(t, c2 - 0.25, c2 + 0.08)
        k_big = app(t, c1 - 0.15, 0.45) * out1
        k_sml = app(t, c1 + 0.25, 0.45) * out1
        if k_big > 0.01:
            stomp_on = 1.0 - sm(t, t_mouse - 0.2, t_mouse + 0.3)
            # Left card: BIG Elephant
            ui.panel(LX, CY, CW, CH, tint=SKY, a=k_big, r=36, strength=0.72)
            glow.rrect(LX, CY, CW, CH, 36, stroke=SKY, sw=4.5, a=k_big * (0.45 + 0.45 * stomp_on))
            ui.chip("BLUE ELEPHANT", LX + CW / 2, CY + 48, SKY, a=k_big, size=26, align="c")
            _draw_elephant(ui, glow, LX + CW / 2, CY + 275, t, k_big, stomp_on)
            ui.text("BIG!", LX + CW / 2, CY + 516, 76, SUN, a=k_big, weight=800, align="c")

        if k_sml > 0.01:
            squeak_on = sm(t, t_mouse - 0.2, t_mouse + 0.3)
            # Right card: SMALL Mouse
            ui.panel(RX, CY, CW, CH, tint=PINK, a=k_sml, r=36, strength=0.72)
            glow.rrect(RX, CY, CW, CH, 36, stroke=PINK, sw=4.5, a=k_sml * (0.45 + 0.45 * squeak_on))
            ui.chip("PINK MOUSE", RX + CW / 2, CY + 48, PINK, a=k_sml, size=26, align="c")
            _draw_mouse(ui, glow, RX + CW / 2, CY + 275, t, k_sml, squeak_on)
            ui.text("SMALL!", RX + CW / 2, CY + 516, 76, PINK, a=k_sml, weight=800, align="c")

            # Center VS badge
            ui.circle(960, CY + 275, 44, fill=(0.12, 0.14, 0.24), a=k_sml, stroke=SUN, sw=4.0)
            glow.circle(960, CY + 275, 48, fill=SUN, a=k_sml * 0.25)
            ui.text("VS", 960, CY + 291, 38, SUN, a=k_sml, weight=800, align="c")

        # ================= ACT 2: FAST vs SLOW (c2 -> c4) =================
        out2 = 1.0 - sm(t, c4 - 0.25, c4 + 0.08)
        k_fast = app(t, c2, 0.45) * out2
        k_slow = app(t, c3, 0.45) * out2
        if k_fast > 0.01:
            ui.panel(LX, CY, CW, CH, tint=RED, a=k_fast, r=36, strength=0.72)
            glow.rrect(LX, CY, CW, CH, 36, stroke=ORANGE, sw=4.5, a=k_fast * 0.85)
            ui.chip("RED ROCKET SHIP", LX + CW / 2, CY + 48, ORANGE, a=k_fast, size=26, align="c")
            _draw_rocket(ui, glow, LX + CW / 2, CY + 275, t, k_fast)
            ui.text("FAST!", LX + CW / 2, CY + 516, 76, ORANGE, a=k_fast, weight=800, align="c")

        if k_slow > 0.01:
            ui.panel(RX, CY, CW, CH, tint=MINT, a=k_slow, r=36, strength=0.72)
            glow.rrect(RX, CY, CW, CH, 36, stroke=MINT, sw=4.5, a=k_slow * 0.85)
            ui.chip("SLEEPY TURTLE", RX + CW / 2, CY + 48, MINT, a=k_slow, size=26, align="c")
            _draw_turtle(ui, glow, RX + CW / 2, CY + 275, t, k_slow)
            ui.text("SLOW!", RX + CW / 2, CY + 516, 76, MINT, a=k_slow, weight=800, align="c")

            ui.circle(960, CY + 275, 44, fill=(0.12, 0.14, 0.24), a=k_slow, stroke=SUN, sw=4.0)
            glow.circle(960, CY + 275, 48, fill=SUN, a=k_slow * 0.25)
            ui.text("VS", 960, CY + 291, 38, SUN, a=k_slow, weight=800, align="c")

        # ================= ACT 3: UP vs DOWN (c4 -> end) =================
        k_up = app(t, c4, 0.45)
        k_dn = app(t, c5, 0.45)
        if k_up > 0.01:
            ui.panel(LX, CY, CW, CH, tint=SKY, a=k_up, r=36, strength=0.72)
            glow.rrect(LX, CY, CW, CH, 36, stroke=SKY, sw=4.5, a=k_up * 0.85)
            ui.chip("HOT-AIR BALLOON", LX + CW / 2, CY + 48, SKY, a=k_up, size=26, align="c")
            _draw_balloon(ui, glow, LX + CW / 2, CY + 270, t, k_up, c4)
            ui.text("UP!", LX + CW / 2, CY + 516, 76, SKY, a=k_up, weight=800, align="c")

        if k_dn > 0.01:
            ui.panel(RX, CY, CW, CH, tint=PINK, a=k_dn, r=36, strength=0.72)
            glow.rrect(RX, CY, CW, CH, 36, stroke=PINK, sw=4.5, a=k_dn * 0.85)
            ui.chip("PARACHUTE", RX + CW / 2, CY + 48, PINK, a=k_dn, size=26, align="c")
            _draw_parachute(ui, glow, RX + CW / 2, CY + 270, t, k_dn, c5)
            ui.text("DOWN!", RX + CW / 2, CY + 516, 76, PINK, a=k_dn, weight=800, align="c")

            ui.circle(960, CY + 275, 44, fill=(0.12, 0.14, 0.24), a=k_dn, stroke=SUN, sw=4.0)
            glow.circle(960, CY + 275, 48, fill=SUN, a=k_dn * 0.25)
            ui.text("VS", 960, CY + 291, 38, SUN, a=k_dn, weight=800, align="c")
