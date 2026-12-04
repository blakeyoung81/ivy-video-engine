"""s09: Neurology I — Cortical Vascular Territories (ACA / MCA / PCA) and
Brainstem Medulla Cross-Section (Lateral Medullary / Wallenberg PICA vs Medial Medullary ASA)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

ACA_COL  = (0.35, 0.88, 1.00)
MCA_COL  = (1.00, 0.74, 0.32)
PCA_COL  = (0.84, 0.50, 1.00)
PICA_COL = (1.00, 0.42, 0.42)
ASA_COL  = (0.38, 0.96, 0.68)


def _spline(pts, closed=True):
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


def _build_coronal(cx, cy, s=1.0):
    """Precompute coronal brain outline + ACA/MCA territory paths + corpus callosum/ventricles."""
    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Outer silhouette (left + right hemispheres with longitudinal fissure & Sylvian notches)
    outline_pts = [
        pt(0, -118), pt(18, -142), pt(68, -146), pt(124, -118), pt(154, -68),
        pt(158, -12), pt(136, 4), pt(156, 26), pt(148, 76), pt(112, 112),
        pt(58, 118), pt(22, 92), pt(0, 74),
        pt(-22, 92), pt(-58, 118), pt(-112, 112), pt(-148, 76), pt(-156, 26),
        pt(-136, 4), pt(-158, -12), pt(-154, -68), pt(-124, -118), pt(-68, -146),
        pt(-18, -142),
    ]
    outline = _spline(outline_pts, closed=True)

    # ACA medial strip (bilateral medial wall + superior medial crown)
    aca_l = _spline([
        pt(-2, -116), pt(-18, -140), pt(-60, -142), pt(-52, -96),
        pt(-28, -50), pt(-18, -10), pt(-4, -22), pt(-2, -74),
    ], closed=True)
    aca_r = _spline([
        pt(2, -116), pt(18, -140), pt(60, -142), pt(52, -96),
        pt(28, -50), pt(18, -10), pt(4, -22), pt(2, -74),
    ], closed=True)

    # MCA lateral convexity (bilateral outer convexity)
    mca_l = _spline([
        pt(-64, -140), pt(-122, -114), pt(-152, -66), pt(-154, -12),
        pt(-134, 4), pt(-152, 26), pt(-142, 74), pt(-106, 104),
        pt(-80, 62), pt(-86, 8), pt(-68, -68), pt(-56, -102),
    ], closed=True)
    mca_r = _spline([
        pt(64, -140), pt(122, -114), pt(152, -66), pt(154, -12),
        pt(134, 4), pt(152, 26), pt(142, 74), pt(106, 104),
        pt(80, 62), pt(86, 8), pt(68, -68), pt(56, -102),
    ], closed=True)

    # Corpus callosum & ventricles
    cc = _spline([
        pt(-44, -22), pt(-18, -36), pt(0, -34), pt(18, -36), pt(44, -22),
        pt(36, -8), pt(0, -16), pt(-36, -8),
    ], closed=True)
    vent_l = _spline([pt(-3, -12), pt(-26, -10), pt(-32, 16), pt(-12, 22), pt(-4, 6)], closed=True)
    vent_r = _spline([pt(3, -12), pt(26, -10), pt(32, 16), pt(12, 22), pt(4, 6)], closed=True)

    # Vessel paths for animated flow
    aca_v = _spline([pt(0, 64), pt(0, -8), pt(-6, -68), pt(-16, -122)], closed=False)
    mca_v = _spline([pt(8, 42), pt(58, 22), pt(118, 4), pt(136, -42), pt(112, -96)], closed=False)

    return dict(outline=outline, aca_l=aca_l, aca_r=aca_r, mca_l=mca_l, mca_r=mca_r,
                cc=cc, vent_l=vent_l, vent_r=vent_r, aca_v=aca_v, mca_v=mca_v, cx=cx, cy=cy, s=s)


def _build_lateral(cx, cy, s=1.0):
    """Precompute lateral brain silhouette + ACA/MCA/PCA territory paths + cerebellum."""
    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Cerebrum lateral profile (frontal left, occipital right)
    cerebrum = _spline([
        pt(-158, 12), pt(-152, -46), pt(-112, -102), pt(-40, -128),
        pt(46, -124), pt(118, -90), pt(158, -32), pt(160, 26),
        pt(126, 66), pt(64, 72), pt(18, 66), pt(-22, 82),
        pt(-74, 82), pt(-118, 56), pt(-148, 36),
    ], closed=True)

    # Cerebellum + brainstem
    cerebellum = _spline([
        pt(48, 72), pt(116, 70), pt(132, 98), pt(102, 126), pt(52, 118), pt(34, 92),
    ], closed=True)
    stem = _spline([
        pt(6, 68), pt(34, 74), pt(42, 116), pt(38, 146), pt(14, 146), pt(8, 112),
    ], closed=True)

    # Sylvian fissure
    sylvian = _spline([pt(-88, 34), pt(-40, 14), pt(14, -4), pt(48, -18)], closed=False)

    # Territories on lateral view
    aca = _spline([
        pt(-152, -32), pt(-114, -98), pt(-40, -124), pt(46, -120),
        pt(88, -102), pt(72, -82), pt(-28, -90), pt(-96, -68), pt(-134, -22),
    ], closed=True)
    mca = _spline([
        pt(-132, -18), pt(-92, -66), pt(-26, -86), pt(68, -78),
        pt(84, -28), pt(72, 46), pt(16, 62), pt(-26, 76),
        pt(-74, 76), pt(-118, 52), pt(-144, 24),
    ], closed=True)
    pca = _spline([
        pt(86, -98), pt(120, -86), pt(156, -30), pt(156, 24),
        pt(124, 64), pt(72, 66), pt(78, 22), pt(88, -32),
    ], closed=True)

    # MCA branching vessel on lateral convexity
    mca_b1 = _spline([pt(-54, 24), pt(-16, 4), pt(22, -26), pt(48, -62)], closed=False)
    mca_b2 = _spline([pt(-54, 24), pt(-68, -18), pt(-86, -54)], closed=False)
    mca_b3 = _spline([pt(-16, 4), pt(24, 14), pt(58, 32)], closed=False)

    return dict(cerebrum=cerebrum, cerebellum=cerebellum, stem=stem, sylvian=sylvian,
                aca=aca, mca=mca, pca=pca, mca_b1=mca_b1, mca_b2=mca_b2, mca_b3=mca_b3,
                cx=cx, cy=cy, s=s)


def _build_medulla(cx, cy, s=1.0):
    """Precompute anatomically stylized Medulla Cross-Section (Wallenberg PICA vs Medial ASA)."""
    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Medulla butterfly/pear outline with dorsal 4th ventricle floor & ventral pyramids
    outline = _spline([
        pt(0, -104), pt(46, -120), pt(108, -118), pt(166, -82),
        pt(196, -24), pt(192, 34), pt(158, 86), pt(112, 116),
        pt(58, 128), pt(16, 124), pt(0, 108),
        pt(-16, 124), pt(-58, 128), pt(-112, 116), pt(-158, 86),
        pt(-192, 34), pt(-196, -24), pt(-166, -82), pt(-108, -118),
        pt(-46, -120),
    ], closed=True)

    # Lateral Medullary (PICA / Wallenberg) wedge on LEFT side
    pica_wedge = _spline([
        pt(-106, -112), pt(-160, -78), pt(-190, -22), pt(-186, 32),
        pt(-154, 78), pt(-112, 86), pt(-84, 34), pt(-78, -36), pt(-84, -84),
    ], closed=True)

    # Medial Medullary (ASA) wedge on RIGHT-MEDIAL side
    asa_wedge = _spline([
        pt(3, -30), pt(48, -26), pt(56, 36), pt(54, 122),
        pt(16, 120), pt(3, 104),
    ], closed=True)

    # Bilateral inferior olivary nuclei (scalloped C-shapes)
    olive_l = _spline([
        pt(-68, 32), pt(-108, 22), pt(-124, 52), pt(-106, 82), pt(-66, 78), pt(-86, 56),
    ], closed=True)
    olive_r = _spline([
        pt(68, 32), pt(108, 22), pt(124, 52), pt(106, 82), pt(66, 78), pt(86, 56),
    ], closed=True)

    # Bilateral pyramids & medial lemnisci
    pyr_l = _spline([pt(-8, 76), pt(-46, 76), pt(-48, 116), pt(-12, 114)], closed=True)
    pyr_r = _spline([pt(8, 76), pt(46, 76), pt(48, 116), pt(12, 114)], closed=True)
    ml_l = _spline([pt(-8, -12), pt(-26, -12), pt(-28, 62), pt(-8, 62)], closed=True)
    ml_r = _spline([pt(8, -12), pt(26, -12), pt(28, 62), pt(8, 62)], closed=True)

    # Vessels: PICA curving along left-lateral edge, ASA at ventral midline
    pica_vessel = _spline([
        pt(-34, 146), pt(-110, 134), pt(-178, 92), pt(-214, 24), pt(-208, -56), pt(-168, -104),
    ], closed=False)
    asa_vessel = _spline([
        pt(0, 158), pt(0, 124), pt(10, 96), pt(14, 52),
    ], closed=False)
    # CN XII exiting right-ventral medulla
    cn12 = _spline([pt(16, -42), pt(36, 18), pt(54, 78), pt(72, 148)], closed=False)

    return dict(
        outline=outline, pica_wedge=pica_wedge, asa_wedge=asa_wedge,
        olive_l=olive_l, olive_r=olive_r, pyr_l=pyr_l, pyr_r=pyr_r,
        ml_l=ml_l, ml_r=ml_r, pica_vessel=pica_vessel, asa_vessel=asa_vessel, cn12=cn12,
        cx=cx, cy=cy, s=s,
        # Key nuclei centers inside PICA wedge
        nuc_amb=pt(-114, 2),
        nuc_vest=pt(-116, -68),
        nuc_symp=pt(-144, -24),
        nuc_stt=pt(-152, 34),
        # Key medial targets
        med_pyr=pt(28, 96),
        med_ml=pt(18, 24),
        med_12=pt(68, 134),
        pica_clot=pt(-204, 54),
        asa_clot=pt(2, 134),
    )


def _draw_mini_icon(ui, kind, cx, cy, r, col, a, t):
    """Custom small animated Skia clinical mini-icons for neurology rows."""
    if a <= 0.01:
        return
    p = 0.5 + 0.5 * math.sin(t * 3.0)
    ui.circle(cx, cy, r, fill=col, a=0.14 * a, stroke=col, sw=1.5)
    if kind == "leg":
        # Stylized leg + hip bend pulsing slightly
        ui.line(cx - 4, cy - r * 0.5, cx + 2, cy + r * 0.05, col, a=a, sw=2.6)
        ui.line(cx + 2, cy + r * 0.05, cx - 2 + 2 * p, cy + r * 0.52, col, a=a, sw=2.6)
        ui.line(cx - 2 + 2 * p, cy + r * 0.52, cx + 7, cy + r * 0.52, col, a=a, sw=2.4)
    elif kind == "gaze":
        # Paired eyes gazing toward lesion (left)
        for dx in (-7, 7):
            ui.circle(cx + dx, cy, 5.2, stroke=col, sw=1.8, a=a)
            ui.circle(cx + dx - 2.2 - 0.8 * p, cy, 2.2, fill=WHITE, a=a)
    elif kind == "macula":
        # Visual field half-cut with spared central macula dot
        ui.circle(cx, cy, r * 0.62, stroke=col, sw=1.8, a=a)
        rect = skia.Rect.MakeLTRB(cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62)
        ui.c.drawArc(rect, 90, 180, True, skia.Paint(AntiAlias=True, Color4f=U.col(col, 0.72 * a)))
        ui.circle(cx, cy, 3.4 + 0.8 * p, fill=WHITE, a=a)
    elif kind == "throat":
        # Swallowing/larynx wave
        ui.arc(cx, cy - 2, r * 0.48, 25, 155, col, a=a, sw=2.2)
        ui.line(cx, cy + 1, cx, cy + r * 0.52, col, a=a, sw=2.2)
        ui.circle(cx, cy - 3 + 2.5 * p, 2.6, fill=WHITE, a=a)
    elif kind == "vertigo":
        # Spinning vestibular arc + nystagmus arrow
        ang = (t * 140) % 360
        ui.arc(cx, cy, r * 0.52, ang, ang + 230, col, a=a, sw=2.2)
        ui.circle(cx, cy, 2.6, fill=WHITE, a=a)
    elif kind == "horner":
        # Ptosis + miosis eye
        ui.arc(cx, cy + 2, r * 0.58, 200, 340, col, a=a, sw=2.4)
        ui.line(cx - r * 0.55, cy - 1, cx + r * 0.55, cy - 1, col, a=a, sw=2.4)
        ui.circle(cx, cy + 3, 2.6, fill=WHITE, a=a)
    elif kind == "crossed":
        # Crossed X pain/temp (ipsi face + contra body)
        ui.line(cx - 7, cy - 7, cx + 7, cy + 7, col, a=a, sw=2.2)
        ui.line(cx + 7, cy - 7, cx - 7, cy + 7, WARN, a=a, sw=2.2)
        ui.circle(cx - 7, cy - 7, 2.5 + 0.6 * p, fill=col, a=a)
        ui.circle(cx + 7, cy + 7, 2.5 + 0.6 * p, fill=WARN, a=a)
    elif kind == "limb":
        # Descending motor bolt
        pts = [(cx + 2, cy - 9), (cx - 4, cy + 1), (cx + 1, cy + 1), (cx - 3, cy + 9)]
        ui.poly(pts, col, a=a, sw=2.4)
    elif kind == "vib":
        # Tuning fork / vibration waves
        ui.line(cx, cy + 8, cx, cy + 1, col, a=a, sw=2.2)
        ui.arc(cx, cy - 3, 5.5, 0, 180, col, a=a, sw=2.0)
        ui.line(cx - 5.5, cy - 3, cx - 5.5, cy - 9, col, a=a, sw=2.0)
        ui.line(cx + 5.5, cy - 3, cx + 5.5, cy - 9, col, a=a, sw=2.0)
        ui.circle(cx, cy - 6, 8 + 2.5 * p, stroke=col, sw=1.1, a=0.5 * a)
    elif kind == "tongue":
        # Tongue deviating right (toward lesion)
        ui.arc(cx - 2, cy - 5, 9, 15, 165, col, a=a, sw=2.2)
        ui.arrow(cx - 5, cy + 2, cx + 7 + 1.5 * p, cy + 5, WHITE, a=a, sw=2.0, head=6)


class S(Scene):
    tail = 1.8
    trail = 0.55
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))

        # Precompute anatomical vector geometry
        self.cor = _build_coronal(312, 354, s=0.92)
        self.lat = _build_lateral(706, 344, s=0.90)
        self.med = _build_medulla(1390, 356, s=0.96)

        # Camera choreography: frame full panels cleanly without clipping headers, wide recap at end
        self.shots = [
            (c1 - 0.2, (95, 118, 845, 720)),     # Cortical brain map + ACA/MCA cards (z ~ 1.22)
            (c4 - 0.3, (95, 225, 845, 745)),     # Lateral brain PCA + MCA/PCA cards (z ~ 1.18)
            (c5 - 0.2, (955, 118, 870, 625)),    # Large Medulla Cross-Section focus (z ~ 1.41)
            (c6 + 5.6, (955, 125, 870, 835)),    # Full Medulla + Wallenberg vs ASA cards (no header clip!)
            (self.dur - 2.4, None),              # Wide recap
        ]

        # Particle swarm choreography: subtle peripheral glow so text/diagrams stay crystal clear
        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(520, 540, 440, SW.NS, thick=65, seed=901),
               dust=SW.cloud(SW.ND, 902),
               scol=(0.24, 0.40, 0.72), ssize=1.7, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=7)
        sw.key(self.at("c2", 0.0), 1.5,
               stars=SW.ring(520, 540, 460, SW.NS, thick=70, seed=903),
               scol=(0.20, 0.52, 0.68), ssize=1.6, wob=5)
        sw.key(self.at("c3", 0.0), 1.5,
               stars=SW.ring(520, 540, 470, SW.NS, thick=70, seed=904),
               scol=(0.62, 0.44, 0.20), ssize=1.6, wob=5)
        sw.key(self.at("c4", 0.0), 1.4,
               stars=SW.ring(520, 560, 460, SW.NS, thick=70, seed=905),
               scol=(0.55, 0.30, 0.70), ssize=1.6, wob=5)
        sw.key(self.at("c5", 0.0), 1.6,
               stars=SW.ring(1390, 540, 460, SW.NS, thick=70, seed=906),
               scol=(0.25, 0.42, 0.72), ssize=1.6, wob=6)
        sw.key(self.at("c6", 0.0), 1.6,
               stars=SW.ring(1390, 540, 470, SW.NS, thick=70, seed=907),
               scol=(0.65, 0.25, 0.25), ssize=1.6, wob=5)
        sw.key(self.at("c7", 0.0), 1.5,
               stars=SW.ring(1390, 540, 470, SW.NS, thick=70, seed=908),
               scol=(0.20, 0.60, 0.44), ssize=1.6, wob=5)
        sw.key(self.at(self.dur - 2.4), 1.4,
               stars=SW.cloud(SW.NS, 909, 70),
               scol=(0.30, 0.48, 0.78), ssize=1.7, wob=8)

    def _draw_cortical(self, t, ui, glow, a, c2, c3, c4, c5, recap):
        if a <= 0.01:
            return
        ui.panel(100, 125, 835, 845, a=a, tint=self.color, r=20)
        ui.kicker("CORTICAL STROKE MAP  ·  209 MISSES", 128, 165, self.color, a=a, size=22)

        # Active territory emphasis
        k_aca = max(recap * 0.85, app(t, c2 + 1.5, 0.6) * (1.0 - 0.55 * sm(t, c3, c3 + 0.6)))
        k_mca = max(recap * 0.85, app(t, c3, 0.6) * (1.0 - 0.55 * sm(t, c4, c4 + 0.6)))
        k_pca = max(recap * 0.85, app(t, c4, 0.6) * (1.0 - 0.55 * sm(t, c5, c5 + 0.6)))
        beat = 0.5 + 0.5 * math.sin(t * 3.8)

        # ---- 1. Coronal Brain Section ----
        cor = self.cor
        k_draw = app(t, 0.4, 1.2)
        ui.path(cor["outline"], (0.58, 0.70, 0.92), a=a * 0.85, sw=2.4, k=k_draw,
                fill=(0.06, 0.08, 0.14), fa=a * 0.90)
        ui.path(cor["cc"], (0.45, 0.54, 0.72), a=a * 0.55, sw=1.6, fill=(0.10, 0.13, 0.22), fa=a * 0.65)
        ui.path(cor["vent_l"], (0.35, 0.42, 0.58), a=a * 0.45, sw=1.4, fill=(0.02, 0.03, 0.06), fa=a * 0.85)
        ui.path(cor["vent_r"], (0.35, 0.42, 0.58), a=a * 0.45, sw=1.4, fill=(0.02, 0.03, 0.06), fa=a * 0.85)

        # ACA medial strip glow
        if k_aca > 0.01:
            fa = a * k_aca * (0.28 + 0.10 * beat)
            ui.path(cor["aca_l"], ACA_COL, a=a * k_aca, sw=2.4, fill=ACA_COL, fa=fa)
            ui.path(cor["aca_r"], ACA_COL, a=a * k_aca, sw=2.4, fill=ACA_COL, fa=fa)
            glow.path(cor["aca_l"], ACA_COL, a=a * k_aca * 0.7, sw=3.5)
            glow.path(cor["aca_r"], ACA_COL, a=a * k_aca * 0.7, sw=3.5)
            glow.path(cor["aca_v"], WHITE, a=a * k_aca * 0.9, sw=2.6, k=sm(t, c2 + 1.8, c2 + 3.2))
            ui.chip("ACA · Leg", cor["cx"], cor["cy"] - 156, ACA_COL, a=a * k_aca, size=18, pad=10, align="c")

        # MCA lateral convexity glow
        if k_mca > 0.01:
            fa = a * k_mca * (0.26 + 0.10 * beat)
            ui.path(cor["mca_l"], MCA_COL, a=a * k_mca, sw=2.4, fill=MCA_COL, fa=fa)
            ui.path(cor["mca_r"], MCA_COL, a=a * k_mca, sw=2.4, fill=MCA_COL, fa=fa)
            glow.path(cor["mca_l"], MCA_COL, a=a * k_mca * 0.65, sw=3.5)
            glow.path(cor["mca_r"], MCA_COL, a=a * k_mca * 0.65, sw=3.5)
            glow.path(cor["mca_v"], WHITE, a=a * k_mca * 0.85, sw=2.6, k=sm(t, c3 + 0.3, c3 + 1.8))
            ui.text("Arm", cor["cx"] + 108, cor["cy"] - 56, 18, WHITE, a=a * k_mca, weight=700, align="c")
            ui.text("Face", cor["cx"] + 114, cor["cy"] + 46, 18, WHITE, a=a * k_mca, weight=700, align="c")

        ui.text("Coronal Section", cor["cx"], 514, 20, DIM, a=a * 0.9, align="c", weight=600)

        # ---- 2. Lateral Sagittal Brain View ----
        lat = self.lat
        ui.path(lat["stem"], (0.48, 0.56, 0.74), a=a * 0.65, sw=1.8, fill=(0.06, 0.08, 0.14), fa=a * 0.85)
        ui.path(lat["cerebellum"], (0.50, 0.60, 0.78), a=a * 0.70, sw=1.8, fill=(0.07, 0.09, 0.16), fa=a * 0.85)
        ui.path(lat["cerebrum"], (0.58, 0.70, 0.92), a=a * 0.88, sw=2.4, k=k_draw,
                fill=(0.06, 0.08, 0.14), fa=a * 0.92)
        ui.path(lat["sylvian"], (0.45, 0.56, 0.76), a=a * 0.65, sw=1.8, k=k_draw)

        if k_aca > 0.01:
            ui.path(lat["aca"], ACA_COL, a=a * k_aca * 0.9, sw=2.0, fill=ACA_COL, fa=a * k_aca * 0.24)
            ui.text("ACA", lat["cx"] - 36, lat["cy"] - 86, 18, ACA_COL, a=a * k_aca, weight=700, align="c")

        if k_mca > 0.01:
            ui.path(lat["mca"], MCA_COL, a=a * k_mca, sw=2.2, fill=MCA_COL, fa=a * k_mca * (0.24 + 0.09 * beat))
            glow.path(lat["mca"], MCA_COL, a=a * k_mca * 0.6, sw=3.2)
            kb = sm(t, c3 + 0.3, c3 + 2.0)
            for b in ("mca_b1", "mca_b2", "mca_b3"):
                glow.path(lat[b], WHITE, a=a * k_mca * 0.8, sw=2.0, k=kb)
            ui.text("MCA", lat["cx"] - 22, lat["cy"] + 4, 22, WHITE, a=a * k_mca, weight=700, align="c")

        if k_pca > 0.01:
            ui.path(lat["pca"], PCA_COL, a=a * k_pca, sw=2.4, fill=PCA_COL, fa=a * k_pca * (0.32 + 0.12 * beat))
            glow.path(lat["pca"], PCA_COL, a=a * k_pca * 0.85, sw=3.8)
            ui.text("PCA", lat["cx"] + 104, lat["cy"] - 4, 20, WHITE, a=a * k_pca, weight=700, align="c")
            # Mini paired visual fields showing macular sparing!
            kv = app(t, c4 + 2.8, 0.6)
            if kv > 0.01:
                for dx in (0, 56):
                    vx, vy, vr = 824 + dx, 474, 22
                    ui.circle(vx, vy, vr, fill=(0.14, 0.18, 0.28), a=a * k_pca * kv, stroke=PCA_COL, sw=1.8)
                    rect = skia.Rect.MakeLTRB(vx - vr, vy - vr, vx + vr, vy + vr)
                    ui.c.drawArc(rect, 90, 180, True, skia.Paint(AntiAlias=True, Color4f=U.col((0.01, 0.01, 0.03), a * k_pca * kv)))
                    glow.circle(vx, vy, 5.2, fill=GOOD, a=a * k_pca * kv)
                    ui.circle(vx, vy, 3.8, fill=WHITE, a=a * k_pca * kv)
                ui.text("Macula spared", 852, 514, 17, GOOD, a=a * k_pca * kv, align="c", weight=600)

        ui.text("Lateral View", lat["cx"] - 36, 514, 20, DIM, a=a * 0.9, align="c", weight=600)

        # ---- 3. Three Artery Clinical Cards ----
        cards = [
            (c2 + 1.5, c3, ACA_COL, "leg", "ACA  ·  Medial Strip",
             "Contra leg weakness & sensory loss",
             "Urinary incontinence  ·  Frontal apathy"),
            (c3, c4, MCA_COL, "gaze", "MCA  ·  Lateral Convexity",
             "Contra face & arm weakness  ·  Gaze toward lesion",
             "Aphasia if dominant hemisphere is hit"),
            (c4, c5, PCA_COL, "macula", "PCA  ·  Occipital Lobe",
             "Contra homonymous hemianopsia",
             "Macular sparing (dual MCA / PCA supply)"),
        ]
        for i, (t_on, t_off, col, ic, title, l1, l2) in enumerate(cards):
            kc = app(t, t_on, 0.5)
            if kc <= 0.01:
                continue
            lit = max(recap, 1.0 - 0.55 * sm(t, t_off, t_off + 0.6))
            ca = a * kc * lit
            cy = 544 + i * 136
            ui.panel(126, cy, 783, 124, a=ca, tint=col, r=16, strength=0.68)
            _draw_mini_icon(ui, ic, 176, cy + 62, 28, col, ca, t + i * 0.6)
            ui.text(title, 224, cy + 40, 26, col, a=ca, weight=700, max_w=660)
            ui.text(l1, 224, cy + 74, 23, WHITE, a=ca * 0.95, weight=500, max_w=660)
            ui.text(l2, 224, cy + 106, 22, INK, a=ca * 0.88, max_w=660)

    def _draw_medulla(self, t, ui, glow, a, c5, c6, c7, recap):
        if a <= 0.01:
            return
        ui.panel(960, 125, 860, 845, a=a, tint=self.color, r=20)
        ui.kicker("MEDULLA CROSS-SECTION  ·  RULE OF 4s", 988, 165, self.color, a=a, size=22)

        med = self.med
        beat = 0.5 + 0.5 * math.sin(t * 4.0)
        k_draw = app(t, c5 - 0.2, 1.1)
        k_pica = max(recap * 0.9, app(t, c5 + 3.0, 0.6) * (1.0 - 0.42 * sm(t, c7, c7 + 0.6)))
        k_asa  = max(recap * 0.9, app(t, c7, 0.6))

        # ---- 1. Large Medulla Cross-Section ----
        ui.path(med["outline"], (0.60, 0.72, 0.94), a=a * 0.9, sw=2.6, k=k_draw,
                fill=(0.055, 0.075, 0.13), fa=a * 0.94)
        # Internal anatomical landmarks
        for key in ("olive_l", "olive_r", "pyr_l", "pyr_r", "ml_l", "ml_r"):
            ui.path(med[key], (0.46, 0.56, 0.74), a=a * 0.55 * k_draw, sw=1.6,
                    fill=(0.09, 0.12, 0.20), fa=a * 0.55 * k_draw)
        # Midline raphe
        ui.line(med["cx"], med["cy"] - 95, med["cx"], med["cy"] + 102, DIM, a=a * 0.35 * k_draw, sw=1.4)
        ui.text("4th Ventricle", med["cx"], med["cy"] - 122, 18, DIM, a=a * 0.8 * k_draw, align="c", weight=600)

        # Lateral Medullary (PICA / Wallenberg) wedge + vessel + clot
        if k_pica > 0.01:
            fa = a * k_pica * (0.28 + 0.10 * beat)
            ui.path(med["pica_wedge"], PICA_COL, a=a * k_pica, sw=2.6, fill=PICA_COL, fa=fa)
            glow.path(med["pica_wedge"], PICA_COL, a=a * k_pica * 0.75, sw=3.8)
            kpv = sm(t, c6, c6 + 1.4)
            ui.path(med["pica_vessel"], PICA_COL, a=a * k_pica * 0.9, sw=3.2, k=kpv)
            glow.path(med["pica_vessel"], PICA_COL, a=a * k_pica * 0.7, sw=4.5, k=kpv)
            # Clot occlusion pulse
            kc = app(t, c6 + 0.4, 0.45)
            if kc > 0.01:
                cx0, cy0 = med["pica_clot"]
                glow.circle(cx0, cy0, 12 + 3 * beat, fill=BAD, a=a * k_pica * kc * 0.65)
                ui.circle(cx0, cy0, 9, fill=BAD, a=a * k_pica * kc)
                ui.line(cx0 - 4.5, cy0 - 4.5, cx0 + 4.5, cy0 + 4.5, WHITE, a=a * k_pica * kc, sw=2.2)
                ui.line(cx0 + 4.5, cy0 - 4.5, cx0 - 4.5, cy0 + 4.5, WHITE, a=a * k_pica * kc, sw=2.2)
                ui.chip("PICA", cx0 - 62, cy0 + 20, PICA_COL, a=a * k_pica * kc, size=18, pad=10, align="c")

            # 4 Nuclei firing one by one during c6
            nuclei = [
                (47.8, med["nuc_amb"],  "Nuc. ambiguus", (-138, 2)),
                (52.6, med["nuc_vest"], "Vestibular",    (-144, -68)),
                (56.3, med["nuc_symp"], "Sympathetic",   (-148, -24)),
                (60.4, med["nuc_stt"],  "STT + Spinal V",(-146, 36)),
            ]
            for t_n, (nx, ny), lab, (dx, dy) in nuclei:
                kn = app(t, t_n, 0.45)
                if kn > 0.01:
                    fl = pulse(t, t_n, 1.0)
                    glow.circle(nx, ny, 9 + 5 * fl, fill=WARN, a=a * k_pica * kn * (0.55 + 0.45 * fl))
                    ui.circle(nx, ny, 5.5, fill=WHITE, a=a * k_pica * kn)
                    lx = med["cx"] + dx - 72
                    ly = med["cy"] + dy
                    ui.line(nx - 6, ny, lx + 4, ly, PICA_COL, a=a * k_pica * kn * 0.75, sw=1.5)
                    ui.text(lab, lx, ly + 6, 18, WHITE, a=a * k_pica * kn, weight=600, align="r", max_w=175)

        # Medial Medullary (ASA) wedge + vessel + CN XII
        if k_asa > 0.01:
            fa = a * k_asa * (0.28 + 0.10 * beat)
            ui.path(med["asa_wedge"], ASA_COL, a=a * k_asa, sw=2.6, fill=ASA_COL, fa=fa)
            glow.path(med["asa_wedge"], ASA_COL, a=a * k_asa * 0.75, sw=3.8)
            kav = sm(t, c7 + 1.8, c7 + 3.2)
            ui.path(med["asa_vessel"], ASA_COL, a=a * k_asa, sw=3.2, k=kav)
            glow.path(med["asa_vessel"], ASA_COL, a=a * k_asa * 0.75, sw=4.5, k=kav)
            ui.path(med["cn12"], WARN, a=a * k_asa, sw=2.6, k=sm(t, c7 + 5.0, c7 + 6.5))
            glow.path(med["cn12"], WARN, a=a * k_asa * 0.7, sw=3.8, k=sm(t, c7 + 5.0, c7 + 6.5))
            # ASA clot
            ax0, ay0 = med["asa_clot"]
            glow.circle(ax0, ay0, 10 + 2.5 * beat, fill=ASA_COL, a=a * k_asa * 0.6)
            ui.circle(ax0, ay0, 7.5, fill=ASA_COL, a=a * k_asa)
            ui.chip("ASA", ax0 - 52, ay0 + 26, ASA_COL, a=a * k_asa, size=18, pad=10, align="c")

            # Medial callouts on right side of medulla
            m_labels = [
                (c7 + 3.5, med["med_ml"],  "Medial lemniscus", (215, 24), ASA_COL),
                (c7 + 3.8, med["med_pyr"], "Pyramid (CST)",    (215, 78), ASA_COL),
                (c7 + 5.6, med["med_12"],  "CN XII (Tongue)",  (215, 134), WARN),
            ]
            for t_m, (mx, my), lab, (dx, dy), col in m_labels:
                km = app(t, t_m, 0.45)
                if km > 0.01:
                    glow.circle(mx, my, 8, fill=col, a=a * k_asa * km * 0.7)
                    ui.circle(mx, my, 4.5, fill=WHITE, a=a * k_asa * km)
                    lx = med["cx"] + dx
                    ly = med["cy"] + dy
                    ui.line(mx + 6, my, lx - 6, ly, col, a=a * k_asa * km * 0.75, sw=1.5)
                    ui.text(lab, lx, ly + 6, 18, WHITE, a=a * k_asa * km, weight=600, max_w=175)

        # ---- 2. Side-by-Side Comparison Cards ----
        # Left Card: Lateral Medullary (Wallenberg / PICA)
        if k_pica > 0.01:
            ui.panel(982, 558, 404, 392, a=a * k_pica, tint=PICA_COL, r=16, strength=0.68)
            ui.chip("PICA  ·  WALLENBERG", 1002, 592, PICA_COL, a=a * k_pica, size=19, pad=12)
            rows_p = [
                (47.8, "throat",  "Nucleus ambiguus",   "Dysphagia, hoarseness, loss of gag"),
                (52.6, "vertigo", "Vestibular nuclei",  "Vertigo & nystagmus"),
                (56.3, "horner",  "Sympathetic fibers", "Ipsi Horner (ptosis, miosis)"),
                (60.4, "crossed", "Crossed pain/temp",  "Ipsi face + Contra body"),
            ]
            for i, (tr, ic, h1, h2) in enumerate(rows_p):
                kr = app(t, tr, 0.45)
                if kr <= 0.01:
                    continue
                ry = 634 + i * 78
                _draw_mini_icon(ui, ic, 1022, ry + 20, 21, PICA_COL, a * k_pica * kr, t + i * 0.5)
                ui.text(h1, 1054, ry + 14, 21, PICA_COL, a=a * k_pica * kr, weight=700, max_w=318)
                ui.text(h2, 1054, ry + 42, 20, WHITE, a=a * k_pica * kr * 0.94, max_w=318)

        # Right Card: Medial Medullary (ASA)
        if k_asa > 0.01:
            ui.panel(1402, 558, 396, 392, a=a * k_asa, tint=ASA_COL, r=16, strength=0.68)
            ui.chip("ASA  ·  MEDIAL MEDULLARY", 1422, 592, ASA_COL, a=a * k_asa, size=19, pad=12)
            rows_a = [
                (c7 + 3.6, "limb",   "Corticospinal tract", "Contra limb weakness"),
                (c7 + 4.8, "vib",    "Medial lemniscus",    "Contra vibration / position"),
                (c7 + 6.2, "tongue", "CN XII (Hypoglossal)","Tongue deviates ipsilaterally"),
            ]
            for i, (tr, ic, h1, h2) in enumerate(rows_a):
                kr = app(t, tr, 0.45)
                if kr <= 0.01:
                    continue
                ry = 642 + i * 98
                _draw_mini_icon(ui, ic, 1442, ry + 22, 22, ASA_COL if i < 2 else WARN, a * k_asa * kr, t + i * 0.5)
                ui.text(h1, 1474, ry + 16, 21, ASA_COL if i < 2 else WARN, a=a * k_asa * kr, weight=700, max_w=310)
                ui.text(h2, 1474, ry + 46, 20, WHITE, a=a * k_asa * kr * 0.94, max_w=310)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))
        recap = sm(t, self.dur - 2.4, self.dur - 1.4)

        a_left  = app(t, 0.2, 0.6) * max(recap, 1.0 - 0.55 * sm(t, c5, c5 + 0.7))
        a_right = app(t, c5 - 0.5, 0.6)

        self._draw_cortical(t, ui, glow, a_left, c2, c3, c4, c5, recap)
        self._draw_medulla(t, ui, glow, a_right, c5, c6, c7, recap)
