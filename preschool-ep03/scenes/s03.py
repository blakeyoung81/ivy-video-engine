"""Episode 3 s03: Color Mixing Magic Pot!
Smiling Rainbow Magic Cauldron + bobbing wooden spoon + bubbling steam + swirling paint vortex!
RED + YELLOW = ORANGE (smiling orange!), RED + BLUE = PURPLE (smiling grapes!),
MYSTERY MIX BLUE + YELLOW (3..2..1..) -> POP!! GREEN (Just like Little Sprout!)."""
import math
import skia
from render import Scene
from engine.ui import W, H, sm, app, pulse, back, clamp, mix, col, WHITE, INK
from engine import swarm as SW
from engine.ivy import move

RED    = (1.00, 0.28, 0.32)
YELLOW = (1.00, 0.88, 0.20)
BLUE   = (0.24, 0.62, 1.00)
ORANGE = (1.00, 0.56, 0.14)
PURPLE = (0.74, 0.36, 1.00)
GREEN  = (0.34, 0.94, 0.48)
PINK   = (1.00, 0.50, 0.78)
SKY    = (0.35, 0.86, 1.00)
WOOD   = (0.78, 0.52, 0.26)
WOOD_D = (0.54, 0.34, 0.14)
POT_C  = (0.18, 0.16, 0.34)
POT_HI = (0.32, 0.28, 0.56)
DARK   = (0.08, 0.09, 0.14)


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


def _draw_sparkle_burst(ui, glow, cx, cy, k, color, a=1.0):
    """Radial sparkle explosion from pot rim when k goes 0..1."""
    if k <= 0.005 or k >= 1.0 or a <= 0.003:
        return
    fade = math.sin(math.pi * k)
    glow.circle(cx, cy, 40 + k * 240, stroke=color, sw=14 * (1.0 - k), a=a * fade * 0.9)
    cols = [color, WHITE, YELLOW, PINK, SKY]
    for i in range(14):
        ang = i * (2 * math.pi / 14) + 0.15
        dist = 55 + k * (240 + (i % 3) * 55)
        sx = cx + math.cos(ang) * dist
        sy = cy + math.sin(ang) * dist * 0.72 - k * 45
        sr = (24 - (i % 3) * 4) * fade
        _draw_sparkle(glow, sx, sy, sr * 1.4, cols[i % 5], a * fade * 0.85)
        _draw_sparkle(ui, sx, sy, sr, WHITE if i % 2 == 0 else color, a * fade)


def _draw_paint_blob(ui, glow, cx, cy, r, color, label, a, t):
    """Glowing glossy cartoon paint blob with optional label pill underneath."""
    if a <= 0.003 or r <= 1.0:
        return
    wob_x = 1.0 + 0.06 * math.sin(t * 6.5)
    wob_y = 1.0 - 0.06 * math.sin(t * 6.5)
    glow.circle(cx, cy, r * 1.35, fill=color, a=a * 0.35)
    _draw_oval(ui, cx, cy, r * wob_x, r * wob_y, fill=color, a=a, stroke=WHITE, sw=4.5)
    # Glossy highlight
    _draw_oval(ui, cx - r * 0.30, cy - r * 0.30, r * 0.28, r * 0.16, fill=WHITE, a=a * 0.75, rot_deg=-30)
    # Cute little paint-drop cheeks & smile
    ui.circle(cx - r * 0.22, cy - r * 0.05, r * 0.11, fill=DARK, a=a)
    ui.circle(cx + r * 0.22, cy - r * 0.05, r * 0.11, fill=DARK, a=a)
    ui.circle(cx - r * 0.19, cy - r * 0.09, r * 0.04, fill=WHITE, a=a)
    ui.circle(cx + r * 0.25, cy - r * 0.09, r * 0.04, fill=WHITE, a=a)
    _draw_smile(ui, cx, cy + r * 0.12, r * 0.18, r * 0.16, DARK, a, sw=3.2)
    if label:
        ui.rrect(cx - 86, cy + r + 14, 172, 46, 23, fill=color, a=a * 0.95, stroke=WHITE, sw=3.0)
        ui.text(label, cx, cy + r + 48, 28, DARK if color == YELLOW else WHITE, a=a, weight=900, align="c")


def _draw_arc_blob(ui, glow, x0, y0, x1, y1, k, color, label, a, t):
    """Paint blob hovering then arcing parabolically into the pot! k<0: hover, 0..1: arc, >1: splashed."""
    if a <= 0.003 or k >= 1.0:
        return
    if k <= 0.0:
        bob = math.sin(t * 5.0) * 10.0
        _draw_paint_blob(ui, glow, x0, y0 + bob, 68, color, label, a, t)
    else:
        bx = x0 + (x1 - x0) * k
        by = y0 + (y1 - y0) * k - 175.0 * (4.0 * k * (1.0 - k))
        br = 68 * (1.0 - 0.35 * k)
        # Droplet trail behind flying blob
        for d in range(1, 4):
            kd = max(0.0, k - d * 0.07)
            tx = x0 + (x1 - x0) * kd
            ty = y0 + (y1 - y0) * kd - 175.0 * (4.0 * kd * (1.0 - kd))
            ui.circle(tx, ty, max(4.0, 18 - d * 4), fill=color, a=a * (0.7 - d * 0.18))
        _draw_paint_blob(ui, glow, bx, by, br, color, "", a * (1.0 - 0.25 * k), t)


def _draw_magic_pot(ui, glow, cx, cy, t, liquid_col, swirl_speed, pop_boost, mystery_q, a):
    """Giant cute smiling Rainbow Magic Cauldron with swirling paint vortex, wooden spoon & bubbles!"""
    if a <= 0.003:
        return
    rim_y = cy - 120
    # Soft glow under pot
    glow.circle(cx, cy + 40, 260, fill=liquid_col, a=a * (0.20 + 0.15 * pop_boost))

    # Bobbing wooden magic spoon stirring inside the rim (drawn behind front rim lip)
    sp_ang = t * swirl_speed
    sx = cx + math.cos(sp_ang) * 110.0
    sy = rim_y - 10 + math.sin(sp_ang) * 18.0
    c = ui.c
    c.save()
    c.translate(sx, sy)
    c.rotate(18.0 + math.cos(sp_ang) * 12.0)
    # Wooden handle sticking out
    ui.rrect(-14, -155, 28, 175, 14, fill=WOOD, a=a, stroke=WOOD_D, sw=4.0)
    ui.circle(0, -148, 16, fill=YELLOW, a=a, stroke=WHITE, sw=3.0)  # magic star knob
    c.restore()

    # Rising bubbling steam circles floating up from rim
    for i in range(7):
        ph = (t * 0.55 + i * 0.145) % 1.0
        bx = cx - 135 + (i * 45) + math.sin(t * 3.0 + i * 1.4) * 18.0
        by = rim_y - 15 - ph * 170.0
        br = (14 + (i % 3) * 6) * (0.6 + 0.5 * ph)
        al = math.sin(math.pi * ph) * a
        glow.circle(bx, by, br + 4, fill=liquid_col, a=al * 0.35)
        ui.circle(bx, by, br, fill=liquid_col, a=al * 0.52, stroke=WHITE, sw=2.5)
        ui.circle(bx - br * 0.3, by - br * 0.3, br * 0.24, fill=WHITE, a=al * 0.85)

    # Pot scale bounce on pop!
    sc = 1.0 + 0.09 * pop_boost + 0.015 * math.sin(t * 4.0)
    c.save()
    c.translate(cx, cy + 20)
    c.scale(sc, 2.0 - sc if pop_boost > 0.05 else sc)
    c.translate(-cx, -(cy + 20))

    # Cute rounded cauldron feet
    _draw_oval(ui, cx - 125, cy + 162, 46, 26, fill=POT_C, a=a, stroke=POT_HI, sw=4.0)
    _draw_oval(ui, cx + 125, cy + 162, 46, 26, fill=POT_C, a=a, stroke=POT_HI, sw=4.0)

    # Side handles
    ui.circle(cx - 218, cy - 30, 38, stroke=POT_HI, sw=14.0, a=a)
    ui.circle(cx + 218, cy - 30, 38, stroke=POT_HI, sw=14.0, a=a)

    # Round cauldron belly
    _draw_oval(ui, cx, cy + 18, 220, 152, fill=POT_C, a=a, stroke=POT_HI, sw=6.0)
    # Glossy crescent highlight on left belly
    _draw_oval(ui, cx - 142, cy - 10, 24, 64, fill=WHITE, a=a * 0.14, rot_deg=18)

    # Rainbow magic gem band across lower belly
    gems = [RED, ORANGE, YELLOW, GREEN, SKY, PURPLE]
    for gi, gc in enumerate(gems):
        gx = cx - 125 + gi * 50
        gy = cy + 108 + math.sin(gi * 0.6) * 8
        glow.circle(gx, gy, 15, fill=gc, a=a * 0.55)
        ui.circle(gx, gy, 11, fill=gc, a=a, stroke=WHITE, sw=2.5)

    # Adorable smiling face on the front of the pot
    blink = 1.0 if (t % 3.4) < 0.14 else 0.0
    for s in (-1, 1):
        ex, ey = cx + s * 62, cy + 2
        if blink > 0.5:
            _draw_smile(ui, ex, ey, 16, -10, WHITE, a, sw=4.5)
        else:
            ui.circle(ex, ey, 20, fill=WHITE, a=a)
            ui.circle(ex + s * 3, ey, 12, fill=DARK, a=a)
            ui.circle(ex + s * 6, ey - 5, 4.5, fill=WHITE, a=a)
        _draw_oval(ui, cx + s * 96, cy + 28, 20, 11, fill=PINK, a=a * 0.65)
    # Big happy grin
    _draw_smile(ui, cx, cy + 26, 40, 38 + 14 * pop_boost, WHITE, a, sw=6.0)

    # Cauldron rim & swirling paint vortex inside
    _draw_oval(ui, cx, rim_y, 202, 46, fill=POT_HI, a=a, stroke=WHITE, sw=4.0)
    _draw_oval(ui, cx, rim_y + 2, 180, 34, fill=liquid_col, a=a * 0.95)
    glow.circle(cx, rim_y, 145, fill=liquid_col, a=a * 0.25)

    # Animated swirling vortex arcs squashed cleanly inside the elliptical liquid rim
    c.save()
    c.translate(cx, rim_y + 2)
    c.scale(1.0, 0.22)
    for v in range(3):
        a0 = (t * swirl_speed * 55 + v * 120) % 360
        ui.arc(0, 0, 52 + v * 42, a0, a0 + 105, WHITE, a=a * 0.65, sw=8.0)
    c.restore()

    # Mystery "?" badge on the cauldron if mystery mode active
    if mystery_q > 0.01:
        qm = 1.0 + 0.10 * math.sin(t * 7.0)
        glow.circle(cx, rim_y - 165, 76 * qm, fill=YELLOW, a=a * mystery_q * 0.45)
        ui.circle(cx, rim_y - 165, 66 * qm, fill=(0.10, 0.12, 0.24), a=a * mystery_q * 0.95, stroke=YELLOW, sw=5.5)
        ui.text("?", cx, rim_y - 130, 96 * qm, YELLOW, a=a * mystery_q, weight=900, align="c")

    c.restore()


def _draw_smiling_orange(ui, glow, cx, cy, t, k, a):
    """Giant smiling Juicy Orange fruit floating above the cauldron!"""
    if a <= 0.003 or k <= 0.01:
        return
    sc = back(k, 1.8) * (1.0 + 0.04 * math.sin(t * 5.5))
    bob = math.sin(t * 4.2) * 10.0
    cy += bob
    r = 104 * sc
    glow.circle(cx, cy, r + 32, fill=ORANGE, a=a * 0.35)
    # Stem & bright green leaf
    ui.line(cx, cy - r + 6, cx + 6, cy - r - 28, WOOD, a=a, sw=9.0)
    _draw_oval(ui, cx + 36, cy - r - 18, 34, 16, fill=GREEN, a=a, stroke=WHITE, sw=3.0, rot_deg=-24)
    # Juicy orange body
    ui.circle(cx, cy, r, fill=ORANGE, a=a, stroke=(1.00, 0.78, 0.36), sw=5.5)
    _draw_oval(ui, cx - r * 0.35, cy - r * 0.32, r * 0.25, r * 0.14, fill=WHITE, a=a * 0.55, rot_deg=-35)
    # Cute peel dimples
    for dx, dy in [(-58, 34), (-44, 54), (56, 36), (44, 56)]:
        ui.circle(cx + dx * sc, cy + dy * sc, 4.0 * sc, fill=(0.86, 0.40, 0.06), a=a * 0.65)
    # Smiling face
    for s in (-1, 1):
        ui.circle(cx + s * 32 * sc, cy - 12 * sc, 15 * sc, fill=DARK, a=a)
        ui.circle(cx + s * 32 * sc + 5 * sc, cy - 17 * sc, 5.5 * sc, fill=WHITE, a=a)
        _draw_oval(ui, cx + s * 54 * sc, cy + 12 * sc, 15 * sc, 9 * sc, fill=RED, a=a * 0.55)
    _draw_smile(ui, cx, cy + 14 * sc, 26 * sc, 26 * sc, DARK, a, sw=5.0)


def _draw_smiling_grapes(ui, glow, cx, cy, t, k, a):
    """Bouncy smiling Purple Grapes cluster floating above the cauldron!"""
    if a <= 0.003 or k <= 0.01:
        return
    sc = back(k, 1.8) * (1.0 + 0.04 * math.sin(t * 5.8))
    bob = math.sin(t * 4.6) * 10.0
    cy += bob
    glow.circle(cx, cy, 130 * sc, fill=PURPLE, a=a * 0.35)
    # Stem + green leaf
    ui.line(cx, cy - 75 * sc, cx, cy - 122 * sc, WOOD, a=a, sw=8.0)
    _draw_oval(ui, cx + 34 * sc, cy - 106 * sc, 34 * sc, 16 * sc, fill=GREEN, a=a, stroke=WHITE, sw=3.0, rot_deg=-22)
    # Cluster of 10 glossy purple grapes
    rows = [
        (-56, -46), (0, -46), (56, -46),
        (-42, 4), (14, 4), (52, 4),
        (-28, 52), (28, 52),
        (0, 92),
    ]
    # Symmetrical neat bunch
    grapes = [
        (-54, -44), (0, -48), (54, -44),
        (-36, 4), (0, 2), (36, 4),
        (-22, 48), (22, 48),
        (0, 86),
    ]
    for gx, gy in grapes:
        px, py = cx + gx * sc, cy + gy * sc
        ui.circle(px, py, 32 * sc, fill=PURPLE, a=a, stroke=(0.90, 0.68, 1.00), sw=3.5)
        ui.circle(px - 10 * sc, py - 10 * sc, 7 * sc, fill=WHITE, a=a * 0.55)
    # Cute happy face centered on the bunch
    for s in (-1, 1):
        ui.circle(cx + s * 24 * sc, cy - 8 * sc, 11 * sc, fill=DARK, a=a)
        ui.circle(cx + s * 24 * sc + 3.5 * sc, cy - 12 * sc, 4 * sc, fill=WHITE, a=a)
        _draw_oval(ui, cx + s * 42 * sc, cy + 12 * sc, 12 * sc, 7 * sc, fill=PINK, a=a * 0.7)
    _draw_smile(ui, cx, cy + 14 * sc, 20 * sc, 20 * sc, WHITE, a, sw=4.5)


def _draw_green_badge(ui, glow, cx, cy, t, k, a):
    """Giant emerald sparkle badge for BLUE + YELLOW = GREEN!"""
    if a <= 0.003 or k <= 0.01:
        return
    sc = back(k, 1.8) * (1.0 + 0.05 * math.sin(t * 6.5))
    bob = math.sin(t * 4.8) * 10.0
    cy += bob
    glow.circle(cx, cy, 138 * sc, fill=GREEN, a=a * 0.42)
    ui.circle(cx, cy, 108 * sc, fill=GREEN, a=a * 0.95, stroke=WHITE, sw=6.0)
    # Cute sprout leaf icon on top of the badge
    _draw_oval(ui, cx - 22 * sc, cy - 116 * sc, 26 * sc, 14 * sc, fill=GREEN, a=a, stroke=WHITE, sw=3.0, rot_deg=30)
    _draw_oval(ui, cx + 22 * sc, cy - 116 * sc, 26 * sc, 14 * sc, fill=GREEN, a=a, stroke=WHITE, sw=3.0, rot_deg=-30)
    ui.text("GREEN!", cx, cy + 20 * sc, 54 * sc, DARK, a=a, weight=900, align="c")
    for i in range(8):
        ang = t * 1.8 + i * math.pi / 4
        _draw_sparkle(glow, cx + math.cos(ang) * 140 * sc, cy + math.sin(ang) * 140 * sc,
                      15, YELLOW if i % 2 == 0 else GREEN, a)


def _draw_equation_bar(ui, glow, c1_col, c1_name, c2_col, c2_name, res_col, res_name, a):
    """Clean bottom visual color-equation pill: [COL1] + [COL2] = [RESULT]!"""
    if a <= 0.003:
        return
    bx, by, bw, bh = 420, 898, 1080, 92
    ui.panel(bx, by, bw, bh, tint=res_col, a=a, r=32, strength=0.80)
    glow.rrect(bx, by, bw, bh, 32, stroke=res_col, sw=3.5, a=a * 0.55)
    cy = by + bh / 2

    # Dot 1 + Name
    ui.circle(bx + 76, cy, 26, fill=c1_col, a=a, stroke=WHITE, sw=3.5)
    ui.text(c1_name, bx + 118, cy + 13, 36, c1_col, a=a, weight=900)
    ui.text("+", bx + 335, cy + 15, 46, WHITE, a=a, weight=900, align="c")

    # Dot 2 + Name
    ui.circle(bx + 412, cy, 26, fill=c2_col, a=a, stroke=WHITE, sw=3.5)
    ui.text(c2_name, bx + 454, cy + 13, 36, c2_col, a=a, weight=900)
    ui.text("=", bx + 688, cy + 15, 46, WHITE, a=a, weight=900, align="c")

    # Result Dot + Name
    glow.circle(bx + 765, cy, 34, fill=res_col, a=a * 0.5)
    ui.circle(bx + 765, cy, 28, fill=res_col, a=a, stroke=WHITE, sw=4.0)
    ui.text(res_name, bx + 810, cy + 14, 40, res_col, a=a, weight=900)


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        # Perimeter-framed rainbow magic particles
        sw.key(self.at(0.0), 1.0,
               stars=SW.ring(960, 540, 750, SW.NS, thick=90, seed=330),
               dust=SW.cloud(SW.ND, 331),
               scol=(1.05, 0.55, 0.90), ssize=2.3,
               dcol=(0.06, 0.05, 0.14), dsize=1.1, wob=8)
        sw.key(self.at("c2", 0.0), 0.9,
               stars=SW.ring(960, 540, 740, SW.NS, thick=85, seed=332),
               scol=(1.18, 0.62, 0.22), ssize=2.6, wob=9)
        sw.key(self.at("c4", 0.0), 0.9,
               stars=SW.ring(960, 540, 740, SW.NS, thick=85, seed=333),
               scol=(0.86, 0.45, 1.20), ssize=2.6, wob=9)
        sw.key(self.at("c5", 0.0), 0.9,
               stars=SW.ring(960, 540, 760, SW.NS, thick=90, seed=334),
               scol=(0.40, 0.95, 1.15), ssize=2.5, wob=10)
        sw.key(self.at("c6", 0.0), 0.8,
               stars=SW.ring(960, 540, 730, SW.NS, thick=95, seed=335),
               scol=(0.40, 1.18, 0.56), ssize=2.9, wob=11)

    def ivy(self, t):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        return move(t, [
            (0.0,       175,  1012, 285, "ivy_explain", False),
            (c2 - 0.15, 1745, 1012, 290, "ivy_thumb",   True),
            (c3 - 0.15, 175,  1012, 285, "ivy_point",   False),
            (c4 - 0.15, 1745, 1012, 290, "ivy_peace",   True),
            (c5 - 0.15, 175,  1012, 285, "ivy_explain", False),
            (c6 - 0.15, 1655, 1005, 325, "ivy_peace",   True),
        ], dur=0.82, hop_h=65.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # Determine active liquid color & swirl speed
        if t < c1:
            liq = mix(PINK, SKY, 0.5 + 0.5 * math.sin(t * 2.5))
            swirl_sp = 2.6
            banner = "ABRACADABRA!   Color Mixing Magic Pot!"
            b_col = PINK
        elif t < c2:
            k_mix = sm(t, c1 + 1.8, c2 - 0.3)
            liq = mix(mix(RED, YELLOW, 0.5 + 0.5 * math.sin(t * 7.0)), ORANGE, k_mix)
            swirl_sp = 6.2
            banner = "SPLASH!   RED + YELLOW ... Stir, stir, stir!"
            b_col = YELLOW
        elif t < c3:
            liq = ORANGE
            swirl_sp = 3.2
            banner = "POP!   RED + YELLOW = ORANGE!"
            b_col = ORANGE
        elif t < c4:
            k_mix = sm(t, c3 + 1.8, c4 - 0.3)
            liq = mix(mix(RED, BLUE, 0.5 + 0.5 * math.sin(t * 7.0)), PURPLE, k_mix)
            swirl_sp = 6.5
            banner = "SWIRL!   RED + BLUE ... Swirl, swirl, swirl!"
            b_col = BLUE
        elif t < c5:
            liq = PURPLE
            swirl_sp = 3.2
            banner = "POP!   RED + BLUE = PURPLE!"
            b_col = PURPLE
        elif t < c6:
            liq = mix(BLUE, YELLOW, 0.5 + 0.5 * math.sin(t * 5.5))
            swirl_sp = 5.4
            banner = "MYSTERY MIX!   BLUE + YELLOW = ?"
            b_col = YELLOW
        else:
            liq = GREEN
            swirl_sp = 4.0
            banner = "POP!!   BLUE + YELLOW = GREEN!"
            b_col = GREEN

        # Top header banner
        a_top = app(t, 0.05, 0.4)
        ui.panel(250, 102, 1420, 84, tint=b_col, a=a_top, r=26)
        glow.rrect(250, 102, 1420, 84, 26, stroke=b_col, sw=3.0, a=a_top * 0.45)
        ui.text(banner, 960, 160, 44, b_col, a=a_top, weight=900, align="c")

        # Pop pulse boosts at each magical reveal
        pop_boost = max(
            pulse(t, c2 - 0.25, 0.65),
            pulse(t, c4 - 0.25, 0.65),
            pulse(t, c6 - 0.15, 0.75),
        )
        mystery_q = sm(t, c5 - 0.1, c5 + 0.3) * (1.0 - sm(t, c6 - 0.15, c6 + 0.1))

        # Centerpiece: Giant smiling Rainbow Magic Cauldron
        _draw_magic_pot(ui, glow, 960, 670, t, liq, swirl_sp, pop_boost, mystery_q, a_top)

        # ---- MIX 1: RED + YELLOW -> ORANGE (c1 .. c3) ----
        a1 = sm(t, c1 - 0.15, c1 + 0.2) * (1.0 - sm(t, c3 - 0.2, c3 + 0.1))
        if a1 > 0.01:
            # RED & YELLOW blobs arc into the pot during c1..c2
            if t < c2 + 0.2:
                k_red = (t - (c1 + 0.35)) / 1.15
                k_yel = (t - (c1 + 1.35)) / 1.15
                _draw_arc_blob(ui, glow, 520, 355, 920, 540, k_red, RED, "RED", a1, t)
                _draw_arc_blob(ui, glow, 1400, 355, 1000, 540, k_yel, YELLOW, "YELLOW", a1, t)
            # Sparkle explosion + Smiling Orange fruit at c2
            _draw_sparkle_burst(ui, glow, 960, 500, (t - (c2 - 0.28)) / 0.85, ORANGE, a1)
            k_or = sm(t, c2 - 0.15, c2 + 0.35)
            if k_or > 0.01:
                _draw_smiling_orange(ui, glow, 960, 348, t, k_or, a1 * k_or)
                _draw_equation_bar(ui, glow, RED, "RED", YELLOW, "YELLOW", ORANGE, "ORANGE!", a1 * k_or)

        # ---- MIX 2: RED + BLUE -> PURPLE (c3 .. c5) ----
        a2 = sm(t, c3 - 0.15, c3 + 0.2) * (1.0 - sm(t, c5 - 0.2, c5 + 0.1))
        if a2 > 0.01:
            if t < c4 + 0.2:
                k_red2 = (t - (c3 + 0.35)) / 1.15
                k_blu2 = (t - (c3 + 1.35)) / 1.15
                _draw_arc_blob(ui, glow, 520, 355, 920, 540, k_red2, RED, "RED", a2, t)
                _draw_arc_blob(ui, glow, 1400, 355, 1000, 540, k_blu2, BLUE, "BLUE", a2, t)
            _draw_sparkle_burst(ui, glow, 960, 500, (t - (c4 - 0.28)) / 0.85, PURPLE, a2)
            k_pu = sm(t, c4 - 0.15, c4 + 0.35)
            if k_pu > 0.01:
                _draw_smiling_grapes(ui, glow, 960, 345, t, k_pu, a2 * k_pu)
                _draw_equation_bar(ui, glow, RED, "RED", BLUE, "BLUE", PURPLE, "PURPLE!", a2 * k_pu)

        # ---- MIX 3: MYSTERY MIX! BLUE + YELLOW (c5 .. c6) ----
        a3 = sm(t, c5 - 0.15, c5 + 0.2) * (1.0 - sm(t, c6 - 0.1, c6 + 0.12))
        if a3 > 0.01:
            # BLUE & YELLOW blobs hover eagerly on left and right, then zip in right before c6!
            k_zip = sm(t, c6 - 0.65, c6 - 0.05)
            _draw_arc_blob(ui, glow, 540, 355, 920, 540, k_zip if k_zip > 0 else -1.0, BLUE, "BLUE", a3, t)
            _draw_arc_blob(ui, glow, 1380, 355, 1000, 540, k_zip if k_zip > 0 else -1.0, YELLOW, "YELLOW", a3, t)

            # Bouncing 3... 2... 1... countdown
            cd_span = max(2.0, c6 - c5)
            t3 = c5 + cd_span * 0.56
            t2 = c5 + cd_span * 0.70
            t1 = c5 + cd_span * 0.84
            cd_txt = "1!" if t >= t1 else ("2..." if t >= t2 else ("3..." if t >= t3 else "SHOUT IT OUT!"))
            cd_col = GREEN if t >= t1 else (YELLOW if t >= t2 else (SKY if t >= t3 else WHITE))
            cd_bob = abs(math.sin(t * 7.5)) * 12.0
            ui.rrect(730, 898 - cd_bob, 460, 86, 32, fill=(0.06, 0.08, 0.18), a=a3 * 0.94, stroke=cd_col, sw=5.0)
            glow.rrect(730, 898 - cd_bob, 460, 86, 32, stroke=cd_col, sw=5.0, a=a3 * 0.5)
            ui.text(cd_txt, 960, 958 - cd_bob, 46, cd_col, a=a3, weight=900, align="c")

        # ---- REVEAL: POP!! GREEN! Just like Little Sprout! (c6 .. end) ----
        a4 = sm(t, c6 - 0.1, c6 + 0.25)
        if a4 > 0.01:
            _draw_sparkle_burst(ui, glow, 960, 500, (t - (c6 - 0.12)) / 0.95, GREEN, a4)
            _draw_green_badge(ui, glow, 960, 348, t, a4, a4)
            _draw_equation_bar(ui, glow, BLUE, "BLUE", YELLOW, "YELLOW", GREEN, "GREEN!", a4)
            # Cheerful tag above Little Sprout on the right (x=1655, bottom=1005, h=325 -> head top ~680)
            jb = math.sin(t * 6.0) * 7.0
            ui.rrect(1475, 560 + jb, 360, 68, 28, fill=GREEN, a=a4 * 0.95, stroke=WHITE, sw=4.0)
            ui.text("Just like Little Sprout!", 1655, 606 + jb, 28, DARK, a=a4, weight=900, align="c")
