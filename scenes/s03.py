"""s03: Biostatistics I — 2x2 table (SN-N-OUT / SP-P-IN), animated dual Gaussian bell curves
with moving vertical cutoff slider, and Prevalence -> PPV / NPV lever."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

CYAN = (0.35, 0.85, 1.00)


def _gauss_pts(x0, w, y_base, h, mu_frac, sig_frac, n=72):
    pts = []
    for i in range(n + 1):
        u = i / n
        z = (u - mu_frac) / sig_frac
        y = y_base - h * math.exp(-0.5 * z * z)
        pts.append((x0 + u * w, y))
    return pts


def _norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _area_path(x0, w, y_base, h, mu_frac, sig_frac, u_lo, u_hi, n=40):
    p = skia.Path()
    if u_hi <= u_lo + 1e-4:
        return p
    p.moveTo(x0 + u_lo * w, y_base)
    for i in range(n + 1):
        u = u_lo + (u_hi - u_lo) * (i / n)
        z = (u - mu_frac) / sig_frac
        y = y_base - h * math.exp(-0.5 * z * z)
        p.lineTo(x0 + u * w, y)
    p.lineTo(x0 + u_hi * w, y_base)
    p.close()
    return p


def _draw_lock(layer, cx, cy, sz, color, a):
    if a <= 0.005:
        return
    # Shackle arc
    layer.arc(cx, cy - sz * 0.18, sz * 0.24, 180, 360, color, a=a, sw=2.6)
    layer.line(cx - sz * 0.24, cy - sz * 0.18, cx - sz * 0.24, cy + sz * 0.02, color, a=a, sw=2.6)
    layer.line(cx + sz * 0.24, cy - sz * 0.18, cx + sz * 0.24, cy + sz * 0.02, color, a=a, sw=2.6)
    # Body
    layer.rrect(cx - sz * 0.34, cy, sz * 0.68, sz * 0.46, 5, fill=color, a=a * 0.22, stroke=color, sw=2.2, sa=a)
    layer.circle(cx, cy + sz * 0.22, sz * 0.07, fill=color, a=a)


class S(Scene):
    tail = 0.9
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7, c8 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        # Camera shots: 2x2 table -> Bell curves + cutoff -> Prevalence lever -> Wide recap
        self.shots = [
            (0.0,      (90, 120, 785, 845)),   # Left zone: 0/9 badge, 2x2 table, SN-N-OUT / SP-P-IN
            (c5 - 0.3, (885, 120, 935, 535)),  # Top-right: Dual Gaussian bell curves + cutoff slider
            (c8 - 0.3, (885, 650, 935, 315)),  # Bottom-right: Prevalence -> PPV / NPV lever
            (self.dur - 2.6, None),            # Wide recap
        ]

        # Precompute bell curve outlines (board coords inside top-right panel)
        self.gx0, self.gw, self.gyb, self.gh = 935.0, 825.0, 565.0, 270.0
        self.mu_h, self.mu_s, self.sig = 0.36, 0.64, 0.125
        self.h_pts = _gauss_pts(self.gx0, self.gw, self.gyb, self.gh, self.mu_h, self.sig, 80)
        self.s_pts = _gauss_pts(self.gx0, self.gw, self.gyb, self.gh, self.mu_s, self.sig, 80)

        # Particle targets: use SW.NS (3854) and SW.ND (22000) dynamically
        rng = np.random.default_rng(303)
        # Two bell-shaped particle clouds for c5
        n_half = SW.NS // 2
        n_rem = SW.NS - n_half
        u_h = np.clip(rng.normal(self.mu_h, self.sig, n_half), 0.04, 0.96)
        y_h = self.gyb - self.gh * np.exp(-0.5 * ((u_h - self.mu_h) / self.sig) ** 2) * rng.uniform(0.15, 1.0, n_half)
        u_s = np.clip(rng.normal(self.mu_s, self.sig, n_rem), 0.04, 0.96)
        y_s = self.gyb - self.gh * np.exp(-0.5 * ((u_s - self.mu_s) / self.sig) ** 2) * rng.uniform(0.15, 1.0, n_rem)
        bell_pts = np.vstack([
            np.column_stack([self.gx0 + u_h * self.gw, y_h]),
            np.column_stack([self.gx0 + u_s * self.gw, y_s]),
        ]).astype(np.float32)

        bell_cols = np.empty((SW.NS, 3), dtype=np.float32)
        bell_cols[:n_half] = (0.14, 0.36, 0.42)
        bell_cols[n_half:] = (0.42, 0.16, 0.16)

        # Key BOTH stars and dust within first second (subtle atmospheric swarm, never obscuring text)
        sw.key(self.at(0.0), 1.4,
               stars=SW.cloud(SW.NS, 301, 60),
               dust=SW.cloud(SW.ND, 302),
               scol=(0.14, 0.38, 0.34), ssize=1.6, dcol=(0.03, 0.07, 0.09), dsize=1.0, wob=7)
        # c2: Gentle drift framing 2x2 table
        sw.key(self.at("c2", 0.0), 1.5,
               stars=SW.ring(482, 480, 440, SW.NS, thick=95, seed=304),
               scol=(0.16, 0.40, 0.36), ssize=1.6, wob=6)
        # c3: Subtle green tint for Sensitivity
        sw.key(self.at("c3", 0.0), 1.4,
               stars=SW.ring(370, 520, 420, SW.NS, thick=100, seed=305),
               scol=(0.16, 0.48, 0.30), ssize=1.6, wob=6)
        # c4: Subtle amber tint for Specificity
        sw.key(self.at("c4", 0.0), 1.4,
               stars=SW.ring(610, 520, 420, SW.NS, thick=100, seed=306),
               scol=(0.45, 0.36, 0.14), ssize=1.6, wob=6)
        # c5: Soft dual Gaussian bell curves
        sw.key(self.at("c5", 0.0), 1.8,
               stars=bell_pts, scol=bell_cols, ssize=1.4, wob=4)
        # c6: Subtle ring around bell panel (left cutoff)
        sw.key(self.at("c6", 0.2), 1.5,
               stars=SW.ring(1350, 390, 480, SW.NS, thick=95, seed=307),
               scol=(0.18, 0.46, 0.34), ssize=1.6, wob=6)
        # c7: Subtle ring around bell panel (right cutoff)
        sw.key(self.at("c7", 0.2), 1.4,
               stars=SW.ring(1350, 390, 480, SW.NS, thick=95, seed=308),
               scol=(0.46, 0.34, 0.14), ssize=1.6, wob=6)
        # c8: Gentle wide cloud for Prevalence lever
        sw.key(self.at("c8", 0.0), 1.5,
               stars=SW.cloud(SW.NS, 309, 60),
               scol=(0.16, 0.40, 0.38), ssize=1.5, wob=6)
        # Wide recap
        sw.key(self.at(self.dur - 2.6), 1.6,
               stars=SW.cloud(SW.NS, 310, 60),
               scol=(0.18, 0.42, 0.38), ssize=1.7, wob=8)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        recap = sm(t, self.dur - 2.6, self.dur - 1.4)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.56 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # =====================================================================
        # ZONE 1 (LEFT): Header + 2x2 Table + SN-N-OUT & SP-P-IN Cards
        # =====================================================================
        a_left = dim(0.0, c5)
        if a_left > 0.01:
            # Top Header Banner
            hx, hy, hw, hh = 100, 130, 765, 92
            ui.panel(hx, hy, hw, hh, tint=self.color, a=a_left, r=18)
            icon(ui, "monitor", hx + 46, hy + 46, 42, self.color, a=a_left, k=app(t, 0.1, 0.7), t=t)
            ui.kicker("BIOSTATISTICS I", hx + 86, hy + 36, self.color, a=a_left, size=19)
            ui.text("Sensitivity & Specificity", hx + 86, hy + 72, 34, WHITE, a=a_left, weight=700)

            # 0 / 9 -> LOCKED badge at c1
            k_badge = app(t, c1, 0.5)
            if k_badge > 0.01:
                flip = sm(t, c8 + 4.0, c8 + 5.2)
                b_col = mix(BAD, GOOD, flip)
                bx, by, bw, bh = hx + hw - 178, hy + 18, 158, 56
                ui.rrect(bx, by, bw, bh, 12, fill=b_col, a=0.16 * a_left * k_badge,
                         stroke=b_col, sw=2.0, sa=0.85 * a_left * k_badge)
                if flip < 0.5:
                    p_bad = pulse(t, c1 + 4.0, 0.9)
                    if p_bad > 0:
                        glow.rrect(bx, by, bw, bh, 12, stroke=BAD, sw=3.0, sa=a_left * p_bad)
                    ui.text("0 / 9", bx + bw / 2, by + 39, 32, BAD, a=a_left * k_badge * (1 - flip * 2),
                            fam="mono", weight=700, align="c")
                else:
                    ui.text("LOCKED", bx + bw / 2, by + 38, 26, GOOD, a=a_left * k_badge * ((flip - 0.5) * 2),
                            fam="mono", weight=700, align="c")

            # ---- 2x2 Table Panel ----
            tx, ty, tw, th = 100, 240, 765, 425
            k_tbl = app(t, c2 - 0.2, 0.6)
            a_tbl = a_left * k_tbl
            if a_tbl > 0.01:
                ui.panel(tx, ty, tw, th, tint=self.color, a=a_tbl, r=18)

                # Column & row geometry
                col_x = [tx + 175, tx + 462]
                col_w = 272
                row_y = [ty + 118, ty + 266]
                row_h = 136

                # Top headers: DISEASE (+ left, - right)
                k_dis = app(t, c2 + 2.8, 0.5)
                ui.kicker("DISEASE", tx + 455, ty + 38, WHITE, a=a_tbl * k_dis, size=20, align="c")
                ui.chip("Present (+)", col_x[0] + col_w / 2, ty + 78, BAD, a=a_tbl * k_dis, size=22, align="c")
                ui.chip("Absent (−)", col_x[1] + col_w / 2, ty + 78, CYAN, a=a_tbl * k_dis, size=22, align="c")

                # Side headers: TEST (Pos top, Neg bottom)
                k_tst = app(t, c2 + 6.6, 0.5)
                ui.kicker("TEST", tx + 88, ty + 96, WHITE, a=a_tbl * k_tst, size=20, align="c")
                ui.chip("Pos (+)", tx + 88, row_y[0] + row_h / 2, self.color, a=a_tbl * k_tst, size=22, align="c")
                ui.chip("Neg (−)", tx + 88, row_y[1] + row_h / 2, DIM, a=a_tbl * k_tst, size=22, align="c")

                # Active column highlights
                hi_sens = sm(t, c3, c3 + 0.5) * (1.0 - 0.65 * sm(t, c4, c4 + 0.5))
                hi_spec = sm(t, c4, c4 + 0.5) * (1.0 - 0.55 * sm(t, c5, c5 + 0.5))
                if recap > 0.01:
                    hi_sens = max(hi_sens, recap * 0.65)
                    hi_spec = max(hi_spec, recap * 0.65)

                # Glowing column boxes
                if hi_sens > 0.02:
                    cx0 = col_x[0] - 8
                    cy0 = row_y[0] - 8
                    cw0 = col_w + 16
                    ch0 = row_h * 2 + 28
                    glow.rrect(cx0, cy0, cw0, ch0, 16, stroke=GOOD, sw=3.5, sa=a_tbl * hi_sens * 0.9)
                    ui.rrect(cx0, cy0, cw0, ch0, 16, fill=GOOD, a=0.08 * a_tbl * hi_sens,
                             stroke=GOOD, sw=2.2, sa=0.85 * a_tbl * hi_sens)

                if hi_spec > 0.02:
                    cx1 = col_x[1] - 8
                    cy1 = row_y[0] - 8
                    cw1 = col_w + 16
                    ch1 = row_h * 2 + 28
                    glow.rrect(cx1, cy1, cw1, ch1, 16, stroke=WARN, sw=3.5, sa=a_tbl * hi_spec * 0.9)
                    ui.rrect(cx1, cy1, cw1, ch1, 16, fill=WARN, a=0.08 * a_tbl * hi_spec,
                             stroke=WARN, sw=2.2, sa=0.85 * a_tbl * hi_spec)

                # 4 Cells: TP, FP, FN, TN
                cells = [
                    (0, 0, "TP", "True Positive",  GOOD, c2 + 4.2, hi_sens),
                    (1, 0, "FP", "False Positive", BAD,  c2 + 5.2, hi_spec * 0.5),
                    (0, 1, "FN", "False Negative", BAD,  c2 + 7.8, hi_sens * 0.5),
                    (1, 1, "TN", "True Negative",  WARN, c2 + 8.6, hi_spec),
                ]
                for ci, ri, code, sub, col_c, t_cell, hi in cells:
                    kc = app(t, t_cell, 0.45)
                    if kc <= 0:
                        continue
                    x, y = col_x[ci], row_y[ri]
                    fill_a = (0.10 + 0.14 * hi) * a_tbl * kc
                    str_a = (0.35 + 0.55 * hi) * a_tbl * kc
                    ui.rrect(x, y, col_w, row_h, 14, fill=col_c, a=fill_a, stroke=col_c, sw=1.8, sa=str_a)
                    ui.text(code, x + col_w / 2, y + 72, 52, mix(WHITE, col_c, 0.35),
                            a=a_tbl * kc, fam="mono", weight=700, align="c")
                    ui.text(sub, x + col_w / 2, y + 108, 22, INK, a=a_tbl * kc * 0.9, align="c")

            # ---- Bottom-Left Dual Formula Cards: SN-N-OUT & SP-P-IN ----
            # Sensitivity Card (c3)
            k_c3 = app(t, c3, 0.55)
            if k_c3 > 0.01:
                sx, sy, sw_, sh = 100, 682, 372, 272
                a_s = a_left * k_c3 * (1.0 - 0.35 * sm(t, c4, c4 + 0.5) * (1.0 - recap))
                ui.panel(sx, sy, sw_, sh, tint=GOOD, a=a_s, r=18)
                icon(ui, "magnifier", sx + 44, sy + 44, 38, GOOD, a=a_s, k=app(t, c3 + 0.1, 0.6), t=t)
                ui.kicker("SENSITIVITY", sx + 82, sy + 50, GOOD, a=a_s, size=20)
                # Formula fraction
                fy = sy + 114
                ui.text("TP", sx + sw_ / 2, fy, 32, GOOD, a=a_s, fam="mono", weight=700, align="c")
                ui.line(sx + 85, fy + 12, sx + sw_ - 85, fy + 12, GOOD, a=a_s * 0.8, sw=2.2, k=app(t, c3 + 1.5, 0.6))
                ui.text("TP + FN", sx + sw_ / 2, fy + 44, 28, INK, a=a_s, fam="mono", weight=600, align="c")
                # SN-N-OUT pill
                k_sn = app(t, c3 + 7.5, 0.5)
                if k_sn > 0.01:
                    ui.chip("SN-N-OUT", sx + sw_ / 2, sy + 204, GOOD, a=a_s * k_sn, size=28, align="c", filled=True)
                    p_sn = pulse(t, c3 + 8.3, 0.9)
                    if p_sn > 0:
                        glow.rrect(sx + 75, sy + 180, sw_ - 150, 48, 24, stroke=GOOD, sw=3.0, sa=a_s * p_sn)
                    ui.text("Negative test rules OUT", sx + sw_ / 2, sy + 252, 22, INK, a=a_s * k_sn, align="c", weight=600)

            # Specificity Card (c4)
            k_c4 = app(t, c4, 0.55)
            if k_c4 > 0.01:
                sx, sy, sw_, sh = 493, 682, 372, 272
                a_p = a_left * k_c4
                ui.panel(sx, sy, sw_, sh, tint=WARN, a=a_p, r=18)
                icon(ui, "shield", sx + 44, sy + 44, 38, WARN, a=a_p, k=app(t, c4 + 0.1, 0.6), t=t + 0.4)
                ui.kicker("SPECIFICITY", sx + 82, sy + 50, WARN, a=a_p, size=20)
                # Formula fraction
                fy = sy + 114
                ui.text("TN", sx + sw_ / 2, fy, 32, WARN, a=a_p, fam="mono", weight=700, align="c")
                ui.line(sx + 85, fy + 12, sx + sw_ - 85, fy + 12, WARN, a=a_p * 0.8, sw=2.2, k=app(t, c4 + 1.5, 0.6))
                ui.text("TN + FP", sx + sw_ / 2, fy + 44, 28, INK, a=a_p, fam="mono", weight=600, align="c")
                # SP-P-IN pill
                k_sp = app(t, c4 + 7.2, 0.5)
                if k_sp > 0.01:
                    ui.chip("SP-P-IN", sx + sw_ / 2, sy + 204, WARN, a=a_p * k_sp, size=28, align="c", filled=True)
                    p_sp = pulse(t, c4 + 8.1, 0.9)
                    if p_sp > 0:
                        glow.rrect(sx + 85, sy + 180, sw_ - 170, 48, 24, stroke=WARN, sw=3.0, sa=a_p * p_sp)
                    ui.text("Positive test rules IN", sx + sw_ / 2, sy + 252, 22, INK, a=a_p * k_sp, align="c", weight=600)

        # =====================================================================
        # ZONE 2 (TOP-RIGHT): Dual Gaussian Bell Curves + Moving Cutoff Slider
        # =====================================================================
        a_bell = dim(c5 - 0.2, c8)
        if a_bell > 0.01:
            bx, by, bw, bh = 895, 130, 915, 515
            ui.panel(bx, by, bw, bh, tint=self.color, a=a_bell, r=20)
            ui.kicker("THE CUTOFF SLIDER  ·  SENSITIVITY vs SPECIFICITY", bx + 28, by + 40, self.color, a=a_bell, size=20)

            # Cutoff position u_cut in [0..1] synchronized to c5 -> c6 -> c7 -> c8
            u_cut = 0.50
            u_cut -= 0.23 * sm(t, c6 + 0.4, c6 + 2.6)        # c6: slide left to 0.27
            u_cut += 0.46 * sm(t, c7 + 0.3, c7 + 2.1)        # c7: slide right to 0.73
            u_cut -= 0.23 * sm(t, c8 + 0.4, c8 + 1.8)        # c8/recap: settle back to 0.50

            # Live Sens & Spec from exact Gaussian CDFs
            sens = 1.0 - _norm_cdf((u_cut - self.mu_s) / self.sig)
            spec = _norm_cdf((u_cut - self.mu_h) / self.sig)

            # Shaded regions under the two bell curves
            k_curves = sm(t, c5 + 2.5, c5 + 5.2)
            if k_curves > 0.01:
                # Healthy curve: TN left of cutoff (CYAN), FP right of cutoff (WARN)
                p_tn = _area_path(self.gx0, self.gw, self.gyb, self.gh, self.mu_h, self.sig, 0.02, u_cut, 36)
                p_fp = _area_path(self.gx0, self.gw, self.gyb, self.gh, self.mu_h, self.sig, u_cut, 0.98, 36)
                ui.path(p_tn, None, fill=CYAN, fa=0.16 * a_bell * k_curves)
                ui.path(p_fp, None, fill=WARN, fa=0.30 * a_bell * k_curves)

                # Sick curve: FN left of cutoff (BAD), TP right of cutoff (GOOD)
                p_fn = _area_path(self.gx0, self.gw, self.gyb, self.gh, self.mu_s, self.sig, 0.02, u_cut, 36)
                p_tp = _area_path(self.gx0, self.gw, self.gyb, self.gh, self.mu_s, self.sig, u_cut, 0.98, 36)
                ui.path(p_fn, None, fill=BAD,  fa=0.30 * a_bell * k_curves)
                ui.path(p_tp, None, fill=GOOD, fa=0.18 * a_bell * k_curves)

                # Crisp + glowing Gaussian outlines
                glow.poly(self.h_pts, CYAN, a=a_bell * 0.85, sw=4.0, k=k_curves)
                ui.poly(self.h_pts, CYAN, a=a_bell, sw=2.6, k=k_curves)
                glow.poly(self.s_pts, BAD, a=a_bell * 0.85, sw=4.0, k=k_curves)
                ui.poly(self.s_pts, BAD, a=a_bell, sw=2.6, k=k_curves)

                # Curve labels (cleanly inside upper bell domes, zero overlap with cutoff pill)
                hx_lbl = self.gx0 + self.mu_h * self.gw
                sx_lbl = self.gx0 + self.mu_s * self.gw
                ui.text("HEALTHY", hx_lbl, self.gyb - self.gh + 56, 23, CYAN, a=a_bell * k_curves, weight=700, align="c")
                ui.text("SICK", sx_lbl, self.gyb - self.gh + 56, 23, BAD, a=a_bell * k_curves, weight=700, align="c")

                # Region tags inside curves
                ui.text("TN", self.gx0 + max(0.14, min(u_cut - 0.10, 0.30)) * self.gw, self.gyb - 30, 22, CYAN,
                        a=a_bell * k_curves * 0.95, fam="mono", weight=700, align="c")
                ui.text("TP", self.gx0 + min(0.86, max(u_cut + 0.10, 0.70)) * self.gw, self.gyb - 30, 22, GOOD,
                        a=a_bell * k_curves * 0.95, fam="mono", weight=700, align="c")
                if u_cut < 0.56:
                    ui.text("FP", self.gx0 + (u_cut + 0.055) * self.gw, self.gyb - 70, 20, WARN,
                            a=a_bell * k_curves * clamp((0.56 - u_cut) * 6), fam="mono", weight=700, align="c")
                if u_cut > 0.44:
                    ui.text("FN", self.gx0 + (u_cut - 0.055) * self.gw, self.gyb - 70, 20, BAD,
                            a=a_bell * k_curves * clamp((u_cut - 0.44) * 6), fam="mono", weight=700, align="c")

            # Horizontal axis
            ui.line(self.gx0, self.gyb, self.gx0 + self.gw, self.gyb, INK, a=a_bell * 0.65, sw=2.0)
            ui.arrow(self.gx0 + 34, self.gyb + 23, self.gx0 + 6, self.gyb + 23, DIM, a=a_bell, sw=2.0, head=7)
            ui.text("Negative Test", self.gx0 + 42, self.gyb + 30, 21, DIM, a=a_bell, weight=600)
            ui.text("Test Value", self.gx0 + self.gw / 2, self.gyb + 30, 22, INK, a=a_bell, align="c", weight=600)
            ui.text("Positive Test", self.gx0 + self.gw - 42, self.gyb + 30, 21, DIM, a=a_bell, align="r", weight=600)
            ui.arrow(self.gx0 + self.gw - 34, self.gyb + 23, self.gx0 + self.gw - 6, self.gyb + 23, DIM, a=a_bell, sw=2.0, head=7)

            # Vertical Moving Cutoff Line + Slider Handle
            cx = self.gx0 + u_cut * self.gw
            k_cut = app(t, c5 + 0.4, 0.5)
            if k_cut > 0.01:
                glow.line(cx, self.gyb - self.gh - 32, cx, self.gyb + 4, WHITE, a=a_bell * k_cut * 0.9, sw=5.0)
                ui.line(cx, self.gyb - self.gh - 32, cx, self.gyb + 4, WHITE, a=a_bell * k_cut, sw=2.6)
                # Handle pill
                ui.chip("CUTOFF", cx, self.gyb - self.gh - 50, WHITE, a=a_bell * k_cut, size=19, align="c", filled=True)
                # Motion direction indicator (cleanly beside CUTOFF pill, zero overlap with curves)
                if c6 <= t < c7 - 0.2:
                    kd = sm(t, c6 + 0.2, c6 + 0.8)
                    ui.arrow(cx - 66, self.gyb - self.gh - 50, cx - 96, self.gyb - self.gh - 50, GOOD, a=a_bell * kd, sw=2.6, head=9)
                    ui.text("LOWER", cx - 106, self.gyb - self.gh - 43, 20, GOOD, a=a_bell * kd, weight=700, align="r")
                elif c7 <= t < c8 - 0.2:
                    kd = sm(t, c7 + 0.2, c7 + 0.8)
                    ui.arrow(cx + 66, self.gyb - self.gh - 50, cx + 96, self.gyb - self.gh - 50, WARN, a=a_bell * kd, sw=2.6, head=9)
                    ui.text("RAISE", cx + 106, self.gyb - self.gh - 43, 20, WARN, a=a_bell * kd, weight=700, align="l")

            # Live Sensitivity & Specificity readout meters (top-right strip of bell panel)
            mx = bx + 28
            my = by + 62
            # Sens bar
            s_col = GOOD if sens >= 0.85 else (WARN if sens >= 0.70 else BAD)
            ui.text("Sensitivity", mx, my + 24, 22, INK, a=a_bell, weight=600)
            ui.bar(mx + 128, my + 6, 210, 20, sens, s_col, a=a_bell, r=6)
            ui.text(f"{int(round(sens * 100))}%", mx + 350, my + 24, 24, s_col, a=a_bell, fam="mono", weight=700)
            # Spec bar
            p_col = GOOD if spec >= 0.85 else (WARN if spec >= 0.70 else BAD)
            mx2 = bx + 465
            ui.text("Specificity", mx2, my + 24, 22, INK, a=a_bell, weight=600)
            ui.bar(mx2 + 128, my + 6, 210, 20, spec, p_col, a=a_bell, r=6)
            ui.text(f"{int(round(spec * 100))}%", mx2 + 350, my + 24, 24, p_col, a=a_bell, fam="mono", weight=700)

        # =====================================================================
        # ZONE 3 (BOTTOM-RIGHT): Prevalence -> PPV / NPV Lever (c8)
        # =====================================================================
        a_prev = app(t, c8 - 0.2, 0.55)
        if a_prev > 0.01:
            px, py, pw, ph = 895, 668, 915, 286
            ui.panel(px, py, pw, ph, tint=self.color, a=a_prev, r=20)
            ui.kicker("THE IRON RULE  ·  PREVALENCE DRIVES PPV & NPV", px + 28, py + 38, self.color, a=a_prev, size=20)

            # Animated prevalence rising from 10% -> 60% between c8+2.5 and c8+9.5
            prev = 0.10 + 0.50 * sm(t, c8 + 5.5, c8 + 10.5)
            # Fixed test: Sens = 0.90, Spec = 0.85
            se0, sp0 = 0.90, 0.85
            ppv = (se0 * prev) / (se0 * prev + (1.0 - sp0) * (1.0 - prev))
            npv = (sp0 * (1.0 - prev)) / (sp0 * (1.0 - prev) + (1.0 - se0) * prev)

            # Left: Prevalence Slider Track
            sx0, sy0, sw0 = px + 36, py + 112, 340
            ui.text("Disease Prevalence", sx0, sy0 - 16, 24, WHITE, a=a_prev, weight=700)
            ui.text(f"{int(round(prev * 100))}%", sx0 + sw0, sy0 - 16, 28, self.color,
                    a=a_prev, fam="mono", weight=700, align="r")
            ui.rrect(sx0, sy0, sw0, 14, 7, fill=DIM, a=0.25 * a_prev)
            knob_x = sx0 + sw0 * ((prev - 0.05) / 0.65)
            ui.rrect(sx0, sy0, max(14, knob_x - sx0), 14, 7, fill=self.color, a=0.85 * a_prev)
            glow.circle(knob_x, sy0 + 7, 13, fill=WHITE, a=a_prev * 0.85)
            ui.circle(knob_x, sy0 + 7, 10, fill=WHITE, stroke=self.color, sw=3.0, a=a_prev)

            # Locked Sens / Spec pill below slider
            lx, ly, lw, lh = px + 36, py + 168, 360, 82
            ui.rrect(lx, ly, lw, lh, 14, fill=self.color, a=0.09 * a_prev, stroke=self.color, sw=1.5, sa=0.55 * a_prev)
            _draw_lock(ui, lx + 34, ly + 42, 34, self.color, a_prev)
            ui.text("Sens & Spec: UNCHANGED", lx + 64, ly + 38, 20, WHITE, a=a_prev, weight=700, max_w=lw - 78)
            ui.text("Intrinsic to the test", lx + 64, ly + 66, 19, DIM, a=a_prev)

            # Right: PPV (rises) and NPV (falls) animated bars
            rx = px + 432
            # PPV
            ui.text("PPV", rx, py + 110, 28, GOOD, a=a_prev, weight=700)
            k_ppv = sm(t, c8 + 6.0, c8 + 7.2)
            if k_ppv > 0.01:
                ui.arrow(rx + 78, py + 110, rx + 78, py + 90, GOOD, a=a_prev * k_ppv, sw=2.4, head=7)
                ui.text("rises", rx + 92, py + 110, 22, GOOD, a=a_prev * k_ppv, weight=600)
            ui.bar(rx, py + 124, 336, 26, ppv, GOOD, a=a_prev, r=8)
            ui.text(f"{int(round(ppv * 100))}%", rx + 354, py + 146, 30, GOOD, a=a_prev, fam="mono", weight=700)
            # NPV
            ui.text("NPV", rx, py + 200, 28, WARN, a=a_prev, weight=700)
            k_npv = sm(t, c8 + 8.5, c8 + 9.8)
            if k_npv > 0.01:
                ui.arrow(rx + 78, py + 182, rx + 78, py + 202, WARN, a=a_prev * k_npv, sw=2.4, head=7)
                ui.text("falls", rx + 92, py + 200, 22, WARN, a=a_prev * k_npv, weight=600)
            ui.bar(rx, py + 214, 336, 26, npv, WARN, a=a_prev, r=8)
            ui.text(f"{int(round(npv * 100))}%", rx + 354, py + 236, 30, WARN, a=a_prev, fam="mono", weight=700)
