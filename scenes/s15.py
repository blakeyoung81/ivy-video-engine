"""s15: Endocrine — Thyroid Axis seesaw (Hashimoto / Graves / De Quervain),
4 Thyroid Cancers row with custom micro-diagrams (Papillary / Follicular / Medullary / Anaplastic),
Hypercalcemia PTH fork (High PTH = 1° HPT vs Low PTH = Malignancy),
and Animated 3-Column CAH Enzyme Grid (21-OH / 11β-OH / 17α-OH)."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

CYAN = (0.38, 0.86, 1.00)
PINK = (0.96, 0.50, 0.82)
LAV = (0.76, 0.58, 1.00)


class S(Scene):
    tail = 1.2
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        self.shots = [
            (c1 - 0.15, (86, 108, 870, 432)),    # Top-left: Thyroid seesaw
            (c2 - 0.15, (964, 108, 870, 432)),   # Top-right: 4 Thyroid Cancers
            (c3 - 0.15, (86, 546, 870, 436)),    # Bottom-left: Hypercalcemia PTH fork
            (c4 - 0.15, (964, 546, 870, 436)),   # Bottom-right: CAH 3-column grid
            (self.dur - 3.2, None),              # Wide recap
        ]

        # Particle choreography (SW.NS & SW.ND) — subtle behind panels!
        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(520, 324, 280, SW.NS, thick=38, seed=1501),
               dust=SW.cloud(SW.ND, 1502),
               scol=(0.45, 0.35, 0.14), ssize=1.7, dcol=(0.05, 0.04, 0.03), dsize=1.0, wob=8)
        sw.key(self.at("c2", 0.0), 1.6,
               stars=SW.cloud(SW.NS, 1503, 70),
               scol=(0.45, 0.22, 0.18), ssize=1.6, wob=6)
        sw.key(self.at("c3", 0.0), 1.6,
               stars=SW.ring(520, 764, 290, SW.NS, thick=38, seed=1504),
               scol=(0.20, 0.45, 0.52), ssize=1.7, wob=6)
        sw.key(self.at("c4", 0.0), 1.6,
               stars=SW.cloud(SW.NS, 1505, 70),
               scol=(0.45, 0.34, 0.14), ssize=1.6, wob=6)
        sw.key(self.at(self.dur - 3.2), 1.6,
               stars=SW.cloud(SW.NS, 1506, 80),
               scol=(0.75, 0.60, 0.30), ssize=2.2, wob=9)

    def _draw_thyroid_seesaw(self, t, ui, glow, a, c1):
        px, py, pw, ph = 96, 118, 850, 412
        ui.panel(px, py, pw, ph, a=a, tint=self.color, r=18)
        ui.kicker("THYROID AXIS SEESAW  ·  TSH vs FREE T4", px + 26, py + 38, self.color, a=a, size=21)

        # Animated Seesaw beam (tilts for Hashimoto -> Graves -> gentle idle)
        fx, fy = px + pw / 2, py + 126
        # Phase: Hashimoto (+15 deg: TSH high left, fT4 low right) -> Graves (-15 deg) -> gentle wave
        h_phase = sm(t, c1 + 1.0, c1 + 2.4) * (1.0 - sm(t, c1 + 10.5, c1 + 12.0))
        g_phase = sm(t, c1 + 10.5, c1 + 12.0) * (1.0 - sm(t, c1 + 20.5, c1 + 22.0))
        idle = 6.0 * math.sin(t * 1.4) * (1.0 - max(h_phase, g_phase))
        ang_deg = -14.0 * h_phase + 14.0 * g_phase + idle
        ang = math.radians(ang_deg)

        # Fulcrum triangle + thyroid icon
        ui.poly([(fx - 26, fy + 32), (fx + 26, fy + 32), (fx, fy + 2)], self.color, a=a * 0.85, sw=2.2,
                closed=True, fill=self.color, fa=a * 0.16)
        icon(ui, "thyroid", fx, fy + 16, 36, self.color, a=a, k=sm(t, c1, c1 + 0.8), t=t)

        # Seesaw plank
        L = 195.0
        lx, ly = fx - L * math.cos(ang), fy - L * math.sin(ang)
        rx, ry = fx + L * math.cos(ang), fy + L * math.sin(ang)
        glow.line(lx, ly, rx, ry, self.color, a=a * 0.65, sw=6.0)
        ui.line(lx, ly, rx, ry, WHITE, a=a * 0.92, sw=3.0)

        # Left pan: TSH
        tsh_col = WARN if h_phase > 0.3 else (CYAN if g_phase > 0.3 else WHITE)
        glow.circle(lx, ly - 14, 28, fill=tsh_col, a=a * 0.22)
        ui.circle(lx, ly - 14, 28, fill=(0.05, 0.07, 0.13), a=a * 0.92, stroke=tsh_col, sw=2.4)
        ui.text("TSH", lx, ly - 6, 20, tsh_col, a=a, weight=700, align="c")
        # Right pan: Free T4
        t4_col = BAD if g_phase > 0.3 else (CYAN if h_phase > 0.3 else WHITE)
        glow.circle(rx, ry - 14, 28, fill=t4_col, a=a * 0.22)
        ui.circle(rx, ry - 14, 28, fill=(0.05, 0.07, 0.13), a=a * 0.92, stroke=t4_col, sw=2.4)
        ui.text("fT4", rx, ry - 6, 20, t4_col, a=a, weight=700, align="c")

        # 3 Disease Cards below seesaw
        rows = [
            ("Hashimoto (1° Hypo)", "HIGH TSH  ·  LOW fT4", "Anti-TPO Ab · Hurthle cells",
             CYAN, "shield", c1 + 1.0, c1 + 11.0),
            ("Graves (Hyper)", "LOW TSH  ·  HIGH fT4", "TSI (TSH-R Ab) · Proptosis · Pretibial myxedema",
             BAD, "thyroid", c1 + 11.0, c1 + 21.0),
            ("De Quervain (Subacute)", "PAINFUL  ·  LOW RAIU", "Post-viral thyroiditis · Self-limited",
             WARN, "bacterium", c1 + 21.0, c1 + 28.0),
        ]
        for i, (name, labs, desc, col, ic, t0, t1) in enumerate(rows):
            ki = app(t, t0, 0.5)
            if ki <= 0.01:
                continue
            ry_c = py + 204 + i * 66
            hi = 0.72 + 0.28 * sm(t, t0, t0 + 0.4) * (1.0 - 0.5 * sm(t, t1, t1 + 0.5))
            ui.rrect(px + 22, ry_c, pw - 44, 58, 12, fill=(1, 1, 1), a=a * ki * 0.045,
                     stroke=col, sw=1.5, sa=a * ki * 0.55 * hi)
            icon(ui, ic, px + 54, ry_c + 29, 36, col, a=a * ki * hi, k=sm(t, t0, t0 + 0.6), t=t + i * 0.6)
            ui.text(name, px + 84, ry_c + 26, 22, col, a=a * ki * hi, weight=700)
            ui.chip(labs, px + 360, ry_c + 20, col, a=a * ki * hi, size=16, pad=10)
            ui.text(desc, px + 84, ry_c + 49, 18, INK, a=a * ki * hi * 0.92, max_w=720)

    def _draw_thyroid_cancers(self, t, ui, glow, a, c2):
        px, py, pw, ph = 974, 118, 850, 412
        ui.panel(px, py, pw, ph, a=a, tint=BAD, r=18)
        ui.kicker("4 THYROID CANCERS IN 4 LINES", px + 26, py + 38, BAD, a=a, size=21)

        cards = [
            ("Papillary", GOOD, ["Most common", "Radiation Hx", "Psammoma bodies", "Orphan Annie nuclei", "Lymph spread"], c2 + 1.0),
            ("Follicular", CYAN, ["Uniform follicles", "Capsular invasion", "Hematogenous", "(blood) spread", "Good prognosis"], c2 + 8.5),
            ("Medullary", WARN, ["Parafollicular", "C cells", "High Calcitonin", "Amyloid stroma", "RET · MEN 2A/2B"], c2 + 12.0),
            ("Anaplastic", BAD, ["Elderly patients", "Undifferentiated", "Rapidly fatal", "Airway invasion", "Worst prognosis"], c2 + 19.0),
        ]
        cw = (pw - 44 - 3 * 14) / 4.0
        for i, (name, col, lines, t0) in enumerate(cards):
            ki = app(t, t0, 0.5)
            if ki <= 0.01:
                continue
            cx0 = px + 22 + i * (cw + 14)
            cy0 = py + 58
            ch = 334
            ui.rrect(cx0, cy0, cw, ch, 14, fill=(1, 1, 1), a=a * ki * 0.045,
                     stroke=col, sw=1.6, sa=a * ki * 0.55)
            mx, my = cx0 + cw / 2, cy0 + 58

            # Custom animated Skia micro-diagram for each cancer
            if i == 0:
                # Papillary: concentric Psammoma body + Orphan Annie clear nucleus
                for r in (28, 20, 12):
                    ui.circle(mx - 18, my, r + 1.5 * math.sin(t * 2.5 + r), stroke=col, sw=2.0, a=a * ki * 0.85)
                glow.circle(mx + 22, my + 2, 18, stroke=WHITE, sw=2.6, a=a * ki * 0.65)
                ui.circle(mx + 22, my + 2, 18, fill=(0.04, 0.05, 0.10), a=a * ki * 0.9, stroke=WHITE, sw=2.2)
            elif i == 1:
                # Follicular: blood vessel with streaming hematogenous cells
                ui.line(mx - 58, my - 14, mx + 58, my - 14, BAD, a=a * ki * 0.85, sw=2.6)
                ui.line(mx - 58, my + 14, mx + 58, my + 14, BAD, a=a * ki * 0.85, sw=2.6)
                for j in range(5):
                    u = ((t * 0.45 + j * 0.2) % 1.0)
                    bx = mx - 50 + 100 * u
                    by = my + 5 * math.sin(u * 8 + j)
                    glow.circle(bx, by, 6, fill=col, a=a * ki * 0.85)
                    ui.circle(bx, by, 4, fill=WHITE, a=a * ki)
            elif i == 2:
                # Medullary: C-cell + wavy amyloid fibrils
                ui.circle(mx - 24, my, 20, fill=col, a=a * ki * 0.25, stroke=col, sw=2.2)
                ui.text("C", mx - 24, my + 7, 20, WHITE, a=a * ki, weight=700, align="c")
                for j in range(3):
                    pts = [(mx + 6 + k * 10, my - 14 + j * 14 + 3 * math.sin(t * 3 + k + j)) for k in range(5)]
                    ui.poly(pts, WARN, a=a * ki * 0.9, sw=2.2)
            else:
                # Anaplastic: spiky jagged aggressive tumor star
                pts = []
                for k in range(14):
                    ang = 2 * math.pi * k / 14 + t * 0.4
                    rr = (30 if k % 2 == 0 else 15) * (1.0 + 0.06 * math.sin(t * 5 + k))
                    pts.append((mx + rr * math.cos(ang), my + rr * math.sin(ang)))
                glow.poly(pts, BAD, a=a * ki * 0.55, sw=2.5, closed=True)
                ui.poly(pts, BAD, a=a * ki, sw=2.0, closed=True, fill=BAD, fa=a * ki * 0.22)

            ui.text(name, mx, cy0 + 118, 25, col, a=a * ki, weight=700, align="c")
            ui.line(cx0 + 18, cy0 + 130, cx0 + cw - 18, cy0 + 130, col, a=a * ki * 0.35, sw=1.2)
            for j, ln in enumerate(lines):
                ui.text(ln, mx, cy0 + 162 + j * 33, 19, WHITE if j == 0 else INK,
                        a=a * ki * 0.95, align="c", weight=600 if j == 0 else 500, max_w=cw - 18)

    def _draw_hypercalcemia(self, t, ui, glow, a, c3):
        px, py, pw, ph = 96, 556, 850, 416
        ui.panel(px, py, pw, ph, a=a, tint=CYAN, r=18)
        ui.kicker("HYPERCALCEMIA  ·  CHECK PTH FIRST", px + 26, py + 38, CYAN, a=a, size=21)

        # Root node: High Ca2+ -> Check PTH
        rx, ry = px + pw / 2, py + 94
        ui.rrect(rx - 185, ry - 30, 370, 60, 30, fill=CYAN, a=a * 0.16, stroke=CYAN, sw=2.2, sa=a * 0.9)
        icon(ui, "test_tube", rx - 145, ry, 34, CYAN, a=a, k=sm(t, c3, c3 + 0.6), t=t)
        ui.text("HIGH Ca2+  :  CHECK PTH", rx + 16, ry + 8, 24, WHITE, a=a, weight=700, align="c")

        # Fork arrows
        lx, ly = px + 215, py + 210
        rx2, ry2 = px + 635, py + 210
        k_l = sm(t, c3 + 1.8, c3 + 2.8)
        k_r = sm(t, c3 + 8.5, c3 + 9.5)
        glow.arrow(rx - 60, ry + 32, lx, ly - 16, WARN, a=a * 0.85 * k_l, sw=3.2, k=k_l)
        ui.arrow(rx - 60, ry + 32, lx, ly - 16, WARN, a=a * k_l, sw=2.4, k=k_l)
        glow.arrow(rx + 60, ry + 32, rx2, ry2 - 16, BAD, a=a * 0.85 * k_r, sw=3.2, k=k_r)
        ui.arrow(rx + 60, ry + 32, rx2, ry2 - 16, BAD, a=a * k_r, sw=2.4, k=k_r)

        # Left branch: HIGH PTH = 1° Hyperparathyroidism
        if k_l > 0.01:
            ui.chip("HIGH PTH", (rx - 60 + lx) / 2 - 42, (ry + 32 + ly - 16) / 2, WARN, a=a * k_l, size=18, pad=10, align="c", filled=True)
            bx, by, bw, bh = px + 26, py + 202, 384, 192
            ui.rrect(bx, by, bw, bh, 14, fill=(1, 1, 1), a=a * k_l * 0.045, stroke=WARN, sw=1.8, sa=a * k_l * 0.65)
            ui.text("1° Hyperparathyroidism", bx + bw / 2, by + 36, 24, WARN, a=a * k_l, weight=700, align="c")
            ui.text("Parathyroid adenoma (most common)", bx + bw / 2, by + 62, 18, DIM, a=a * k_l, align="c")
            # 2x2 Stones / Bones / Groans / Psych
            sb = [("Stones", "Kidney"), ("Bones", "Osteitis"), ("Groans", "Abd pain"), ("Psych", "Overtones")]
            for j, (t1, t2) in enumerate(sb):
                col_i, row_i = j % 2, j // 2
                sx = bx + 18 + col_i * 180
                sy = by + 80 + row_i * 50
                ui.rrect(sx, sy, 168, 42, 10, fill=WARN, a=a * k_l * 0.10, stroke=WARN, sw=1.1, sa=a * k_l * 0.4)
                ui.text(f"{t1} · {t2}", sx + 84, sy + 27, 17, WHITE, a=a * k_l, align="c", weight=600)

        # Right branch: LOW PTH = Malignancy
        if k_r > 0.01:
            ui.chip("LOW PTH", (rx + 60 + rx2) / 2 + 42, (ry + 32 + ry2 - 16) / 2, BAD, a=a * k_r, size=18, pad=10, align="c", filled=True)
            bx, by, bw, bh = px + 440, py + 202, 384, 192
            ui.rrect(bx, by, bw, bh, 14, fill=(1, 1, 1), a=a * k_r * 0.045, stroke=BAD, sw=1.8, sa=a * k_r * 0.65)
            icon(ui, "cancer", bx + 54, by + 46, 42, BAD, a=a * k_r, k=sm(t, c3 + 8.5, c3 + 9.2), t=t)
            ui.text("Malignancy", bx + 92, by + 42, 26, BAD, a=a * k_r, weight=700)
            ui.text("PTH suppressed by high Ca2+", bx + 92, by + 66, 18, DIM, a=a * k_r)
            ui.rrect(bx + 20, by + 86, bw - 40, 42, 10, fill=BAD, a=a * k_r * 0.12, stroke=BAD, sw=1.2, sa=a * k_r * 0.45)
            ui.text("PTHrP  (Squamous lung, RCC)", bx + bw / 2, by + 113, 19, WHITE, a=a * k_r, weight=600, align="c")
            ui.rrect(bx + 20, by + 136, bw - 40, 42, 10, fill=BAD, a=a * k_r * 0.12, stroke=BAD, sw=1.2, sa=a * k_r * 0.45)
            ui.text("Osteolytic Bone Metastases", bx + bw / 2, by + 163, 19, WHITE, a=a * k_r, weight=600, align="c")

    def _draw_cah_grid(self, t, ui, glow, a, c4):
        px, py, pw, ph = 974, 556, 850, 416
        ui.panel(px, py, pw, ph, a=a, tint=self.color, r=18)
        ui.kicker("CONGENITAL ADRENAL HYPERPLASIA  ·  3 ENZYMES, 1 GRID", px + 26, py + 38, self.color, a=a, size=20)

        cols = [
            ("21-OH Def", "Most common", "Low Cortisol · Low Aldo",
             "↓ BP", BAD, "↑ K⁺", WARN, "Virilization", PINK, c4 + 2.5),
            ("11β-OH Def", "High DOC (salt)", "Low Cortisol · High DOC",
             "↑ BP", BAD, "↓ K⁺", CYAN, "Virilization", PINK, c4 + 10.5),
            ("17α-OH Def", "No sex path", "High DOC · No Androgens",
             "↑ BP", BAD, "↓ K⁺", CYAN, "No Puberty (Female)", LAV, c4 + 18.0),
        ]
        cw = (pw - 44 - 2 * 16) / 3.0
        for i, (enz, sub, mech, bp, bp_c, k_txt, k_c, sex, sex_c, t0) in enumerate(cols):
            ki = app(t, t0, 0.55)
            if ki <= 0.01:
                continue
            cx0 = px + 22 + i * (cw + 16)
            cy0 = py + 58
            ch = 338
            mx = cx0 + cw / 2
            ui.rrect(cx0, cy0, cw, ch, 14, fill=(1, 1, 1), a=a * ki * 0.045,
                     stroke=self.color, sw=1.6, sa=a * ki * 0.50)
            # Enzyme header + animated block X
            ui.text(enz, mx, cy0 + 36, 27, self.color, a=a * ki, weight=700, align="c")
            ui.text(sub, mx, cy0 + 60, 18, DIM, a=a * ki, align="c")
            ui.text(mech, mx, cy0 + 88, 18, WHITE, a=a * ki, align="c", weight=600)
            ui.line(cx0 + 18, cy0 + 102, cx0 + cw - 18, cy0 + 102, self.color, a=a * ki * 0.3, sw=1.2)

            # 3 big animated switch pills: BP, K+, Sex steroids
            bob = 2.5 * math.sin(t * 3.5 + i * 1.1)
            # BP
            ui.rrect(cx0 + 18, cy0 + 116, cw - 36, 56, 12, fill=bp_c, a=a * ki * 0.14, stroke=bp_c, sw=1.5, sa=a * ki * 0.65)
            ui.text(bp, mx, cy0 + 153 + (bob if "↑" in bp else -bob), 28, bp_c, a=a * ki, fam="mono", weight=700, align="c")
            # K+
            ui.rrect(cx0 + 18, cy0 + 184, cw - 36, 56, 12, fill=k_c, a=a * ki * 0.14, stroke=k_c, sw=1.5, sa=a * ki * 0.65)
            ui.text(k_txt, mx, cy0 + 221 + (bob if "↑" in k_txt else -bob), 28, k_c, a=a * ki, fam="mono", weight=700, align="c")
            # Sex steroids
            ui.rrect(cx0 + 18, cy0 + 252, cw - 36, 66, 12, fill=sex_c, a=a * ki * 0.14, stroke=sex_c, sw=1.5, sa=a * ki * 0.65)
            ui.text(sex, mx, cy0 + 292, 22, sex_c, a=a * ki, weight=700, align="c", max_w=cw - 48)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4 = (self.c(k) for k in ("c1", "c2", "c3", "c4"))
        recap = sm(t, self.dur - 3.2, self.dur - 2.0)

        # Intro title before c1
        k0 = app(t, 0.2, 0.5) * (1.0 - sm(t, c1 - 0.3, c1 + 0.2))
        if k0 > 0.01:
            ui.kicker("LAST CLINICAL CHAPTER  ·  60+ MISSES", W / 2, 375, self.color, a=k0, size=26, align="c")
            ui.rise("Endocrine Axes & Enzyme Switches", W / 2, 460, k0, size=58, color=WHITE, weight=700, align="c")
            ui.rise("Thyroid seesaw · 4 cancers · PTH fork · CAH grid", W / 2, 520, k0,
                    size=32, fam="serif", italic=True, color=INK, align="c")

        def qa(t_on, t_off):
            return max(recap, 1.0 - 0.55 * sm(t, t_off, t_off + 0.65)) * app(t, t_on, 0.55)

        a1 = qa(c1 - 0.2, c2)
        if a1 > 0.01:
            self._draw_thyroid_seesaw(t, ui, glow, a1, c1)

        a2 = qa(c2 - 0.2, c3)
        if a2 > 0.01:
            self._draw_thyroid_cancers(t, ui, glow, a2, c2)

        a3 = qa(c3 - 0.2, c4)
        if a3 > 0.01:
            self._draw_hypercalcemia(t, ui, glow, a3, c3)

        a4 = qa(c4 - 0.2, self.dur + 5.0)
        if a4 > 0.01:
            self._draw_cah_grid(t, ui, glow, a4, c4)
