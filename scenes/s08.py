"""s08: Microbiology II — 3-Column CSF Profile with drawn lumbar-puncture tubes,
Age-Based Meningitis Pathogen Ladder with icons, Nontuberculous Mycobacteria (MAC & M. marinum),
and an original QCard practice question on elderly bacterial meningitis (+ Ampicillin for Listeria)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon
from engine.qcard import QCard

CYAN = (0.36, 0.86, 1.00)
SOFT_BLUE = (0.52, 0.74, 1.00)
PURPLE = (0.76, 0.56, 1.00)


def _draw_csf_tube(ui, glow, cx, top_y, tube_w, tube_h, kind, color, fill_k, t, a):
    """Draw an animated lumbar-puncture CSF collection tube with fluid, meniscus, cells, and glucose."""
    if a <= 0.005:
        return
    x0 = cx - tube_w / 2
    r = tube_w / 2
    # Fluid height inside tube
    fh = tube_h * 0.72 * clamp(fill_k)
    fy = top_y + tube_h - fh

    # Outer glass rim & body
    ui.rrect(x0 - 4, top_y - 5, tube_w + 8, 10, 4, fill=INK, a=0.22 * a, stroke=INK, sw=1.4, sa=0.55 * a)
    ui.rrect(x0, top_y, tube_w, tube_h, r * 0.85, fill=(0.05, 0.07, 0.12), a=0.65 * a)

    # Fluid fill with turbidity/color
    if fh > 4:
        turb = 0.42 if kind == "bact" else (0.18 if kind == "viral" else 0.28)
        ui.rrect(x0 + 3, fy, tube_w - 6, fh - 2, min(r * 0.75, fh / 2), fill=color, a=turb * a)
        # Animated meniscus wave
        men_pts = []
        for i in range(9):
            u = i / 8.0
            mx = x0 + 4 + (tube_w - 8) * u
            my = fy + 2.2 * math.sin(u * math.pi * 2 + t * 2.6 + (0 if kind == "bact" else 2.0))
            men_pts.append((mx, my))
        ui.poly(men_pts, color=mix(color, WHITE, 0.45), a=0.85 * a, sw=2.0)
        glow.poly(men_pts, color=color, a=0.55 * a, sw=2.5)

        # Microscopic contents inside fluid
        if fill_k > 0.35:
            ck = sm(fill_k, 0.35, 0.95) * a
            if kind == "bact":
                # Multi-lobed PMNs (neutrophils) + small rod bacteria eating tiny glucose dots
                pmn_pos = [(-0.22, 0.28), (0.18, 0.44), (-0.16, 0.62), (0.20, 0.76), (-0.02, 0.48)]
                for idx, (ox, oy) in enumerate(pmn_pos):
                    px = cx + ox * (tube_w - 16) + 2.5 * math.sin(t * 1.5 + idx * 1.3)
                    py = fy + oy * (fh - 14) + 2.0 * math.cos(t * 1.3 + idx)
                    ui.circle(px, py, 6.2, fill=BAD, a=0.28 * ck, stroke=mix(BAD, WHITE, 0.3), sw=1.2)
                    # 3-lobed nucleus
                    for lobe in (-1, 0, 1):
                        ui.circle(px + lobe * 2.3, py + (1.2 if lobe == 0 else -0.8), 1.6, fill=WHITE, a=0.85 * ck)
                # Tiny bacteria rods
                for idx in range(4):
                    bx = cx + ((idx % 2) * 2 - 1) * (tube_w * 0.24) + 3 * math.cos(t * 2.2 + idx)
                    by = fy + (0.22 + idx * 0.18) * (fh - 10)
                    ui.line(bx - 3, by - 1.5, bx + 3, by + 1.5, WARN, a=0.85 * ck, sw=2.2)
            elif kind == "viral":
                # Clear fluid: few round-nucleus lymphocytes + abundant bright glucose dots
                lym_pos = [(-0.18, 0.38), (0.18, 0.64)]
                for idx, (ox, oy) in enumerate(lym_pos):
                    px = cx + ox * (tube_w - 16) + 2.0 * math.sin(t * 1.1 + idx)
                    py = fy + oy * (fh - 14) + 2.0 * math.cos(t * 1.0 + idx)
                    ui.circle(px, py, 5.5, fill=CYAN, a=0.22 * ck, stroke=CYAN, sw=1.2)
                    ui.circle(px, py, 3.2, fill=mix(CYAN, WHITE, 0.5), a=0.85 * ck)
                # Normal glucose sparkles
                for idx in range(7):
                    ang = idx * 0.9 + t * 0.6
                    gx = cx + math.cos(ang) * (tube_w * 0.28)
                    gy = fy + (0.18 + (idx / 7.0) * 0.68) * (fh - 10)
                    ui.circle(gx, gy, 2.2, fill=GOOD, a=0.90 * ck)
            else:
                # Fungal / TB: hazy fluid, lymphocytes + budding yeast / acid-fast rods, low glucose
                lym_pos = [(-0.20, 0.30), (0.16, 0.50), (-0.12, 0.72)]
                for idx, (ox, oy) in enumerate(lym_pos):
                    px = cx + ox * (tube_w - 16) + 2.0 * math.sin(t * 1.2 + idx)
                    py = fy + oy * (fh - 14) + 2.0 * math.cos(t * 1.1 + idx)
                    ui.circle(px, py, 5.5, fill=WARN, a=0.24 * ck, stroke=WARN, sw=1.2)
                    ui.circle(px, py, 3.1, fill=WHITE, a=0.80 * ck)
                # Budding yeast / fungal figure-8
                yx = cx + 0.18 * (tube_w - 16)
                yy = fy + 0.70 * (fh - 14) + 2.0 * math.sin(t * 1.4)
                ui.circle(yx, yy, 3.5, stroke=WHITE, sw=1.3, a=0.85 * ck)
                ui.circle(yx + 4.0, yy - 3.2, 2.1, stroke=WHITE, sw=1.2, a=0.85 * ck)

    # Glass tube border & specular highlight
    ui.rrect(x0, top_y, tube_w, tube_h, r * 0.85, stroke=mix(color, WHITE, 0.45), sw=2.0, sa=0.82 * a)
    ui.line(x0 + 6, top_y + 12, x0 + 6, top_y + tube_h - 18, WHITE, a=0.22 * a, sw=2.0)

    # Side opening-pressure manometer column next to tube
    mx = x0 - 15
    mh = tube_h - 12
    my_bot = top_y + tube_h - 4
    ui.line(mx, top_y + 8, mx, my_bot, DIM, a=0.40 * a, sw=4.0)
    p_frac = (0.90 if kind == "bact" else (0.38 if kind == "viral" else 0.78)) * clamp(fill_k)
    p_col = BAD if kind == "bact" else (GOOD if kind == "viral" else WARN)
    ph = mh * p_frac
    if ph > 2:
        ui.line(mx, my_bot, mx, my_bot - ph, p_col, a=0.92 * a, sw=4.2)
        glow.line(mx, my_bot, mx, my_bot - ph, p_col, a=0.55 * a, sw=5.5)
        ui.circle(mx, my_bot - ph, 3.5, fill=WHITE, a=0.9 * a)


def _draw_aquarium_hand(ui, glow, x, y, w, h, k, t, a):
    """Draw an animated aquarium tank with swimming fish + hand with red subcutaneous nodules (M. marinum)."""
    if a <= 0.005 or k <= 0.01:
        return
    # Left side: small aquarium tank
    tx, ty, tw, th = x, y + 6, w * 0.50, h - 12
    ui.rrect(tx, ty, tw, th, 10, fill=(0.04, 0.14, 0.22), a=0.72 * a * k, stroke=CYAN, sw=2.0, sa=0.75 * a * k)
    # Animated water surface wave
    w_pts = []
    wy = ty + 20
    for i in range(13):
        u = i / 12.0
        w_pts.append((tx + 5 + (tw - 10) * u, wy + 2.8 * math.sin(u * math.pi * 3 + t * 2.8)))
    ui.poly(w_pts, color=CYAN, a=0.85 * a * k, sw=2.0)
    glow.poly(w_pts, color=CYAN, a=0.45 * a * k, sw=2.5)
    # Rising bubbles
    for bi in range(4):
        prog = (t * 0.45 + bi * 0.26) % 1.0
        bx = tx + 22 + bi * (tw - 44) / 3.0 + 3.0 * math.sin(t * 2.0 + bi)
        by = ty + th - 12 - prog * (th - 36)
        ui.circle(bx, by, 2.5 + (bi % 2), stroke=mix(CYAN, WHITE, 0.5), sw=1.2, a=0.65 * (1 - prog) * a * k)
    # Animated swimming fish silhouette
    fx = tx + tw * 0.52 + (tw * 0.22) * math.sin(t * 1.1)
    fy = ty + th * 0.58 + 5.0 * math.sin(t * 2.2)
    dir_x = 1.0 if math.cos(t * 1.1) >= 0 else -1.0
    fish = skia.Path()
    fish.moveTo(fx + dir_x * 18, fy)
    fish.cubicTo(fx + dir_x * 6, fy - 11, fx - dir_x * 8, fy - 9, fx - dir_x * 16, fy)
    fish.lineTo(fx - dir_x * 24, fy - 8)
    fish.lineTo(fx - dir_x * 24, fy + 8)
    fish.lineTo(fx - dir_x * 16, fy)
    fish.cubicTo(fx - dir_x * 8, fy + 9, fx + dir_x * 6, fy + 11, fx + dir_x * 18, fy)
    ui.path(fish, mix(CYAN, WHITE, 0.4), a=0.90 * a * k, sw=1.8, fill=CYAN, fa=0.30 * a * k)
    ui.circle(fx + dir_x * 10, fy - 2, 1.8, fill=WHITE, a=0.9 * a * k)

    # Connector arrow from tank to hand
    ax0 = tx + tw + 10
    ax1 = x + w * 0.58
    ay = y + h * 0.50
    ui.arrow(ax0, ay, ax1, ay, WARN, a=0.85 * a * k, sw=2.4, k=clamp((k - 0.25) / 0.5), head=9)

    # Right side: stylized hand silhouette with glowing red sporotrichoid/nodular lesions
    hx = x + w * 0.78
    hy = y + h * 0.56
    hand = skia.Path()
    # Palm + 4 fingers + thumb
    hand.moveTo(hx - 20, hy + 42)
    hand.lineTo(hx - 24, hy + 10)
    # Thumb
    hand.lineTo(hx - 40, hy - 4)
    hand.cubicTo(hx - 44, hy - 10, hx - 37, hy - 16, hx - 31, hy - 10)
    hand.lineTo(hx - 18, hy - 1)
    # Index
    hand.lineTo(hx - 18, hy - 40)
    hand.cubicTo(hx - 18, hy - 47, hx - 8, hy - 47, hx - 8, hy - 40)
    hand.lineTo(hx - 6, hy - 8)
    # Middle
    hand.lineTo(hx - 3, hy - 46)
    hand.cubicTo(hx - 3, hy - 53, hx + 7, hy - 53, hx + 7, hy - 46)
    hand.lineTo(hx + 8, hy - 8)
    # Ring
    hand.lineTo(hx + 12, hy - 41)
    hand.cubicTo(hx + 12, hy - 48, hx + 21, hy - 48, hx + 21, hy - 41)
    hand.lineTo(hx + 20, hy - 5)
    # Pinky
    hand.lineTo(hx + 25, hy - 28)
    hand.cubicTo(hx + 25, hy - 34, hx + 33, hy - 34, hx + 33, hy - 28)
    hand.lineTo(hx + 28, hy + 12)
    hand.lineTo(hx + 20, hy + 42)
    hand.close()
    ui.path(hand, INK, a=0.82 * a * k, sw=2.0, k=clamp(k * 1.1), fill=INK, fa=0.10 * a * k)

    # Pulsing red hand nodules (M. marinum fish-tank granuloma)
    nodules = [(hx - 13, hy - 22), (hx - 6, hy + 2), (hx + 4, hy + 20)]
    for ni, (nx, ny) in enumerate(nodules):
        nk = sm(k, 0.45 + ni * 0.12, 0.80 + ni * 0.12)
        if nk > 0:
            p = 1.0 + 0.18 * math.sin(t * 3.2 + ni * 1.1)
            glow.circle(nx, ny, 7.5 * p, fill=BAD, a=0.55 * a * nk)
            ui.circle(nx, ny, 5.2, fill=BAD, a=0.95 * a * nk, stroke=WHITE, sw=1.2)


def _draw_cd4_gauge(ui, glow, cx, cy, r, k, t, a):
    """Animated semicircular CD4 count gauge dropping below 50 (danger zone for MAC)."""
    if a <= 0.005 or k <= 0.01:
        return
    # Background track: -180 to 0 deg (left to right top semicircle)
    ui.arc(cx, cy, r, -180, 0, DIM, a=0.30 * a, sw=14)
    # Danger zone (<50): leftmost 35 degrees (-180 to -142)
    ui.arc(cx, cy, r, -180, -140, BAD, a=0.85 * a * k, sw=14)
    glow.arc(cx, cy, r, -180, -140, BAD, a=0.55 * a * k, sw=16)
    # Safe zone (>200): right arc
    ui.arc(cx, cy, r, -135, 0, GOOD, a=0.25 * a * k, sw=10)
    # Animated needle sweeping from normal (-40 deg) down into danger (-162 deg)
    ang_deg = -35.0 - 128.0 * ease(clamp((k - 0.15) / 0.75)) + 3.0 * math.sin(t * 2.8) * sm(k, 0.7, 1.0)
    ang = math.radians(ang_deg)
    nx = cx + (r - 12) * math.cos(ang)
    ny = cy + (r - 12) * math.sin(ang)
    ui.line(cx, cy, nx, ny, BAD, a=0.95 * a, sw=3.2)
    glow.line(cx, cy, nx, ny, BAD, a=0.60 * a, sw=4.5)
    ui.circle(cx, cy, 6.5, fill=WHITE, a=0.95 * a)
    # Numeric readout
    cd4_val = int(round(320 - 285 * ease(clamp((k - 0.15) / 0.75))))
    ui.text(f"CD4 {cd4_val}", cx, cy - 18, 26, BAD if cd4_val < 50 else WARN, a=a * k, fam="mono", weight=700, align="c")
    ui.text("< 50", cx - r + 14, cy + 24, 20, BAD, a=a * k, fam="mono", weight=700, align="c")
    ui.text("500", cx + r - 12, cy + 24, 18, DIM, a=a * k, fam="mono", align="c")


class S(Scene):
    tail = 2.4
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        # Camera shots: Panel D (intro misses) -> Panel A (CSF) -> Panel B (Pathogen Ladder)
        # -> Panel C (NTM) -> QCard spotlight -> Wide recap
        self.shots = [
            (0.0,            (1265, 560, 575, 425)),   # Panel D: Micro II misses overview
            (c1 - 0.15,      (85,   108, 1050, 455)),  # Panel A: 3-Column CSF Profile
            (c5 - 0.15,      (1130, 108, 705,  455)),  # Panel B: Age-Based Pathogen Ladder
            (c6 - 0.15,      (85,   565, 1190, 415)),  # Panel C: Nontuberculous Mycobacteria
            (c7 - 0.15,      (410,  165, 1100, 645)),  # Spotlight: QCard practice question
            (self.dur - 2.3, None),                    # Wide recap
        ]

        # Original QCard for c7..c9
        self.q = QCard(
            stem=(
                "A 68-year-old man is brought to the emergency department with high fever, "
                "neck stiffness, and acute confusion. Physical examination shows nuchal rigidity "
                "and a positive Kernig sign. Lumbar puncture is performed."
            ),
            vitals=[
                ("Temp", "39.4 °C"),
                ("CSF WBC", "2,000/µL (92% PMNs)"),
                ("Glucose", "24 mg/dL"),
                ("Protein", "210 mg/dL"),
            ],
            ask="Which empiric regimen covers all likely pathogens?",
            choices=[
                "Ceftriaxone alone",
                "Vancomycin + ceftriaxone + dexamethasone",
                "Vancomycin + ceftriaxone + dexamethasone + ampicillin",
                "Acyclovir + dexamethasone",
                "Amphotericin B + flucytosine",
            ],
            answer=2,
            box=(440, 185, 1040, 600),
            marks=[
                ("68-year-old man", "pivot"),
                ("high fever, neck stiffness, and acute confusion", "clue"),
                ("2,000/µL (92% PMNs)", "pivot"),
                ("24 mg/dL", "trap"),
                ("210 mg/dL", "clue"),
            ],
            accent=self.color,
            label="Practice Question  ·  Meningitis Empiric Therapy",
            cols=1,
            size=26.0,
        )

        # Particle swarm choreography using SW.NS (3854) and SW.ND (22000)
        # Keep stars subtle and framed away from text so typography is razor-clean
        sw.key(
            self.at(0.0), 1.4,
            stars=SW.ring(1552, 772, 310, SW.NS, thick=22, seed=801),
            dust=SW.cloud(SW.ND, 802),
            scol=(0.30, 0.72, 0.36), ssize=1.9,
            dcol=(0.03, 0.06, 0.05), dsize=1.0, wob=6.0,
        )
        # c1: 3-column CSF particle streams behind the 3 tubes (dim ambient glow)
        n1 = SW.NS // 3
        n2 = SW.NS // 3
        n3 = SW.NS - n1 - n2
        csf_pts = np.vstack([
            SW.rect_pts(145, 195, 70, 300, n1, seed=811),
            SW.rect_pts(474, 195, 70, 300, n2, seed=812),
            SW.rect_pts(803, 195, 70, 300, n3, seed=813),
        ])
        csf_col = np.zeros((SW.NS, 3), "f4")
        csf_col[:n1] = (0.55, 0.22, 0.22)
        csf_col[n1:n1 + n2] = (0.18, 0.48, 0.62)
        csf_col[n1 + n2:] = (0.58, 0.44, 0.18)
        sw.key(
            self.at("c1", 0.0), 1.6,
            stars=csf_pts, scol=csf_col, ssize=1.6,
            dcol=(0.025, 0.05, 0.04), wob=4.5, stag=0.45,
        )
        # c5: Pathogen ladder outer halo framing Panel B (clear of text)
        sw.key(
            self.at("c5", 0.0), 1.6,
            stars=SW.ring(1482, 335, 390, SW.NS, thick=20, seed=815),
            scol=(0.32, 0.72, 0.38), ssize=1.9, wob=5.0, stag=0.4,
        )
        # c6: NTM panel subtle ambient frame
        sw.key(
            self.at("c6", 0.0), 1.6,
            stars=SW.ring(680, 772, 460, SW.NS, thick=22, seed=816),
            scol=(0.24, 0.58, 0.65), ssize=1.8, wob=5.0, stag=0.4,
        )
        # c7: QCard spotlight outer ring (well outside card edges)
        sw.key(
            self.at("c7", 0.0), 1.5,
            stars=SW.ring(960, 485, 640, SW.NS, thick=24, seed=817),
            scol=(0.30, 0.68, 0.38), ssize=2.0, dcol=(0.02, 0.04, 0.035), wob=5.5,
        )
        # c9: Answer lit -> emerald glow on outer ring
        sw.key(
            self.at("c9", 0.0), 1.2,
            scol=(0.45, 1.15, 0.58), ssize=2.4, wob=5.0,
        )
        # Wide recap
        sw.key(
            self.at(self.dur - 2.3), 1.6,
            stars=SW.cloud(SW.NS, 819, 45),
            scol=(0.34, 0.72, 0.42), ssize=2.0, dcol=(0.03, 0.06, 0.05), wob=7.0,
        )

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        q_out = self.dur - 2.2
        q_on = app(t, c7, 0.55) * (1.0 - sm(t, q_out, q_out + 0.5))
        recap = sm(t, self.dur - 2.2, self.dur - 1.2)
        bg_fade = 1.0 - 0.86 * q_on  # dim background panels cleanly while QCard is spotlighted

        def vis(t_on, t_off):
            base = max(recap, 1.0 - 0.70 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)
            return base * bg_fade

        # =====================================================================
        # PANEL D (Bottom-Right): Intro Micro II Misses & Core Rule
        # =====================================================================
        ad = vis(0.0, c1)
        if ad > 0.01:
            px, py, pw, ph = 1285, 575, 535, 395
            ui.panel(px, py, pw, ph, tint=self.color, a=ad, r=20)
            ui.kicker("MICROBIOLOGY II  ·  YOUR MISSES", px + 26, py + 40, self.color, a=ad, size=20)

            rows = [
                ("Meningitis", 16, "brain", BAD, 0.4),
                ("Pneumonia", 12, "lungs", WARN, 2.5),
                ("Nontuberculous TB", 7, "bacterium", CYAN, 4.1),
            ]
            for i, (label, cnt, ic, col, dt) in enumerate(rows):
                ki = app(t, dt, 0.5)
                if ki <= 0:
                    continue
                ry = py + 82 + i * 78
                icon(ui, ic, px + 46, ry + 22, 42, col, a=ad * ki, k=sm(t, dt, dt + 0.55), t=t + i * 0.4)
                ui.text(label, px + 82, ry + 18, 25, WHITE, a=ad * ki, weight=600, max_w=270)
                bk = sm(t, dt + 0.1, dt + 1.0)
                ui.bar(px + 82, ry + 30, 315, 16, (cnt / 18.0) * bk, col, a=ad * ki, r=6)
                val = int(round(cnt * bk))
                ui.text(f"-{val}", px + pw - 28, ry + 30, 28, col, a=ad * ki, fam="mono", weight=700, align="r")

            # Bottom summary strip
            ks = app(t, 5.2, 0.6)
            if ks > 0:
                ui.rrect(px + 24, py + ph - 66, pw - 48, 44, 12, fill=self.color, a=0.12 * ad * ks,
                         stroke=self.color, sw=1.4, sa=0.55 * ad * ks)
                ui.text("CSF Pattern  ·  Age Bug  ·  Empiric Regimen", px + pw / 2, py + ph - 37, 21, WHITE,
                        a=ad * ks, weight=600, align="c", max_w=pw - 68)

        # =====================================================================
        # PANEL A (Top-Left): 3-Column CSF Profile with Lumbar-Puncture Tubes
        # =====================================================================
        aa = vis(c1 - 0.2, c5)
        if aa > 0.01:
            px, py, pw, ph = 100, 118, 1020, 435
            ui.panel(px, py, pw, ph, tint=self.color, a=aa, r=20)
            ui.kicker("SPINAL FLUID PROFILE  ·  3 COLUMNS", px + 28, py + 38, self.color, a=aa, size=20)

            cols_data = [
                (
                    "BACTERIAL", "bact", BAD, c2,
                    [("Pressure", "↑↑ High", 0.92, BAD, c2 + 1.5),
                     ("Cells", "↑↑↑ PMNs", 0.96, BAD, c2 + 2.8),
                     ("Protein", "↑↑ High", 0.88, BAD, c2 + 4.4),
                     ("Glucose", "↓↓ Low", 0.16, BAD, c2 + 5.5)],
                    "Bacteria eat sugar", c2 + 6.4,
                ),
                (
                    "VIRAL", "viral", CYAN, c3,
                    [("Pressure", "Normal", 0.35, GOOD, c3 + 1.3),
                     ("Cells", "↑ Lymphs", 0.56, CYAN, c3 + 2.3),
                     ("Protein", "Nml / ↑", 0.40, CYAN, c3 + 3.4),
                     ("Glucose", "Normal", 0.76, GOOD, c3 + 5.2)],
                    "Clear · sugar spared", c3 + 5.5,
                ),
                (
                    "FUNGAL / TB", "fungal", WARN, c4,
                    [("Pressure", "↑ High", 0.80, WARN, c4 + 2.0),
                     ("Cells", "↑ Lymphs", 0.62, WARN, c4 + 3.0),
                     ("Protein", "↑ High", 0.82, WARN, c4 + 4.0),
                     ("Glucose", "↓ Low", 0.24, BAD, c4 + 4.9)],
                    "Lymphs + low sugar", c4 + 5.2,
                ),
            ]

            col_w = 314
            gap = 15
            x_start = px + 24
            for ci, (title, kind, col, t0, metrics, foot, t_foot) in enumerate(cols_data):
                cx0 = x_start + ci * (col_w + gap)
                cy0 = py + 54
                ch = ph - 70
                kc = app(t, t0 - 0.15, 0.5)
                # Subtle dim when another column is being spoken (unless recap)
                next_t = cols_data[ci + 1][3] if ci < 2 else c5
                active = max(recap, 1.0 - 0.32 * sm(t, next_t, next_t + 0.5)) if t > t0 else 1.0
                ac = aa * kc * active
                if ac <= 0.01:
                    continue

                ui.rrect(cx0, cy0, col_w, ch, 14, fill=(0.04, 0.055, 0.10), a=0.72 * ac,
                         stroke=col, sw=1.8, sa=0.55 * ac)
                # Column header
                ui.text(title, cx0 + col_w / 2, cy0 + 30, 23, col, a=ac, weight=700, align="c")

                # Left side of sub-card: drawn LP tube + manometer
                tube_cx = cx0 + 52
                fill_k = sm(t, t0 + 0.1, t0 + 1.5)
                _draw_csf_tube(ui, glow, tube_cx, cy0 + 50, 44, 240, kind, col, fill_k, t, ac)
                ui.text("OP", tube_cx - 37, cy0 + 306, 15, DIM, a=ac * 0.85, fam="mono", align="c")

                # Right side of sub-card: 4 animated parameter bars
                bx = cx0 + 96
                bw = col_w - 110
                for mi, (mlab, mval, frac, mcol, mt) in enumerate(metrics):
                    my = cy0 + 54 + mi * 62
                    km = app(t, mt, 0.45)
                    ui.text(mlab, bx, my + 14, 18, DIM, a=ac * (0.35 + 0.65 * km), weight=600)
                    ui.text(mval, bx + bw, my + 14, 19, mcol, a=ac * km, fam="mono", weight=700, align="r")
                    bk = sm(t, mt, mt + 0.75)
                    ui.bar(bx, my + 24, bw, 14, frac * bk, mcol, a=ac * (0.3 + 0.7 * km), r=6)
                    if mcol == BAD and bk > 0.7:
                        glow.rrect(bx, my + 24, max(bw * frac * bk, 14), 14, 6, stroke=BAD, sw=1.4,
                                   sa=0.45 * ac * pulse(t, mt + 0.5, 0.9))

                # Footnote pearl at bottom of column
                kf = app(t, t_foot, 0.5)
                if kf > 0:
                    ui.text(foot, cx0 + col_w / 2, cy0 + ch - 14, 18, mix(col, WHITE, 0.35),
                            a=ac * kf, italic=True, align="c", max_w=col_w - 20)

        # =====================================================================
        # PANEL B (Top-Right): Age-Based Meningitis Pathogen Ladder
        # =====================================================================
        ab = vis(c5 - 0.2, c6)
        if ab > 0.01:
            px, py, pw, ph = 1145, 118, 675, 435
            ui.panel(px, py, pw, ph, tint=self.color, a=ab, r=20)
            ui.kicker("MATCH THE BUG TO THE AGE", px + 26, py + 38, self.color, a=ab, size=20)

            rungs = [
                (
                    "NEONATE  (< 1 mo)", "GBS  ·  E. coli  ·  Listeria",
                    "Ampicillin + Cefotaxime (or Gent)", "bacterium", SOFT_BLUE,
                    c5 + 1.9,
                ),
                (
                    "ADULT  (1 mo – 50 yr)", "S. pneumoniae  ·  N. meningitidis",
                    "Vancomycin + Ceftriaxone (+ Dex)", "head", self.color,
                    c5 + 5.7,
                ),
                (
                    "> 50 yr  OR  IMMUNOCOMPROMISED", "S. pneumo  ·  N. mening  ·  + LISTERIA",
                    "Vanc + Ceftriaxone + AMPICILLIN", "shield", WARN,
                    c5 + 9.7,
                ),
            ]

            for ri, (age_lbl, bugs, tx_lbl, ic, col, rt) in enumerate(rungs):
                kr = app(t, rt, 0.55)
                if kr <= 0.01:
                    continue
                ry = py + 58 + ri * 122
                rh = 108
                # Vertical ladder spine connecting rungs
                if ri < 2:
                    ui.line(px + 54, ry + rh, px + 54, ry + 122, DIM, a=ab * kr * 0.55, sw=2.5,
                            k=sm(t, rt + 0.3, rt + 0.9))
                # Rung card
                is_elder = (ri == 2)
                ui.rrect(px + 22, ry, pw - 44, rh, 14, fill=(0.045, 0.06, 0.11), a=0.78 * ab * kr,
                         stroke=col, sw=2.2 if is_elder else 1.5, sa=(0.82 if is_elder else 0.50) * ab * kr)
                if is_elder:
                    glow.rrect(px + 22, ry, pw - 44, rh, 14, stroke=WARN, sw=2.5,
                               sa=0.55 * ab * pulse(t, c5 + 13.7, 1.4))

                # Animated icon badge on left of rung
                ui.circle(px + 60, ry + rh / 2, 28, fill=col, a=0.14 * ab * kr, stroke=col, sw=1.6)
                icon(ui, ic, px + 60, ry + rh / 2, 38, col, a=ab * kr, k=sm(t, rt, rt + 0.55), t=t + ri * 0.5)

                # Text lines
                ui.text(age_lbl, px + 104, ry + 32, 21, col, a=ab * kr, weight=700, max_w=pw - 140)
                ui.text(bugs, px + 104, ry + 64, 24, WHITE, a=ab * kr, weight=700, max_w=pw - 140)
                # Empiric therapy pill
                kt = app(t, rt + (3.8 if is_elder else 0.8), 0.5)
                if kt > 0:
                    pill_col = WARN if is_elder else GOOD
                    ui.text("Rx: " + tx_lbl, px + 104, ry + 93, 19, pill_col, a=ab * kr * kt,
                            fam="mono", weight=700, max_w=pw - 140)

        # =====================================================================
        # PANEL C (Bottom-Left): Nontuberculous Mycobacteria (MAC & M. marinum)
        # =====================================================================
        ac = vis(c6 - 0.2, c7)
        if ac > 0.01:
            px, py, pw, ph = 100, 575, 1160, 395
            ui.panel(px, py, pw, ph, tint=CYAN, a=ac, r=20)
            ui.kicker("NONTUBERCULOUS MYCOBACTERIA", px + 28, py + 38, CYAN, a=ac, size=20)

            # ---- Left Half: MAC (Mycobacterium avium complex) ----
            kmac = app(t, c6 + 1.8, 0.55)
            if kmac > 0.01:
                mx, my, mw, mh = px + 24, py + 56, 545, ph - 74
                ui.rrect(mx, my, mw, mh, 16, fill=(0.04, 0.055, 0.10), a=0.75 * ac * kmac,
                         stroke=BAD, sw=1.6, sa=0.55 * ac * kmac)
                icon(ui, "bacterium", mx + 36, my + 34, 34, BAD, a=ac * kmac,
                     k=sm(t, c6 + 1.8, c6 + 2.4), t=t)
                ui.text("M. avium complex (MAC)", mx + 64, my + 42, 26, WHITE, a=ac * kmac, weight=700, max_w=mw - 80)

                # Animated CD4 < 50 semicircular gauge
                kg = sm(t, c6 + 4.0, c6 + 6.5)
                _draw_cd4_gauge(ui, glow, mx + 122, my + 178, 76, kg, t, ac * kmac)
                ui.text("HIV · CD4 < 50", mx + 122, my + 228, 20, BAD, a=ac * kmac * sm(t, c6 + 4.5, c6 + 5.2),
                        weight=700, align="c")

                # Symptoms & Rx on right of MAC card
                ksym = app(t, c6 + 7.0, 0.5)
                if ksym > 0:
                    sx = mx + 236
                    ui.text("PRESENTATION", sx, my + 98, 17, DIM, a=ac * kmac * ksym, weight=700)
                    for si, sym in enumerate(("Fevers & night sweats", "Chronic diarrhea", "Weight loss · Hepatosplenomegaly")):
                        ui.circle(sx + 6, my + 124 + si * 30, 3.2, fill=WARN, a=ac * kmac * ksym)
                        ui.text(sym, sx + 18, my + 130 + si * 30, 20, INK, a=ac * kmac * ksym, max_w=278)

                krx = app(t, c6 + 9.8, 0.5)
                if krx > 0:
                    ui.rrect(mx + 22, my + mh - 62, mw - 44, 44, 12, fill=GOOD, a=0.14 * ac * kmac * krx,
                             stroke=GOOD, sw=1.6, sa=0.75 * ac * kmac * krx)
                    icon(ui, "pill", mx + 48, my + mh - 40, 26, GOOD, a=ac * kmac * krx, k=krx, t=t)
                    ui.text("Rx: Macrolide (Azithro/Clarithro) + Ethambutol", mx + 72, my + mh - 33, 20, GOOD,
                            a=ac * kmac * krx, weight=700, max_w=mw - 102)

            # ---- Right Half: M. marinum ----
            kmar = app(t, c6 + 11.8, 0.55)
            if kmar > 0.01:
                rx, ry, rw, rh = px + 590, py + 56, 546, ph - 74
                ui.rrect(rx, ry, rw, rh, 16, fill=(0.04, 0.055, 0.10), a=0.75 * ac * kmar,
                         stroke=CYAN, sw=1.6, sa=0.55 * ac * kmar)
                icon(ui, "bacterium", rx + 36, ry + 34, 34, CYAN, a=ac * kmar,
                     k=sm(t, c6 + 11.8, c6 + 12.4), t=t + 0.7)
                ui.text("M. marinum", rx + 64, ry + 42, 26, WHITE, a=ac * kmar, weight=700)
                ui.text("Fish-tank granuloma", rx + rw - 22, ry + 41, 20, CYAN, a=ac * kmar, align="r", weight=600)

                # Drawn aquarium tank + hand with red nodules
                kd = sm(t, c6 + 12.2, c6 + 14.5)
                _draw_aquarium_hand(ui, glow, rx + 24, ry + 66, rw - 48, 178, kd, t, ac * kmar)

                # Bottom takeaway pill
                ktk = app(t, c6 + 13.6, 0.5)
                if ktk > 0:
                    ui.rrect(rx + 22, ry + rh - 62, rw - 44, 44, 12, fill=CYAN, a=0.14 * ac * kmar * ktk,
                             stroke=CYAN, sw=1.5, sa=0.70 * ac * kmar * ktk)
                    ui.text("Aquarium handler  ·  Subcutaneous hand nodules", rx + rw / 2, ry + rh - 33, 21, WHITE,
                            a=ac * kmar * ktk, weight=600, align="c", max_w=rw - 60)

        # =====================================================================
        # SPOTLIGHT OVERLAY: Original QCard (c7 -> c9)
        # =====================================================================
        if q_on > 0.005:
            mark_times = [
                (c8 + 0.25, 0.6),   # 68-year-old man
                (c8 + 1.40, 1.5),   # high fever, neck stiffness, and acute confusion
                (c8 + 5.00, 0.7),   # 2,000/uL (92% PMNs)
                (c8 + 6.50, 0.6),   # 24 mg/dL
                (c8 + 7.90, 0.6),   # 210 mg/dL
            ]
            self.q.draw(
                ui, t, t_in=c7,
                mark_times=mark_times,
                t_answer=c9,
                t_out=q_out,
                glow=glow,
            )
            # Small animated pearl badge below QCard when answer hits at c9
            ka = app(t, c9 + 0.3, 0.5) * (1.0 - sm(t, q_out, q_out + 0.4))
            if ka > 0.01:
                qx, qy, qw, qh = self.q.rect
                by = qy + qh + 16
                ui.rrect(qx, by, qw, 52, 14, fill=(0.035, 0.055, 0.08), a=0.92 * ka,
                         stroke=GOOD, sw=1.8, sa=0.80 * ka)
                icon(ui, "shield", qx + 36, by + 26, 30, GOOD, a=ka, k=ka, t=t)
                ui.text("Age > 50 + bacterial CSF (high PMNs, low glucose): Add Ampicillin for Listeria",
                        qx + 64, by + 34, 22, GOOD, a=ka, weight=700, max_w=qw - 86)
