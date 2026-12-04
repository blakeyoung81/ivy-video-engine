"""s04: Biostatistics II — ARR = CER - EER bar comparison, NNT = 1/ARR fraction counter (0.04 -> 25),
RR (cohort) vs OR (case-control) icon cards, animated correlation scatter plot (r: -1 -> +1 -> 0),
and original QCard (statin 12% -> 7% -> NNT = 20)."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon
from engine.qcard import QCard

CYAN = (0.35, 0.85, 1.00)


class S(Scene):
    tail = 0.9
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7, c8 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))

        # Camera shots: 4 quadrants + wide recap
        self.shots = [
            (0.0,      (90, 120, 845, 435)),   # Top-left: ARR & NNT
            (c4 - 0.3, (90, 560, 845, 405)),   # Bottom-left: RR vs OR
            (c5 - 0.3, (940, 120, 885, 435)),  # Top-right: Correlation r scatter plot
            (c6 - 0.2, (940, 558, 885, 412)),  # Bottom-right: Original QCard
            (self.dur - 2.4, None),            # Wide recap
        ]

        # Precompute deterministic scatter plot latent variables (z1, z2) for 38 points
        rng = np.random.default_rng(404)
        self.sc_x = np.linspace(-0.88, 0.88, 38) + rng.uniform(-0.04, 0.04, 38)
        self.sc_x = np.clip(self.sc_x, -0.92, 0.92)
        e = rng.normal(0.0, 0.45, 38)
        e = e - np.mean(e)
        # Orthogonalize noise to sc_x so correlation r is visually exact
        e = e - (np.dot(e, self.sc_x) / np.dot(self.sc_x, self.sc_x)) * self.sc_x
        self.sc_e = e / (np.std(e) + 1e-6) * 0.48
        self.sc_x_norm = self.sc_x / (np.std(self.sc_x) + 1e-6) * 0.48

        # Original practice question QCard (c6..c8)
        self.q = QCard(
            stem=(
                "A randomized clinical trial evaluates a new statin in 4,000 high-risk adults. "
                "Over 5 years, myocardial infarction occurs in 12% of placebo controls "
                "and 7% of statin-treated patients."
            ),
            choices=["5", "12", "20", "25", "50"],
            answer=2,
            box=(950, 568, 865, 392),
            vitals=[("Control (CER)", "12%"), ("Statin (EER)", "7%"), ("Follow-up", "5 years")],
            marks=[("12% of placebo controls", "pivot"), ("7% of statin-treated", "clue")],
            ask="What is the number needed to treat (NNT) to prevent one MI?",
            size=25.0,
            accent=self.color,
            label="Practice Question · Biostats",
        )

        # Word times for QCard marks & answer
        self.t_m1 = self.word("twelve")
        self.t_m2 = self.word("seven")
        self.t_ans = self.word("twenty")

        # Particle choreography (SW.NS = 3854, SW.ND = 22000; subtle atmospheric swarm, never obscuring text)
        sw.key(self.at(0.0), 1.4,
               stars=SW.cloud(SW.NS, 401, 60),
               dust=SW.cloud(SW.ND, 402),
               scol=(0.14, 0.38, 0.34), ssize=1.5, dcol=(0.03, 0.07, 0.09), dsize=1.0, wob=6)
        sw.key(self.at("c3", 0.0), 1.6,
               stars=SW.ring(512, 338, 430, SW.NS, thick=95, seed=403),
               scol=(0.16, 0.44, 0.30), ssize=1.5, wob=6)
        sw.key(self.at("c4", 0.0), 1.5,
               stars=SW.ring(512, 764, 430, SW.NS, thick=95, seed=405),
               scol=(0.16, 0.38, 0.48), ssize=1.5, wob=6)
        sw.key(self.at("c5", 0.0), 1.6,
               stars=SW.ring(1382, 338, 440, SW.NS, thick=95, seed=406),
               scol=(0.45, 0.36, 0.16), ssize=1.5, wob=6)
        sw.key(self.at("c6", 0.0), 1.4,
               stars=SW.cloud(SW.NS, 407, 60),
               scol=(0.14, 0.34, 0.32), ssize=1.3, wob=5)
        sw.key(self.at(self.dur - 2.4), 1.6,
               stars=SW.cloud(SW.NS, 408, 60),
               scol=(0.18, 0.42, 0.38), ssize=1.6, wob=8)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        recap = sm(t, self.dur - 2.4, self.dur - 1.2)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.56 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # =====================================================================
        # PANEL 1 (TOP-LEFT): ARR = CER - EER & NNT = 1 / ARR (0.04 -> 25)
        # =====================================================================
        a1 = dim(0.0, c4)
        if a1 > 0.01:
            px, py, pw, ph = 100, 130, 825, 415
            ui.panel(px, py, pw, ph, tint=self.color, a=a1, r=18)
            icon(ui, "pill", px + 44, py + 42, 36, self.color, a=a1, k=app(t, 0.1, 0.6), t=t)
            ui.kicker("RISK REDUCTION & NNT", px + 78, py + 48, self.color, a=a1, size=20)

            # 0 / 7 -> 1 FRACTION badge at c2
            k_b = app(t, c2 + 3.5, 0.5)
            if k_b > 0.01:
                flip = sm(t, c3 + 9.5, c3 + 10.8)
                bcol = mix(BAD, GOOD, flip)
                bx, by, bw, bh = px + pw - 195, py + 18, 172, 42
                ui.rrect(bx, by, bw, bh, 10, fill=bcol, a=0.15 * a1 * k_b, stroke=bcol, sw=1.8, sa=0.8 * a1 * k_b)
                lbl = "0 / 7  MISS" if flip < 0.5 else "1 FRACTION"
                ui.text(lbl, bx + bw / 2, by + 29, 20, bcol, a=a1 * k_b, fam="mono", weight=700, align="c")

            # Left half: Animated CER vs EER vertical bars
            k_arr = sm(t, c1 + 0.3, c1 + 2.8)
            k_ex = sm(t, c3 + 0.6, c3 + 3.2)
            base_y = py + 345
            max_h = 205.0
            # CER bar (10%)
            cer_h = max_h * 0.90 * k_arr
            cer_x = px + 56
            ui.rrect(cer_x, base_y - cer_h, 88, cer_h, 10, fill=BAD, a=0.82 * a1)
            ui.text("CER", cer_x + 44, base_y + 28, 22, BAD, a=a1, weight=700, align="c")
            ui.text("Control", cer_x + 44, base_y + 52, 18, DIM, a=a1, align="c")
            if k_ex > 0.05:
                ui.text(f"{int(round(10 * k_ex))}%", cer_x + 44, base_y - cer_h - 12, 26, BAD,
                        a=a1 * k_ex, fam="mono", weight=700, align="c")

            # EER bar (6%)
            eer_h = max_h * 0.54 * k_arr
            eer_x = px + 180
            ui.rrect(eer_x, base_y - eer_h, 88, eer_h, 10, fill=GOOD, a=0.82 * a1)
            ui.text("EER", eer_x + 44, base_y + 28, 22, GOOD, a=a1, weight=700, align="c")
            ui.text("Treated", eer_x + 44, base_y + 52, 18, DIM, a=a1, align="c")
            if k_ex > 0.05:
                ui.text(f"{int(round(6 * k_ex))}%", eer_x + 44, base_y - eer_h - 12, 26, GOOD,
                        a=a1 * k_ex, fam="mono", weight=700, align="c")

            # Animated ARR Difference Bracket between tops of CER and EER
            k_br = sm(t, c1 + 1.8, c1 + 3.5)
            if k_br > 0.01:
                y_top = base_y - cer_h
                y_bot = base_y - eer_h
                bx_l = eer_x + 104
                ui.line(cer_x + 88, y_top, bx_l, y_top, WARN, a=a1 * k_br * 0.7, sw=1.8, k=k_br)
                ui.line(eer_x + 88, y_bot, bx_l, y_bot, WARN, a=a1 * k_br * 0.7, sw=1.8, k=k_br)
                glow.line(bx_l, y_top, bx_l, y_bot, WARN, a=a1 * k_br, sw=4.0, k=k_br)
                ui.line(bx_l, y_top, bx_l, y_bot, WARN, a=a1 * k_br, sw=2.6, k=k_br)
                mid_y = (y_top + y_bot) / 2
                ui.text("ARR", bx_l + 14, mid_y - 4, 24, WARN, a=a1 * k_br, weight=700)
                if k_ex > 0.2:
                    ui.text("4% = 0.04", bx_l + 14, mid_y + 24, 21, WARN, a=a1 * k_ex, fam="mono", weight=700)
                else:
                    ui.text("CER − EER", bx_l + 14, mid_y + 24, 19, INK, a=a1 * k_br, fam="mono")

            # Vertical divider
            ui.line(px + 422, py + 84, px + 422, py + ph - 24, DIM, a=a1 * 0.35, sw=1.5)

            # Right half: Animated NNT = 1 / ARR Fraction Counter + 5x5 Patient Grid
            k_nnt = app(t, c2, 0.55)
            if k_nnt > 0.01:
                nx = px + 455
                ui.text("NNT =", nx, py + 150, 32, WHITE, a=a1 * k_nnt, weight=700)
                # Fraction 1 / ARR -> 1 / 0.04
                fx = nx + 132
                ui.text("1", fx, py + 124, 32, GOOD, a=a1 * k_nnt, fam="mono", weight=700, align="c")
                ui.line(fx - 46, py + 136, fx + 46, py + 136, GOOD, a=a1 * k_nnt, sw=2.4, k=k_nnt)
                denom = "0.04" if t >= c3 + 5.2 else "ARR"
                ui.text(denom, fx, py + 170, 28, WARN if denom == "0.04" else INK,
                        a=a1 * k_nnt, fam="mono", weight=700, align="c")

                # Equals 25 animated counter
                k_25 = sm(t, c3 + 7.8, c3 + 10.2)
                if k_25 > 0.01:
                    val_nnt = int(round(25 * ease(k_25)))
                    ui.text("=", fx + 72, py + 150, 32, INK, a=a1 * k_25, weight=700)
                    glow.text(f"{val_nnt}", fx + 142, py + 158, 56, GOOD, a=a1 * k_25 * 0.85, fam="mono", weight=700, align="c")
                    ui.text(f"{val_nnt}", fx + 142, py + 158, 56, GOOD, a=a1 * k_25, fam="mono", weight=700, align="c")

                # 5x5 Patient Dot Grid (25 patients treated -> 1 glowing stroke prevented!)
                k_grid = app(t, c3 + 10.5, 0.6)
                if k_grid > 0.01:
                    gx0, gy0 = nx + 18, py + 216
                    for idx in range(25):
                        row, col_i = divmod(idx, 5)
                        dx = gx0 + col_i * 34
                        dy = gy0 + row * 28
                        ki = clamp(k_grid * 28 - idx * 0.6)
                        if ki <= 0:
                            continue
                        is_saved = (idx == 12)
                        if is_saved:
                            glow.circle(dx, dy, 11, fill=GOOD, a=a1 * ki * 0.9)
                            ui.circle(dx, dy, 8, fill=GOOD, a=a1 * ki)
                        else:
                            ui.circle(dx, dy, 6.5, fill=DIM, a=a1 * ki * 0.55)
                    icon(ui, "brain", nx + 245, py + 258, 44, GOOD, a=a1 * k_grid, k=k_grid, t=t)
                    ui.text("Treat 25", nx + 245, py + 312, 23, WHITE, a=a1 * k_grid, weight=700, align="c")
                    ui.text("prevent 1 stroke", nx + 245, py + 340, 20, GOOD, a=a1 * k_grid, weight=600, align="c")

        # =====================================================================
        # PANEL 2 (BOTTOM-LEFT): RR (Cohort) vs OR (Case-Control) Icon Cards
        # =====================================================================
        a2 = dim(c4 - 0.2, c5)
        if a2 > 0.01:
            px, py, pw, ph = 100, 568, 825, 392
            ui.panel(px, py, pw, ph, tint=CYAN, a=a2, r=18)
            ui.kicker("STUDY DESIGN SWITCHES  ·  RR vs OR", px + 28, py + 40, CYAN, a=a2, size=20)

            # Left sub-card: Relative Risk (Cohort — Forward)
            k_rr = app(t, c4, 0.55)
            rx, ry, rw, rh = px + 24, py + 62, 378, 306
            ui.rrect(rx, ry, rw, rh, 14, fill=CYAN, a=0.07 * a2 * k_rr, stroke=CYAN, sw=1.6, sa=0.55 * a2 * k_rr)
            icon(ui, "magnifier", rx + 38, ry + 38, 36, CYAN, a=a2 * k_rr, k=k_rr, t=t)
            ui.text("Relative Risk (RR)", rx + 68, ry + 48, 28, WHITE, a=a2 * k_rr, weight=700)
            ui.chip("COHORT STUDIES", rx + rw / 2, ry + 94, CYAN, a=a2 * k_rr, size=20, align="c")
            # Forward timeline diagram
            ly = ry + 158
            ui.rrect(rx + 22, ly - 22, 118, 44, 10, fill=CYAN, a=0.16 * a2 * k_rr, stroke=CYAN, sw=1.5, sa=0.7 * a2 * k_rr)
            ui.text("Exposed?", rx + 81, ly + 8, 20, WHITE, a=a2 * k_rr, weight=600, align="c")
            ui.arrow(rx + 146, ly, rx + 224, ly, CYAN, a=a2 * k_rr, sw=3.0, k=sm(t, c4 + 0.5, c4 + 1.4))
            ui.text("Forward", rx + 185, ly - 12, 17, CYAN, a=a2 * k_rr, align="c", weight=600)
            ui.rrect(rx + 232, ly - 22, 124, 44, 10, fill=GOOD, a=0.16 * a2 * k_rr, stroke=GOOD, sw=1.5, sa=0.7 * a2 * k_rr)
            ui.text("Disease?", rx + 294, ly + 8, 20, WHITE, a=a2 * k_rr, weight=600, align="c")
            # Formula
            ui.text("RR = EER / CER", rx + rw / 2, ry + 244, 28, CYAN, a=a2 * k_rr, fam="mono", weight=700, align="c")
            ui.text("Divides the two risks", rx + rw / 2, ry + 280, 21, DIM, a=a2 * k_rr, align="c")

            # Right sub-card: Odds Ratio (Case-Control — Backward + Cross-Product X)
            k_or = app(t, c4 + 3.6, 0.55)
            if k_or > 0.01:
                ox, oy, ow, oh = px + 422, py + 62, 378, 306
                ui.rrect(ox, oy, ow, oh, 14, fill=WARN, a=0.07 * a2 * k_or, stroke=WARN, sw=1.6, sa=0.55 * a2 * k_or)
                icon(ui, "test_tube", ox + 38, oy + 38, 36, WARN, a=a2 * k_or, k=k_or, t=t + 0.5)
                ui.text("Odds Ratio (OR)", ox + 68, oy + 48, 28, WHITE, a=a2 * k_or, weight=700)
                ui.chip("CASE-CONTROL", ox + ow / 2, oy + 94, WARN, a=a2 * k_or, size=20, align="c")
                # Mini 2x2 cross-product diagram (A*D / B*C)
                mx0, my0 = ox + 115, ry + 128
                cw, ch = 74, 44
                for ci, ri, ch_lbl, c_col in [(0, 0, "A", GOOD), (1, 0, "B", BAD), (0, 1, "C", BAD), (1, 1, "D", GOOD)]:
                    ui.rrect(mx0 + ci * cw, my0 + ri * ch, cw - 4, ch - 4, 8, fill=c_col, a=0.14 * a2 * k_or,
                             stroke=c_col, sw=1.4, sa=0.6 * a2 * k_or)
                    ui.text(ch_lbl, mx0 + ci * cw + (cw - 4) / 2, my0 + ri * ch + 28, 22, c_col,
                            a=a2 * k_or, fam="mono", weight=700, align="c")
                # Diagonal cross lines
                k_x = sm(t, c4 + 5.2, c4 + 6.8)
                glow.line(mx0 + 18, my0 + 14, mx0 + cw + 52, my0 + ch + 28, GOOD, a=a2 * k_x * 0.9, sw=3.2, k=k_x)
                ui.line(mx0 + cw + 52, my0 + 14, mx0 + 18, my0 + ch + 28, BAD, a=a2 * k_x * 0.85, sw=2.4, k=k_x)
                # Formula
                ui.text("OR = (A × D) / (B × C)", ox + ow / 2, ry + 252, 24, WARN, a=a2 * k_or, fam="mono", weight=700, align="c")
                ui.text("Look back from cases", ox + ow / 2, ry + 284, 21, DIM, a=a2 * k_or, align="c")

        # =====================================================================
        # PANEL 3 (TOP-RIGHT): Animated Correlation Scatter Plot (r: -1 -> +1 -> 0)
        # =====================================================================
        a3 = dim(c5 - 0.2, c6)
        if a3 > 0.01:
            px, py, pw, ph = 950, 130, 865, 415
            ui.panel(px, py, pw, ph, tint=WARN, a=a3, r=18)
            ui.kicker("CORRELATION COEFFICIENT (r)", px + 28, py + 40, WARN, a=a3, size=20)

            # Animate r in sync with c5 narration:
            # c5..c5+3.5: -0.95 -> +0.95 ("minus one to plus one")
            # c5+4.5..c5+6.5: stays tight at +0.92 ("sign = direction, magnitude = tightness")
            # c5+8.2..c5+10.0: drops to 0.00 ("zero means no linear relationship")
            # recap: gently settles at +0.85
            r_val = -0.95
            r_val += 1.90 * sm(t, c5 + 2.2, c5 + 4.4)
            r_val -= 0.95 * sm(t, c5 + 8.3, c5 + 9.7)
            r_val += 0.85 * recap

            # Scatter plot frame
            gx, gy, gw, gh = px + 44, py + 72, 430, 295
            ui.rrect(gx, gy, gw, gh, 12, fill=(0.02, 0.03, 0.06), a=0.7 * a3, stroke=DIM, sw=1.4, sa=0.45 * a3)
            # Axes
            ui.line(gx + 34, gy + gh - 28, gx + gw - 20, gy + gh - 28, INK, a=a3 * 0.6, sw=1.8)
            ui.line(gx + 34, gy + gh - 28, gx + 34, gy + 20, INK, a=a3 * 0.6, sw=1.8)
            ui.text("X", gx + gw - 14, gy + gh - 22, 18, DIM, a=a3, fam="mono")
            ui.text("Y", gx + 20, gy + 28, 18, DIM, a=a3, fam="mono")

            # Plot dots & regression line
            cx_p = gx + 34 + (gw - 54) * 0.5
            cy_p = gy + 20 + (gh - 48) * 0.5
            sx_p = (gw - 84) * 0.5
            sy_p = (gh - 72) * 0.5
            r_col = GOOD if r_val > 0.25 else (BAD if r_val < -0.25 else WARN)

            # Regression line (fades smoothly as |r| -> 0)
            line_a = clamp(abs(r_val) * 1.4)
            if line_a > 0.02:
                x_l0, y_l0 = cx_p - 0.85 * sx_p, cy_p + 0.85 * r_val * sy_p
                x_l1, y_l1 = cx_p + 0.85 * sx_p, cy_p - 0.85 * r_val * sy_p
                glow.line(x_l0, y_l0, x_l1, y_l1, r_col, a=a3 * line_a * 0.85, sw=4.0)
                ui.line(x_l0, y_l0, x_l1, y_l1, WHITE, a=a3 * line_a * 0.9, sw=2.0)

            # 38 scatter dots morphing smoothly with r_val
            noise_s = math.sqrt(max(0.0, 1.0 - r_val * r_val))
            k_dots = app(t, c5 + 0.2, 0.7)
            for i in range(len(self.sc_x)):
                xv = self.sc_x[i]
                yv = clamp(r_val * self.sc_x_norm[i] * 1.7 + noise_s * self.sc_e[i] * 1.35, -0.92, 0.92)
                dx = cx_p + xv * sx_p
                dy = cy_p - yv * sy_p
                ui.circle(dx, dy, 4.8, fill=r_col, a=a3 * k_dots * 0.92)

            # Right side of panel: Live r readout + r-scale bar + key rules
            rx = px + 510
            ui.text(f"r = {r_val:+.2f}", rx, py + 132, 48, r_col, a=a3, fam="mono", weight=700)

            # r-scale bar (-1 .. 0 .. +1)
            bx0, by0, bw0 = rx, py + 162, 315
            ui.rrect(bx0, by0, bw0, 12, 6, fill=DIM, a=0.25 * a3)
            knob = bx0 + bw0 * ((r_val + 1.0) / 2.0)
            glow.circle(knob, by0 + 6, 11, fill=r_col, a=a3 * 0.9)
            ui.circle(knob, by0 + 6, 8, fill=WHITE, stroke=r_col, sw=2.5, a=a3)
            ui.text("-1", bx0, by0 + 34, 19, BAD, a=a3, fam="mono", weight=700)
            ui.text("0", bx0 + bw0 / 2, by0 + 34, 19, WARN, a=a3, fam="mono", weight=700, align="c")
            ui.text("+1", bx0 + bw0, by0 + 34, 19, GOOD, a=a3, fam="mono", weight=700, align="r")

            # Three compact takeaways
            rules = [
                ("Sign (+ / −)", "Direction of slope", c5 + 4.3, CYAN),
                ("Magnitude |r|", "Tightness to line", c5 + 6.0, GOOD),
                ("r = 0", "No linear relation", c5 + 8.3, WARN),
            ]
            for idx, (k_txt, v_txt, t_r, rc) in enumerate(rules):
                kr = app(t, t_r, 0.45)
                if kr <= 0:
                    continue
                ry_i = py + 244 + idx * 46
                ui.circle(rx + 8, ry_i - 6, 5, fill=rc, a=a3 * kr)
                ui.text(k_txt, rx + 24, ry_i, 21, rc, a=a3 * kr, weight=700)
                ui.text(v_txt, rx + 184, ry_i, 20, INK, a=a3 * kr, max_w=160)

        # =====================================================================
        # PANEL 4 (BOTTOM-RIGHT): Original QCard (c6..c8)
        # =====================================================================
        if t >= c6 - 0.1:
            self.q.draw(
                ui, t, t_in=c6,
                mark_times=[(self.t_m1, 0.7), (self.t_m2, 0.7)],
                t_answer=self.t_ans,
                glow=glow,
            )
            # Live calculation pill overlaid cleanly at bottom-right of QCard during c8
            k_calc = app(t, c8, 0.5)
            if k_calc > 0.01:
                cx, cy, cw, ch = 1326, 898, 468, 46
                ui.rrect(cx, cy, cw, ch, 12, fill=(0.04, 0.08, 0.07), a=0.92 * k_calc,
                         stroke=GOOD, sw=1.8, sa=0.85 * k_calc)
                calc_str = "12% - 7% = 5% (0.05)  ->  1 / 0.05 = 20" if t >= self.t_ans - 0.3 else "12% - 7% = 5% (0.05)"
                ui.text(calc_str, cx + cw / 2, cy + 30, 19, GOOD, a=k_calc, fam="mono", weight=700, align="c", max_w=cw - 24)
