"""3D Danny Go!-style Continuous Corridor Choreography Engine for IvySprouts Episode 5.
Provides true 3D perspective projection down the GPU corridor, 28 continuously rushing glossy 3D orbs,
and alternating 128 BPM running/jumping/ducking/dodging/freeze-dancing Little Sprout."""
import math
import numpy as np
import skia
from engine.ui import WHITE
from engine.world import _load_item, draw_item

# Pre-seeded 3D corridor floating orbs (like Danny Go! Burning Energy)
_RNG = np.random.default_rng(2026)
_ORBS = []
for i in range(30):
    side = -1 if (i % 2 == 0) else 1
    # Place along left wall, right wall, and upper ceiling edges so center lane stays open for runner
    if i % 5 == 0:
        ox = float(_RNG.uniform(-1.35, 1.35))
        oy = float(_RNG.uniform(0.55, 0.98))
    else:
        ox = float(side * _RNG.uniform(0.95, 1.72))
        oy = float(_RNG.uniform(-0.78, 0.92))
    oz0 = float((i / 30.0) * 14.0)
    rad = float(_RNG.uniform(0.14, 0.24))
    kind = i % 3  # 0=sunny gold, 1=bright cyan, 2=hot pink/mint accent
    _ORBS.append((ox, oy, oz0, rad, kind))


def project(x3, y3, z3):
    """Project 3D corridor coordinates (x3 in [-1.9,1.9], y3 in [-1.05,1.15], z3 > 0.4) to 1920x1080 screen."""
    f = 1080.0 * 1.25
    z = max(0.35, float(z3))
    sx = 960.0 + (x3 / z) * f
    sy = 540.0 + 0.04 * 1080.0 - (y3 / z) * f
    sc = f / z
    return sx, sy, sc


def _draw_glossy_orb(ui, glow, cx, cy, r, col, a):
    if r < 2.0 or a <= 0.01:
        return
    if cx + r < -40 or cx - r > 1960 or cy + r < -40 or cy - r > 1120:
        return
    c = ui.c
    # 3D radial gradient sphere shading (bright specular top-left -> rich color -> deep shaded bottom-right)
    c_hi = skia.Color(
        min(255, int((col[0] * 0.55 + 0.45) * 255)),
        min(255, int((col[1] * 0.55 + 0.45) * 255)),
        min(255, int((col[2] * 0.55 + 0.45) * 255)),
        int(255 * a),
    )
    c_mid = skia.Color(int(col[0] * 255), int(col[1] * 255), int(col[2] * 255), int(255 * a))
    c_sh = skia.Color(int(col[0] * 115), int(col[1] * 115), int(col[2] * 125), int(255 * a))
    shader = skia.GradientShader.MakeRadial(
        center=(cx - r * 0.30, cy - r * 0.32),
        radius=r * 1.28,
        colors=[c_hi, c_mid, c_sh],
        positions=[0.0, 0.52, 1.0],
    )
    c.drawCircle(cx, cy, r, skia.Paint(Shader=shader, AntiAlias=True))
    # Subtle soft bloom rim on closer orbs
    if r > 20.0:
        glow.circle(cx, cy, r * 0.85, fill=col, a=a * 0.16)


def draw_corridor_orbs(ui, glow, t_global, speed=1.0, accent=None, z_min=1.2, z_max=15.0):
    """Draw 30 floating 3D glossy orbs rushing continuously past the camera (sorted far -> near)."""
    pal = [
        (1.00, 0.78, 0.14),  # Danny Go! sunny gold
        (0.32, 0.86, 1.00),  # Bright cyan
        accent if accent is not None else (1.00, 0.42, 0.78),
    ]
    z_span = 14.0
    drawn = []
    for ox, oy, oz0, rad, kind in _ORBS:
        z = (oz0 - t_global * (4.2 * speed)) % z_span + 0.65
        if z < z_min or z > z_max:
            continue
        # Gentle float bob
        by = oy + math.sin(t_global * 2.6 + oz0) * 0.05
        sx, sy, sc = project(ox, by, z)
        sr = rad * sc
        fade_far = min(1.0, max(0.0, (14.5 - z) / 3.5))
        fade_near = min(1.0, max(0.0, (z - 0.65) / 0.55))
        a = fade_far * fade_near * 0.96
        drawn.append((z, sx, sy, sr, pal[kind], a))
    drawn.sort(key=lambda item: -item[0])  # far to near
    for _, sx, sy, sr, col, a in drawn:
        _draw_glossy_orb(ui, glow, sx, sy, sr, col, a)


def draw_runner(ui, glow, t_global, x=960.0, y_floor=955.0, h=430.0,
                jump_h=0.0, duck_k=0.0, lean=0.0, speed=1.0, freeze=False, a=1.0):
    """Draw 3D Little Sprout running continuously at 128 BPM with alternating L/R strides,
    squash & stretch, realistic glossy floor shadow, jumps, ducks, dodges, and freeze poses!"""
    if a <= 0.01:
        return
    bpm = 128.0 * speed
    stride_phase = t_global * (bpm / 60.0)  # 1 beat = 1 step!
    step_idx = int(math.floor(stride_phase))
    frac = stride_phase - step_idx

    if freeze:
        pose = "sprout_run_r"
        bob = 0.0
        tilt = -14.0
        sx, sy = 1.04, 0.96
    else:
        pose = "sprout_run_l" if (step_idx % 2 == 0) else "sprout_run_r"
        # Bouncy vertical stride arc peaking mid-step
        bob = math.sin(frac * math.pi) * (24.0 + 10.0 * min(1.0, speed - 0.8)) * (1.0 - 0.7 * duck_k)
        # Rhythmic shoulder/head sway + dodge lean
        sway_deg = (5.0 if step_idx % 2 == 0 else -5.0) * math.sin(frac * math.pi)
        tilt = sway_deg + lean
        # Lively squash on landing, stretch on jump/peak
        squash = math.sin(frac * math.pi) * 0.055
        sx = (1.0 - squash) * (1.0 + 0.16 * duck_k)
        sy = (1.0 + squash) * (1.0 - 0.28 * duck_k)

    if jump_h > 5.0:
        sx *= 0.94
        sy *= 1.08

    dh = h * sy
    cy = y_floor - dh * 0.48 - bob - jump_h

    # Glossy dance-floor contact shadow directly under runner
    sh_w = h * (0.28 - 0.07 * min(1.0, (bob + jump_h) / 200.0))
    sh_a = max(0.10, 0.46 * a * (1.0 - min(0.65, (bob + jump_h) / 260.0)))
    ui.c.drawOval(
        skia.Rect.MakeXYWH(x - sh_w, y_floor - 18, sh_w * 2, 36),
        skia.Paint(Color=skia.Color(4, 6, 14, int(255 * sh_a)),
                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0)),
    )
    # Soft emerald floor rim-glow reflection under Little Sprout's shoes!
    glow.circle(x, y_floor + 4, sh_w * 0.75, fill=(0.35, 0.95, 0.55), a=0.22 * a)

    draw_item(ui, pose, x, cy, h, a=a, bob=0.0, tilt=tilt, sx=sx, sy=sy, shadow=False)


def draw_action_banner(ui, glow, text, col, a, y=126, size=64, sub=None):
    """Big punchy Danny Go!-style floating action cue banner (JUMP!, DUCK!, DODGE LEFT!, TURBO!)."""
    if a <= 0.01:
        return
    bw = min(1100, max(440, len(text) * int(size * 0.68) + 120))
    bh = 112 if sub else 94
    bx = 960 - bw / 2
    by = y - bh / 2
    ui.panel(bx, by, bw, bh, tint=col, a=a * 0.90, r=32)
    glow.rrect(bx, by, bw, bh, 32, stroke=col, sw=4.5, a=a * 0.92)
    if sub:
        ui.text(text, 960, by + 56, size, WHITE, a=a, weight=800, align="c")
        ui.text(sub, 960, by + 94, 28, col, a=a, weight=700, align="c")
    else:
        ui.text(text, 960, by + bh * 0.66, size, WHITE, a=a, weight=800, align="c")
