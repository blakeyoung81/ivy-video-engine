"""Episode 3 s02: Count Silly Animals 1-5!
1 Yellow Duck splashing, 2 Pink Bunnies hopping, 3 Orange Fish blowing bubbles,
4 Purple Butterflies fluttering, 5 Golden Stars zooming, + Super-Fast Recap & HIGH FIVE!"""
import math
import skia
from render import Scene
from engine.ui import W, H, sm, app, pulse, back, clamp, mix, col, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

SKY    = (0.35, 0.86, 1.00)
SUN    = (1.00, 0.86, 0.22)
GOLD   = (1.00, 0.80, 0.18)
ORANGE = (1.00, 0.56, 0.18)
PINK   = (1.00, 0.50, 0.78)
PURP   = (0.76, 0.48, 1.00)
MINT   = (0.42, 0.96, 0.58)
RED    = (1.00, 0.36, 0.42)
WATER  = (0.28, 0.78, 1.00)
DARK   = (0.08, 0.09, 0.14)


def _star_path(cx, cy, r_out, r_in, pts=5, rot=-math.pi / 2):
    p = skia.Path()
    for i in range(pts * 2):
        r = r_out if i % 2 == 0 else r_in
        ang = rot + i * math.pi / pts
        x = cx + r * math.cos(ang)
        y = cy + r * math.sin(ang)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    return p


def _draw_oval(layer, cx, cy, rx, ry, fill=None, a=1.0, stroke=None, sw=3.0, rot_deg=0.0):
    if a <= 0.003 or rx <= 0.1 or ry <= 0.1:
        return
    c = layer.c
    c.save()
    c.translate(cx, cy)
    if rot_deg:
        c.rotate(rot_deg)
    rect = skia.Rect.MakeLTRB(-rx, -ry, rx, ry)
    if fill is not None:
        c.drawOval(rect, skia.Paint(AntiAlias=True, Color4f=col(fill, a)))
    if stroke is not None:
        c.drawOval(rect, skia.Paint(AntiAlias=True, Color4f=col(stroke, a),
                                    Style=skia.Paint.kStroke_Style, StrokeWidth=sw))
    c.restore()


def _draw_smile(layer, cx, cy, w, h, color=DARK, a=1.0, sw=4.5):
    if a <= 0.003:
        return
    p = skia.Path()
    p.moveTo(cx - w, cy)
    p.quadTo(cx, cy + h, cx + w, cy)
    layer.path(p, color=color, a=a, sw=sw)


def _draw_sparkle(layer, cx, cy, r, color, a=1.0):
    if a <= 0.003 or r <= 0.5:
        return
    p = skia.Path()
    p.moveTo(cx, cy - r)
    p.quadTo(cx, cy, cx + r, cy)
    p.quadTo(cx, cy, cx, cy + r)
    p.quadTo(cx, cy, cx - r, cy)
    p.quadTo(cx, cy, cx, cy - r)
    p.close()
    layer.path(p, color=None, fill=color, fa=a)


def _draw_big_numeral(ui, glow, num_str, cx, cy, color, a, pop_k, t):
    if a <= 0.003:
        return
    sc = (0.35 + 0.65 * back(pop_k, 1.8)) * (1.0 + 0.04 * math.sin(t * 5.2))
    r_bg = 112 * sc
    # Outer glowing ring + rotating sparkles
    glow.circle(cx, cy, r_bg + 12, fill=color, a=a * 0.28)
    glow.circle(cx, cy, r_bg + 6, stroke=color, sw=7.0, a=a * 0.85)
    ui.circle(cx, cy, r_bg, fill=(0.06, 0.08, 0.16), a=a * 0.92, stroke=color, sw=6.0)
    for i in range(8):
        ang = t * 1.4 + i * math.pi / 4
        sx = cx + (r_bg + 26) * math.cos(ang)
        sy = cy + (r_bg + 26) * math.sin(ang)
        _draw_sparkle(glow, sx, sy, 11 + 4 * math.sin(t * 6 + i), WHITE if i % 2 == 0 else color, a * 0.9)
    # Huge 160px bouncy numeral
    fsize = 160 * sc
    ui.text(num_str, cx + 4, cy + fsize * 0.36 + 5, fsize, (0.02, 0.03, 0.08), a=a * 0.55, weight=900, align="c")
    glow.text(num_str, cx, cy + fsize * 0.36, fsize, color, a=a * 0.55, weight=900, align="c")
    ui.text(num_str, cx, cy + fsize * 0.36, fsize, WHITE, a=a, weight=900, align="c")


def _draw_duck(ui, glow, cx, cy, t, a):
    """1 bright yellow cartoon duck bobbing & splashing animated blue water droplets!"""
    if a <= 0.003:
        return
    # Shimmering blue puddle
    py = cy + 128
    glow.circle(cx, py, 160, fill=WATER, a=a * 0.16)
    _draw_oval(ui, cx, py, 240, 56, fill=(0.14, 0.52, 0.88), a=a * 0.85, stroke=SKY, sw=4.0)
    _draw_oval(ui, cx, py - 4, 190, 34, fill=WATER, a=a * 0.65)
    # Expanding splash ripple rings
    for k in range(2):
        rp = (t * 1.3 + k * 0.5) % 1.0
        _draw_oval(ui, cx, py, 90 + rp * 155, 22 + rp * 34, stroke=WHITE, sw=3.5 * (1.0 - rp), a=a * (1.0 - rp) * 0.85)

    # Animated water droplets arcing out of the puddle
    for i in range(8):
        side = -1 if i < 4 else 1
        idx = i % 4
        ph = (t * 2.1 + idx * 0.25 + (0.12 if side > 0 else 0.0)) % 1.0
        dx = side * (95 + ph * (120 + idx * 24))
        dy = py - 10 - (180 + idx * 20) * (4.0 * ph * (1.0 - ph))
        dr = 13 * (1.0 - 0.45 * ph)
        glow.circle(cx + dx, dy, dr + 4, fill=SKY, a=a * 0.4 * (1.0 - ph))
        ui.circle(cx + dx, dy, dr, fill=SKY, a=a * (1.0 - 0.3 * ph), stroke=WHITE, sw=2.0)

    # Bobbing duck transform
    bob = math.sin(t * 6.0) * 18.0
    tilt = math.sin(t * 4.2) * 8.0
    quack = max(0.0, math.sin(t * 9.5))

    c = ui.c
    c.save()
    c.translate(cx, cy + bob)
    c.rotate(tilt)

    # Tail feathers
    tp = skia.Path()
    tp.moveTo(-115, 10)
    tp.lineTo(-165, -36)
    tp.lineTo(-128, -22)
    tp.lineTo(-152, -62)
    tp.lineTo(-92, -16)
    tp.close()
    ui.path(tp, color=(0.88, 0.62, 0.08), a=a, sw=4.0, fill=SUN, fa=a)

    # Plump yellow body
    _draw_oval(ui, -12, 42, 130, 88, fill=SUN, a=a, stroke=(0.92, 0.66, 0.10), sw=5.0)
    # Flapping wing
    wing_ang = -16 + math.sin(t * 11.0) * 26
    _draw_oval(ui, -28, 36, 72, 42, fill=(1.00, 0.92, 0.42), a=a, stroke=(0.90, 0.64, 0.08), sw=4.0, rot_deg=wing_ang)

    # Head
    hx, hy = 72, -52
    ui.circle(hx, hy, 74, fill=SUN, a=a, stroke=(0.92, 0.66, 0.10), sw=5.0)
    # Cute tuft on top of head
    tuft = skia.Path()
    tuft.moveTo(hx - 12, hy - 68)
    tuft.quadTo(hx - 24, hy - 108, hx + 6, hy - 96)
    tuft.quadTo(hx + 22, hy - 114, hx + 28, hy - 70)
    ui.path(tuft, color=(0.92, 0.66, 0.10), a=a, sw=4.5, fill=SUN, fa=a)

    # Big shiny eye + rosy cheek
    ui.circle(hx + 22, hy - 12, 18, fill=DARK, a=a)
    ui.circle(hx + 28, hy - 18, 6.5, fill=WHITE, a=a)
    ui.circle(hx + 16, hy - 6, 3.0, fill=WHITE, a=a)
    _draw_oval(ui, hx + 2, hy + 18, 18, 11, fill=PINK, a=a * 0.65)

    # Orange bill opening/closing to quack!
    top_bill = skia.Path()
    top_bill.moveTo(hx + 62, hy - 12)
    top_bill.quadTo(hx + 128, hy - 20 - quack * 14, hx + 132, hy + 4 - quack * 10)
    top_bill.lineTo(hx + 64, hy + 12)
    top_bill.close()
    ui.path(top_bill, color=(0.82, 0.34, 0.04), a=a, sw=4.0, fill=ORANGE, fa=a)

    bot_bill = skia.Path()
    bot_bill.moveTo(hx + 64, hy + 12)
    bot_bill.lineTo(hx + 122, hy + 10 + quack * 16)
    bot_bill.quadTo(hx + 95, hy + 34 + quack * 14, hx + 58, hy + 24)
    bot_bill.close()
    ui.path(bot_bill, color=(0.82, 0.34, 0.04), a=a, sw=4.0, fill=(0.95, 0.42, 0.10), fa=a)

    c.restore()

    # Playful comic speech bubble: "QUACK! QUACK!"
    q_bob = math.sin(t * 7.5) * 8.0
    bx, by = cx + 210, cy - 175 + q_bob
    ui.rrect(bx - 165, by - 42, 330, 74, 34, fill=SUN, a=a * 0.95, stroke=WHITE, sw=4.0)
    ui.text("QUACK! QUACK!", bx, by + 11, 32, DARK, a=a, weight=900, align="c")


def _draw_bunny(ui, glow, cx, base_y, t, phase, a, flip=False):
    """Cute pink cartoon bunny with flopping ears hopping high!"""
    if a <= 0.003:
        return
    hop_s = abs(math.sin(t * 4.4 + phase))
    hop_y = hop_s * 115.0
    cy = base_y - hop_y
    squash = 1.0 + 0.12 * (1.0 - hop_s) - 0.08 * hop_s
    stretch = 1.0 - 0.10 * (1.0 - hop_s) + 0.10 * hop_s
    ear_flop = math.sin(t * 4.4 + phase - 0.6) * 18.0

    # Ground shadow shrinks as bunny jumps higher
    sh_rx = 84 * (1.0 - 0.35 * hop_s)
    _draw_oval(ui, cx, base_y + 92, sh_rx, 20 * (1.0 - 0.35 * hop_s), fill=(0.04, 0.07, 0.14), a=a * 0.55)

    c = ui.c
    c.save()
    c.translate(cx, cy)
    if flip:
        c.scale(-1, 1)
    c.scale(squash, stretch)

    # Fluffy white cotton tail
    ui.circle(-66, 48, 26, fill=WHITE, a=a, stroke=PINK, sw=3.5)

    # Plump pink body & white belly
    _draw_oval(ui, 0, 42, 74, 68, fill=PINK, a=a, stroke=(0.88, 0.34, 0.64), sw=4.5)
    _draw_oval(ui, 6, 48, 44, 46, fill=(1.00, 0.86, 0.94), a=a)

    # Feet
    _draw_oval(ui, -34, 96, 30, 16, fill=PINK, a=a, stroke=(0.88, 0.34, 0.64), sw=3.5)
    _draw_oval(ui, 34, 96, 30, 16, fill=PINK, a=a, stroke=(0.88, 0.34, 0.64), sw=3.5)

    # Long floppy ears
    for s, ang0 in [(-1, -18), (1, 16)]:
        ex, ey = s * 28, -98
        ang = ang0 + s * ear_flop
        _draw_oval(ui, ex, ey, 22, 62, fill=PINK, a=a, stroke=(0.88, 0.34, 0.64), sw=4.0, rot_deg=ang)
        _draw_oval(ui, ex, ey + 4, 11, 42, fill=(1.00, 0.80, 0.90), a=a, rot_deg=ang)

    # Head
    ui.circle(0, -36, 58, fill=PINK, a=a, stroke=(0.88, 0.34, 0.64), sw=4.5)
    # Big bright eyes
    for s in (-1, 1):
        ui.circle(s * 22, -46, 13, fill=DARK, a=a)
        ui.circle(s * 22 + 4, -50, 5, fill=WHITE, a=a)
        _draw_oval(ui, s * 34, -26, 12, 7, fill=(1.00, 0.36, 0.60), a=a * 0.55)
    # Cute pink nose + smile + whiskers
    _draw_oval(ui, 0, -28, 10, 7, fill=(1.00, 0.30, 0.58), a=a)
    _draw_smile(ui, 0, -18, 14, 14, DARK, a, sw=3.8)
    for s in (-1, 1):
        ui.line(s * 24, -26, s * 54, -32, WHITE, a=a * 0.85, sw=2.5)
        ui.line(s * 24, -20, s * 54, -18, WHITE, a=a * 0.85, sw=2.5)

    c.restore()


def _draw_fish(ui, glow, cx, cy, t, idx, a):
    """Cheerful orange fish swimming in sine wave & blowing translucent rising bubbles!"""
    if a <= 0.003:
        return
    swim_x = cx + math.sin(t * 2.4 + idx * 1.8) * 58.0
    swim_y = cy + math.sin(t * 4.2 + idx * 2.1) * 26.0
    tail_wag = math.sin(t * 11.0 + idx * 1.5) * 16.0

    # Rising translucent bubbles from mouth
    mx, my = swim_x + 92, swim_y - 4
    for b in range(3):
        ph = (t * 0.95 + idx * 0.31 + b * 0.33) % 1.0
        bx = mx + 16 + math.sin(ph * 8.0 + idx + b) * 14.0
        by = my - ph * 140.0
        br = 8 + b * 4 + ph * 6
        glow.circle(bx, by, br + 3, stroke=SKY, sw=2.5, a=a * (1.0 - ph) * 0.6)
        ui.circle(bx, by, br, fill=(0.55, 0.92, 1.00), a=a * (1.0 - ph) * 0.32, stroke=WHITE, sw=2.5)
        ui.circle(bx - br * 0.32, by - br * 0.32, br * 0.25, fill=WHITE, a=a * (1.0 - ph) * 0.85)

    c = ui.c
    c.save()
    c.translate(swim_x, swim_y)

    # Swishing fan tail
    tp = skia.Path()
    tp.moveTo(-72, 0)
    tp.lineTo(-124, -44 + tail_wag)
    tp.quadTo(-104, 0, -124, 44 + tail_wag)
    tp.close()
    ui.path(tp, color=(0.86, 0.34, 0.06), a=a, sw=4.0, fill=(1.00, 0.46, 0.14), fa=a)

    # Dorsal fin
    dp = skia.Path()
    dp.moveTo(-36, -42)
    dp.quadTo(0, -82, 34, -42)
    dp.close()
    ui.path(dp, color=(0.86, 0.34, 0.06), a=a, sw=3.5, fill=SUN, fa=a)

    # Plump orange body
    _draw_oval(ui, 0, 0, 86, 54, fill=ORANGE, a=a, stroke=(0.86, 0.34, 0.06), sw=4.5)
    # Tropical white & gold stripes
    for sx, h_st in [(-24, 48), (12, 50)]:
        ui.rrect(sx - 10, -h_st + 4, 20, h_st * 2 - 8, 10, fill=WHITE, a=a * 0.88)

    # Side fin
    _draw_oval(ui, -4, 18, 22, 12, fill=SUN, a=a, stroke=(0.86, 0.34, 0.06), sw=3.0, rot_deg=22 + tail_wag * 0.5)

    # Big cute eye & puckered bubble lips
    ui.circle(46, -12, 15, fill=WHITE, a=a)
    ui.circle(50, -12, 9, fill=DARK, a=a)
    ui.circle(53, -16, 3.5, fill=WHITE, a=a)
    ui.circle(84, 6, 10, fill=(1.00, 0.36, 0.42), a=a, stroke=(0.82, 0.24, 0.08), sw=2.5)
    ui.circle(85, 6, 4.5, fill=DARK, a=a)

    c.restore()


def _draw_butterfly(ui, glow, cx, cy, t, idx, a):
    """Colorful purple/pink butterfly flapping animated wings in figure-8 flight!"""
    if a <= 0.003:
        return
    ang = t * 1.9 + idx * 1.55
    fx = cx + math.sin(ang) * 78.0
    fy = cy + math.sin(ang * 2.0) * 38.0
    flap = 0.38 + 0.62 * abs(math.sin(t * 12.0 + idx * 1.1))

    # Sparkle trail behind butterfly
    for k in range(1, 5):
        pa = ang - k * 0.22
        tx = cx + math.sin(pa) * 78.0
        ty = cy + math.sin(pa * 2.0) * 38.0
        ui.circle(tx, ty, 6.5 - k * 1.1, fill=PINK if idx % 2 else PURP, a=a * (0.65 - k * 0.13))

    w_col = PURP if idx % 2 == 0 else PINK
    w_col2 = PINK if idx % 2 == 0 else PURP

    c = ui.c
    c.save()
    c.translate(fx, fy)
    c.rotate(math.cos(ang) * 14.0)

    # Upper & lower wings
    for s in (-1, 1):
        glow.circle(s * 42 * flap, -22, 44, fill=w_col, a=a * 0.28)
        _draw_oval(ui, s * 42 * flap, -22, 42 * flap, 36, fill=w_col, a=a, stroke=WHITE, sw=3.5, rot_deg=s * -18)
        _draw_oval(ui, s * 32 * flap, 24, 30 * flap, 26, fill=w_col2, a=a, stroke=WHITE, sw=3.0, rot_deg=s * 16)
        # Golden polka-dot wing spots
        ui.circle(s * 44 * flap, -22, 11 * flap, fill=SUN, a=a * 0.95)
        ui.circle(s * 32 * flap, 24, 7 * flap, fill=SKY, a=a * 0.9)

    # Cute smiling body + curly antennae
    ui.rrect(-11, -44, 22, 88, 11, fill=SUN, a=a, stroke=(0.82, 0.56, 0.08), sw=3.0)
    ui.circle(0, -48, 16, fill=SUN, a=a, stroke=(0.82, 0.56, 0.08), sw=3.0)
    ui.circle(-5, -51, 3.5, fill=DARK, a=a)
    ui.circle(5, -51, 3.5, fill=DARK, a=a)
    _draw_smile(ui, 0, -43, 6, 6, DARK, a, sw=2.5)
    for s in (-1, 1):
        ap = skia.Path()
        ap.moveTo(s * 6, -62)
        ap.quadTo(s * 22, -88, s * 30, -82)
        ui.path(ap, color=WHITE, a=a, sw=3.0)
        ui.circle(s * 30, -82, 5.5, fill=w_col2, a=a)

    c.restore()


def _draw_smiling_star(ui, glow, cx, cy, r, t, idx, a):
    """Smiling golden cartoon star zooming with rainbow comet trail!"""
    if a <= 0.003:
        return
    rot = math.sin(t * 4.5 + idx * 1.2) * 0.25
    # Rainbow comet tail streaking to bottom-left
    rb = [RED, ORANGE, SUN, MINT, SKY, PURP]
    for k, rc in enumerate(rb):
        ox = -12 - k * 14
        oy = 8 + k * 9
        ui.circle(cx + ox, cy + oy, max(4.0, (24 - k * 3.0)), fill=rc, a=a * (0.65 - k * 0.09))
    glow.circle(cx, cy, r + 18, fill=GOLD, a=a * 0.35)
    sp = _star_path(cx, cy, r, r * 0.48, 5, -math.pi / 2 + rot)
    glow.path(sp, color=GOLD, a=a * 0.7, sw=6.0)
    ui.path(sp, color=(0.90, 0.62, 0.06), a=a, sw=4.5, fill=GOLD, fa=a)
    # Cute face
    ui.circle(cx - r * 0.22, cy - r * 0.08, r * 0.12, fill=DARK, a=a)
    ui.circle(cx + r * 0.22, cy - r * 0.08, r * 0.12, fill=DARK, a=a)
    ui.circle(cx - r * 0.19, cy - r * 0.12, r * 0.045, fill=WHITE, a=a)
    ui.circle(cx + r * 0.25, cy - r * 0.12, r * 0.045, fill=WHITE, a=a)
    _draw_oval(ui, cx - r * 0.34, cy + r * 0.06, r * 0.12, r * 0.07, fill=PINK, a=a * 0.7)
    _draw_oval(ui, cx + r * 0.34, cy + r * 0.06, r * 0.12, r * 0.07, fill=PINK, a=a * 0.7)
    _draw_smile(ui, cx, cy + r * 0.10, r * 0.18, r * 0.18, DARK, a, sw=3.5)


class S(Scene):
    tail = 1.0
    trail = 0.42
    ivy_pose = "ivy_point"

    def setup(self, sw):
        # Perimeter-framed bright rainbow star ring + soft cosmic dust
        sw.key(self.at(0.0), 1.0,
               stars=SW.ring(960, 540, 760, SW.NS, thick=90, seed=320),
               dust=SW.cloud(SW.ND, 321),
               scol=(0.45, 0.95, 1.15), ssize=2.2,
               dcol=(0.05, 0.08, 0.14), dsize=1.1, wob=8)
        sw.key(self.at("c1", 0.0), 0.9,
               stars=SW.ring(960, 540, 740, SW.NS, thick=80, seed=322),
               scol=(1.15, 0.92, 0.30), ssize=2.4, wob=7)
        sw.key(self.at("c2", 0.0), 0.9,
               stars=SW.ring(960, 540, 750, SW.NS, thick=80, seed=323),
               scol=(1.15, 0.55, 0.85), ssize=2.4, wob=8)
        sw.key(self.at("c3", 0.0), 0.9,
               stars=SW.ring(960, 540, 740, SW.NS, thick=80, seed=324),
               scol=(1.15, 0.62, 0.25), ssize=2.4, wob=7)
        sw.key(self.at("c4", 0.0), 0.9,
               stars=SW.ring(960, 540, 750, SW.NS, thick=85, seed=325),
               scol=(0.85, 0.55, 1.20), ssize=2.5, wob=9)
        sw.key(self.at("c5", 0.0), 0.9,
               stars=SW.ring(960, 540, 760, SW.NS, thick=90, seed=326),
               scol=(1.20, 0.95, 0.28), ssize=2.6, wob=9)
        sw.key(self.at("c6", 0.0), 0.9,
               stars=SW.ring(960, 540, 740, SW.NS, thick=95, seed=327),
               scol=(0.50, 1.15, 0.72), ssize=2.8, wob=10)

    def ivy(self, t):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        return move(t, [
            (0.0,       960,  1020, 260, "ivy_explain", False),
            (c1 - 0.25, 165,  1010, 285, "ivy_point",   False),
            (c2 - 0.25, 1755, 1010, 285, "ivy_point",   True),
            (c3 - 0.25, 165,  1010, 285, "ivy_thumb",   False),
            (c4 - 0.25, 1755, 1010, 285, "ivy_peace",   True),
            (c5 - 0.25, 165,  1010, 285, "ivy_peace",   False),
            (c6 - 0.25, 1755, 1010, 305, "ivy_peace",   True),
        ], dur=0.78, hop_h=65.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        rb_cols = [SUN, PINK, ORANGE, PURP, GOLD]

        # ---- INTRO (0 .. c1) ----
        a_intro = app(t, 0.05, 0.4) * (1.0 - sm(t, c1 - 0.25, c1 + 0.15))
        if a_intro > 0.01:
            ui.panel(240, 106, 1440, 90, tint=SKY, a=a_intro, r=28)
            ui.text("COUNT SILLY ANIMALS!  1 - 2 - 3 - 4 - 5!", 960, 168, 46, SKY, a=a_intro, weight=900, align="c")
            for i in range(5):
                bx = 360 + i * 300
                by = 445 + math.sin(t * 5.2 + i * 0.9) * 26.0
                pk = app(t, 0.15 + i * 0.14, 0.45)
                sc = 0.5 + 0.5 * back(pk, 1.7)
                col_i = rb_cols[i]
                glow.circle(bx, by, 86 * sc, fill=col_i, a=a_intro * 0.30)
                ui.circle(bx, by, 76 * sc, fill=(0.06, 0.08, 0.16), a=a_intro * 0.92, stroke=col_i, sw=6.0)
                ui.text(str(i + 1), bx, by + 34 * sc, 96 * sc, WHITE, a=a_intro, weight=900, align="c")
            ui.text("Count out loud with Little Sprout!", 960, 645, 42, WHITE, a=a_intro, weight=800, align="c")

        # ---- MAIN COUNTING STAGE (c1 .. c6) ----
        a_stage = sm(t, c1 - 0.2, c1 + 0.2) * (1.0 - sm(t, c6 - 0.25, c6 + 0.15))
        if a_stage > 0.01:
            stages = [
                (c1, c2, "1", "1 YELLOW DUCK!   Quack, quack!",        SUN),
                (c2, c3, "2", "2 PINK BUNNIES!   Hop, hop!",           PINK),
                (c3, c4, "3", "3 ORANGE FISH!   Bloop, bloop, bloop!", ORANGE),
                (c4, c5, "4", "4 PURPLE BUTTERFLIES!   Flutter!",      PURP),
                (c5, c6, "5", "5 GOLDEN STARS!   Zoom!",               GOLD),
            ]
            # Active stage index
            active_idx = 0
            for idx, (ts, te, _, _, _) in enumerate(stages):
                if t >= ts - 0.15:
                    active_idx = idx
            ts_cur, _, num_cur, title_cur, col_cur = stages[active_idx]

            # Top cheerful banner
            ui.panel(260, 102, 1400, 84, tint=col_cur, a=a_stage, r=26)
            glow.rrect(260, 102, 1400, 84, 26, stroke=col_cur, sw=3.0, a=a_stage * 0.45)
            ui.text(title_cur, 960, 160, 44, col_cur, a=a_stage, weight=900, align="c")

            # Centered Stage Card (x=330..1590 -> leaves 0..330 LEFT & 1590..1920 RIGHT 100% open for Little Sprout!)
            sx, sy, sw_c, sh_c = 330, 206, 1260, 710
            ui.panel(sx, sy, sw_c, sh_c, tint=col_cur, a=a_stage, r=36, strength=0.72)
            glow.rrect(sx, sy, sw_c, sh_c, 36, stroke=col_cur, sw=4.0, a=a_stage * 0.45)

            # Bottom 1-5 progress pill bar (x=660..1260, y=936..996)
            for i in range(5):
                px = 665 + i * 120
                py = 942
                is_cur = (i == active_idx)
                is_done = (i <= active_idx)
                pc = rb_cols[i]
                bob_p = -6 * abs(math.sin(t * 6.0)) if is_cur else 0.0
                if is_cur:
                    glow.rrect(px - 4, py + bob_p - 4, 98, 60, 28, fill=pc, a=a_stage * 0.35)
                ui.rrect(px, py + bob_p, 90, 52, 26,
                         fill=pc if is_cur else (0.10, 0.13, 0.22),
                         a=a_stage * (0.95 if is_cur else 0.78),
                         stroke=pc if is_done else (0.35, 0.40, 0.55), sw=3.0)
                ui.text(str(i + 1), px + 45, py + bob_p + 39, 36,
                        DARK if is_cur else (WHITE if is_done else (0.55, 0.62, 0.75)),
                        a=a_stage, weight=900, align="c")

            # Draw each animal stage with smooth crossfade
            for idx, (ts, te, nstr, _, scol) in enumerate(stages):
                ai = a_stage * sm(t, ts - 0.18, ts + 0.18) * (1.0 - sm(t, te - 0.18, te + 0.12))
                if ai <= 0.01:
                    continue
                pop_k = clamp((t - ts) / 0.45)
                _draw_big_numeral(ui, glow, nstr, 495, 560, scol, ai, pop_k, t)

                if idx == 0:
                    # c1: 1 Yellow Duck splashing in a puddle
                    _draw_duck(ui, glow, 1105, 540, t, ai)

                elif idx == 1:
                    # c2: 2 Pink Bunnies hopping high
                    _draw_oval(ui, 1110, 815, 390, 55, fill=(0.18, 0.56, 0.34), a=ai * 0.85, stroke=MINT, sw=4.0)
                    _draw_bunny(ui, glow, 920, 660, t, 0.0, ai, flip=False)
                    _draw_bunny(ui, glow, 1300, 660, t, 1.55, ai, flip=True)
                    hb = math.sin(t * 7.0) * 8.0
                    ui.rrect(995, 255 + hb, 230, 64, 28, fill=PINK, a=ai * 0.95, stroke=WHITE, sw=3.5)
                    ui.text("HOP!  HOP!", 1110, 300 + hb, 34, DARK, a=ai, weight=900, align="c")

                elif idx == 2:
                    # c3: 3 Orange Fish swimming & blowing bubbles
                    # Soft aqua underwater backdrop inside right half
                    ui.rrect(665, 240, 885, 640, 28, fill=(0.04, 0.18, 0.32), a=ai * 0.75, stroke=WATER, sw=3.0)
                    # Gentle wavy water surface at top of tank
                    wp = skia.Path()
                    wp.moveTo(675, 285)
                    for wx in range(675, 1545, 20):
                        wy = 285 + math.sin(t * 4.0 + wx * 0.025) * 10.0
                        wp.lineTo(wx, wy)
                    ui.path(wp, color=SKY, a=ai * 0.75, sw=4.0)
                    _draw_fish(ui, glow, 930, 395, t, 0, ai)
                    _draw_fish(ui, glow, 1230, 560, t, 1, ai)
                    _draw_fish(ui, glow, 950, 735, t, 2, ai)
                    ui.text("BLOOP! BLOOP! BLOOP!", 1330, 338, 28, SKY, a=ai, weight=900, align="c")

                elif idx == 3:
                    # c4: 4 Purple/Pink Butterflies flapping in figure-8 flight
                    coords = [(880, 395), (1310, 395), (900, 715), (1330, 715)]
                    for bi, (bx, by) in enumerate(coords):
                        _draw_butterfly(ui, glow, bx, by, t, bi, ai)
                    fb = math.sin(t * 6.5) * 7.0
                    ui.rrect(940, 520 + fb, 340, 62, 28, fill=PURP, a=ai * 0.92, stroke=WHITE, sw=3.0)
                    ui.text("FLUTTER! FLUTTER!", 1110, 562 + fb, 26, WHITE, a=ai, weight=900, align="c")

                elif idx == 4:
                    # c5: 5 Golden Stars zooming in a rainbow arc
                    # Subtle rainbow arc guide
                    for ri, rc in enumerate([RED, ORANGE, SUN, MINT, SKY]):
                        ui.arc(1110, 820, 410 - ri * 18, 205, 335, rc, a=ai * 0.32, sw=12)
                    for si in range(5):
                        u = si / 4.0
                        ang = math.radians(205 + u * 130)
                        zoom_w = math.sin(t * 4.5 + si * 0.9) * 18.0
                        rr = 365 + zoom_w
                        sx_s = 1110 + rr * math.cos(ang)
                        sy_s = 790 + rr * math.sin(ang)
                        _draw_smiling_star(ui, glow, sx_s, sy_s, 62, t, si, ai)
                    ui.text("ZOOM ACROSS THE SKY!", 1110, 835, 36, GOLD, a=ai, weight=900, align="c")

        # ---- RECAP & HIGH FIVE! (c6 .. end) ----
        a_recap = sm(t, c6 - 0.15, c6 + 0.25)
        if a_recap > 0.01:
            ui.panel(220, 102, 1400, 84, tint=MINT, a=a_recap, r=26)
            ui.text("SUPER-FAST COUNT!  1 - 2 - 3 - 4 - 5!", 920, 160, 46, MINT, a=a_recap, weight=900, align="c")

            # Stage card shifted slightly left (x=150..1580) to leave right side completely clear for Little Sprout at x=1755
            ui.panel(150, 206, 1430, 720, tint=GOLD, a=a_recap, r=36, strength=0.72)

            labels = [("1", "Duck", SUN), ("2", "Bunnies", PINK), ("3", "Fish", ORANGE),
                      ("4", "Butterflies", PURP), ("5", "Stars", GOLD)]
            dt = t - c6
            for i, (nstr, lbl, lc) in enumerate(labels):
                bx = 290 + i * 285
                by = 370
                lit = sm(dt, 0.75 + i * 0.42, 0.95 + i * 0.42)
                pop_b = 1.0 + 0.18 * pulse(dt, 0.80 + i * 0.42, 0.45) + 0.06 * lit
                bob_b = -10 * lit * abs(math.sin(t * 5.0 + i))
                if lit > 0.05:
                    glow.circle(bx, by + bob_b, 92 * pop_b, fill=lc, a=a_recap * lit * 0.36)
                    glow.circle(bx, by + bob_b, 86 * pop_b, stroke=lc, sw=6.0, a=a_recap * lit * 0.9)
                ui.circle(bx, by + bob_b, 78 * pop_b,
                          fill=lc if lit > 0.5 else (0.08, 0.10, 0.18),
                          a=a_recap * 0.95, stroke=lc, sw=5.5)
                ui.text(nstr, bx, by + bob_b + 34 * pop_b, 92 * pop_b,
                        DARK if lit > 0.5 else WHITE, a=a_recap, weight=900, align="c")
                ui.text(lbl, bx, by + 116, 30, lc if lit > 0.5 else INK, a=a_recap, weight=800, align="c")

            # Giant "HIGH FIVE!" starburst popping in after the 5th badge
            hf_k = sm(dt, 2.55, 3.05)
            if hf_k > 0.01:
                hcx, hcy = 865, 710
                sc_h = back(hf_k, 1.7) * (1.0 + 0.05 * math.sin(t * 7.0))
                # Rotating golden 12-point starburst (wide enough to comfortably frame HIGH FIVE!)
                sp = _star_path(hcx, hcy, 215 * sc_h, 158 * sc_h, 12, t * 0.9)
                glow.path(sp, color=GOLD, a=a_recap * hf_k * 0.75, sw=8.0, fill=GOLD, fa=a_recap * hf_k * 0.25)
                ui.path(sp, color=WHITE, a=a_recap * hf_k, sw=5.0, fill=GOLD, fa=a_recap * hf_k * 0.95)
                ui.text("HIGH FIVE!", hcx, hcy + 19 * sc_h, 54 * sc_h, DARK, a=a_recap * hf_k, weight=900, align="c")
                # Celebration sparkles around starburst
                for k in range(10):
                    ang = t * 1.6 + k * (2 * math.pi / 10)
                    rx = hcx + math.cos(ang) * (240 + 20 * math.sin(t * 5 + k))
                    ry = hcy + math.sin(ang) * (145 + 15 * math.cos(t * 5 + k))
                    _draw_sparkle(glow, rx, ry, 16, rb_cols[k % 5], a_recap * hf_k)
