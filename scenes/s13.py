"""s13: Pulmonary — Cystic Fibrosis (CFTR ΔF508 trapped in ER, thick airway/pancreas mucus + ADEK,
Sweat Gland reverse Cl- ≥ 60 mEq/L) & High-Altitude Illness (Mountain ↓PAO2, Resp Alkalosis,
Hypoxic Pulmonary Vasoconstriction -> HAPE/HACE, Acetazolamide -> CA block -> HCO3- excretion -> brainstem drive)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine import icons as IC
from engine.icons import icon

CYAN = (0.42, 0.86, 0.98)
AMBER = (0.98, 0.72, 0.28)
PURPLE = (0.76, 0.58, 1.00)


class S(Scene):
    tail = 1.0
    trail = 0.52
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        IC.warm()
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        self.shots = [
            (c1 - 0.2, (95, 118, 850, 430)),
            (c3 - 0.2, (95, 553, 850, 430)),
            (c4 - 0.2, (950, 118, 875, 430)),
            (c6 - 0.2, (950, 553, 875, 430)),
            (self.dur - 2.6, None),
        ]

        # Particle choreography paths
        sweat_up = [(275, 920), (275, 760), (275, 625)]
        mtn_slope = [(1005, 470), (1120, 310), (1195, 225), (1295, 360), (1380, 470)]
        neph_flow = [(1045, 710), (1150, 710), (1215, 775), (1165, 865), (1250, 915)]

        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(960, 520, 290, SW.NS, thick=38, seed=131),
               dust=SW.cloud(SW.ND, 132),
               scol=(0.55, 1.35, 1.65), ssize=3.0, dcol=(0.04, 0.07, 0.11), dsize=1.1, wob=8)
        sw.key(self.at("c1", 0.0), 1.5,
               stars=SW.ring(295, 395, 78, SW.NS, thick=18, seed=133),
               dust=SW.rect_pts(110, 130, 820, 405, SW.ND, seed=134),
               scol=(1.55, 0.55, 0.45), ssize=2.6, dcol=(0.04, 0.07, 0.10), dsize=1.0, wob=5)
        sw.key(self.at("c3", 0.0), 1.5,
               stars=SW.flow(sweat_up, SW.NS, speed=0.25, thick=22, seed=135, closed=False),
               dust=SW.rect_pts(110, 565, 820, 405, SW.ND, seed=136),
               scol=(0.55, 1.40, 1.75), ssize=2.6, dcol=(0.04, 0.07, 0.11), dsize=1.0, wob=5)
        sw.key(self.at("c4", 0.0), 1.5,
               stars=SW.path_pts(mtn_slope, SW.NS, thick=24, seed=137),
               dust=SW.rect_pts(965, 130, 845, 405, SW.ND, seed=138),
               scol=(0.75, 1.35, 1.85), ssize=2.5, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=5)
        sw.key(self.at("c6", 0.0), 1.5,
               stars=SW.flow(neph_flow, SW.NS, speed=0.20, thick=16, seed=139, closed=False),
               dust=SW.rect_pts(965, 565, 845, 405, SW.ND, seed=140),
               scol=(0.55, 1.55, 0.95), ssize=2.6, dcol=(0.04, 0.07, 0.09), dsize=1.0, wob=5)
        sw.key(self.at(self.dur - 2.6), 1.6,
               stars=SW.cloud(SW.NS, 141, 90),
               dust=SW.cloud(SW.ND, 142),
               scol=(0.65, 1.35, 1.65), ssize=2.8, dcol=(0.04, 0.07, 0.11), dsize=1.1, wob=8)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        recap = sm(t, self.dur - 2.6, self.dur - 1.6)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.55 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # ---- Intro Hero Card (0 .. c1) ----
        a_intro = app(t, 0.1, 0.6) * (1.0 - sm(t, c1 - 0.55, c1 - 0.05))
        if a_intro > 0.01:
            ix, iy, iw, ih = 385, 275, 1150, 445
            ui.panel(ix, iy, iw, ih, a=a_intro, tint=CYAN, r=24, strength=0.74)
            icon(ui, "lungs", ix + 135, iy + 145, 112, CYAN, a=a_intro, k=sm(t, 0.2, 1.4), t=t)
            ui.kicker("PULMONARY PHYSIOLOGY  ·  48% LOG", ix + 235, iy + 112, CYAN, a=a_intro, size=24)
            ui.rise("Cystic Fibrosis & High Altitude", ix + 235, iy + 185, app(t, 0.4, 0.6), size=58, color=WHITE, a=a_intro, weight=700, max_w=860)

            k_cf = app(t, 3.4, 0.5)
            ui.panel(ix + 65, iy + 250, 490, 138, a=a_intro * k_cf, tint=AMBER, r=16)
            icon(ui, "bacterium", ix + 125, iy + 318, 50, AMBER, a=a_intro * k_cf, k=sm(t, 3.5, 4.3), t=t)
            ui.text("CFTR ΔF508", ix + 190, iy + 312, 30, AMBER, a=a_intro * k_cf, weight=700)
            ui.text("ER trap · Thick mucus · Sweat Cl-", ix + 190, iy + 348, 20, DIM, a=a_intro * k_cf)

            k_ha = app(t, 4.7, 0.5)
            ui.panel(ix + 590, iy + 250, 495, 138, a=a_intro * k_ha, tint=CYAN, r=16)
            icon(ui, "lungs", ix + 650, iy + 318, 50, CYAN, a=a_intro * k_ha, k=sm(t, 4.8, 5.6), t=t)
            ui.text("High Altitude (3/10)", ix + 710, iy + 312, 28, CYAN, a=a_intro * k_ha, weight=700)
            ui.text("HPV · HAPE/HACE · Acetazolamide", ix + 710, iy + 348, 20, DIM, a=a_intro * k_ha)

        # ---- Panel 1: CFTR ΔF508 Cell Membrane & Mucus (Top-Left) ----
        a1 = dim(c1 - 0.1, c3)
        if a1 > 0.01:
            px, py, pw, ph = 110, 130, 820, 405
            ui.panel(px, py, pw, ph, a=a1, tint=AMBER, r=20)
            icon(ui, "lungs", px + 46, py + 42, 34, AMBER, a=a1, k=sm(t, c1, c1 + 0.8), t=t)
            ui.kicker("1. CYSTIC FIBROSIS  ·  CFTR ΔF508", px + 76, py + 48, AMBER, a=a1, size=22)

            k_er = sm(t, self.word("trapped") - 0.5, self.word("trapped") + 0.8)
            k_muc = sm(t, c2 + 1.0, c2 + 4.5)

            # Left half: Epithelial Cell Cross-Section
            cx0, cy0, cw0, ch0 = px + 26, py + 76, 368, 306
            # Thickening sticky mucus layer on top (apical lumen)
            muc_h = 26 + 38 * ease(k_muc)
            ui.rrect(cx0, cy0 + (64 - muc_h), cw0, muc_h, 12, fill=AMBER, a=a1 * (0.20 + 0.42 * k_muc),
                     stroke=AMBER, sw=1.8, sa=a1 * 0.8)
            ui.text("THICK MUCUS (GLUE)" if k_muc > 0.4 else "AIRWAY LUMEN",
                    cx0 + cw0 / 2, cy0 + 42, 20, WHITE if k_muc > 0.4 else DIM, a=a1, weight=700, align="c")

            # Apical Lipid Bilayer Membrane
            my = cy0 + 82
            ui.line(cx0 + 6, my, cx0 + 138, my, CYAN, a=a1 * 0.9, sw=6.0)
            ui.line(cx0 + 230, my, cx0 + cw0 - 6, my, CYAN, a=a1 * 0.9, sw=6.0)
            # Empty/Missing CFTR channel slot
            ui.rrect(cx0 + 144, my - 16, 80, 32, 8, fill=(0.14, 0.04, 0.05), a=a1 * 0.9, stroke=BAD, sw=2.0)
            ui.text("NO CFTR", cx0 + 184, my + 7, 17, BAD, a=a1, weight=700, align="c")

            # Intracellular box
            ui.rrect(cx0, my + 16, cw0, ch0 - 98, 14, fill=(0.04, 0.06, 0.11), a=a1 * 0.85, stroke=DIM, sw=1.4, sa=a1 * 0.4)
            # Blocked Cl- / Na+ / H2O staying inside
            if k_muc > 0.05:
                ui.text("Cl- trapped", cx0 + 78, my + 56, 19, CYAN, a=a1 * k_muc, weight=700, align="c")
                ui.text("Na+ & H2O inside", cx0 + 280, my + 56, 18, (0.45, 0.72, 1.0), a=a1 * k_muc, weight=700, align="c", max_w=160)
                # Red blocked arrow trying to reach apical slot
                ui.line(cx0 + 184, my + 90, cx0 + 184, my + 24, BAD, a=a1 * k_er * 0.85, sw=2.5)
                ui.text("X", cx0 + 184, my + 58, 26, BAD, a=a1 * k_er, weight=700, align="c")

            # Endoplasmic Reticulum (ER) wavy compartment at bottom of cell
            er_x, er_y = cx0 + 184, my + 148
            ui.rrect(cx0 + 36, er_y - 44, cw0 - 72, 86, 22, fill=(0.14, 0.06, 0.16), a=a1 * 0.9, stroke=PURPLE, sw=2.2)
            ui.text("ER", cx0 + 62, er_y - 20, 18, PURPLE, a=a1, weight=700)
            # Misfolded ΔF508 CFTR vibrating/trapped in ER
            jx = 3.0 * math.sin(t * 9.0) * k_er
            glow.circle(er_x + jx, er_y + 4, 24, stroke=BAD, sw=4.0, a=a1 * (0.4 + 0.5 * k_er))
            ui.circle(er_x + jx, er_y + 4, 20, fill=(0.24, 0.05, 0.06), a=a1, stroke=BAD, sw=2.5)
            ui.text("ΔF508", er_x + jx, er_y + 11, 16, WHITE, a=a1, fam="mono", weight=700, align="c")
            ui.text("Misfolded -> Trapped in ER", er_x, er_y + 34, 17, WARN, a=a1 * k_er, weight=600, align="c")

            # Right half: 4 Clinical Sequelae rows
            seq = [
                ("Pseudomonas & S. aureus", "Recurrent lung infections",     "bacterium", BAD,    self.word("Pseudomonas")),
                ("Nasal Polyps",            "Chronic sinusitis & polyps",    "head",      WARN,   self.word("nasal")),
                ("Pancreatic Insufficiency","Fat malabsorption / steatorrhea","gut_liver", AMBER,  self.word("pancreatic")),
                ("ADEK Deficiency",         "Fat-soluble vitamins A, D, E, K","pill",     PURPLE, self.word("fat-soluble")),
            ]
            rx = px + 414
            for i, (tit, sub, ic_n, col, ts) in enumerate(seq):
                ks = app(t, ts - 0.15, 0.45)
                if ks <= 0:
                    continue
                ry = py + 82 + i * 76
                ui.rrect(rx, ry, 380, 64, 12, fill=(0.05, 0.06, 0.11), a=a1 * ks * 0.9, stroke=col, sw=1.5, sa=a1 * ks * 0.8)
                icon(ui, ic_n, rx + 32, ry + 32, 32, col, a=a1 * ks, k=sm(t, ts - 0.1, ts + 0.5), t=t + i * 0.3)
                ui.text(tit, rx + 62, ry + 28, 22, col, a=a1 * ks, weight=700, max_w=308)
                ui.text(sub, rx + 62, ry + 52, 18, INK, a=a1 * ks, max_w=308)

        # ---- Panel 2: Sweat Gland Reverse Direction (Bottom-Left) ----
        a2 = dim(c3 - 0.1, c4)
        if a2 > 0.01:
            px, py, pw, ph = 110, 565, 820, 405
            ui.panel(px, py, pw, ph, a=a2, tint=CYAN, r=20)
            icon(ui, "test_tube", px + 46, py + 42, 34, CYAN, a=a2, k=sm(t, c3, c3 + 0.8), t=t)
            ui.kicker("2. SWEAT GLAND  ·  REVERSE DIRECTION", px + 76, py + 48, CYAN, a=a2, size=22)

            k_rev = sm(t, c3 + 1.0, c3 + 3.5)
            k_cl = sm(t, self.word("sixty") - 1.2, self.word("sixty") + 0.8)

            # Left: Sweat Duct Vertical Channel Diagram
            dx, dy = px + 165, py + 95
            # Skin surface line
            ui.line(dx - 110, dy + 16, dx + 110, dy + 16, WARN, a=a2 * 0.8, sw=3.0)
            ui.text("SKIN SURFACE", dx, dy + 6, 17, WARN, a=a2, weight=700, align="c")
            # Duct walls
            ui.rrect(dx - 52, dy + 16, 104, 240, 18, fill=(0.04, 0.09, 0.16), a=a2 * 0.9, stroke=CYAN, sw=3.0)
            # Upward sweat flow arrow
            glow.arrow(dx, dy + 235, dx, dy + 36, CYAN, a=a2 * 0.85, sw=4.0, k=sm(t, c3 + 0.2, c3 + 1.2), head=13)
            # Blocked reabsorption arrows on duct walls (Cl- cannot be reabsorbed!)
            for sgn in (-1, 1):
                wx = dx + sgn * 52
                ui.arrow(dx + sgn * 14, dy + 145, wx + sgn * 30, dy + 145, BAD, a=a2 * k_rev, sw=2.5, head=8)
                ui.text("X", wx + sgn * 4, dy + 153, 24, BAD, a=a2 * k_rev, weight=700, align="c")
            # Animated Cl- ions escaping up to the skin
            for j in range(5):
                ph_i = (t * 0.55 + j * 0.2) % 1.0
                iy = dy + 235 - ph_i * 200
                ix = dx + (j % 3 - 1) * 18
                ui.circle(ix, iy, 6.5, fill=CYAN, a=a2 * math.sin(math.pi * ph_i))
            ui.text("Cl- cannot reabsorb", dx, dy + 282, 20, BAD, a=a2 * k_rev, weight=700, align="c")

            # Right: Diagnostic Sweat Chloride Gauge & Contrast Card
            gx, gy, gw = px + 345, py + 110, 445
            ui.rrect(gx, gy, gw, 162, 16, fill=(0.04, 0.06, 0.11), a=a2 * 0.9, stroke=WARN, sw=1.8)
            cl_val = int(round(20 + 58 * ease(k_cl)))
            ui.text("SWEAT CHLORIDE", gx + 22, gy + 36, 19, DIM, a=a2, weight=600)
            ui.text(f"{cl_val} mEq/L", gx + gw - 22, gy + 46, 36, BAD if cl_val >= 60 else CYAN, a=a2, fam="mono", weight=700, align="r")
            # Bar with 60 mEq/L cutoff marker
            ui.bar(gx + 22, gy + 74, gw - 44, 30, (cl_val / 100.0), BAD if cl_val >= 60 else CYAN, a=a2, r=8)
            x60 = gx + 22 + (gw - 44) * 0.60
            glow.line(x60, gy + 66, x60, gy + 112, WARN, a=a2, sw=3.0)
            ui.text("Cutoff ≥ 60 mEq/L", x60, gy + 140, 20, WARN, a=a2, weight=700, align="c")

            # Bottom contrast strip
            ui.rrect(gx, gy + 182, gw, 86, 14, fill=(0.05, 0.07, 0.12), a=a2 * 0.9, stroke=CYAN, sw=1.4)
            ui.text("Airway / GI:   Cl- fails to EXIT -> Thick mucus", gx + 18, gy + 216, 18, AMBER, a=a2, weight=600, max_w=gw - 36)
            ui.text("Sweat Gland:   Cl- fails to REABSORB -> Salty sweat", gx + 18, gy + 248, 18, CYAN, a=a2, weight=700, max_w=gw - 36)

        # ---- Panel 3: High-Altitude Mountain & HPV (Top-Right) ----
        a3 = dim(c4 - 0.1, c6)
        if a3 > 0.01:
            px, py, pw, ph = 965, 130, 845, 405
            ui.panel(px, py, pw, ph, a=a3, tint=CYAN, r=20)
            icon(ui, "lungs", px + 46, py + 42, 34, CYAN, a=a3, k=sm(t, c4, c4 + 0.8), t=t)
            ui.kicker("3. HIGH-ALTITUDE ILLNESS  ·  3/10 LOG", px + 76, py + 48, CYAN, a=a3, size=22)

            k_alt = sm(t, self.word("alveolar") - 0.4, self.word("alveolar") + 1.0)
            k_alk = app(t, self.word("hyperventilation") - 0.2, 0.5)
            k_hpv = sm(t, c5 + 0.8, c5 + 3.2)

            # Left: Animated Mountain Peak Silhouette
            mx0, my0 = px + 36, py + 350
            mtn = [(mx0, my0), (mx0 + 135, my0 - 215), (mx0 + 215, my0 - 115), (mx0 + 285, my0 - 175), (mx0 + 365, my0)]
            ui.poly(mtn, CYAN, a=a3 * 0.9, sw=3.0, closed=True, fill=(0.06, 0.12, 0.20), fa=a3 * 0.75)
            # Snow cap highlight
            snow = [(mx0 + 135, my0 - 215), (mx0 + 96, my0 - 152), (mx0 + 124, my0 - 162), (mx0 + 150, my0 - 148), (mx0 + 168, my0 - 162)]
            ui.poly(snow, WHITE, a=a3 * 0.85, sw=1.5, closed=True, fill=WHITE, fa=a3 * 0.35)
            # Altitude & LOW PAO2 readout at summit
            pao2 = int(round(104 - 46 * ease(k_alt)))
            ui.chip(f"LOW PAO2 = {pao2} mmHg", mx0 + 145, my0 - 242, WARN, a=a3 * max(0.3, k_alt), size=20, align="c", filled=True)
            ui.text("High Altitude -> Thin Air", mx0 + 182, my0 + 28, 20, DIM, a=a3, align="c")

            # Right Top: Hyperventilation -> Respiratory Alkalosis
            rx, ry = px + 425, py + 84
            ui.rrect(rx, ry, 392, 126, 14, fill=(0.04, 0.07, 0.12), a=a3 * k_alk * 0.9, stroke=CYAN, sw=1.8)
            icon(ui, "lungs", rx + 42, ry + 62, 46, CYAN, a=a3 * k_alk, k=k_alk, t=t * 2.1)
            ui.text("Hyperventilation", rx + 82, ry + 42, 24, WHITE, a=a3 * k_alk, weight=700, max_w=296)
            ui.text("LOW PaCO2 -> Resp. Alkalosis", rx + 82, ry + 74, 20, CYAN, a=a3 * k_alk, weight=600, max_w=296)
            ui.text("Immediate hypoxic chemoreceptor reflex", rx + 82, ry + 104, 17, DIM, a=a3 * k_alk, max_w=296)

            # Right Bottom: Hypoxic Pulmonary Vasoconstriction (HPV) -> HAPE / HACE
            ry2 = py + 226
            ui.rrect(rx, ry2, 392, 154, 14, fill=(0.06, 0.04, 0.08), a=a3 * app(t, c5 - 0.1, 0.5) * 0.9,
                     stroke=BAD, sw=2.0)
            # Animated clamping pulmonary arteriole cross-section!
            acx, acy = rx + 58, ry2 + 78
            r_clamp = 36 - 16 * ease(k_hpv)
            glow.circle(acx, acy, 40, stroke=BAD, sw=4.0, a=a3 * k_hpv * 0.6)
            ui.circle(acx, acy, 38, fill=(0.24, 0.06, 0.08), a=a3 * app(t, c5, 0.5), stroke=BAD, sw=3.0)
            ui.circle(acx, acy, r_clamp, fill=(0.04, 0.04, 0.07), a=a3 * app(t, c5, 0.5))
            ui.text("Hypoxic Vasoconstriction", rx + 114, ry2 + 38, 22, BAD, a=a3 * app(t, c5, 0.5), weight=700, max_w=266)
            ui.text("Clamps arterioles -> HIGH PA Pressure", rx + 114, ry2 + 68, 18, INK, a=a3 * app(t, c5, 0.5), max_w=266)
            ui.chip("HAPE", rx + 166, ry2 + 114, BAD, a=a3 * k_hpv, size=19, align="c", filled=True)
            ui.chip("HACE", rx + 278, ry2 + 114, WARN, a=a3 * k_hpv, size=19, align="c", filled=True)

        # ---- Panel 4: Acetazolamide — Carbonic Anhydrase & Brainstem Drive (Bottom-Right) ----
        a4 = dim(c6 - 0.1, self.dur - 1.0)
        if a4 > 0.01:
            px, py, pw, ph = 965, 565, 845, 405
            ui.panel(px, py, pw, ph, a=a4, tint=GOOD, r=20)
            icon(ui, "pill", px + 46, py + 42, 34, GOOD, a=a4, k=sm(t, c6, c6 + 0.8), t=t)
            ui.kicker("4. ACETAZOLAMIDE  ·  PROPHYLAXIS & FIX", px + 76, py + 48, GOOD, a=a4, size=22)

            k_ca = sm(t, self.word("carbonic") - 0.2, self.word("carbonic") + 0.8)
            k_hco = sm(t, self.word("bicarbonate") - 0.2, self.word("bicarbonate") + 0.9)
            k_ac = sm(t, self.word("acidosis") - 0.3, self.word("acidosis") + 0.7)
            k_br = sm(t, self.word("brainstem") - 0.2, self.word("brainstem") + 0.8)

            # Left: Proximal Tubule Nephron + CA Block
            nx, ny = px + 34, py + 84
            ui.rrect(nx, ny, 360, 294, 16, fill=(0.04, 0.07, 0.11), a=a4 * 0.9, stroke=GOOD, sw=1.6)
            icon(ui, "kidney", nx + 54, ny + 54, 52, CYAN, a=a4, k=sm(t, c6, c6 + 0.8), t=t)
            ui.text("Proximal Tubule", nx + 98, ny + 48, 24, WHITE, a=a4, weight=700)
            ui.text("Carbonic Anhydrase (CA)", nx + 98, ny + 76, 19, DIM, a=a4)

            # Tubule pipe with Acetazolamide blocking CA
            ui.rrect(nx + 28, ny + 114, 304, 62, 24, fill=(0.06, 0.12, 0.18), a=a4 * 0.9, stroke=CYAN, sw=2.2)
            ui.text("CA", nx + 180, ny + 154, 28, WARN, a=a4, weight=700, align="c")
            # Red/Green block badge over CA
            if k_ca > 0.01:
                glow.circle(nx + 180, ny + 145, 30, stroke=GOOD, sw=4.0, a=a4 * k_ca * 0.8)
                ui.line(nx + 156, ny + 122, nx + 204, ny + 168, BAD, a=a4 * k_ca, sw=4.0)
                ui.chip("Acetazolamide BLOCKS CA", nx + 180, ny + 208, GOOD, a=a4 * k_ca, size=18, align="c", filled=True)

            # HCO3- dumping into urine
            if k_hco > 0.01:
                for j in range(4):
                    ph_u = (t * 0.8 + j * 0.25) % 1.0
                    ux = nx + 75 + j * 70
                    uy = ny + 228 + ph_u * 26
                    ui.text("HCO3-", ux, uy, 16, WARN, a=a4 * k_hco * math.sin(math.pi * ph_u), fam="mono", weight=700, align="c")
                ui.text("UP Urine HCO3- Excretion", nx + 180, ny + 278, 20, WARN, a=a4 * k_hco, weight=700, align="c")

            # Right: Acidosis -> Brainstem Ventilatory Drive Chain
            bx, by = px + 422, py + 84
            # Step 1: Mild Metabolic Acidosis
            ui.rrect(bx, by, 392, 118, 16, fill=(0.05, 0.06, 0.11), a=a4 * max(0.25, k_ac) * 0.9, stroke=WARN, sw=1.8)
            ui.text("Mild Metabolic Acidosis", bx + 196, by + 48, 25, WARN, a=a4 * max(0.25, k_ac), weight=700, align="c")
            ui.text("↓ Serum HCO₃⁻   ·   ↓ Blood pH", bx + 196, by + 84, 21, INK, a=a4 * max(0.25, k_ac), fam="mono", align="c")

            # Connecting Arrow down to Brainstem
            glow.arrow(bx + 196, by + 122, bx + 196, by + 166, GOOD, a=a4 * k_br, sw=4.5, k=k_br, head=13)

            # Step 2: Brainstem Respiratory Drive
            ui.rrect(bx, by + 170, 392, 124, 16, fill=(0.04, 0.11, 0.09), a=a4 * max(0.25, k_br) * 0.92, stroke=GOOD, sw=2.2)
            glow.rrect(bx, by + 170, 392, 124, 16, stroke=GOOD, sw=4.0, a=a4 * k_br * 0.45)
            icon(ui, "brain", bx + 54, by + 232, 54, GOOD, a=a4 * max(0.25, k_br), k=max(0.3, k_br), t=t)
            ui.text("Brainstem Drive UP", bx + 102, by + 222, 26, GOOD, a=a4 * max(0.25, k_br), weight=700)
            ui.text("Breathe harder -> Acclimatize", bx + 102, by + 258, 20, WHITE, a=a4 * max(0.25, k_br), weight=600)
