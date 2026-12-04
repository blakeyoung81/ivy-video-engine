"""s06: Immunology — Rule of 8, MHC Class I (Nucleated Cell -> CD8+ Perforin/Granzyme)
vs MHC Class II (APC -> Phagolysosome -> Invariant Chain -> CD4+), Two-Signal Switch
(TCR-MHC + CD28-B7 -> Activation vs Anergy), Th1 (IL-12 -> Macrophage) vs Th2 (IL-4 -> IgE),
and original QCard on MHC Class II Deficiency (Bare Lymphocyte Syndrome)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, back, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon
from engine.qcard import QCard

CYAN = (0.38, 0.86, 1.00)
GOLD = (0.98, 0.68, 0.28)
VIOLET = (0.78, 0.56, 1.00)
PINK = (0.96, 0.48, 0.76)


def _rounded_cell(cx, cy, rx, ry, wob=0.0, phase=0.0, n=48):
    """Smooth organic cell membrane path."""
    p = skia.Path()
    for i in range(n + 1):
        ang = 2 * math.pi * i / n
        r_mod = 1.0 + wob * (0.55 * math.sin(3 * ang + phase) + 0.45 * math.cos(5 * ang - phase * 0.7))
        x = cx + rx * r_mod * math.cos(ang)
        y = cy + ry * r_mod * math.sin(ang)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    return p


def _draw_y_antibody(layer, cx, cy, sz, color, a, ang=0.0, sw=2.4):
    """Small Y-shaped IgE antibody."""
    if a <= 0.003:
        return
    c = layer.c
    c.save()
    c.translate(cx, cy)
    c.rotate(ang)
    # Stem
    layer.line(0, sz * 0.55, 0, -sz * 0.05, color, a=a, sw=sw)
    # Arms
    layer.line(0, -sz * 0.05, -sz * 0.42, -sz * 0.50, color, a=a, sw=sw)
    layer.line(0, -sz * 0.05, sz * 0.42, -sz * 0.50, color, a=a, sw=sw)
    # Light chain ticks
    layer.line(-sz * 0.16, -sz * 0.20, -sz * 0.48, -sz * 0.34, WHITE, a=a * 0.75, sw=sw * 0.7)
    layer.line(sz * 0.16, -sz * 0.20, sz * 0.48, -sz * 0.34, WHITE, a=a * 0.75, sw=sw * 0.7)
    c.restore()


class S(Scene):
    tail = 2.2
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
        c8 = self.c("c8")
        c9 = self.c("c9")

        # Word timings for fine-grained animation sync
        self.t_cd4 = self.word("four", nth=1)
        self.t_prot = self.word("proteasome")
        self.t_tap = self.word("transporter")
        self.t_virus = self.word("virus")
        self.t_perf = self.word("perforin")
        self.t_phago = self.word("phagolysosome")
        self.t_inv = self.word("invariant")
        self.t_sig1 = self.word("Signal", nth=1)
        self.t_sig2 = self.word("Signal", nth=2)
        self.t_anergy = self.word("Without")
        self.t_il12 = self.word("twelve")
        self.t_il4 = self.word("Interleukin", nth=2)
        self.t_q_rec = self.word("recurrent")
        self.t_q_bcell = self.word("normal")
        self.t_q_hladr = self.word("absent")

        # QCard setup (original Step 1 immunology question)
        self.q = QCard(
            stem=(
                "A 4-month-old male infant is brought to the clinic for recurrent viral pneumonia, "
                "chronic diarrhea, and oral candidiasis.\n"
                "Flow cytometry reveals normal B-cell and CD8+ T-cell counts, markedly decreased CD4+ T cells, "
                "and absent expression of HLA-DR on lymphocytes."
            ),
            choices=[
                "Bruton tyrosine kinase (BTK) deficiency",
                "MHC class II deficiency (Bare lymphocyte syndrome)",
                "TAP transporter (MHC class I) deficiency",
                "CD40 ligand (CD154) deficiency",
                "Adenosine deaminase (ADA) deficiency",
            ],
            answer=1,
            box=(110, 150, 1360, 770),
            vitals=[
                ("CD19+ B cells", "Normal"),
                ("CD8+ T cells", "Normal"),
                ("CD4+ T cells", "Markedly ↓"),
                ("HLA-DR (MHC II)", "Absent"),
            ],
            marks=[
                ("recurrent viral pneumonia, chronic diarrhea, and oral candidiasis", "clue"),
                ("normal B-cell", "clue"),
                ("absent expression of HLA-DR", "pivot"),
            ],
            ask="Which of the following is the most likely underlying defect?",
            size=27.0,
            accent=self.color,
            label="Step 1 Vignette  ·  Immunology",
        )

        # Camera shots: follow each visual stage, then wide recap in tail
        self.shots = [
            (c1 - 0.1, (90, 108, 1740, 210)),       # Rule of 8 banner
            (c3 - 0.1, (90, 280, 865, 405)),        # MHC Class I: Nucleated cell -> CD8+
            (c4 - 0.1, (965, 280, 865, 405)),       # MHC Class II: APC -> CD4+
            (c5 - 0.1, (90, 678, 865, 305)),        # Two-Signal Switch
            (c6 - 0.1, (965, 678, 865, 305)),       # Th1 vs Th2
            (c7 - 0.1, (95, 135, 1390, 800)),       # QCard (fits left of Ivy)
            (self.dur - 2.3, None),                 # Clean wide recap
        ]

        # Particle swarm choreography (both SW.NS stars and SW.ND dust keyed within 1s)
        # Keep stars subtle and framed around the perimeter so diagrams & text stay razor-sharp
        sw.key(
            self.at(0.0), 1.4,
            stars=SW.ring(960, 540, 860, SW.NS, thick=130, seed=601),
            dust=SW.cloud(SW.ND, 602),
            scol=(0.30, 0.22, 0.10), ssize=1.6,
            dcol=(0.04, 0.03, 0.06), dsize=1.0, wob=7,
        )
        sw.key(
            self.at("c3", 0.0), 1.6,
            stars=SW.ring(520, 480, 500, SW.NS, thick=90, seed=603),
            scol=(0.14, 0.28, 0.36), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c4", 0.0), 1.6,
            stars=SW.ring(1395, 480, 500, SW.NS, thick=90, seed=604),
            scol=(0.32, 0.22, 0.10), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c5", 0.0), 1.5,
            stars=SW.ring(520, 830, 490, SW.NS, thick=90, seed=605),
            scol=(0.14, 0.32, 0.20), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c6", 0.0), 1.5,
            stars=SW.ring(1395, 830, 490, SW.NS, thick=90, seed=606),
            scol=(0.28, 0.18, 0.34), ssize=1.5, wob=5,
        )
        sw.key(
            self.at("c7", 0.0), 1.4,
            stars=SW.ring(790, 535, 760, SW.NS, thick=110, seed=607),
            scol=(0.24, 0.18, 0.08), ssize=1.4,
            dcol=(0.03, 0.03, 0.05), dsize=0.9, wob=4,
        )
        sw.key(
            self.at("c9", 0.0), 1.4,
            stars=SW.ring(960, 540, 890, SW.NS, thick=120, seed=608),
            scol=(0.18, 0.34, 0.22), ssize=1.6, wob=7,
        )

    def draw(self, t, ui, glow):
        c1 = self.c("c1")
        c2 = self.c("c2")
        c3 = self.c("c3")
        c4 = self.c("c4")
        c5 = self.c("c5")
        c6 = self.c("c6")
        c7 = self.c("c7")
        c9 = self.c("c9")

        # QCard overlay alpha: active during c7..dur-2.5, then fades out for wide recap
        q_out = self.dur - 2.6
        q_vis = self.q.alpha(t, c7, q_out)
        recap = sm(t, self.dur - 2.4, self.dur - 1.3)
        board_fade = 1.0 - 0.84 * q_vis * (1.0 - recap)

        def dim(t_on, t_off):
            active = max(recap, 1.0 - 0.56 * sm(t, t_off, t_off + 0.7))
            return active * app(t, t_on, 0.55) * board_fade

        # =====================================================================
        # PANEL 0: TOP BANNER — RULE OF 8
        # =====================================================================
        a0 = dim(0.0, c3)
        if a0 > 0.01:
            px, py, pw, ph = 100, 118, 1720, 156
            ui.panel(px, py, pw, ph, a=a0, tint=self.color, r=18)

            # Left badge + shield icon
            icon(ui, "shield", px + 56, py + 78, 56, self.color, a=a0, k=sm(t, 0.1, 1.1), t=t)
            ui.kicker("IMMUNOLOGY  ·  22 MISSES", px + 102, py + 56, self.color, a=a0, size=22)
            ui.text("The Rule of 8", px + 102, py + 114, 48, WHITE, a=a0 * app(t, c1, 0.5), weight=700)

            # Divider
            ui.line(px + 490, py + 26, px + 490, py + ph - 26, DIM, a=a0 * 0.4, sw=1.5)

            # Equation 1: CD8 × MHC I = 8
            k_eq1 = app(t, c2, 0.55)
            if k_eq1 > 0.01:
                ex1 = px + 530
                ey = py + 94
                p1 = pulse(t, c2 + 1.2, 1.0)
                ui.rrect(ex1, py + 28, 540, 100, 16, fill=CYAN, a=a0 * k_eq1 * (0.09 + 0.08 * p1),
                         stroke=CYAN, sw=2.0, sa=a0 * k_eq1 * 0.75)
                if p1 > 0.01:
                    glow.rrect(ex1, py + 28, 540, 100, 16, stroke=CYAN, sw=3.5, sa=a0 * p1 * 0.8)
                ui.text("CD8", ex1 + 78, ey, 46, CYAN, a=a0 * k_eq1, fam="mono", weight=700, align="c")
                ui.text("×", ex1 + 160, ey - 2, 40, DIM, a=a0 * k_eq1, weight=600, align="c")
                ui.text("MHC I", ex1 + 272, ey, 46, WHITE, a=a0 * k_eq1, fam="mono", weight=700, align="c")
                ui.text("=", ex1 + 388, ey - 2, 42, DIM, a=a0 * k_eq1, weight=600, align="c")
                ui.text("8", ex1 + 462, ey + 2, 54, CYAN, a=a0 * k_eq1, fam="mono", weight=700, align="c")
                glow.text("8", ex1 + 462, ey + 2, 54, CYAN, a=a0 * k_eq1 * (0.45 + 0.4 * p1), fam="mono", weight=700, align="c")
                ui.text("Cytotoxic T  ·  All nucleated cells", ex1 + 270, py + 118, 20, INK, a=a0 * k_eq1 * 0.85, align="c")

            # Equation 2: CD4 × MHC II = 8
            k_eq2 = app(t, self.t_cd4 - 0.3, 0.55)
            if k_eq2 > 0.01:
                ex2 = px + 1110
                ey = py + 94
                p2 = pulse(t, self.t_cd4 + 1.0, 1.0)
                ui.rrect(ex2, py + 28, 570, 100, 16, fill=GOLD, a=a0 * k_eq2 * (0.09 + 0.08 * p2),
                         stroke=GOLD, sw=2.0, sa=a0 * k_eq2 * 0.75)
                if p2 > 0.01:
                    glow.rrect(ex2, py + 28, 570, 100, 16, stroke=GOLD, sw=3.5, sa=a0 * p2 * 0.8)
                ui.text("CD4", ex2 + 78, ey, 46, GOLD, a=a0 * k_eq2, fam="mono", weight=700, align="c")
                ui.text("×", ex2 + 160, ey - 2, 40, DIM, a=a0 * k_eq2, weight=600, align="c")
                ui.text("MHC II", ex2 + 288, ey, 46, WHITE, a=a0 * k_eq2, fam="mono", weight=700, align="c")
                ui.text("=", ex2 + 414, ey - 2, 42, DIM, a=a0 * k_eq2, weight=600, align="c")
                ui.text("8", ex2 + 490, ey + 2, 54, GOLD, a=a0 * k_eq2, fam="mono", weight=700, align="c")
                glow.text("8", ex2 + 490, ey + 2, 54, GOLD, a=a0 * k_eq2 * (0.45 + 0.4 * p2), fam="mono", weight=700, align="c")
                ui.text("Helper T  ·  Professional APCs", ex2 + 285, py + 118, 20, INK, a=a0 * k_eq2 * 0.85, align="c")

        # =====================================================================
        # PANEL 1 (LEFT): MHC CLASS I — NUCLEATED CELL -> CD8+ CYTOTOXIC T CELL
        # =====================================================================
        a1 = dim(c3 - 0.2, c4)
        if a1 > 0.01:
            px, py, pw, ph = 100, 290, 845, 382
            ui.panel(px, py, pw, ph, a=a1, tint=CYAN, r=18)
            ui.kicker("MHC CLASS I  ·  NUCLEATED CELL", px + 26, py + 38, CYAN, a=a1, size=19)
            ui.chip("Endogenous Pathway", px + pw - 24, py + 30, CYAN, a=a1, size=20, align="r")

            # --- Nucleated Cell (left side) ---
            ncx, ncy = px + 245, py + 216
            k_cell = app(t, c3, 0.6)
            k_kill = sm(t, self.t_perf, self.t_perf + 1.8)
            cell_col = mix(CYAN, BAD, 0.45 * k_kill)
            cell_path = _rounded_cell(ncx, ncy, 195, 134, wob=0.025 + 0.02 * k_kill, phase=t * 1.4)
            ui.path(cell_path, cell_col, a=a1 * k_cell * 0.9, sw=3.2, fill=cell_col, fa=a1 * k_cell * 0.08)
            glow.path(cell_path, cell_col, a=a1 * k_cell * 0.35, sw=4.0)

            # Nucleus inside nucleated cell
            ui.circle(ncx - 95, ncy + 10, 48, fill=(0.24, 0.45, 0.72), a=a1 * k_cell * 0.35, stroke=CYAN, sw=2.0)
            ui.text("Nucleus", ncx - 95, ncy + 16, 19, WHITE, a=a1 * k_cell * 0.9, align="c", weight=600)
            ui.text("Nucleated Cell", ncx - 60, py + 362, 22, CYAN, a=a1 * k_cell, align="c", weight=700)

            # Viral protein squiggle inside cell (appears at virus / proteasome)
            k_prot = app(t, self.t_prot - 0.5, 0.5)
            if k_prot > 0.01:
                vx, vy = ncx - 10, ncy - 68
                v_col = BAD if t >= self.t_virus else WARN
                # Viral protein squiggle
                vpts = [(vx - 30 + i * 10, vy + 7 * math.sin(i * 1.5 + t * 5)) for i in range(7)]
                ui.poly(vpts, v_col, a=a1 * k_prot, sw=3.0)
                ui.text("Viral protein" if t >= self.t_virus else "Self protein", vx, vy - 14, 18, v_col, a=a1 * k_prot, align="c", weight=600)

                # Proteasome barrel
                prx, pry = ncx + 2, ncy - 6
                ui.rrect(prx - 32, pry - 20, 64, 40, 12, fill=(0.18, 0.25, 0.40), a=a1 * k_prot * 0.9, stroke=WARN, sw=2.2)
                for seg in (-12, 0, 12):
                    ui.line(prx + seg, pry - 18, prx + seg, pry + 18, WARN, a=a1 * k_prot * 0.65, sw=1.5)
                ui.arrow(vx, vy + 12, prx, pry - 24, WARN, a=a1 * k_prot * 0.85, sw=2.2, head=9)
                ui.text("Proteasome", prx, pry + 38, 19, WARN, a=a1 * k_prot, align="c", weight=600)

            # TAP transporter on ER -> MHC I loading
            k_tap = app(t, self.t_tap - 0.4, 0.5)
            if k_tap > 0.01:
                tx, ty = ncx + 108, ncy + 8
                # ER membrane arc
                ui.arc(tx, ty, 38, -110, 110, CYAN, a=a1 * k_tap * 0.6, sw=2.5)
                # TAP channel gate
                ui.rrect(tx - 18, ty - 14, 36, 28, 8, fill=CYAN, a=a1 * k_tap * 0.28, stroke=CYAN, sw=2.2)
                ui.text("TAP", tx, ty + 6, 18, WHITE, a=a1 * k_tap, fam="mono", weight=700, align="c")
                ui.arrow(ncx + 38, ncy - 4, tx - 22, ty, CYAN, a=a1 * k_tap * 0.9, sw=2.2, head=9)
                # Animated peptide dots flowing proteasome -> TAP -> MHC I
                for i in range(4):
                    frac = (t * 0.65 + i * 0.25) % 1.0
                    dx = ncx + 38 + frac * (155)
                    dy = ncy - 4 + math.sin(frac * math.pi) * (-18)
                    glow.circle(dx, dy, 4.5, fill=WARN, a=a1 * k_tap * 0.9)
                    ui.circle(dx, dy, 3.0, fill=WHITE, a=a1 * k_tap)

            # --- MHC Class I Clasp on right edge of Nucleated Cell ---
            mx, my = ncx + 195, ncy - 12
            # Stem + peptide groove
            ui.line(mx - 6, my, mx + 36, my, CYAN, a=a1 * k_cell, sw=5.0)
            ui.arc(mx + 46, my, 15, 115, 245, CYAN, a=a1 * k_cell, sw=4.5)
            glow.arc(mx + 46, my, 15, 115, 245, CYAN, a=a1 * k_cell * 0.7, sw=6.0)
            # Peptide dot sitting inside groove
            ui.circle(mx + 44, my, 5.5, fill=BAD if t >= self.t_virus else WARN, a=a1 * k_cell)
            ui.text("MHC I", mx + 34, my - 26, 20, CYAN, a=a1 * k_cell, fam="mono", weight=700, align="c")

            # --- CD8+ Cytotoxic T Cell (right side) ---
            k_cd8 = app(t, self.t_virus, 0.6)
            if k_cd8 > 0.01:
                tcx = px + 695 - (1 - ease(k_cd8)) * 55
                tcy = py + 216
                t_path = _rounded_cell(tcx, tcy, 108, 108, wob=0.018, phase=-t * 1.2)
                ui.path(t_path, GOOD, a=a1 * k_cd8 * 0.9, sw=3.2, fill=GOOD, fa=a1 * k_cd8 * 0.10)
                glow.path(t_path, GOOD, a=a1 * k_cd8 * 0.35, sw=4.0)
                ui.text("CD8+", tcx, tcy - 8, 34, GOOD, a=a1 * k_cd8, fam="mono", weight=700, align="c")
                ui.text("Cytotoxic T", tcx, tcy + 24, 21, WHITE, a=a1 * k_cd8, align="c", weight=600)

                # TCR docking onto MHC I
                ui.line(tcx - 106, my, mx + 56, my, GOOD, a=a1 * k_cd8, sw=4.5)
                ui.text("TCR", (tcx - 106 + mx + 56) / 2, my - 14, 18, GOOD, a=a1 * k_cd8, fam="mono", weight=700, align="c")
                # CD8 co-receptor arm hugging MHC I stem
                ui.poly([(tcx - 98, my + 26), (mx + 58, my + 26), (mx + 22, my + 8)], CYAN, a=a1 * k_cd8 * 0.9, sw=2.8)
                ui.text("CD8", mx + 72, my + 44, 18, CYAN, a=a1 * k_cd8, fam="mono", weight=700, align="c")

                # Perforin pores & Granzyme dots shooting across at t_perf
                if k_kill > 0.01:
                    for i in range(6):
                        frac = (t * 1.2 + i * 0.17) % 1.0
                        gx = (tcx - 95) - frac * 165
                        gy = my + 58 + (i % 3 - 1) * 16 + math.sin(frac * 6 + i) * 5
                        glow.circle(gx, gy, 6.0, fill=BAD, a=a1 * k_kill * 0.9)
                        ui.circle(gx, gy, 3.5, fill=WHITE, a=a1 * k_kill)
                    # Perforin pore ring on target membrane
                    ui.circle(ncx + 188, my + 58, 9, stroke=BAD, sw=2.5, a=a1 * k_kill)
                    ui.text("Perforin + Granzymes", mx + 42, my + 102, 20, BAD, a=a1 * k_kill, weight=700, align="c")
                    ui.text("Triggers Apoptosis", mx + 42, my + 126, 19, WARN, a=a1 * k_kill, weight=600, align="c")

        # =====================================================================
        # PANEL 2 (RIGHT): MHC CLASS II — PROFESSIONAL APC -> CD4+ HELPER T CELL
        # =====================================================================
        a2 = dim(c4 - 0.2, c5)
        if a2 > 0.01:
            px, py, pw, ph = 975, 290, 845, 382
            ui.panel(px, py, pw, ph, a=a2, tint=GOLD, r=18)
            ui.kicker("MHC CLASS II  ·  APCs", px + 26, py + 38, GOLD, a=a2, size=19)

            # 3 APC mini-chips with icons (Macrophage, Dendritic, B cell)
            apcs = [("Macrophage", "shield"), ("Dendritic", "brain"), ("B cell", "blood")]
            for i, (nm, ic) in enumerate(apcs):
                ki = app(t, c4 + 1.4 + i * 0.45, 0.45)
                cx_chip = px + 445 + i * 132
                if ki > 0.01:
                    ui.rrect(cx_chip, py + 16, 124, 34, 17, fill=GOLD, a=a2 * ki * 0.14, stroke=GOLD, sw=1.2, sa=a2 * ki * 0.6)
                    icon(ui, ic, cx_chip + 18, py + 33, 20, GOLD, a=a2 * ki, k=ki, t=t + i * 0.4)
                    ui.text(nm, cx_chip + 34, py + 39, 17, WHITE, a=a2 * ki, weight=600, max_w=84)

            # --- APC Cell (left side) ---
            acx, acy = px + 255, py + 218
            k_apc = app(t, c4, 0.6)
            apc_path = _rounded_cell(acx, acy, 195, 132, wob=0.045, phase=t * 1.1 + 1.0)
            ui.path(apc_path, GOLD, a=a2 * k_apc * 0.9, sw=3.2, fill=GOLD, fa=a2 * k_apc * 0.08)
            glow.path(apc_path, GOLD, a=a2 * k_apc * 0.32, sw=4.0)
            ui.text("Professional APC", acx - 30, py + 362, 22, GOLD, a=a2 * k_apc, align="c", weight=700)

            # Outside microbe being swallowed into Phagolysosome
            k_ph = app(t, self.t_phago - 1.2, 0.6)
            if k_ph > 0.01:
                # Incoming microbe at left edge
                mx0 = acx - 208 + 52 * ease(min(1.0, k_ph))
                my0 = acy - 42
                icon(ui, "bacterium", mx0, my0, 34, BAD, a=a2 * k_ph, k=k_ph, t=t)
                ui.arrow(mx0 + 22, my0 + 4, acx - 76, acy - 12, BAD, a=a2 * k_ph * 0.85, sw=2.2, head=9)

                # Phagolysosome acidic vesicle
                phx, phy = acx - 25, acy - 4
                ui.circle(phx, phy, 48, fill=WARN, a=a2 * k_ph * 0.16, stroke=WARN, sw=2.5)
                glow.circle(phx, phy, 48, stroke=WARN, sw=3.5, a=a2 * k_ph * 0.4)
                # Acidic peptide fragments inside
                for i in range(4):
                    ang = t * 1.5 + i * 1.57
                    ui.circle(phx + 18 * math.cos(ang), phy + 16 * math.sin(ang), 4.0, fill=BAD, a=a2 * k_ph)
                ui.text("Phago-", phx, phy - 4, 17, WHITE, a=a2 * k_ph, align="c", weight=700)
                ui.text("lysosome", phx, phy + 15, 17, WHITE, a=a2 * k_ph, align="c", weight=700)

            # Invariant chain (Ii) stripping off MHC II
            k_inv = app(t, self.t_inv - 0.5, 0.6)
            if k_inv > 0.01:
                ix, iy = acx + 95, acy + 18
                strip = sm(t, self.t_inv, self.t_inv + 1.4)
                # MHC II cradle inside vesicle
                ui.arc(ix, iy, 16, 110, 250, GOLD, a=a2 * k_inv, sw=4.0)
                # Invariant chain detaching upward & fading
                ii_x = ix + strip * 18
                ii_y = iy - strip * 52
                ii_a = a2 * k_inv * (1.0 - 0.72 * strip)
                ui.rrect(ii_x - 22, ii_y - 10, 44, 20, 8, fill=VIOLET, a=ii_a * 0.35, stroke=VIOLET, sw=2.0, sa=ii_a)
                ui.text("Ii", ii_x, ii_y + 6, 16, WHITE, a=ii_a, fam="mono", weight=700, align="c")
                ui.text("Invariant chain", acx + 90, iy - 68, 18, VIOLET, a=a2 * k_inv, align="c", weight=600)
                ui.text("stripped off", acx + 90, iy - 48, 17, INK, a=a2 * k_inv * strip, align="c")
                # Peptide snapping into groove after strip
                if strip > 0.3:
                    ui.circle(ix + 2, iy, 5.0, fill=BAD, a=a2 * strip)
                    ui.arrow(ix + 22, iy - 2, acx + 182, acy - 12, GOLD, a=a2 * strip * 0.9, sw=2.2, head=9)

            # --- MHC Class II Clasp on right edge of APC ---
            mx2, my2 = acx + 195, acy - 12
            ui.line(mx2 - 6, my2 - 6, mx2 + 36, my2 - 6, GOLD, a=a2 * k_apc, sw=4.2)
            ui.line(mx2 - 6, my2 + 6, mx2 + 36, my2 + 6, GOLD, a=a2 * k_apc, sw=4.2)
            ui.arc(mx2 + 46, my2, 16, 115, 245, GOLD, a=a2 * k_apc, sw=4.5)
            glow.arc(mx2 + 46, my2, 16, 115, 245, GOLD, a=a2 * k_apc * 0.7, sw=6.0)
            ui.circle(mx2 + 44, my2, 5.5, fill=BAD, a=a2 * k_apc)
            ui.text("MHC II", mx2 + 36, my2 - 26, 20, GOLD, a=a2 * k_apc, fam="mono", weight=700, align="c")

            # --- CD4+ Helper T Cell (right side) ---
            k_cd4 = app(t, self.t_inv + 1.2, 0.6)
            if k_cd4 > 0.01:
                tcx2 = px + 695 - (1 - ease(k_cd4)) * 55
                tcy2 = py + 218
                t_path2 = _rounded_cell(tcx2, tcy2, 108, 108, wob=0.018, phase=t * 1.3)
                ui.path(t_path2, GOLD, a=a2 * k_cd4 * 0.9, sw=3.2, fill=GOLD, fa=a2 * k_cd4 * 0.10)
                glow.path(t_path2, GOLD, a=a2 * k_cd4 * 0.35, sw=4.0)
                ui.text("CD4+", tcx2, tcy2 - 8, 34, GOLD, a=a2 * k_cd4, fam="mono", weight=700, align="c")
                ui.text("Helper T", tcx2, tcy2 + 24, 21, WHITE, a=a2 * k_cd4, align="c", weight=600)

                # TCR + CD4 docking
                ui.line(tcx2 - 106, my2, mx2 + 56, my2, GOLD, a=a2 * k_cd4, sw=4.5)
                ui.text("TCR", (tcx2 - 106 + mx2 + 56) / 2, my2 - 14, 18, WHITE, a=a2 * k_cd4, fam="mono", weight=700, align="c")
                ui.poly([(tcx2 - 98, my2 + 26), (mx2 + 58, my2 + 26), (mx2 + 22, my2 + 8)], WARN, a=a2 * k_cd4 * 0.9, sw=2.8)
                ui.text("CD4", mx2 + 72, my2 + 44, 18, WARN, a=a2 * k_cd4, fam="mono", weight=700, align="c")

        # =====================================================================
        # PANEL 3 (BOTTOM-LEFT): THE TWO-SIGNAL SWITCH
        # =====================================================================
        a3 = dim(c5 - 0.2, c6)
        if a3 > 0.01:
            px, py, pw, ph = 100, 690, 845, 282
            ui.panel(px, py, pw, ph, a=a3, tint=GOOD, r=18)
            ui.kicker("ACTIVATION  ·  THE TWO-SIGNAL SWITCH", px + 26, py + 36, GOOD, a=a3, size=21)

            k_s1 = app(t, self.t_sig1, 0.55)
            k_s2 = app(t, self.t_sig2, 0.55)
            anergy = sm(t, self.t_anergy, self.t_anergy + 0.6) * (1.0 - sm(t, c6 - 0.3, c6 + 0.3))

            # Left APC membrane arc & Right T-cell membrane arc
            ui.rrect(px + 28, py + 62, 118, 195, 22, fill=GOLD, a=a3 * 0.12, stroke=GOLD, sw=2.4, sa=a3 * 0.85)
            ui.text("APC", px + 87, py + 166, 26, GOLD, a=a3, weight=700, align="c")

            ui.rrect(px + 412, py + 62, 128, 195, 22, fill=CYAN, a=a3 * 0.12, stroke=CYAN, sw=2.4, sa=a3 * 0.85)
            ui.text("T Cell", px + 476, py + 166, 26, CYAN, a=a3, weight=700, align="c")

            # Signal 1: MHC-Peptide <-> TCR (top bridge)
            y_s1 = py + 114
            ui.line(px + 146, y_s1, px + 264, y_s1, GOLD, a=a3 * k_s1, sw=4.5, k=k_s1)
            ui.line(px + 412, y_s1, px + 294, y_s1, CYAN, a=a3 * k_s1, sw=4.5, k=k_s1)
            ui.circle(px + 279, y_s1, 13, fill=WARN, a=a3 * k_s1 * 0.9)
            glow.circle(px + 279, y_s1, 13, fill=WARN, a=a3 * k_s1 * 0.6)
            ui.text("SIGNAL 1:  MHC-Peptide + TCR", px + 279, y_s1 - 24, 19, WHITE, a=a3 * k_s1, weight=700, align="c")

            # Signal 2: B7 (CD80/86) <-> CD28 (bottom bridge, breaks during anergy!)
            y_s2 = py + 206
            s2_col = mix(GOOD, BAD, anergy)
            gap = anergy * 32.0
            ui.line(px + 146, y_s2, px + 266 - gap, y_s2, s2_col, a=a3 * k_s2, sw=4.5, k=k_s2)
            ui.line(px + 412, y_s2, px + 292 + gap, y_s2, s2_col, a=a3 * k_s2, sw=4.5, k=k_s2)
            if anergy < 0.5:
                ui.circle(px + 279, y_s2, 12, fill=GOOD, a=a3 * k_s2 * (1 - anergy * 2))
                glow.circle(px + 279, y_s2, 12, fill=GOOD, a=a3 * k_s2 * (1 - anergy * 2) * 0.7)
            else:
                # Red X in the broken gap
                xa = a3 * (anergy - 0.5) * 2
                ui.line(px + 267, y_s2 - 12, px + 291, y_s2 + 12, BAD, a=xa, sw=3.5)
                ui.line(px + 291, y_s2 - 12, px + 267, y_s2 + 12, BAD, a=xa, sw=3.5)
                glow.line(px + 267, y_s2 - 12, px + 291, y_s2 + 12, BAD, a=xa * 0.7, sw=4.5)
            ui.text("SIGNAL 2:  B7 + CD28", px + 279, y_s2 - 22, 19, s2_col, a=a3 * k_s2, weight=700, align="c")
            ui.text("(Co-stimulation)", px + 279, y_s2 + 30, 17, DIM, a=a3 * k_s2, align="c")

            # Right-side Output Switch Box: ACTIVATED vs ANERGY
            bx, by, bw, bh = px + 566, py + 62, 254, 195
            # Top outcome: Activated
            act_a = a3 * k_s2 * (1.0 - 0.55 * anergy)
            ui.rrect(bx, by, bw, 88, 14, fill=GOOD, a=act_a * 0.14, stroke=GOOD, sw=2.0, sa=act_a * 0.85)
            ui.text("1 + 2 ON", bx + bw / 2, by + 34, 20, GOOD, a=act_a, fam="mono", weight=700, align="c")
            ui.text("T CELL ACTIVATED", bx + bw / 2, by + 66, 22, WHITE, a=act_a, weight=700, align="c")

            # Bottom outcome: Anergy
            an_a = a3 * max(0.32 * k_s2, anergy)
            ui.rrect(bx, by + 106, bw, 88, 14, fill=BAD, a=an_a * (0.14 + 0.12 * anergy),
                     stroke=BAD, sw=2.0 + anergy, sa=an_a * 0.9)
            if anergy > 0.2:
                glow.rrect(bx, by + 106, bw, 88, 14, stroke=BAD, sw=3.0, sa=a3 * anergy * 0.7)
            ui.text("NO SIGNAL 2", bx + bw / 2, by + 140, 20, BAD, a=an_a, fam="mono", weight=700, align="c")
            ui.text("ANERGY · SHUT DOWN", bx + bw / 2, by + 172, 21, WHITE, a=an_a, weight=700, align="c")

        # =====================================================================
        # PANEL 4 (BOTTOM-RIGHT): Th1 (IL-12 -> MACROPHAGE) vs Th2 (IL-4 -> IgE)
        # =====================================================================
        a4 = dim(c6 - 0.2, c7)
        if a4 > 0.01:
            px, py, pw, ph = 975, 690, 845, 282
            ui.panel(px, py, pw, ph, a=a4, tint=VIOLET, r=18)
            ui.kicker("CD4+ DIFFERENTIATION  ·  Th1 vs Th2", px + 26, py + 36, VIOLET, a=a4, size=21)

            # Left: Naive/Activated CD4+ Th0 cell
            cx0, cy0 = px + 92, py + 162
            k_th0 = app(t, c6, 0.5)
            ui.circle(cx0, cy0, 50, fill=GOLD, a=a4 * k_th0 * 0.16, stroke=GOLD, sw=2.8)
            ui.text("CD4+", cx0, cy0 - 2, 24, GOLD, a=a4 * k_th0, fam="mono", weight=700, align="c")
            ui.text("Th0", cx0, cy0 + 22, 20, WHITE, a=a4 * k_th0, align="c", weight=600)

            # --- TOP BRANCH: IL-12 -> Th1 -> Macrophage (intracellular bugs) ---
            k_th1 = app(t, self.t_il12 - 0.4, 0.55)
            if k_th1 > 0.01:
                y1 = py + 108
                ui.arrow(cx0 + 48, cy0 - 20, px + 278, y1, CYAN, a=a4 * k_th1, sw=3.0, k=k_th1, head=11)
                ui.chip("IL-12", px + 206, y1 - 22, CYAN, a=a4 * k_th1, size=19, align="c", filled=True)

                # Th1 circle
                ui.circle(px + 324, y1, 38, fill=CYAN, a=a4 * k_th1 * 0.18, stroke=CYAN, sw=2.6)
                glow.circle(px + 324, y1, 38, stroke=CYAN, sw=3.2, a=a4 * k_th1 * 0.45)
                ui.text("Th1", px + 324, y1 + 8, 25, WHITE, a=a4 * k_th1, weight=700, align="c")

                # IFN-gamma arrow to Macrophage
                ui.arrow(px + 368, y1, px + 492, y1, CYAN, a=a4 * k_th1, sw=3.0, k=k_th1, head=11)
                ui.text("IFN-γ", px + 430, y1 - 12, 19, CYAN, a=a4 * k_th1, fam="mono", weight=700, align="c")

                # Macrophage card + icon
                ui.rrect(px + 502, y1 - 38, 316, 76, 14, fill=CYAN, a=a4 * k_th1 * 0.10, stroke=CYAN, sw=1.8, sa=a4 * k_th1 * 0.7)
                icon(ui, "shield", px + 542, y1, 40, CYAN, a=a4 * k_th1, k=k_th1, t=t)
                ui.text("Macrophage", px + 576, y1 - 4, 24, WHITE, a=a4 * k_th1, weight=700)
                ui.text("Kills intracellular bugs", px + 576, y1 + 22, 19, INK, a=a4 * k_th1 * 0.9)

            # --- BOTTOM BRANCH: IL-4 -> Th2 -> B Cell -> IgE ---
            k_th2 = app(t, self.t_il4 - 0.3, 0.55)
            if k_th2 > 0.01:
                y2 = py + 216
                ui.arrow(cx0 + 48, cy0 + 20, px + 278, y2, PINK, a=a4 * k_th2, sw=3.0, k=k_th2, head=11)
                ui.chip("IL-4", px + 206, y2 + 24, PINK, a=a4 * k_th2, size=19, align="c", filled=True)

                # Th2 circle
                ui.circle(px + 324, y2, 38, fill=PINK, a=a4 * k_th2 * 0.18, stroke=PINK, sw=2.6)
                glow.circle(px + 324, y2, 38, stroke=PINK, sw=3.2, a=a4 * k_th2 * 0.45)
                ui.text("Th2", px + 324, y2 + 8, 25, WHITE, a=a4 * k_th2, weight=700, align="c")

                # Arrow to B cell + IgE
                ui.arrow(px + 368, y2, px + 492, y2, PINK, a=a4 * k_th2, sw=3.0, k=k_th2, head=11)
                ui.text("IL-4", px + 430, y2 - 12, 19, PINK, a=a4 * k_th2, fam="mono", weight=700, align="c")

                # B cell card + animated Y-shaped IgE antibodies
                ui.rrect(px + 502, y2 - 38, 316, 76, 14, fill=PINK, a=a4 * k_th2 * 0.10, stroke=PINK, sw=1.8, sa=a4 * k_th2 * 0.7)
                _draw_y_antibody(ui, px + 536, y2 + 2, 30, PINK, a4 * k_th2, ang=-12 + 6 * math.sin(t * 2.5))
                _draw_y_antibody(ui, px + 560, y2 - 4, 24, WARN, a4 * k_th2 * 0.9, ang=16 + 5 * math.cos(t * 2.2))
                ui.text("B Cell : IgE Switch", px + 586, y2 - 4, 24, WHITE, a=a4 * k_th2, weight=700)
                ui.text("Class switching · Parasites", px + 586, y2 + 22, 19, INK, a=a4 * k_th2 * 0.9)

        # =====================================================================
        # QCARD OVERLAY (c7..c9 -> MHC Class II Deficiency)
        # =====================================================================
        if q_vis > 0.005:
            self.q.draw(
                ui, t, c7,
                mark_times=[
                    (self.t_q_rec, 1.4),
                    (self.t_q_bcell, 0.7),
                    (self.t_q_hladr, 1.0),
                ],
                t_answer=c9,
                t_out=q_out,
                glow=glow,
            )
            # Small mechanism pill at bottom of QCard when answer reveals
            k_ans = app(t, c9 + 0.5, 0.5) * q_vis
            if k_ans > 0.01:
                rx, ry, rw, rh = self.q.rect
                by = ry + rh + 22
                ui.rrect(rx, by, rw, 54, 14, fill=GOOD, a=k_ans * 0.14, stroke=GOOD, sw=1.8, sa=k_ans * 0.8)
                ui.text("RULE OF 8:  Absent HLA-DR (MHC II)  =  No CD4+ T-cell help  ·  Recurrent viral & fungal infections",
                        rx + rw / 2, by + 35, 24, WHITE, a=k_ans, weight=700, align="c", max_w=rw - 36)
