"""s11: Cardiovascular I — Nitrates: NO -> Guanylate Cyclase -> cGMP -> MLC Phosphatase -> Relaxation,
Venodilation >> Arteriodilation (preload & O2 demand), Reflex Tachycardia + Beta-Blocker,
Nitrate-Free Interval (tachyphylaxis), and PDE-5 Inhibitor contraindication."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine import icons as IC
from engine.icons import icon

CYAN = (0.38, 0.88, 1.00)
BLUE_V = (0.32, 0.62, 1.00)
PURPLE = (0.76, 0.58, 1.00)


class S(Scene):
    tail = 1.0
    trail = 0.55
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        IC.warm()
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        self.shots = [
            (c1 - 0.2, (95, 118, 850, 430)),
            (c3 - 0.2, (950, 118, 875, 430)),
            (c4 - 0.2, (95, 553, 850, 430)),
            (c5 - 0.2, (950, 553, 875, 430)),
            (self.dur - 2.6, None),
        ]

        # Precompute particle flow paths
        cascade_pts = [(195, 315), (345, 315), (505, 315), (675, 315), (840, 315)]
        vein_flow = [(1110 + 78 * math.cos(a), 320 + 78 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
        reflex_pts = [(220, 815), (220, 685), (370, 650), (495, 705), (495, 845), (350, 895)]
        clock_ring = SW.ring(1165, 775, 112, SW.NS, thick=12, seed=115)

        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(960, 520, 290, SW.NS, thick=38, seed=111),
               dust=SW.cloud(SW.ND, 112),
               scol=(1.45, 0.50, 0.52), ssize=3.0, dcol=(0.06, 0.05, 0.10), dsize=1.1, wob=8)
        sw.key(self.at("c1", 0.0), 1.6,
               stars=SW.flow(cascade_pts, SW.NS, speed=0.14, thick=18, seed=113, closed=False),
               dust=SW.rect_pts(110, 130, 820, 405, SW.ND, seed=114),
               scol=(0.24, 0.58, 0.78), ssize=1.7, dcol=(0.04, 0.07, 0.11), dsize=1.0, wob=5)
        sw.key(self.at("c3", 0.0), 1.6,
               stars=SW.flow(vein_flow, SW.NS, speed=0.12, thick=14, seed=116, closed=True),
               dust=SW.rect_pts(965, 130, 845, 405, SW.ND, seed=117),
               scol=(0.35, 0.68, 1.35), ssize=2.2, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=5)
        sw.key(self.at("c4", 0.0), 1.6,
               stars=SW.flow(reflex_pts, SW.NS, speed=0.18, thick=14, seed=118, closed=True),
               dust=SW.rect_pts(110, 565, 820, 405, SW.ND, seed=119),
               scol=(0.82, 0.55, 0.24), ssize=1.7, dcol=(0.06, 0.05, 0.09), dsize=1.0, wob=5)
        sw.key(self.at("c5", 0.0), 1.5,
               stars=clock_ring,
               dust=SW.rect_pts(965, 565, 845, 405, SW.ND, seed=120),
               scol=(0.55, 1.45, 0.95), ssize=2.6, dcol=(0.04, 0.07, 0.09), dsize=1.0, wob=4)
        sw.key(self.at("c6", 0.0), 1.2,
               stars=SW.ring(1585, 775, 130, SW.NS, thick=18, seed=121),
               scol=(1.85, 0.38, 0.38), ssize=3.0, wob=6)
        sw.key(self.at(self.dur - 2.6), 1.6,
               stars=SW.cloud(SW.NS, 122, 90),
               dust=SW.cloud(SW.ND, 123),
               scol=(1.35, 0.65, 0.72), ssize=2.8, dcol=(0.05, 0.06, 0.10), dsize=1.1, wob=8)

    def _draw_ecg(self, layer, glow, x0, y0, w, h, freq, t, col, a, k=1.0):
        """Animated sweeping ECG waveform."""
        if a <= 0.01 or k <= 0:
            return
        n = 96
        pts = []
        for i in range(n):
            u = i / (n - 1)
            if u > k:
                break
            x = x0 + u * w
            ph = (u * freq - t * freq * 0.38) % 1.0
            # P-QRS-T shape
            dy = 0.0
            if 0.12 < ph < 0.22:
                dy = -0.18 * math.sin(math.pi * (ph - 0.12) / 0.10)
            elif 0.28 < ph < 0.32:
                dy = 0.22 * math.sin(math.pi * (ph - 0.28) / 0.04)
            elif 0.32 <= ph < 0.38:
                dy = -1.0 * math.sin(math.pi * (ph - 0.32) / 0.06)
            elif 0.38 <= ph < 0.43:
                dy = 0.38 * math.sin(math.pi * (ph - 0.38) / 0.05)
            elif 0.54 < ph < 0.70:
                dy = -0.28 * math.sin(math.pi * (ph - 0.54) / 0.16)
            pts.append((x, y0 + dy * h))
        if len(pts) >= 2:
            glow.poly(pts, col, a=a * 0.7, sw=4.0)
            layer.poly(pts, WHITE, a=a * 0.9, sw=1.8)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        recap = sm(t, self.dur - 2.6, self.dur - 1.6)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.55 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # ---- Intro Hero Card (0 .. c1) ----
        a_intro = app(t, 0.1, 0.6) * (1.0 - sm(t, c1 - 0.6, c1 - 0.05))
        if a_intro > 0.01:
            ix, iy, iw, ih = 410, 280, 1100, 440
            ui.panel(ix, iy, iw, ih, a=a_intro, tint=self.color, r=24, strength=0.72)
            icon(ui, "heart_ecg", ix + 135, iy + 150, 110, self.color, a=a_intro, k=sm(t, 0.2, 1.4), t=t)
            ui.kicker("CARDIOVASCULAR PHYSIOLOGY", ix + 235, iy + 118, self.color, a=a_intro, size=24)
            ui.rise("Nitrates & Vascular Tone", ix + 235, iy + 190, app(t, 0.4, 0.6), size=62, color=WHITE, a=a_intro, weight=700)
            # Two stat chips counting up
            k_st = sm(t, 1.6, 3.6)
            n_miss = int(round(137 * ease(k_st)))
            ui.panel(ix + 65, iy + 255, 455, 130, a=a_intro * app(t, 1.5, 0.5), tint=WARN, r=16)
            ui.text(f"{n_miss}", ix + 155, iy + 340, 64, WARN, a=a_intro * app(t, 1.5, 0.5), fam="mono", weight=700, align="c")
            ui.text("Cardio misses", ix + 245, iy + 312, 28, WHITE, a=a_intro * app(t, 1.5, 0.5), weight=600)
            ui.text("across your log", ix + 245, iy + 348, 22, DIM, a=a_intro * app(t, 1.5, 0.5))

            k_nit = app(t, 4.5, 0.5)
            ui.panel(ix + 565, iy + 255, 470, 130, a=a_intro * k_nit, tint=BAD, r=16)
            icon(ui, "pill", ix + 625, iy + 320, 52, BAD, a=a_intro * k_nit, k=sm(t, 4.6, 5.5), t=t)
            ui.text("0 / 8", ix + 735, iy + 340, 62, BAD, a=a_intro * k_nit, fam="mono", weight=700, align="c")
            ui.text("on Nitrates", ix + 835, iy + 318, 28, WHITE, a=a_intro * k_nit, weight=600)
            ui.text("4-step switch", ix + 835, iy + 350, 22, GOOD, a=a_intro * k_nit)

        # ---- Panel 1: Molecular Cascade (Top-Left) ----
        a1 = dim(c1 - 0.1, c3)
        if a1 > 0.01:
            px, py, pw, ph = 110, 130, 820, 405
            ui.panel(px, py, pw, ph, a=a1, tint=CYAN, r=20)
            icon(ui, "pill", px + 46, py + 42, 34, self.color, a=a1, k=sm(t, c1, c1 + 0.8), t=t)
            ui.kicker("1. VASCULAR SMOOTH MUSCLE CASCADE", px + 76, py + 48, CYAN, a=a1, size=22)

            # Curved smooth muscle cell membrane boundary on left side
            mem = skia.Path()
            mem.moveTo(px + 130, py + 78)
            mem.cubicTo(px + 158, py + 185, px + 158, py + 315, px + 130, py + 388)
            glow.path(mem, PURPLE, a=a1 * 0.45, sw=8.0, k=sm(t, c1 + 0.3, c1 + 1.4))
            ui.path(mem, PURPLE, a=a1 * 0.85, sw=3.0, k=sm(t, c1 + 0.3, c1 + 1.4))
            ui.text("CELL", px + 148, py + 95, 16, PURPLE, a=a1 * 0.85, weight=700)
            ui.text("MEMBRANE", px + 148, py + 114, 15, PURPLE, a=a1 * 0.75, weight=600)

            # 4 molecular nodes
            t_no = self.word("nitric")
            t_gc = self.word("guanylate")
            t_cgmp = self.word("cyclic")
            t_mlcp = self.word("myosin")
            t_rel = self.word("relaxing")

            nodes = [
                (px + 75,  py + 215, "Nitrate",  "-> NO",       self.color, c2),
                (px + 255, py + 215, "Guanylate","Cyclase",     CYAN,       t_gc),
                (px + 440, py + 215, "UP cGMP",  "2nd mess.",   WARN,       t_cgmp),
                (px + 625, py + 215, "MLC",      "Phosphatase", PURPLE,     t_mlcp),
            ]
            # Draw connecting arrows
            for i in range(len(nodes) - 1):
                x0, y0 = nodes[i][0] + 54, nodes[i][1]
                x1, y1 = nodes[i + 1][0] - 54, nodes[i + 1][1]
                ka = sm(t, nodes[i + 1][5] - 0.3, nodes[i + 1][5] + 0.5)
                if ka > 0:
                    glow.arrow(x0, y0, x1, y1, nodes[i + 1][4], a=a1 * 0.7, sw=4.0, k=ka, head=13)
                    ui.arrow(x0, y0, x1, y1, WHITE, a=a1 * 0.9, sw=2.0, k=ka, head=12)

            for i, (nx, ny, l1, l2, col, tn) in enumerate(nodes):
                kn = app(t, tn - 0.1, 0.45)
                if kn <= 0:
                    continue
                p_glow = pulse(t, tn, 1.0)
                rr = 48 + 4 * p_glow + 2 * math.sin(t * 2.2 + i)
                glow.circle(nx, ny, rr + 4, stroke=col, sw=5, a=a1 * kn * (0.45 + 0.45 * p_glow))
                ui.circle(nx, ny, rr, fill=(0.05, 0.07, 0.13), a=a1 * kn * 0.92, stroke=col, sw=2.5)
                ui.text(l1, nx, ny - 2, 22, WHITE, a=a1 * kn, weight=700, align="c", max_w=86)
                ui.text(l2, nx, ny + 22, 18, col, a=a1 * kn, weight=600, align="c", max_w=86)

            # NO gas puffs drifting across membrane
            k_no = app(t, t_no, 0.5)
            if k_no > 0:
                for j in range(4):
                    ph = (t * 0.75 + j * 0.25) % 1.0
                    gx = px + 118 + ph * 85
                    gy = py + 178 + j * 22 + 5 * math.sin(t * 4 + j)
                    glow.circle(gx, gy, 5, fill=CYAN, a=a1 * k_no * math.sin(math.pi * ph))

            # Animated Actin-Myosin Smooth Muscle Relaxation Diagram (bottom strip of Panel 1)
            k_rel = sm(t, t_rel - 0.2, t_rel + 1.4)
            by = py + 315
            ui.rrect(px + 185, by - 26, 605, 92, 14, fill=(0.04, 0.06, 0.11), a=a1 * 0.85,
                     stroke=GOOD if k_rel > 0.5 else DIM, sw=1.8, sa=a1 * 0.7)
            # Arrow from MLCP down to sarcomere
            if k_rel > 0.01:
                glow.arrow(px + 625, py + 266, px + 625, by - 26, GOOD, a=a1 * k_rel, sw=3.0, k=k_rel, head=10)
            # Actin-myosin filaments sliding apart as k_rel goes 0 -> 1
            spread = 46 * ease(k_rel)
            cx_f = px + 365
            # Myosin thick center bar
            ui.line(cx_f - 62, by + 20, cx_f + 62, by + 20, self.color, a=a1, sw=7.0)
            # Actin thin bars pulling outward (relaxation)
            for sgn in (-1, 1):
                ax0 = cx_f + sgn * (28 + spread)
                ax1 = cx_f + sgn * (112 + spread)
                for dy_a in (-14, 14):
                    ui.line(ax0, by + 20 + dy_a, ax1, by + 20 + dy_a, CYAN, a=a1, sw=3.2)
            # Dephosphorylated badge
            ui.text("MLC-P  ->  MLC", px + 640, by + 10, 22, WARN if k_rel < 0.5 else GOOD, a=a1 * app(t, t_mlcp, 0.5),
                    fam="mono", weight=700, align="c")
            ui.text("RELAXATION" if k_rel > 0.35 else "CONTRACTED", px + 640, by + 44, 24,
                    GOOD if k_rel > 0.35 else DIM, a=a1 * app(t, t_mlcp, 0.5), weight=700, align="c")

        # ---- Panel 2: Venodilation >> Arteriodilation (Top-Right) ----
        a2 = dim(c3 - 0.1, c4)
        if a2 > 0.01:
            px, py, pw, ph = 965, 130, 845, 405
            ui.panel(px, py, pw, ph, a=a2, tint=BLUE_V, r=20)
            icon(ui, "blood", px + 46, py + 42, 34, BLUE_V, a=a2, k=sm(t, c3, c3 + 0.8), t=t)
            ui.kicker("2. VENODILATION >> ARTERIODILATION", px + 76, py + 48, BLUE_V, a=a2, size=22)

            k_dil = sm(t, c3 + 1.8, c3 + 4.0)
            # Vein (large expansion)
            vx, vy = px + 145, py + 205
            vr_out = 52 + 30 * ease(k_dil)
            vr_in = 42 + 28 * ease(k_dil)
            glow.circle(vx, vy, vr_out + 5, stroke=BLUE_V, sw=6, a=a2 * (0.35 + 0.5 * k_dil))
            ui.circle(vx, vy, vr_out, fill=(0.08, 0.14, 0.30), a=a2 * 0.9, stroke=BLUE_V, sw=4.0)
            ui.circle(vx, vy, vr_in, fill=(0.04, 0.07, 0.16), a=a2 * 0.95)
            # Pooling blood droplets inside vein
            for j in range(7):
                ang = j * 0.9 + t * 0.6
                rr_d = (vr_in - 12) * (0.35 + 0.5 * ((j * 0.37) % 1.0))
                ui.circle(vx + rr_d * math.cos(ang), vy + rr_d * math.sin(ang), 4.5, fill=BLUE_V, a=a2 * 0.85)
            # Outward expansion arrows
            if k_dil > 0.1:
                for ang_d in (0, 90, 180, 270):
                    rad = math.radians(ang_d)
                    ui.arrow(vx + (vr_in - 16) * math.cos(rad), vy + (vr_in - 16) * math.sin(rad),
                             vx + (vr_in - 3) * math.cos(rad), vy + (vr_in - 3) * math.sin(rad),
                             CYAN, a=a2 * k_dil, sw=2.2, head=7)
            ui.text("VEIN", vx, py + 318, 26, BLUE_V, a=a2, weight=700, align="c")
            ui.chip("DILATES +++", vx, py + 356, BLUE_V, a=a2 * k_dil, size=20, align="c", filled=True)

            # Artery (minimal expansion, thick muscular wall)
            ax, ay = px + 345, py + 205
            ar_out = 52 + 6 * ease(k_dil)
            ar_in = 32 + 6 * ease(k_dil)
            ui.circle(ax, ay, ar_out, fill=(0.24, 0.08, 0.10), a=a2 * 0.9, stroke=self.color, sw=4.0)
            ui.circle(ax, ay, ar_in, fill=(0.06, 0.03, 0.05), a=a2 * 0.95)
            ui.text("ARTERY", ax, py + 318, 26, self.color, a=a2, weight=700, align="c")
            ui.chip("DILATES +", ax, py + 356, self.color, a=a2 * k_dil, size=20, align="c")

            # Right side: Hemodynamic Waterfall
            steps = [
                ("Venous Pooling",       "blood",       BLUE_V, self.word("pools")),
                ("LOW Venous Return",    "blood",       CYAN,   self.word("return")),
                ("LOW Preload (EDV)",    "heart_valve", WARN,   self.word("preload")),
                ("LOW LV Wall Tension",  "heart_ecg",   WARN,   self.word("tension")),
                ("DROP Myocardial O2 Demand", "shield", GOOD,   self.word("oxygen")),
            ]
            sx = px + 468
            for i, (lab, ic_name, col, ts) in enumerate(steps):
                ks = app(t, ts - 0.15, 0.45)
                if ks <= 0:
                    continue
                ry = py + 84 + i * 62
                ui.rrect(sx, ry, 348, 48, 12, fill=(0.05, 0.07, 0.12), a=a2 * ks * 0.9,
                         stroke=col, sw=2.0 if i == 4 else 1.4, sa=a2 * ks * 0.85)
                if i == 4:
                    glow.rrect(sx, ry, 348, 48, 12, stroke=GOOD, sw=3.5, a=a2 * ks * 0.6)
                icon(ui, ic_name, sx + 28, ry + 24, 28, col, a=a2 * ks, k=sm(t, ts - 0.1, ts + 0.5), t=t + i * 0.3)
                ui.text(lab, sx + 54, ry + 32, 23, WHITE if i < 4 else GOOD, a=a2 * ks, weight=700 if i == 4 else 600, max_w=282)
                if i > 0:
                    ui.arrow(sx + 174, ry - 14, sx + 174, ry - 2, col, a=a2 * ks * 0.8, sw=2.2, head=6)

        # ---- Panel 3: Reflex Tachycardia & Beta-Blocker (Bottom-Left) ----
        a3 = dim(c4 - 0.1, c5)
        if a3 > 0.01:
            px, py, pw, ph = 110, 565, 820, 405
            ui.panel(px, py, pw, ph, a=a3, tint=WARN, r=20)
            icon(ui, "heart_ecg", px + 46, py + 42, 34, WARN, a=a3, k=sm(t, c4, c4 + 0.8), t=t)
            ui.kicker("3. REFLEX TACHYCARDIA  &  BETA-BLOCKER", px + 76, py + 48, WARN, a=a3, size=22)

            t_bp = self.word("pressure")
            t_baro = self.word("baroreceptor")
            t_tachy = self.word("tachycardia")
            t_bb = self.word("beta")

            k_bp = app(t, t_bp, 0.5)
            k_baro = app(t, t_baro, 0.5)
            k_tachy = sm(t, t_tachy, t_tachy + 1.0)
            k_bb = sm(t, t_bb, t_bb + 1.2)

            # Left: Baroreceptor Reflex Loop Diagram
            # 3 nodes in triangle/arc: ↓ BP -> Baroreceptor (Brainstem) -> Heart (SA Node)
            bx_bp, by_bp = px + 115, py + 290
            bx_br, by_br = px + 225, py + 140
            bx_ht, by_ht = px + 345, py + 290

            # Arcs
            ui.arrow(bx_bp + 24, by_bp - 42, bx_br - 32, by_br + 36, WARN, a=a3 * k_baro, sw=3.0, k=sm(t, t_baro - 0.2, t_baro + 0.6), head=11)
            symp_col = mix(BAD, DIM, k_bb)
            ui.arrow(bx_br + 32, by_br + 36, bx_ht - 24, by_ht - 42, symp_col, a=a3 * k_baro, sw=3.0, k=sm(t, t_tachy - 0.5, t_tachy + 0.3), head=11)

            # Node 1: LOW BP
            ui.circle(bx_bp, by_bp, 44, fill=(0.06, 0.08, 0.14), a=a3 * k_bp, stroke=CYAN, sw=2.5)
            ui.text("LOW BP", bx_bp, by_bp + 8, 22, CYAN, a=a3 * k_bp, weight=700, align="c")
            ui.text("arterial dip", bx_bp, by_bp + 64, 18, DIM, a=a3 * k_bp, align="c")

            # Node 2: Baroreceptor / Brainstem
            ui.circle(bx_br, by_br, 46, fill=(0.06, 0.08, 0.14), a=a3 * k_baro, stroke=WARN, sw=2.5)
            icon(ui, "brain", bx_br, by_br - 4, 46, WARN, a=a3 * k_baro, k=sm(t, t_baro, t_baro + 0.7), t=t)
            ui.text("Baroreceptor", bx_br, by_br - 58, 20, WARN, a=a3 * k_baro, weight=700, align="c")

            # Node 3: Heart SA Node
            h_col = mix(BAD, GOOD, k_bb)
            ui.circle(bx_ht, by_ht, 46, fill=(0.06, 0.08, 0.14), a=a3 * k_baro, stroke=h_col, sw=2.8)
            icon(ui, "heart_ecg", bx_ht, by_ht, 48, h_col, a=a3 * k_baro, k=sm(t, t_tachy - 0.3, t_tachy + 0.4), t=t * (1.8 - 0.8 * k_bb))
            ui.text("Sympathetic", bx_ht, by_ht + 66, 18, h_col, a=a3 * k_baro, weight=600, align="c")

            # Beta-Blocker shield clamping the sympathetic arrow!
            if k_bb > 0.01:
                mx, my = (bx_br + bx_ht) * 0.5 + 8, (by_br + by_ht) * 0.5 + 4
                glow.circle(mx, my, 30, stroke=GOOD, sw=4.0, a=a3 * k_bb * 0.7)
                ui.circle(mx, my, 26, fill=(0.04, 0.12, 0.09), a=a3 * k_bb * 0.95, stroke=GOOD, sw=2.5)
                icon(ui, "shield", mx, my, 32, GOOD, a=a3 * k_bb, k=k_bb, t=t)
                ui.chip("β-BLOCKER", mx + 22, my - 46, GOOD, a=a3 * k_bb, size=17, align="c", filled=True)

            # Right side: Live Animated ECG Monitor
            ex, ey, ew, eh = px + 430, py + 95, 360, 275
            ui.rrect(ex, ey, ew, eh, 16, fill=(0.03, 0.05, 0.09), a=a3 * 0.92, stroke=h_col, sw=1.8, sa=a3 * 0.75)
            hr = int(round(72 + 42 * k_tachy - 50 * k_bb))
            freq = 2.0 + 1.6 * k_tachy - 1.7 * k_bb
            ui.text("HEART RATE", ex + 20, ey + 34, 18, DIM, a=a3, weight=600)
            ui.text(f"{hr} bpm", ex + ew - 20, ey + 44, 38, h_col, a=a3, fam="mono", weight=700, align="r")
            self._draw_ecg(ui, glow, ex + 18, ey + 145, ew - 36, 56, freq, t, h_col, a3, k=sm(t, c4 + 0.3, c4 + 1.3))
            # Status banner inside ECG box
            if k_bb < 0.45:
                ui.chip("Reflex Tachy -> HIGH O2 Demand", ex + ew / 2, ey + 235, BAD, a=a3 * k_tachy * (1 - k_bb), size=18, align="c")
            else:
                ui.chip("HR Blunted -> O2 Demand Saved", ex + ew / 2, ey + 235, GOOD, a=a3 * k_bb, size=18, align="c", filled=True)

        # ---- Panel 4: Nitrate-Free Interval & PDE-5 Warning (Bottom-Right) ----
        a4 = dim(c5 - 0.1, self.dur - 1.0)
        if a4 > 0.01:
            px, py, pw, ph = 965, 565, 845, 405
            ui.panel(px, py, pw, ph, a=a4, tint=BAD if t >= c6 else GOOD, r=20)
            ui.kicker("4. TWO CLINICAL TRAPS", px + 32, py + 44, WARN, a=a4, size=22)

            # Left half: 24-hour Nitrate-Free Interval Clock
            cx, cy, rr = px + 195, py + 200, 92
            k_c5 = app(t, c5, 0.6)
            k_win = sm(t, self.word("nitrate-free") - 0.2, self.word("nitrate-free") + 1.0)
            ui.circle(cx, cy, rr, fill=(0.04, 0.06, 0.11), a=a4 * k_c5 * 0.9, stroke=DIM, sw=2.0)
            # Active nitrate hours (0..14h = -90 to +120 deg)
            ui.arc(cx, cy, rr - 10, -90, 120, CYAN, a=a4 * k_c5 * 0.85, sw=14)
            # Nitrate-free window (14..24h = 120 to 270 deg)
            if k_win > 0.01:
                glow.arc(cx, cy, rr - 10, 120, 120 + 150 * ease(k_win), GOOD, a=a4 * k_win * 0.9, sw=16)
                ui.arc(cx, cy, rr - 10, 120, 120 + 150 * ease(k_win), WHITE, a=a4 * k_win * 0.5, sw=4)
            # Rotating clock hand
            ang_h = math.radians(-90 + (t * 42) % 360)
            ui.line(cx, cy, cx + (rr - 24) * math.cos(ang_h), cy + (rr - 24) * math.sin(ang_h), WHITE, a=a4 * k_c5, sw=3.0)
            ui.circle(cx, cy, 5, fill=WHITE, a=a4 * k_c5)
            ui.text("24h", cx, cy + 28, 22, WHITE, a=a4 * k_c5, fam="mono", weight=700, align="c")
            ui.text("Nitrate-Free", cx, py + 326, 23, GOOD if k_win > 0.4 else INK, a=a4 * k_c5, weight=700, align="c")
            ui.text("Interval (8–12h OFF)", cx, py + 354, 19, DIM, a=a4 * k_c5, align="c")
            # Sulfhydryl (-SH) reserve mini-bar
            sh_lvl = 0.22 + 0.72 * k_win
            ui.text("-SH", cx - 105, py + 382, 18, WARN, a=a4 * k_c5, fam="mono", weight=700)
            ui.bar(cx - 58, py + 368, 165, 16, sh_lvl, GOOD if k_win > 0.5 else BAD, a=a4 * k_c5, r=6)

            # Divider
            ui.line(px + 398, py + 72, px + 398, py + 382, DIM, a=a4 * 0.35, sw=1.5)

            # Right half: Flashing Red PDE-5 Inhibitor Warning
            k_c6 = app(t, c6 - 0.1, 0.5)
            if k_c6 > 0.01:
                wx, wy, ww, wh = px + 422, py + 72, 396, 310
                flash = 0.55 + 0.45 * math.sin(t * 7.5) if t >= c6 else 0.0
                glow.rrect(wx, wy, ww, wh, 16, stroke=BAD, sw=5.5, a=a4 * k_c6 * (0.45 + 0.55 * flash))
                ui.rrect(wx, wy, ww, wh, 16, fill=(0.16, 0.03, 0.04), a=a4 * k_c6 * 0.88, stroke=BAD, sw=2.5)
                ui.chip("NEVER COMBINE", wx + ww / 2, wy + 34, BAD, a=a4 * k_c6, size=20, align="c", filled=True)

                # Nitrate + Sildenafil visual equation
                icon(ui, "pill", wx + 66, wy + 96, 36, CYAN, a=a4 * k_c6, k=k_c6, t=t)
                ui.text("Nitrate", wx + 66, wy + 136, 19, CYAN, a=a4 * k_c6, weight=700, align="c")
                ui.text("+", wx + 132, wy + 104, 32, BAD, a=a4 * k_c6, weight=700, align="c")
                icon(ui, "pill", wx + 202, wy + 96, 36, BAD, a=a4 * k_c6, k=k_c6, t=t + 0.6)
                ui.text("Sildenafil", wx + 202, wy + 136, 19, BAD, a=a4 * k_c6, weight=700, align="c")
                ui.text("(PDE-5i)", wx + 202, wy + 158, 16, DIM, a=a4 * k_c6, align="c")
                ui.text("-> ↑↑ cGMP", wx + 322, wy + 104, 20, WARN, a=a4 * k_c6, fam="mono", weight=700, align="c", max_w=125)

                # Crashing BP curve
                k_drop = sm(t, self.word("hypotension") - 1.2, self.word("hypotension") + 0.6)
                bx0, by0, bw0 = wx + 28, wy + 186, ww - 56
                pts_bp = []
                for i in range(40):
                    u = i / 39.0
                    drop = 1.0 / (1.0 + math.exp(-(u - 0.45) * 10.0))
                    pts_bp.append((bx0 + u * bw0, by0 + 10 + 52 * drop))
                glow.poly(pts_bp, BAD, a=a4 * k_c6 * 0.85, sw=4.0, k=max(0.25, k_drop))
                ui.poly(pts_bp, WHITE, a=a4 * k_c6 * 0.9, sw=2.0, k=max(0.25, k_drop))
                sbp = int(round(120 - 58 * ease(k_drop)))
                dbp = int(round(78 - 40 * ease(k_drop)))
                ui.text(f"BP {sbp}/{dbp}", wx + ww - 28, wy + 224, 26, BAD, a=a4 * k_c6, fam="mono", weight=700, align="r")
                ui.text("Catastrophic Hypotension", wx + ww / 2, wy + 288, 23, WHITE, a=a4 * k_c6, weight=700, align="c")
