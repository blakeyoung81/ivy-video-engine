"""s07: Microbiology I — Hepatitis B Serology Timeline (HBsAg, anti-HBs, IgM/IgG anti-HBc, HBeAg
with glowing Window Period band), 3-row Vaccinated/Resolved/Chronic matrix with icons,
and Diphtheria diagram (club-shaped Gram+ rods, throat pseudomembrane & bull neck,
EF-2 ADP-ribosylation halting ribosome protein synthesis, myocarditis/palatal palsy,
antitoxin + erythromycin/penicillin)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

CYAN = (0.38, 0.86, 1.00)
VIOLET = (0.84, 0.54, 1.00)
PURPLE_GRAM = (0.68, 0.44, 0.98)
GRAY_MEM = (0.76, 0.79, 0.84)


def _gauss(x, mu, sig, amp=1.0):
    return amp * math.exp(-0.5 * ((x - mu) / sig) ** 2)


def _sigmoid(x, x0, slope=2.4):
    return 1.0 / (1.0 + math.exp(-slope * (x - x0)))


def _make_curve_path(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for x, y in pts[1:]:
        p.lineTo(x, y)
    return p


def _draw_club_rod(layer, cx, cy, length, ang_deg, color, a, gran_col=WARN):
    """Draw one club-shaped Corynebacterium Gram+ rod with metachromatic granules."""
    if a <= 0.003:
        return
    c = layer.c
    c.save()
    c.translate(cx, cy)
    c.rotate(ang_deg)
    hw = length * 0.5
    # Tapered rod body
    layer.line(-hw, 0, hw, 0, color, a=a, sw=7.5)
    # Swollen club ends
    layer.circle(-hw, 0, 5.5, fill=color, a=a)
    layer.circle(hw, 0, 4.6, fill=color, a=a)
    # Metachromatic (Babes-Ernst) granules
    layer.circle(-hw + 1, 0, 2.6, fill=gran_col, a=a * 0.95)
    layer.circle(hw - 1, 0, 2.2, fill=gran_col, a=a * 0.9)
    c.restore()


class S(Scene):
    tail = 2.4
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1 = self.c("c1")
        c2 = self.c("c2")
        c3 = self.c("c3")
        c4 = self.c("c4")
        c5 = self.c("c5")
        c6 = self.c("c6")
        c7 = self.c("c7")

        # Fine word timings
        self.t_anti_hbs = self.word("Surface", nth=2)
        self.t_vacc = self.word("Vaccination")
        self.t_real = self.word("Real")
        self.t_window = self.word("window")
        self.t_pseudo = self.word("pseudomembrane")
        self.t_bull = self.word("bull")
        self.t_ef2 = self.word("elongation")
        self.t_pseudom = self.word("Pseudomonas")
        self.t_myo = self.word("myocarditis")
        self.t_anti = self.word("antitoxin")

        # Precompute Hepatitis B Serology Timeline curves in graph coordinates
        # Graph area inside Top-Left Panel (100, 118, 1120, 535)
        self.gx, self.gy, self.gw, self.gh = 175, 210, 995, 375
        self.thresh_y = self.gy + self.gh * 0.82  # detection threshold line

        def to_xy(mo, val):
            x = self.gx + self.gw * (mo / 8.0)
            y = self.gy + self.gh * (0.94 - 0.86 * clamp(val, 0.0, 1.0))
            return (x, y)

        xs = np.linspace(0.0, 8.0, 140)
        # 1. HBsAg: rises ~0.4, peaks ~2.1, drops below threshold (~0.14) at mo 4.1
        pts_hbsag = [to_xy(m, _gauss(m, 2.1, 0.95, 0.88) if m < 4.5 else 0.04 * math.exp(-(m - 4.5))) for m in xs]
        # 2. anti-HBs: rises after window period (mo 5.3), plateaus high
        pts_antihbs = [to_xy(m, 0.80 * _sigmoid(m, 5.75, 2.8)) for m in xs]
        # 3. IgG anti-HBc: rises mo 3.0, plateaus high forever
        pts_igg = [to_xy(m, 0.64 * _sigmoid(m, 3.6, 2.1)) for m in xs]
        # 4. IgM anti-HBc: rises mo 2.0, peaks high right through window (4.1..5.3), falls by mo 7.2
        pts_igm = [to_xy(m, _gauss(m, 4.45, 1.15, 0.92)) for m in xs]
        # 5. HBeAg: narrow sharp early peak mo 1.2..3.1
        pts_hbeag = [to_xy(m, _gauss(m, 2.05, 0.52, 0.62)) for m in xs]

        self.p_hbsag = _make_curve_path(pts_hbsag)
        self.p_antihbs = _make_curve_path(pts_antihbs)
        self.p_igg = _make_curve_path(pts_igg)
        self.p_igm = _make_curve_path(pts_igm)
        self.p_hbeag = _make_curve_path(pts_hbeag)

        # Window period x-span: mo 4.1 to mo 5.35
        self.win_x0 = self.gx + self.gw * (4.1 / 8.0)
        self.win_x1 = self.gx + self.gw * (5.35 / 8.0)
        self.win_peak_xy = to_xy(4.72, _gauss(4.72, 4.45, 1.15, 0.92))

        # Camera shots
        self.shots = [
            (c1 - 0.1, (86, 108, 1148, 558)),       # Hep B Serology Timeline
            (c3 - 0.1, (86, 430, 1148, 558)),       # Lower Timeline + 3-Row Matrix
            (c4 - 0.1, (86, 108, 1148, 558)),       # Window Period + IgM anti-HBc + HBeAg
            (c6 - 0.1, (1228, 108, 608, 490)),      # Diphtheria Organism + Pseudomembrane
            (c7 - 0.1, (1228, 415, 608, 572)),      # Diphtheria EF-2 Mechanism + Treatment
            (self.dur - 2.3, None),                 # Clean wide recap
        ]

        # Particle swarm choreography (SW.NS stars + SW.ND dust keyed at t=0)
        # Keep stars subtle and framed around the perimeter so graph curves & text stay razor-sharp
        sw.key(
            self.at(0.0), 1.4,
            stars=SW.ring(660, 385, 620, SW.NS, thick=110, seed=701),
            dust=SW.cloud(SW.ND, 702),
            scol=(0.16, 0.34, 0.18), ssize=1.5,
            dcol=(0.03, 0.06, 0.04), dsize=1.0, wob=7,
        )
        sw.key(
            self.at("c2", 0.0), 1.6,
            stars=SW.ring(660, 385, 640, SW.NS, thick=120, seed=703),
            scol=(0.30, 0.16, 0.15), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c3", 0.0), 1.6,
            stars=SW.ring(660, 820, 620, SW.NS, thick=100, seed=704),
            scol=(0.14, 0.30, 0.36), ssize=1.4, wob=4,
        )
        sw.key(
            self.at("c4", 0.0), 1.5,
            stars=SW.ring(660, 385, 630, SW.NS, thick=100, seed=705),
            scol=(0.34, 0.26, 0.10), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c6", 0.0), 1.6,
            stars=SW.ring(1530, 340, 440, SW.NS, thick=80, seed=706),
            scol=(0.26, 0.16, 0.36), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c7", 0.0), 1.6,
            stars=SW.ring(1530, 680, 460, SW.NS, thick=80, seed=707),
            scol=(0.32, 0.14, 0.14), ssize=1.5, wob=5,
        )
        sw.key(
            self.at(self.dur - 2.3), 1.5,
            stars=SW.ring(960, 540, 890, SW.NS, thick=130, seed=708),
            scol=(0.18, 0.34, 0.20), ssize=1.6, wob=7,
        )

    def draw(self, t, ui, glow):
        c1 = self.c("c1")
        c2 = self.c("c2")
        c3 = self.c("c3")
        c4 = self.c("c4")
        c5 = self.c("c5")
        c6 = self.c("c6")
        c7 = self.c("c7")

        recap = sm(t, self.dur - 2.3, self.dur - 1.2)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.55 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # =====================================================================
        # PANEL 1 (TOP-LEFT): HEPATITIS B SEROLOGY TIMELINE
        # =====================================================================
        a1 = dim(0.0, c6)
        if a1 > 0.01:
            px, py, pw, ph = 100, 118, 1120, 535
            ui.panel(px, py, pw, ph, a=a1, tint=self.color, r=18)
            icon(ui, "gut_liver", px + 46, py + 44, 38, self.color, a=a1, k=sm(t, 0.1, 1.0), t=t)
            ui.kicker("HEPATITIS B SEROLOGY TIMELINE  ·  3 / 14 IN LOG", px + 80, py + 42, self.color, a=a1, size=21)
            ui.text("Read the timeline — never guess", px + 80, py + 76, 30, WHITE, a=a1 * app(t, c1, 0.5), weight=700)

            gx, gy, gw, gh = self.gx, self.gy, self.gw, self.gh
            # Axes
            k_ax = app(t, c1, 0.6)
            ui.line(gx, gy, gx, gy + gh, DIM, a=a1 * k_ax * 0.65, sw=2.0, k=k_ax)
            ui.line(gx, gy + gh, gx + gw, gy + gh, DIM, a=a1 * k_ax * 0.65, sw=2.0, k=k_ax)
            # X-axis month ticks
            months = [(0, "0"), (1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5"), (6, "6"), (7, "7"), (8, "8+ mo")]
            for m, lab in months:
                mx = gx + gw * (m / 8.0)
                ui.line(mx, gy + gh, mx, gy + gh + 8, DIM, a=a1 * k_ax * 0.6, sw=1.5)
                ui.text(lab, mx, gy + gh + 32, 20, INK, a=a1 * k_ax * 0.85, fam="mono", align="c")

            # Y-axis label
            ui.text("Titer", gx - 14, gy + 16, 20, DIM, a=a1 * k_ax * 0.85, align="r")

            # Horizontal Detection Threshold dashed line
            ty = self.thresh_y
            for dx in range(0, int(gw), 18):
                ui.line(gx + dx, ty, min(gx + gw, gx + dx + 10), ty, DIM, a=a1 * k_ax * 0.45, sw=1.5)
            ui.text("Detection threshold", gx + gw - 4, ty - 8, 17, DIM, a=a1 * k_ax * 0.85, align="r")

            # --- Glowing Shaded WINDOW PERIOD Band (months 4.1 .. 5.35) ---
            k_win = app(t, self.t_window - 0.3, 0.65)
            if k_win > 0.01:
                wx0, wx1 = self.win_x0, self.win_x1
                w_pulse = 0.5 + 0.5 * math.sin(t * 3.2)
                ui.rrect(wx0, gy - 4, wx1 - wx0, gh + 4, 8, fill=WARN, a=a1 * k_win * (0.14 + 0.05 * w_pulse),
                         stroke=WARN, sw=1.8, sa=a1 * k_win * 0.65)
                glow.rrect(wx0, gy - 4, wx1 - wx0, gh + 4, 8, stroke=WARN, sw=3.2, sa=a1 * k_win * (0.35 + 0.25 * w_pulse))
                # Window Period header pill above band
                wcx = (wx0 + wx1) / 2
                ui.chip("WINDOW PERIOD", wcx, gy - 22, WARN, a=a1 * k_win, size=18, align="c", filled=True)
                # Glowing marker dot on IgM peak inside Window Period
                px_w, py_w = self.win_peak_xy
                glow.circle(px_w, py_w, 12 + 3 * w_pulse, fill=WARN, a=a1 * k_win * 0.65)
                ui.circle(px_w, py_w, 6.5, fill=WHITE, a=a1 * k_win)
                ui.text("ONLY IgM anti-HBc (+)", wcx, py_w - 22, 19, WARN, a=a1 * k_win, weight=700, align="c")

            # --- Curve 1: HBsAg (coral red) ---
            k_hbsag = sm(t, c2, c2 + 2.2)
            if k_hbsag > 0.01:
                glow.path(self.p_hbsag, BAD, a=a1 * 0.55, sw=5.5, k=k_hbsag)
                ui.path(self.p_hbsag, BAD, a=a1, sw=3.6, k=k_hbsag)
                kl = app(t, c2 + 0.8, 0.45)
                lx = gx + gw * (2.05 / 8.0)
                ly = gy + 26
                ui.chip("HBsAg  (Virus present)", lx, ly, BAD, a=a1 * kl, size=19, align="c")

            # --- Curve 2: anti-HBs (emerald GOOD) ---
            k_ahbs = sm(t, self.t_anti_hbs, self.t_anti_hbs + 2.2)
            if k_ahbs > 0.01:
                glow.path(self.p_antihbs, GOOD, a=a1 * 0.55, sw=5.5, k=k_ahbs)
                ui.path(self.p_antihbs, GOOD, a=a1, sw=3.6, k=k_ahbs)
                kl = app(t, self.t_anti_hbs + 0.9, 0.45)
                lx = gx + gw * (7.05 / 8.0)
                ly = gy + 58
                ui.chip("anti-HBs  (Immunity)", lx, ly, GOOD, a=a1 * kl, size=19, align="c")

            # --- Curve 3: IgG anti-HBc (sky cyan) ---
            k_igg = sm(t, c3, c3 + 2.2)
            if k_igg > 0.01:
                glow.path(self.p_igg, CYAN, a=a1 * 0.48, sw=5.0, k=k_igg)
                ui.path(self.p_igg, CYAN, a=a1, sw=3.4, k=k_igg)
                kl = app(t, c3 + 0.9, 0.45)
                lx = gx + gw * (7.05 / 8.0)
                ly = gy + 180
                ui.chip("IgG anti-HBc  (Forever)", lx, ly, CYAN, a=a1 * kl, size=18, align="c")

            # --- Curve 4: IgM anti-HBc (bright amber WARN) ---
            k_igm = sm(t, c4, c4 + 2.2)
            if k_igm > 0.01:
                glow.path(self.p_igm, WARN, a=a1 * 0.65, sw=6.0, k=k_igm)
                ui.path(self.p_igm, WARN, a=a1, sw=4.0, k=k_igm)
                kl = app(t, c4 + 0.8, 0.45)
                lx = gx + gw * (3.15 / 8.0)
                ly = gy + 94
                ui.chip("IgM anti-HBc  (Acute)", lx, ly, WARN, a=a1 * kl, size=18, align="c")

            # --- Curve 5: HBeAg (violet — high infectivity) ---
            k_hbe = sm(t, c5, c5 + 2.0)
            if k_hbe > 0.01:
                glow.path(self.p_hbeag, VIOLET, a=a1 * 0.55, sw=5.0, k=k_hbe)
                ui.path(self.p_hbeag, VIOLET, a=a1, sw=3.2, k=k_hbe)
                kl = app(t, c5 + 0.7, 0.45)
                lx = gx + gw * (1.85 / 8.0)
                ly = gy + 178
                ui.chip("HBeAg  (High infectivity)", lx, ly, VIOLET, a=a1 * kl, size=18, align="c")

        # =====================================================================
        # PANEL 2 (BOTTOM-LEFT): 3-ROW MATRIX — VACCINATED vs RESOLVED vs CHRONIC
        # =====================================================================
        a2 = dim(c3 - 0.3, c6)
        if a2 > 0.01:
            px, py, pw, ph = 100, 672, 1120, 305
            ui.panel(px, py, pw, ph, a=a2, tint=CYAN, r=18)
            ui.kicker("THE 3-ROW SEROLOGY SWITCH", px + 26, py + 34, CYAN, a=a2, size=20)

            # Column headers
            cols_x = [px + 295, px + 440, px + 595, px + 755, px + 950]
            headers = ["HBsAg", "anti-HBs", "IgM HBc", "IgG HBc", "Key Switch"]
            hy = py + 70
            for hx, hlab in zip(cols_x, headers):
                ui.text(hlab, hx, hy, 20, DIM, a=a2 * 0.9, fam="mono", weight=700, align="c")
            ui.line(px + 24, hy + 12, px + pw - 24, hy + 12, DIM, a=a2 * 0.35, sw=1.4)

            rows = [
                ("Vaccinated",      "syringe",   GOOD, ("−", DIM), ("+", GOOD), ("−", DIM), ("−", DIM), "Only surface Ab (+)",      self.t_vacc - 0.2),
                ("Resolved",        "shield",    CYAN, ("−", DIM), ("+", GOOD), ("−", DIM), ("+", CYAN), "Core IgG stays forever",   self.t_real - 0.2),
                ("Chronic (>6 mo)", "bacterium", BAD,  ("+", BAD), ("−", DIM),  ("−", DIM), ("+", CYAN), "HBsAg persists > 6 mo",    c5 - 0.1),
            ]
            for i, (label, ic, rcol, v1, v2, v3, v4, note, t_on) in enumerate(rows):
                kr = app(t, t_on, 0.5)
                if kr <= 0.01:
                    continue
                ry = py + 114 + i * 62
                # Subtle row highlight bar
                ui.rrect(px + 22, ry - 24, pw - 44, 50, 10, fill=rcol, a=a2 * kr * 0.07)
                icon(ui, ic, px + 52, ry + 1, 32, rcol, a=a2 * kr, k=kr, t=t + i * 0.4)
                ui.text(label, px + 80, ry + 9, 23, WHITE, a=a2 * kr, weight=700, max_w=175)

                for vx, (sym, scol) in zip(cols_x[:4], (v1, v2, v3, v4)):
                    is_pos = sym == "+"
                    if is_pos:
                        ui.circle(vx, ry + 1, 17, fill=scol, a=a2 * kr * 0.20, stroke=scol, sw=2.0)
                        glow.circle(vx, ry + 1, 17, stroke=scol, sw=2.6, a=a2 * kr * 0.45)
                        ui.text("+", vx, ry + 10, 28, scol, a=a2 * kr, fam="mono", weight=700, align="c")
                    else:
                        ui.text("−", vx, ry + 9, 26, DIM, a=a2 * kr * 0.7, fam="mono", weight=600, align="c")

                ui.text(note, cols_x[4], ry + 8, 20, INK, a=a2 * kr * 0.95, align="c", max_w=270)

        # =====================================================================
        # PANEL 3 (RIGHT): DIPHTHERIA — ORGANISM, PSEUDOMEMBRANE & EF-2 HALT
        # =====================================================================
        a3 = dim(c6 - 0.2, self.dur - 0.5)
        if a3 > 0.01:
            px, py, pw, ph = 1244, 118, 576, 859
            ui.panel(px, py, pw, ph, a=a3, tint=PURPLE_GRAM, r=18)
            ui.kicker("DIPHTHERIA  ·  0 / 7 IN LOG", px + 24, py + 36, PURPLE_GRAM, a=a3, size=21)
            ui.text("Corynebacterium diphtheriae", px + 24, py + 70, 28, WHITE, a=a3, italic=True, weight=700)

            # ---- ZONE A (Top): Club-Shaped Gram+ Rods & Throat Pseudomembrane ----
            k_org = app(t, c6 + 1.8, 0.6)
            # Left circle: Microscope field with club-shaped Gram+ rods (V/L Chinese letters)
            mcx, mcy, mr = px + 132, py + 188, 96
            ui.circle(mcx, mcy, mr, fill=(0.08, 0.06, 0.14), a=a3 * k_org * 0.9, stroke=PURPLE_GRAM, sw=2.8)
            glow.circle(mcx, mcy, mr, stroke=PURPLE_GRAM, sw=3.5, a=a3 * k_org * 0.35)
            rods = [
                (-34, -34, 42, 32), (-8, -14, 40, -48),
                (28, -28, 38, 62),  (38, 8, 42, -25),
                (-38, 26, 40, -18), (-4, 38, 38, 44),
                (22, 36, 36, -64),
            ]
            for idx, (rx, ry_, rl, rang) in enumerate(rods):
                wob = 3.0 * math.sin(t * 1.8 + idx)
                _draw_club_rod(ui, mcx + rx, mcy + ry_, rl, rang + wob, PURPLE_GRAM, a3 * k_org)
            ui.text("Club-shaped Gram+ rods", mcx, py + 308, 19, PURPLE_GRAM, a=a3 * k_org, weight=700, align="c")
            ui.text("Metachromatic granules", mcx, py + 330, 17, INK, a=a3 * k_org * 0.85, align="c")

            # Right box: Oropharynx / Bull Neck + Gray Pseudomembrane
            k_ps = app(t, self.t_pseudo - 0.5, 0.6)
            k_bn = app(t, self.t_bull - 0.5, 0.6)
            tcx, tcy = px + 420, py + 188
            # Neck + open mouth silhouette
            neck_w = 56 + 22 * k_bn
            ui.rrect(tcx - neck_w, tcy + 26, neck_w * 2, 68, 20, fill=BAD, a=a3 * k_ps * (0.08 + 0.10 * k_bn),
                     stroke=mix(INK, BAD, k_bn), sw=2.2, sa=a3 * k_ps * 0.75)
            # Swollen cervical nodes ("Bull neck")
            if k_bn > 0.01:
                bn_p = 0.5 + 0.5 * math.sin(t * 3.5)
                for sx in (-1, 1):
                    ui.circle(tcx + sx * (neck_w - 6), tcy + 58, 15 + 3 * bn_p, fill=BAD, a=a3 * k_bn * 0.35, stroke=BAD, sw=2.0)
                ui.chip("BULL NECK", tcx, tcy + 88, BAD, a=a3 * k_bn, size=16, align="c", filled=True)
            # Open oropharynx cavity
            ui.circle(tcx, tcy - 18, 68, fill=(0.24, 0.08, 0.10), a=a3 * k_ps * 0.9, stroke=INK, sw=2.2)
            # Palatal arch + uvula
            ui.arc(tcx, tcy - 10, 48, 200, 340, (0.95, 0.55, 0.55), a=a3 * k_ps, sw=3.2)
            ui.line(tcx, tcy - 54, tcx, tcy - 30, (0.95, 0.55, 0.55), a=a3 * k_ps, sw=5.5)
            # Creeping Gray Pseudomembrane across tonsils/throat
            mem_k = sm(t, self.t_pseudo, self.t_pseudo + 1.5)
            if mem_k > 0.01:
                mp = skia.Path()
                mp.moveTo(tcx - 42, tcy - 22)
                mp.quadTo(tcx - 12, tcy - 44, tcx + 12, tcy - 26)
                mp.quadTo(tcx + 42, tcy - 36, tcx + 40, tcy + 8)
                mp.quadTo(tcx + 8, tcy + 24, tcx - 38, tcy + 12)
                mp.close()
                ui.path(mp, WHITE, a=a3 * mem_k * 0.9, sw=2.0, fill=GRAY_MEM, fa=a3 * mem_k * 0.78)
                glow.path(mp, GRAY_MEM, a=a3 * mem_k * 0.4, sw=3.5)
            ui.text("Gray pseudomembrane", tcx, py + 308, 19, GRAY_MEM, a=a3 * k_ps, weight=700, align="c")
            ui.text("Bleeds if scraped", tcx, py + 330, 17, BAD, a=a3 * k_ps * 0.9, align="c")

            # Divider between Zone A and Zone B
            ui.line(px + 24, py + 350, px + pw - 24, py + 350, DIM, a=a3 * 0.35, sw=1.5)

            # ---- ZONE B (Middle): EF-2 ADP-Ribosylation Halting Ribosome ----
            k_ef = app(t, c7, 0.6)
            if k_ef > 0.01:
                zy = py + 382
                ui.kicker("EXOTOXIN MECHANISM  ·  ADP-RIBOSYLATION", px + 24, zy, BAD, a=a3 * k_ef, size=19)

                # mRNA strand running horizontally
                ry_mrna = py + 530
                ui.line(px + 34, ry_mrna, px + pw - 34, ry_mrna, CYAN, a=a3 * k_ef * 0.85, sw=4.0, k=k_ef)
                for bx in range(px + 54, px + pw - 44, 24):
                    ui.line(bx, ry_mrna, bx, ry_mrna - 10, CYAN, a=a3 * k_ef * 0.55, sw=2.0)
                ui.text("mRNA", px + 44, ry_mrna + 22, 18, CYAN, a=a3 * k_ef, fam="mono", weight=700)

                # Ribosome (large + small subunits) stalled at center
                halt = sm(t, self.t_ef2 + 0.6, self.t_ef2 + 1.8)
                rib_x = px + 265 + (1.0 - halt) * 14 * math.sin(t * 4.0)
                ui.rrect(rib_x - 66, ry_mrna - 64, 132, 62, 28, fill=(0.18, 0.26, 0.42), a=a3 * k_ef * 0.92, stroke=INK, sw=2.4)
                ui.rrect(rib_x - 52, ry_mrna + 4, 104, 34, 16, fill=(0.14, 0.20, 0.34), a=a3 * k_ef * 0.92, stroke=INK, sw=2.0)
                ui.text("Ribosome", rib_x, ry_mrna - 26, 20, WHITE, a=a3 * k_ef, weight=700, align="c")

                # Nascent polypeptide chain emerging from top of ribosome (halts!)
                for bi in range(5):
                    bx_p = rib_x - 36 - bi * 14
                    by_p = ry_mrna - 76 - bi * 12
                    ui.circle(bx_p, by_p, 7.5, fill=GOOD if halt < 0.5 else DIM, a=a3 * k_ef * 0.9)
                ui.text("Protein chain", rib_x - 148, ry_mrna - 96, 17, GOOD if halt < 0.5 else DIM, a=a3 * k_ef, align="c", weight=600)

                # EF-2 factor + Diphtheria Toxin ADP-ribosylating it
                efx, efy = px + 448, ry_mrna - 46
                ef_col = mix(GOOD, BAD, halt)
                ui.circle(efx, efy, 32, fill=ef_col, a=a3 * k_ef * 0.22, stroke=ef_col, sw=2.6)
                ui.text("EF-2", efx, efy + 7, 22, WHITE, a=a3 * k_ef, fam="mono", weight=700, align="c")

                # Toxin -> ADP-ribose tag flying into EF-2
                tx0, ty0 = px + 448, py + 412
                ui.chip("Diphtheria Toxin", tx0, ty0, BAD, a=a3 * k_ef, size=18, align="c", filled=True)
                ui.arrow(tx0, ty0 + 18, efx, efy - 34, BAD, a=a3 * k_ef, sw=2.8, k=sm(t, c7 + 0.5, c7 + 1.5), head=10)
                ui.text("+ ADP-ribose", tx0 - 16, (ty0 + efy) / 2 + 4, 17, WARN, a=a3 * k_ef, fam="mono", weight=700, align="r")

                # Big HALT / STOP badge when elongation halts
                if halt > 0.05:
                    ui.rrect(px + 34, ry_mrna + 48, pw - 68, 42, 10, fill=BAD, a=a3 * halt * 0.18, stroke=BAD, sw=2.0, sa=a3 * halt * 0.9)
                    glow.rrect(px + 34, ry_mrna + 48, pw - 68, 42, 10, stroke=BAD, sw=3.0, sa=a3 * halt * 0.5)
                    ui.text("PROTEIN SYNTHESIS HALTED  ·  CELL DEATH", px + pw / 2, ry_mrna + 76, 20, WHITE, a=a3 * halt, weight=700, align="c")

                # Pseudomonas Exotoxin A comparison pill
                k_ps_ex = app(t, self.t_pseudom - 0.3, 0.5)
                if k_ps_ex > 0.01:
                    ui.chip("Same target: Pseudomonas Exotoxin A", px + pw / 2, ry_mrna + 114, WARN, a=a3 * k_ps_ex, size=18, align="c")

            # Divider between Zone B and Zone C
            ui.line(px + 24, py + 668, px + pw - 24, py + 668, DIM, a=a3 * 0.35, sw=1.5)

            # ---- ZONE C (Bottom): Complications & Immediate Treatment ----
            k_comp = app(t, self.t_myo - 0.5, 0.55)
            if k_comp > 0.01:
                cy_c = py + 716
                # Myocarditis
                ui.rrect(px + 24, cy_c - 30, 256, 66, 12, fill=BAD, a=a3 * k_comp * 0.10, stroke=BAD, sw=1.6, sa=a3 * k_comp * 0.7)
                icon(ui, "heart_ecg", px + 58, cy_c + 3, 34, BAD, a=a3 * k_comp, k=k_comp, t=t)
                ui.text("Myocarditis", px + 88, cy_c + 2, 22, WHITE, a=a3 * k_comp, weight=700)
                ui.text("Heart block · Arrhythmia", px + 88, cy_c + 24, 16, INK, a=a3 * k_comp * 0.85)

                # Palatal palsy / Neuropathy
                ui.rrect(px + 296, cy_c - 30, 256, 66, 12, fill=WARN, a=a3 * k_comp * 0.10, stroke=WARN, sw=1.6, sa=a3 * k_comp * 0.7)
                icon(ui, "brain", px + 330, cy_c + 3, 34, WARN, a=a3 * k_comp, k=k_comp, t=t + 0.5)
                ui.text("Palatal Palsy", px + 360, cy_c + 2, 22, WHITE, a=a3 * k_comp, weight=700)
                ui.text("Cranial nerve demyelination", px + 360, cy_c + 24, 16, INK, a=a3 * k_comp * 0.85, max_w=184)

            k_tx = app(t, self.t_anti - 0.5, 0.55)
            if k_tx > 0.01:
                ty_c = py + 800
                ui.rrect(px + 24, ty_c - 34, pw - 48, 72, 14, fill=GOOD, a=a3 * k_tx * 0.14, stroke=GOOD, sw=2.2, sa=a3 * k_tx * 0.9)
                glow.rrect(px + 24, ty_c - 34, pw - 48, 72, 14, stroke=GOOD, sw=3.0, sa=a3 * k_tx * 0.4)
                icon(ui, "syringe", px + 60, ty_c + 2, 34, GOOD, a=a3 * k_tx, k=k_tx, t=t)
                ui.text("TREAT IMMEDIATELY:", px + 92, ty_c - 4, 18, GOOD, a=a3 * k_tx, weight=700)
                ui.text("Antitoxin  +  Erythromycin or Penicillin", px + 92, ty_c + 24, 22, WHITE, a=a3 * k_tx, weight=700, max_w=410)
                icon(ui, "pill", px + pw - 56, ty_c + 2, 30, GOOD, a=a3 * k_tx, k=k_tx, t=t + 0.4)
