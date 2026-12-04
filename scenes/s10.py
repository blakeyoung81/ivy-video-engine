"""s10: Neurology II — Visual Pathway Diagram (5 lesion switches + paired visual fields),
Neural Tube Defects (Week 4 closure, AFP/AChE, occulta vs myelomeningocele),
Head Trauma Dual CT (Epidural MMA biconvex lens vs Subdural bridging vein crescent),
and original Practice Question QCard (Prolactinoma -> Optic chiasm)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.qcard import QCard

NASAL_COL = (0.35, 0.90, 1.00)
TEMP_COL  = (1.00, 0.78, 0.34)
CORT_COL  = (0.66, 0.62, 1.00)
EPI_COL   = (1.00, 0.42, 0.42)
SUB_COL   = (1.00, 0.74, 0.34)


def _spline(pts, closed=False):
    n = len(pts)
    p = skia.Path()
    p.moveTo(*pts[0])
    def g(i):
        return pts[i % n] if closed else pts[min(max(i, 0), n - 1)]
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(
            p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0,
            p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0,
            p2[0], p2[1],
        )
    if closed:
        p.close()
    return p


def _build_visual_pathway():
    """Precompute smooth Skia paths for the entire visual pathway (eyes -> occipital cortex)."""
    lx, rx = 235.0, 415.0
    cx = 325.0
    # Left temporal fiber (stays left): L eye outer -> L chiasm edge -> L LGN
    lt_pre = _spline([(lx - 14, 270), (lx + 10, 325), (cx - 24, 388), (225, 480), (225, 535)])
    # Right temporal fiber (stays right): R eye outer -> R chiasm edge -> R LGN
    rt_pre = _spline([(rx + 14, 270), (rx - 10, 325), (cx + 24, 388), (425, 480), (425, 535)])
    # Left nasal fiber (crosses at chiasm to right tract -> R LGN)
    ln_pre = _spline([(lx + 14, 270), (lx + 42, 330), (cx, 388), (382, 468), (425, 535)])
    # Right nasal fiber (crosses at chiasm to left tract -> L LGN)
    rn_pre = _spline([(rx - 14, 270), (rx - 42, 330), (cx, 388), (268, 468), (225, 535)])

    # Optic radiations (LGN -> Occipital cortex): Meyer's loop (outer temporal) & Baum's loop (inner parietal)
    meyer_l = _spline([(225, 548), (156, 595), (144, 678), (168, 785), (235, 865)])
    baum_l  = _spline([(225, 548), (218, 635), (226, 755), (245, 865)])
    meyer_r = _spline([(425, 548), (494, 595), (506, 678), (482, 785), (415, 865)])
    baum_r  = _spline([(425, 548), (432, 635), (424, 755), (405, 865)])

    # Occipital cortex calcarine arcs
    occ_l = _spline([(172, 856), (204, 898), (256, 916), (308, 898)], closed=False)
    occ_r = _spline([(342, 898), (394, 916), (446, 898), (478, 856)], closed=False)

    return dict(
        lx=lx, rx=rx, cx=cx,
        lt_pre=lt_pre, rt_pre=rt_pre, ln_pre=ln_pre, rn_pre=rn_pre,
        meyer_l=meyer_l, baum_l=baum_l, meyer_r=meyer_r, baum_r=baum_r,
        occ_l=occ_l, occ_r=occ_r,
    )


def _draw_vf_pair(ui, glow, cx_l, cx_r, cy, r, mode, k_cut, a):
    """Draw paired Left & Right visual-field circles cutting pitch-black according to `mode`."""
    if a <= 0.01:
        return
    dark = (0.015, 0.02, 0.04)
    lit = (0.20, 0.28, 0.44)
    for side, cx in (("L", cx_l), ("R", cx_r)):
        ui.circle(cx, cy, r, fill=lit, a=a * 0.92, stroke=(0.60, 0.72, 0.92), sw=1.8)
        # Crosshair
        ui.line(cx - r, cy, cx + r, cy, (0.55, 0.65, 0.85), a=a * 0.35, sw=1.0)
        ui.line(cx, cy - r, cx, cy + r, (0.55, 0.65, 0.85), a=a * 0.35, sw=1.0)
        if k_cut > 0.01:
            rect = skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r)
            p_dark = skia.Paint(AntiAlias=True, Color4f=U.col(dark, a * k_cut * 0.96))
            p_rim  = skia.Paint(AntiAlias=True, Color4f=U.col(BAD, a * k_cut * 0.9),
                                Style=skia.Paint.kStroke_Style, StrokeWidth=2.2)
            # Determine start angle & sweep (degrees, 0=3 o'clock, clockwise)
            arcs = []
            if mode == "monocular" and side == "R":
                arcs = [(0, 360)]
            elif mode == "bitemporal":
                arcs = [(90, 180)] if side == "L" else [(-90, 180)]
            elif mode == "homonymous":
                arcs = [(90, 180)]
            elif mode == "pie_sky":
                arcs = [(180, 90)]   # Upper-left quadrant (contralateral superior)
            elif mode == "pie_floor":
                arcs = [(90, 90)]    # Lower-left quadrant (contralateral inferior)
            for a0, swp in arcs:
                if swp >= 360:
                    ui.circle(cx, cy, r - 0.5, fill=dark, a=a * k_cut * 0.96)
                    ui.circle(cx, cy, r, stroke=BAD, sw=2.2, a=a * k_cut * 0.9)
                    glow.circle(cx, cy, r, stroke=BAD, sw=3.0, a=a * k_cut * 0.45)
                else:
                    ui.c.drawArc(rect, a0, swp, True, p_dark)
                    ui.c.drawArc(rect, a0, swp, False, p_rim)
        ui.text(side, cx, cy + r + 16, 15, DIM, a=a * 0.85, align="c", weight=600)


def _draw_ct_head(ui, glow, cx, cy, rx, ry, kind, k_bleed, a, t):
    """Draw stylized axial head CT with skull, sutures, ventricles, and animated epidural/subdural hematoma."""
    if a <= 0.01:
        return
    beat = 0.5 + 0.5 * math.sin(t * 4.2)
    shift = 9.0 * k_bleed if kind == "epidural" else 6.5 * k_bleed

    # Outer skull bone (bright CT ring)
    skull = skia.Path()
    skull.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    brain = skia.Path()
    brain.addOval(skia.Rect.MakeLTRB(cx - rx + 10, cy - ry + 10, cx + rx - 10, cy + ry - 10))
    ui.path(skull, (0.86, 0.90, 0.98), a=a * 0.92, sw=6.5, fill=(0.04, 0.05, 0.09), fa=a * 0.96)
    ui.path(brain, (0.36, 0.42, 0.54), a=a * 0.55, sw=1.5, fill=(0.11, 0.13, 0.19), fa=a * 0.90)

    # Midline falx + shifted lateral ventricles
    falx = _spline([(cx, cy - ry + 12), (cx - shift, cy), (cx, cy + ry - 12)], closed=False)
    ui.path(falx, (0.55, 0.62, 0.78), a=a * 0.65, sw=1.8)
    for sx in (-1, 1):
        vx = cx - shift * 0.85 + sx * 16
        vy = cy - 4
        vpath = _spline([(vx, vy - 24), (vx + sx * 10, vy - 10), (vx + sx * 6, vy + 18), (vx - sx * 2, vy + 6)], closed=True)
        ui.path(vpath, (0.30, 0.36, 0.48), a=a * 0.6, sw=1.2, fill=(0.03, 0.04, 0.07), fa=a * 0.9)

    # Coronal & lambdoid suture tick marks on skull
    suture_angles = (-42, 42, 138, 222)
    for deg in suture_angles:
        rad = math.radians(deg)
        x0 = cx + (rx - 9) * math.cos(rad)
        y0 = cy + (ry - 9) * math.sin(rad)
        x1 = cx + (rx + 9) * math.cos(rad)
        y1 = cy + (ry + 9) * math.sin(rad)
        ui.line(x0, y0, x1, y1, (0.45, 0.88, 1.0), a=a * 0.9, sw=2.6)

    # Hematoma shape
    if k_bleed > 0.01:
        if kind == "epidural":
            # Biconvex lens strictly bounded between coronal (-42 deg) and lambdoid (+42 deg) sutures!
            a0, a1 = math.radians(-38), math.radians(38)
            p_top = (cx + (rx - 10) * math.cos(a0), cy + (ry - 10) * math.sin(a0))
            p_bot = (cx + (rx - 10) * math.cos(a1), cy + (ry - 10) * math.sin(a1))
            outer_mid = (cx + (rx - 8), cy)
            inner_mid = (cx + (rx - 10) - 44 * k_bleed, cy)
            lens = skia.Path()
            lens.moveTo(*p_top)
            lens.quadTo(outer_mid[0] + 4, outer_mid[1], p_bot[0], p_bot[1])
            lens.quadTo(inner_mid[0] - 12, inner_mid[1], p_top[0], p_top[1])
            lens.close()
            ui.path(lens, WHITE, a=a * k_bleed, sw=2.2, fill=EPI_COL, fa=a * k_bleed * (0.78 + 0.14 * beat))
            glow.path(lens, EPI_COL, a=a * k_bleed * 0.85, sw=4.0)
            # Pulsing MMA arterial tear dot at pterion
            px_m, py_m = cx + (rx - 6) * math.cos(math.radians(-16)), cy + (ry - 6) * math.sin(math.radians(-16))
            glow.circle(px_m, py_m, 7 + 3 * beat, fill=WARN, a=a * k_bleed * 0.85)
            ui.circle(px_m, py_m, 4.2, fill=WHITE, a=a * k_bleed)
        else:
            # Subdural crescent crossing sutures (from -78 deg to +78 deg)!
            outer_pts, inner_pts = [], []
            n_seg = 14
            for i in range(n_seg + 1):
                deg = -76 + 152 * (i / n_seg)
                rad = math.radians(deg)
                bell = math.sin(math.pi * i / n_seg)
                thick = (26 * bell + 5) * k_bleed
                outer_pts.append((cx + (rx - 10) * math.cos(rad), cy + (ry - 10) * math.sin(rad)))
                inner_pts.append((cx + (rx - 10 - thick) * math.cos(rad), cy + (ry - 10 - thick) * math.sin(rad)))
            cres = _spline(outer_pts + list(reversed(inner_pts)), closed=True)
            ui.path(cres, WHITE, a=a * k_bleed * 0.95, sw=2.0, fill=SUB_COL, fa=a * k_bleed * (0.72 + 0.12 * beat))
            glow.path(cres, SUB_COL, a=a * k_bleed * 0.8, sw=3.6)


class S(Scene):
    tail = 2.6
    trail = 0.55
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))
        self.vp = _build_visual_pathway()

        # Original Step 1 practice question QCard (34F galactorrhea, amenorrhea, bumps doorframes -> Optic chiasm)
        self.q = QCard(
            stem=(
                "A 34-year-old woman presents with 6 months of galactorrhea and amenorrhea. "
                "She reports repeatedly bumping into doorframes on both sides when walking through hallways. "
                "Visual acuity is 20/20 bilaterally."
            ),
            vitals=[("BP", "118/74 mm Hg"), ("Prolactin", "245 ng/mL"), ("β-hCG", "Negative")],
            ask="Compression of which structure best explains her visual deficit?",
            choices=[
                "Right optic nerve",
                "Optic chiasm",
                "Left optic tract",
                "Meyer's loop (temporal lobe)",
                "Occipital pole (PCA territory)",
            ],
            answer=1,
            box=(965, 145, 850, 725),
            marks=[
                ("galactorrhea and amenorrhea", "clue"),
                ("bumping into doorframes on both sides", "pivot"),
            ],
            accent=self.color,
            label="Your Turn  ·  Step 1 Practice",
        )

        # Camera shots: zoom onto Visual Pathway -> NTD -> Head Trauma -> QCard -> wide recap
        self.shots = [
            (c1 - 0.2, (95, 120, 850, 680)),     # Visual Pathway upper (eye -> optic chiasm -> tract) z ~ 1.29
            (c2 + 2.8, (95, 290, 850, 680)),     # Visual Pathway lower (Meyer's + Baum's loops) z ~ 1.29
            (c3 - 0.2, (955, 120, 875, 435)),    # Neural Tube Defects panel z ~ 1.64
            (c4 - 0.2, (955, 545, 875, 435)),    # Head Trauma Dual CT panel z ~ 1.64
            (c5 - 0.1, (950, 130, 880, 710)),    # QCard focus z ~ 1.24 (Ivy visible on right!)
            (self.dur - 2.3, None),              # Wide recap showing all 3 visual diagrams
        ]

        # Particle swarm choreography: subtle peripheral framing so diagrams/text stay crisp
        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(520, 540, 460, SW.NS, thick=70, seed=1001),
               dust=SW.cloud(SW.ND, 1002),
               scol=(0.24, 0.42, 0.72), ssize=1.6, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=7)
        sw.key(self.at("c1", 5.5), 1.4,
               stars=SW.ring(520, 540, 470, SW.NS, thick=70, seed=1003),
               scol=(0.62, 0.25, 0.28), ssize=1.6, wob=5)
        sw.key(self.at("c2", 3.5), 1.5,
               stars=SW.ring(520, 580, 470, SW.NS, thick=70, seed=1004),
               scol=(0.42, 0.32, 0.72), ssize=1.6, wob=5)
        sw.key(self.at("c3", 0.0), 1.5,
               stars=SW.ring(1390, 325, 440, SW.NS, thick=65, seed=1005),
               scol=(0.22, 0.56, 0.46), ssize=1.5, wob=6)
        sw.key(self.at("c4", 0.0), 1.5,
               stars=SW.ring(1390, 745, 440, SW.NS, thick=65, seed=1006),
               scol=(0.62, 0.36, 0.22), ssize=1.5, wob=6)
        sw.key(self.at("c5", 0.0), 1.4,
               stars=SW.ring(1390, 500, 470, SW.NS, thick=65, seed=1007),
               scol=(0.24, 0.40, 0.68), ssize=1.5, wob=4)
        sw.key(self.at("c7", 0.0), 1.2,
               stars=SW.ring(1390, 500, 460, SW.NS, thick=65, seed=1008),
               scol=(0.22, 0.68, 0.44), ssize=1.6, wob=5)
        sw.key(self.at(self.dur - 2.3), 1.4,
               stars=SW.cloud(SW.NS, 1009, 75),
               scol=(0.30, 0.48, 0.78), ssize=1.7, wob=8)

    def _draw_visual_panel(self, t, ui, glow, a, c1, c2, c3, recap):
        if a <= 0.01:
            return
        ui.panel(100, 125, 840, 845, a=a, tint=self.color, r=20)
        ui.kicker("VISUAL PATHWAY  ·  5 LESION SWITCHES", 128, 165, self.color, a=a, size=22)

        vp = self.vp
        k_path = app(t, c1 - 0.2, 1.3)
        beat = 0.5 + 0.5 * math.sin(t * 4.5)

        # Animated light rays entering eyes from top
        for ex in (vp["lx"], vp["rx"]):
            for dx in (-14, 0, 14):
                ray_y0 = 186
                ray_y1 = 212
                glow.line(ex + dx, ray_y0, ex + dx * 0.6, ray_y1, WARN, a=a * k_path * (0.45 + 0.35 * beat), sw=2.0)
                ui.line(ex + dx, ray_y0, ex + dx * 0.6, ray_y1, WHITE, a=a * k_path * 0.75, sw=1.2)
            # Eyeball
            ui.circle(ex, 240, 30, fill=(0.08, 0.11, 0.18), a=a * k_path, stroke=(0.68, 0.78, 0.96), sw=2.4)
            # Lens
            ui.circle(ex, 218, 9, fill=(0.45, 0.85, 1.0), a=a * k_path * 0.45)
            # Nasal vs Temporal retina arcs
            rect = skia.Rect.MakeLTRB(ex - 25, 240 - 25, ex + 25, 240 + 25)
            if ex == vp["lx"]:
                ui.c.drawArc(rect, 0, 90, False, skia.Paint(AntiAlias=True, Color4f=U.col(NASAL_COL, a * k_path), Style=skia.Paint.kStroke_Style, StrokeWidth=4.2))
                ui.c.drawArc(rect, 90, 90, False, skia.Paint(AntiAlias=True, Color4f=U.col(TEMP_COL, a * k_path), Style=skia.Paint.kStroke_Style, StrokeWidth=4.2))
            else:
                ui.c.drawArc(rect, 90, 90, False, skia.Paint(AntiAlias=True, Color4f=U.col(NASAL_COL, a * k_path), Style=skia.Paint.kStroke_Style, StrokeWidth=4.2))
                ui.c.drawArc(rect, 0, 90, False, skia.Paint(AntiAlias=True, Color4f=U.col(TEMP_COL, a * k_path), Style=skia.Paint.kStroke_Style, StrokeWidth=4.2))

        # Pathway fibers
        for key, col in (("lt_pre", TEMP_COL), ("rt_pre", TEMP_COL), ("ln_pre", NASAL_COL), ("rn_pre", NASAL_COL)):
            ui.path(vp[key], col, a=a * 0.88, sw=3.2, k=k_path)
            glow.path(vp[key], col, a=a * 0.45, sw=4.6, k=k_path)

        # LGN relay nodes
        for gx in (225, 425):
            ui.circle(gx, 540, 12, fill=(0.14, 0.20, 0.34), a=a * k_path, stroke=WHITE, sw=2.0)
            ui.text("LGN", gx, 545, 11, WHITE, a=a * k_path, align="c", weight=700)

        # Radiations (Meyer's & Baum's)
        k_rad = app(t, c1 + 0.5, 1.3)
        for key, col in (("meyer_l", CORT_COL), ("meyer_r", CORT_COL), ("baum_l", NASAL_COL), ("baum_r", NASAL_COL)):
            ui.path(vp[key], col, a=a * 0.85, sw=2.8, k=k_rad)
            glow.path(vp[key], col, a=a * 0.38, sw=4.2, k=k_rad)

        # Occipital Cortex
        ui.path(vp["occ_l"], CORT_COL, a=a * k_rad, sw=5.5)
        ui.path(vp["occ_r"], CORT_COL, a=a * k_rad, sw=5.5)
        glow.path(vp["occ_l"], CORT_COL, a=a * k_rad * 0.65, sw=7.5)
        glow.path(vp["occ_r"], CORT_COL, a=a * k_rad * 0.65, sw=7.5)
        ui.text("Occipital Cortex", vp["cx"], 944, 19, CORT_COL, a=a * k_rad, align="c", weight=700)

        # Anatomical structure labels on left side
        ui.text("Optic Chiasm", 155, 392, 16, DIM, a=a * k_path, align="c", weight=600)
        ui.text("Meyer's", 142, 694, 15, CORT_COL, a=a * k_rad, align="c", weight=600)
        ui.text("Baum's", 268, 694, 15, NASAL_COL, a=a * k_rad, align="c", weight=600)

        # Pituitary tumor mass swelling at chiasm (12.6s)
        k_pit = app(t, 12.6, 0.6)
        if k_pit > 0.01:
            glow.circle(vp["cx"], 388, 16 + 4 * beat, fill=BAD, a=a * k_pit * 0.65)
            ui.circle(vp["cx"], 388, 12 * k_pit, fill=BAD, a=a * k_pit * 0.85, stroke=WHITE, sw=1.5)

        # 5 Numbered Cut-Bars on the pathway + 5 Visual Field Cards on the right
        lesions = [
            (9.9,  12.6, "1", (386, 324), "Optic Nerve",  "Monocular blindness",    "monocular"),
            (12.6, 18.5, "2", (325, 388), "Optic Chiasm", "Bitemporal hemianopsia", "bitemporal"),
            (18.5, 22.4, "3", (394, 468), "Optic Tract",  "Contra homonymous",      "homonymous"),
            (22.4, 27.7, "4", (503, 675), "Meyer's Loop", "Pie in the sky · Temp",  "pie_sky"),
            (27.7, 32.6, "5", (427, 705), "Baum's Loop",  "Pie on the floor · Par", "pie_floor"),
        ]
        for i, (t_on, t_off, num, (lx0, ly0), name, deficit, mode) in enumerate(lesions):
            kl = app(t, t_on, 0.45)
            lit = max(recap, 1.0 - 0.50 * sm(t, t_off, t_off + 0.5))
            # Cut bar on pathway
            if kl > 0.01:
                fl = pulse(t, t_on, 0.9)
                ui.line(lx0 - 16, ly0, lx0 + 16, ly0, BAD, a=a * kl, sw=3.8)
                glow.line(lx0 - 16, ly0, lx0 + 16, ly0, BAD, a=a * kl * (0.6 + 0.4 * fl), sw=5.5)
                ui.circle(lx0 + 24, ly0, 11, fill=BAD, a=a * kl)
                ui.text(num, lx0 + 24, ly0 + 5, 15, WHITE, a=a * kl, align="c", weight=700)

            # Right column visual-field card
            ry = 192 + i * 150
            ca = a * max(0.32, kl * lit) if kl > 0.01 else a * 0.25 * k_path
            ui.panel(536, ry, 382, 138, a=ca, tint=BAD if kl > 0.01 else self.color, r=14, strength=0.68)
            ui.circle(564, ry + 34, 14, fill=BAD if kl > 0.01 else DIM, a=ca)
            ui.text(num, 564, ry + 40, 17, WHITE, a=ca, align="c", weight=700)
            ui.text(name, 588, ry + 41, 22, WHITE, a=ca, weight=700, max_w=175)
            ui.text(deficit, 554, ry + 84, 19, WARN if kl > 0.01 else DIM, a=ca, weight=600, max_w=210)
            _draw_vf_pair(ui, glow, 804, 872, ry + 64, 27, mode, kl, ca)

    def _draw_ntd_panel(self, t, ui, glow, a, c3):
        if a <= 0.01:
            return
        ui.panel(965, 125, 855, 410, a=a, tint=GOOD, r=20)
        ui.kicker("NEURAL TUBE DEFECTS  ·  WEEK 4 CLOSURE", 992, 162, GOOD, a=a, size=22)

        beat = 0.5 + 0.5 * math.sin(t * 3.8)
        k_fold = sm(t, c3 + 2.5, c3 + 5.8)

        # ---- Left: Embryonic Neural Groove failing to close ----
        cx, cy = 1175, 258
        # Neural plate folding inward (stops short with red open gap!)
        gap = 58 - 32 * k_fold
        left_fold = _spline([(cx - 115, cy + 28), (cx - 65, cy + 36), (cx - 38, cy - 10), (cx - gap, cy - 36)])
        right_fold = _spline([(cx + 115, cy + 28), (cx + 65, cy + 36), (cx + 38, cy - 10), (cx + gap, cy - 36)])
        ui.path(left_fold, GOOD, a=a * 0.95, sw=4.2)
        ui.path(right_fold, GOOD, a=a * 0.95, sw=4.2)
        glow.path(left_fold, GOOD, a=a * 0.45, sw=6.0)
        glow.path(right_fold, GOOD, a=a * 0.45, sw=6.0)
        # Notochord below
        ui.circle(cx, cy + 48, 10, fill=WARN, a=a * 0.85)
        ui.text("Week 4", cx, cy + 78, 16, WARN, a=a, align="c", weight=700)
        # Open gap warning
        k_fol = app(t, 36.0, 0.5)
        if k_fol > 0.01:
            glow.circle(cx, cy - 32, 16 + 4 * beat, fill=BAD, a=a * k_fol * 0.55)
            ui.chip("Low Maternal Folate  ·  Open Tube", cx, cy - 66, BAD, a=a * k_fol, size=18, pad=12, align="c")

        # Biomarker bars below (↑ AFP, ↑ AChE)
        k_afp  = sm(t, 39.9, 41.5)
        k_ache = sm(t, 44.2, 45.4)
        ui.text("↑ AFP", 995, 392, 22, WARN, a=a * app(t, 39.8, 0.4), weight=700, fam="mono")
        ui.bar(1095, 372, 265, 26, 0.88 * k_afp, WARN, a=a * app(t, 39.8, 0.4), r=7)
        ui.text("Maternal serum & amniotic fluid", 1095, 422, 17, INK, a=a * app(t, 40.4, 0.4))

        ui.text("↑ AChE", 995, 466, 22, BAD, a=a * app(t, 44.0, 0.4), weight=700, fam="mono")
        ui.bar(1095, 446, 265, 26, 0.82 * k_ache, BAD, a=a * app(t, 44.0, 0.4), r=7)
        ui.text("Amniotic fluid (confirms open NTD)", 1095, 496, 17, INK, a=a * app(t, 44.4, 0.4))

        # ---- Right: Occulta vs Myelomeningocele mini-diagrams ----
        # 1. Spina Bifida Occulta (45.8s)
        k_occ = app(t, 45.8, 0.5)
        if k_occ > 0.01:
            ui.panel(1395, 182, 404, 154, a=a * k_occ, tint=GOOD, r=14, strength=0.68)
            # Spine + skin + hair tuft icon
            sx, sy = 1465, 268
            ui.circle(sx, sy + 18, 18, stroke=DIM, sw=2.2, a=a * k_occ, fill=(0.12, 0.15, 0.24))
            ui.arc(sx, sy - 6, 24, 155, 245, GOOD, a=a * k_occ, sw=3.0)
            ui.arc(sx, sy - 6, 24, -65, 25, GOOD, a=a * k_occ, sw=3.0)
            # Intact skin line + animated hair tuft
            ui.line(sx - 34, sy - 32, sx + 34, sy - 32, INK, a=a * k_occ, sw=2.6)
            for dx in (-8, -2, 4, 10):
                ui.line(sx + dx, sy - 32, sx + dx * 1.4 + 2 * beat, sy - 48, WARN, a=a * k_occ, sw=2.0)
            ui.text("Spina Bifida Occulta", 1525, 222, 22, GOOD, a=a * k_occ, weight=700, max_w=260)
            ui.text("Intact skin · Tuft of hair", 1525, 254, 19, WHITE, a=a * k_occ, max_w=260)
            ui.chip("Normal AFP", 1525, 294, GOOD, a=a * k_occ, size=17, pad=10)

        # 2. Myelomeningocele (50.1s)
        k_mye = app(t, 50.1, 0.5)
        if k_mye > 0.01:
            ui.panel(1395, 352, 404, 160, a=a * k_mye, tint=BAD, r=14, strength=0.68)
            sx, sy = 1465, 444
            ui.circle(sx, sy + 16, 17, stroke=DIM, sw=2.2, a=a * k_mye, fill=(0.12, 0.15, 0.24))
            # Herniating sac with cord + meninges
            glow.circle(sx, sy - 24, 24 + 2 * beat, fill=BAD, a=a * k_mye * 0.45)
            ui.circle(sx, sy - 24, 22, fill=BAD, a=a * k_mye * 0.28, stroke=BAD, sw=2.6)
            ui.line(sx, sy + 4, sx, sy - 24, WARN, a=a * k_mye, sw=3.2)
            ui.circle(sx, sy - 24, 6, fill=WARN, a=a * k_mye)
            ui.text("Myelomeningocele", 1525, 394, 22, BAD, a=a * k_mye, weight=700, max_w=260)
            ui.text("Herniates cord + meninges", 1525, 426, 19, WHITE, a=a * k_mye, max_w=260)
            ui.chip("High AFP  ·  High AChE", 1525, 468, BAD, a=a * k_mye, size=17, pad=10)

    def _draw_trauma_panel(self, t, ui, glow, a, c4):
        if a <= 0.01:
            return
        ui.panel(965, 555, 855, 415, a=a, tint=WARN, r=20)
        ui.kicker("HEAD TRAUMA  ·  DUAL CT SCHEMATIC  ·  0 / 7", 992, 592, WARN, a=a, size=22)

        k_epi = sm(t, 55.5, 58.2)
        k_sub = sm(t, 63.8, 66.5)

        # Left CT: Epidural Hematoma
        _draw_ct_head(ui, glow, 1175, 732, 96, 110, "epidural", k_epi, a * app(t, 55.2, 0.5), t)
        ke_txt = app(t, 55.5, 0.5)
        ui.text("EPIDURAL HEMATOMA", 1175, 878, 22, EPI_COL, a=a * ke_txt, align="c", weight=700)
        ui.text("MMA tear (pterion) · Lucid interval", 1175, 908, 18, WHITE, a=a * ke_txt, align="c", max_w=385)
        ui.text("Biconvex lens · Stops at sutures", 1175, 936, 18, WARN, a=a * ke_txt, align="c", weight=600, max_w=385)

        # Center divider
        ui.line(1392, 622, 1392, 945, DIM, a=a * 0.35, sw=1.5)

        # Right CT: Subdural Hematoma
        _draw_ct_head(ui, glow, 1608, 732, 96, 110, "subdural", k_sub, a * app(t, 63.5, 0.5), t)
        ks_txt = app(t, 63.8, 0.5)
        ui.text("SUBDURAL HEMATOMA", 1608, 878, 22, SUB_COL, a=a * ks_txt, align="c", weight=700)
        ui.text("Bridging veins · Elderly / alcoholics", 1608, 908, 18, WHITE, a=a * ks_txt, align="c", max_w=385)
        ui.text("Crescent shape · Crosses sutures", 1608, 936, 18, GOOD, a=a * ks_txt, align="c", weight=600, max_w=385)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))
        recap = sm(t, self.dur - 2.3, self.dur - 1.3)

        # Panel alphas: keep clean separation when QCard appears on right side at c5
        q_up = sm(t, c5 - 0.1, c5 + 0.4) * (1.0 - sm(t, self.dur - 2.5, self.dur - 1.9))

        a_vis = app(t, 0.2, 0.6) * max(recap, 1.0 - 0.52 * sm(t, c3, c3 + 0.6))
        a_ntd = app(t, c3 - 0.4, 0.6) * max(recap, (1.0 - 0.50 * sm(t, c4, c4 + 0.6)) * (1.0 - 0.92 * q_up))
        a_trm = app(t, c4 - 0.4, 0.6) * max(recap, 1.0 - 0.92 * q_up)

        self._draw_visual_panel(t, ui, glow, a_vis, c1, c2, c3, recap)
        self._draw_ntd_panel(t, ui, glow, a_ntd, c3)
        self._draw_trauma_panel(t, ui, glow, a_trm, c4)

        # Practice Question QCard (c5 .. dur - 2.4)
        self.q.draw(
            ui, t, t_in=c5,
            mark_times=[(72.7, 1.4), (74.8, 1.8)],
            t_answer=c7,
            t_out=self.dur - 2.4,
            glow=glow,
        )
        # Mechanism confirmation pill under QCard when answered at c7
        k_ans = app(t, c7 + 0.4, 0.45) * (1.0 - sm(t, self.dur - 2.4, self.dur - 2.0))
        if k_ans > 0.01:
            rx, ry, rw, rh = self.q.rect
            ui.chip("Prolactinoma  ·  Compresses Optic Chiasm  ·  Bitemporal Hemianopsia",
                    rx + rw / 2, ry + rh + 34, GOOD, a=k_ans, size=20, pad=16, align="c")
