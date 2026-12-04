"""s05: Molecular Genetics — RNA Pol I/II/III (alpha-amanitin red X on Pol II),
DNA runway with TATA/CAAT promoter + looping Enhancer/Silencer,
nuclear pre-mRNA (5' 7-mG cap, 3' poly-A tail, animated lariat intron splicing by snRNPs + anti-Smith SLE note),
and original QCard (beta-thalassemia intron-exon splice-site mutation)."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon
from engine.qcard import QCard

CYAN = (0.38, 0.86, 1.00)
PINK = (0.98, 0.50, 0.80)


def _draw_mushroom(layer, cx, cy, sz, color, a):
    if a <= 0.005:
        return
    # Cap dome
    p = skia.Path()
    p.moveTo(cx - sz * 0.48, cy + sz * 0.02)
    p.cubicTo(cx - sz * 0.50, cy - sz * 0.52, cx + sz * 0.50, cy - sz * 0.52, cx + sz * 0.48, cy + sz * 0.02)
    p.close()
    layer.path(p, color, a=a, sw=2.0, fill=color, fa=0.22 * a)
    # Stem
    layer.rrect(cx - sz * 0.14, cy + sz * 0.02, sz * 0.28, sz * 0.42, 4, fill=color, a=0.18 * a, stroke=color, sw=1.8, sa=a)
    # Spots on cap
    layer.circle(cx - sz * 0.16, cy - sz * 0.18, sz * 0.06, fill=WHITE, a=a * 0.85)
    layer.circle(cx + sz * 0.18, cy - sz * 0.14, sz * 0.05, fill=WHITE, a=a * 0.85)


def _draw_trna_clover(layer, cx, cy, sz, color, a, t):
    if a <= 0.005:
        return
    r = sz * 0.17
    wob = math.sin(t * 2.4) * sz * 0.03
    # Stem top
    layer.line(cx, cy - sz * 0.45, cx, cy - sz * 0.15, color, a=a, sw=2.2)
    # 3 loops (left, bottom, right)
    for ox, oy in [(-sz * 0.28, wob), (0, sz * 0.26 - wob), (sz * 0.28, wob)]:
        layer.line(cx, cy - sz * 0.05, cx + ox * 0.6, cy + oy * 0.6, color, a=a, sw=2.0)
        layer.circle(cx + ox, cy + oy, r, stroke=color, sw=2.0, fill=color, a=a * 0.85)
    layer.circle(cx, cy + sz * 0.26 - wob, r * 0.45, fill=WHITE, a=a * 0.7)


def _draw_antibody_y(layer, cx, cy, sz, color, a):
    if a <= 0.005:
        return
    layer.line(cx, cy + sz * 0.45, cx, cy, color, a=a, sw=2.8)
    layer.line(cx, cy, cx - sz * 0.34, cy - sz * 0.38, color, a=a, sw=2.8)
    layer.line(cx, cy, cx + sz * 0.34, cy - sz * 0.38, color, a=a, sw=2.8)


class S(Scene):
    tail = 0.9
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9"))

        # Camera shots: 4 quadrants + wide recap
        self.shots = [
            (0.0,      (90, 120, 800, 400)),   # Top-left: RNA Pol I, II, III
            (c3 - 0.3, (900, 120, 925, 400)),  # Top-right: DNA Runway + Promoter + Looping Enhancer
            (c4 - 0.3, (90, 525, 845, 440)),   # Bottom-left: Nuclear Pre-mRNA + Cap + Poly-A + Lariat Splicing
            (c7 - 0.2, (940, 525, 885, 440)),  # Bottom-right: Original QCard (beta-thalassemia)
            (self.dur - 2.3, None),            # Wide recap
        ]

        # Original practice question QCard (c7..c9)
        self.q = QCard(
            stem=(
                "A 14-month-old boy presents with severe microcytic anemia, hepatosplenomegaly, "
                "and elevated HbF. DNA sequencing of the beta-globin gene reveals a single-base "
                "substitution at an intron-exon splice junction."
            ),
            choices=[
                "5' mRNA capping",
                "Intron splicing",
                "3' polyadenylation",
                "TATA promoter binding",
                "Ribosome assembly",
            ],
            answer=1,
            box=(948, 535, 868, 422),
            vitals=[("Hb", "6.4 g/dL"), ("MCV", "61 fL"), ("HbA", "Absent")],
            marks=[("severe microcytic anemia", "clue"), ("intron-exon splice junction", "pivot")],
            ask="Which molecular process is directly impaired by this mutation?",
            size=24.0,
            accent=self.color,
            label="Practice Question · Genetics",
        )

        # Cue word timings
        self.t_pol1 = self.word("ribosomal")
        self.t_pol2 = self.word("messenger")
        self.t_aman = self.word("alpha-amanitin")
        self.t_pol3 = self.word("transfer")
        self.t_tata = self.word("T")
        self.t_enh = self.word("Enhancers")
        self.t_sil = self.word("silencers")
        self.t_cap = self.word("seven-methylguanosine")
        self.t_polya = self.word("poly-A")
        self.t_lariat = self.word("lariat")
        self.t_smith = self.word("anti-Smith")
        self.t_q_m1 = self.word("beta-thalassemia")
        self.t_q_m2 = self.word("intron-exon")

        # Particle choreography (SW.NS = 3854, SW.ND = 22000; subtle atmospheric swarm, never obscuring text)
        sw.key(self.at(0.0), 1.4,
               stars=SW.cloud(SW.NS, 501, 60),
               dust=SW.cloud(SW.ND, 502),
               scol=(0.36, 0.24, 0.50), ssize=1.5, dcol=(0.05, 0.04, 0.09), dsize=1.0, wob=6)
        sw.key(self.at("c3", 0.0), 1.6,
               stars=SW.ring(1360, 320, 460, SW.NS, thick=95, seed=503),
               scol=(0.38, 0.28, 0.54), ssize=1.5, wob=6)
        sw.key(self.at("c4", 0.0), 1.6,
               stars=SW.ring(510, 745, 440, SW.NS, thick=95, seed=504),
               scol=(0.20, 0.42, 0.48), ssize=1.5, wob=6)
        sw.key(self.at("c6", 0.0), 1.6,
               stars=SW.ring(510, 745, 440, SW.NS, thick=95, seed=505),
               scol=(0.46, 0.36, 0.16), ssize=1.5, wob=6)
        sw.key(self.at("c7", 0.0), 1.4,
               stars=SW.cloud(SW.NS, 506, 60),
               scol=(0.32, 0.22, 0.45), ssize=1.3, wob=5)
        sw.key(self.at(self.dur - 2.3), 1.6,
               stars=SW.cloud(SW.NS, 507, 60),
               scol=(0.38, 0.28, 0.52), ssize=1.6, wob=8)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9"))
        recap = sm(t, self.dur - 2.3, self.dur - 1.1)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.56 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # =====================================================================
        # PANEL 1 (TOP-LEFT): RNA Polymerases I, II, III (c1..c2)
        # =====================================================================
        a1 = dim(0.0, c3)
        if a1 > 0.01:
            px, py, pw, ph = 100, 130, 780, 380
            ui.panel(px, py, pw, ph, tint=self.color, a=a1, r=18)
            icon(ui, "test_tube", px + 44, py + 42, 36, self.color, a=a1, k=app(t, 0.1, 0.6), t=t)
            ui.kicker("RNA POLYMERASES  ·  1 · 2 · 3", px + 78, py + 48, self.color, a=a1, size=20)

            # 0 / 13 badge
            k_b = app(t, 1.8, 0.5)
            flip = sm(t, c9, c9 + 1.2)
            bcol = mix(BAD, GOOD, flip)
            bx, by, bw, bh = px + pw - 178, py + 18, 156, 40
            ui.rrect(bx, by, bw, bh, 10, fill=bcol, a=0.15 * a1 * k_b, stroke=bcol, sw=1.8, sa=0.8 * a1 * k_b)
            ui.text("0 / 13" if flip < 0.5 else "LOCKED", bx + bw / 2, by + 28, 22, bcol,
                    a=a1 * k_b, fam="mono", weight=700, align="c")

            # Three animated polymerase lanes
            lanes = [
                ("Pol I",   "rRNA", "Nucleolus",       CYAN,       self.t_pol1 - 1.0, "nucleolus"),
                ("Pol II",  "mRNA", "Protein-coding",  self.color, self.t_pol2 - 1.0, "amanitin"),
                ("Pol III", "tRNA", "Transfer RNA",    WARN,       self.t_pol3 - 1.0, "trna"),
            ]
            for i, (name, prod, sub, col_l, t_on, kind) in enumerate(lanes):
                kl = app(t, t_on, 0.55)
                if kl <= 0.01:
                    continue
                ry = py + 82 + i * 96
                rh = 82
                ui.rrect(px + 24, ry, pw - 48, rh, 14, fill=col_l, a=0.08 * a1 * kl,
                         stroke=col_l, sw=1.6, sa=0.55 * a1 * kl)

                # Polymerase enzyme badge (pulsing circle)
                ecx, ecy = px + 84, ry + rh / 2
                glow.circle(ecx, ecy, 28, stroke=col_l, sw=3.0, a=a1 * kl * 0.7)
                ui.circle(ecx, ecy, 26, fill=col_l, a=0.22 * a1 * kl, stroke=col_l, sw=2.2)
                ui.text(name, ecx, ecy + 8, 22, WHITE, a=a1 * kl, weight=700, align="c")

                # Animated RNA wave spooling out from polymerase
                wx0, wx1 = px + 126, px + 265
                w_pts = []
                for s_i in range(24):
                    u = s_i / 23.0
                    wx = wx0 + u * (wx1 - wx0)
                    wy = ecy + math.sin(u * 11.0 - t * 4.5 + i * 1.3) * 8.0
                    w_pts.append((wx, wy))
                ui.poly(w_pts, col_l, a=a1 * kl * 0.9, sw=2.8, k=kl)
                ui.arrow(wx1 - 8, ecy, wx1 + 14, ecy, col_l, a=a1 * kl, sw=2.4, k=kl, head=10)

                # Product & location labels
                ui.text(prod, px + 298, ry + 38, 30, col_l, a=a1 * kl, fam="mono", weight=700)
                ui.text(sub, px + 298, ry + 66, 20, INK, a=a1 * kl * 0.9)

                # Right-side custom animated picture for each polymerase!
                ix, iy = px + pw - 92, ecy
                if kind == "nucleolus":
                    ui.circle(ix, iy, 28, stroke=CYAN, sw=2.0, fill=CYAN, a=a1 * kl * 0.14)
                    ui.circle(ix + 5, iy - 3, 12 + 1.5 * math.sin(t * 2.8), fill=CYAN, a=a1 * kl * 0.75)
                elif kind == "trna":
                    _draw_trna_clover(ui, ix, iy, 52, WARN, a1 * kl, t)
                elif kind == "amanitin":
                    # Alpha-amanitin death cap mushroom + slamming RED X!
                    k_am = app(t, self.t_aman - 0.5, 0.45)
                    if k_am > 0.01:
                        _draw_mushroom(ui, ix - 85, iy, 46, BAD, a1 * k_am)
                        ui.text("α-amanitin", ix - 85, iy + 36, 16, BAD, a=a1 * k_am, weight=700, align="c")
                        # Red X slamming onto Pol II
                        kx = sm(t, self.t_aman - 0.2, self.t_aman + 0.35)
                        glow.line(ecx - 22, ecy - 22, ecx + 22, ecy + 22, BAD, a=a1 * kx, sw=5.0, k=kx)
                        glow.line(ecx + 22, ecy - 22, ecx - 22, ecy + 22, BAD, a=a1 * kx, sw=5.0, k=kx)
                        ui.line(ecx - 22, ecy - 22, ecx + 22, ecy + 22, BAD, a=a1 * kx, sw=3.5, k=kx)
                        ui.line(ecx + 22, ecy - 22, ecx - 22, ecy + 22, BAD, a=a1 * kx, sw=3.5, k=kx)
                        ui.chip("BLOCKED", ix + 8, iy, BAD, a=a1 * k_am, size=18, align="c", filled=True)

        # =====================================================================
        # PANEL 2 (TOP-RIGHT): DNA Runway — Promoter + Looping Enhancer/Silencer
        # =====================================================================
        a2 = dim(c3 - 0.2, c4)
        if a2 > 0.01:
            px, py, pw, ph = 910, 130, 905, 380
            ui.panel(px, py, pw, ph, tint=self.color, a=a2, r=18)
            ui.kicker("DNA RUNWAY  ·  PROMOTER, ENHANCER & SILENCER", px + 28, py + 40, self.color, a=a2, size=20)

            # Horizontal double-stranded DNA runway
            dx0, dx1 = px + 44, px + pw - 44
            dy_top, dy_bot = py + 248, py + 278
            k_dna = sm(t, c3 - 0.1, c3 + 1.0)
            ui.line(dx0, dy_top, dx1, dy_top, CYAN, a=a2 * k_dna * 0.85, sw=3.0, k=k_dna)
            ui.line(dx0, dy_bot, dx1, dy_bot, CYAN, a=a2 * k_dna * 0.85, sw=3.0, k=k_dna)
            # Base-pair rungs
            n_rungs = 36
            for r_i in range(n_rungs):
                u = (r_i + 0.5) / n_rungs
                if u > k_dna:
                    break
                rx = dx0 + u * (dx1 - dx0)
                ui.line(rx, dy_top + 2, rx, dy_bot - 2, DIM, a=a2 * 0.45, sw=1.8)
            ui.text("5'", dx0 - 24, dy_top + 6, 19, DIM, a=a2, fam="mono", weight=700)
            ui.text("3'", dx1 + 10, dy_top + 6, 19, DIM, a=a2, fam="mono", weight=700)

            # CAAT box (-75) & TATA box (-25) upstream
            k_prom = app(t, self.t_tata - 1.2, 0.55)
            caat_x, tata_x, tss_x = px + 285, px + 430, px + 575
            if k_prom > 0.01:
                for bx_p, lbl, sub_p in [(caat_x, "CAAT", "−75"), (tata_x, "TATA", "−25")]:
                    glow.rrect(bx_p, dy_top - 6, 98, 42, 8, stroke=WARN, sw=3.0, sa=a2 * k_prom * 0.8)
                    ui.rrect(bx_p, dy_top - 6, 98, 42, 8, fill=WARN, a=0.22 * a2 * k_prom, stroke=WARN, sw=2.0, sa=a2 * k_prom)
                    ui.text(lbl, bx_p + 49, dy_top + 22, 21, WHITE, a=a2 * k_prom, fam="mono", weight=700, align="c")
                    ui.text(sub_p, bx_p + 49, dy_bot + 30, 18, WARN, a=a2 * k_prom, fam="mono", align="c")

                # Transcription Factors dropping onto Promoter
                tf_drop = (1.0 - k_prom) * 28.0
                ui.rrect(caat_x + 12, dy_top - 48 - tf_drop, 74, 32, 16, fill=self.color, a=0.28 * a2 * k_prom,
                         stroke=self.color, sw=1.6, sa=a2 * k_prom)
                ui.text("TF", caat_x + 49, dy_top - 26 - tf_drop, 18, WHITE, a=a2 * k_prom, weight=700, align="c")
                ui.rrect(tata_x + 12, dy_top - 48 - tf_drop, 74, 32, 16, fill=self.color, a=0.28 * a2 * k_prom,
                         stroke=self.color, sw=1.6, sa=a2 * k_prom)
                ui.text("TFIID", tata_x + 49, dy_top - 26 - tf_drop, 17, WHITE, a=a2 * k_prom, weight=700, align="c")

            # Coding Region & RNA Pol II takeoff
            ui.rrect(tss_x, dy_top - 4, 270, 38, 8, fill=GOOD, a=0.14 * a2 * k_dna, stroke=GOOD, sw=1.6, sa=0.6 * a2 * k_dna)
            ui.text("GENE  (+1 →)", tss_x + 135, dy_top + 22, 20, GOOD, a=a2 * k_dna, fam="mono", weight=700, align="c")

            # Pol II capsule gliding slightly forward when boosted, stopping when silenced
            boost = sm(t, self.t_enh + 2.0, self.t_enh + 3.6) * (1.0 - sm(t, self.t_sil, self.t_sil + 0.8))
            pol_x = tss_x + 42 + boost * 105.0
            pol_y = dy_top - 32
            glow.rrect(pol_x - 42, pol_y - 22, 84, 44, 22, stroke=self.color, sw=3.0, sa=a2 * k_prom * 0.8)
            ui.rrect(pol_x - 42, pol_y - 22, 84, 44, 22, fill=self.color, a=0.35 * a2 * k_prom, stroke=WHITE, sw=1.8, sa=a2 * k_prom)
            ui.text("Pol II", pol_x, pol_y + 7, 20, WHITE, a=a2 * k_prom, weight=700, align="c")

            # Animated Looping Enhancer (cubic Bezier loop from far upstream to Pol II!)
            k_enh = sm(t, self.t_enh - 0.2, self.t_enh + 2.4)
            if k_enh > 0.01:
                ex_start = px + 115
                lp = skia.Path()
                lp.moveTo(ex_start, dy_top)
                lp.cubicTo(ex_start - 20, py + 72, pol_x - 120, py + 58, pol_x - 10, pol_y - 22)
                glow.path(lp, GOOD, a=a2 * k_enh * 0.85, sw=4.2, k=k_enh)
                ui.path(lp, GOOD, a=a2 * k_enh, sw=2.6, k=k_enh)
                # Enhancer box at loop apex
                ui.chip("ENHANCER  (+SPEED)", ex_start + 135, py + 94, GOOD, a=a2 * k_enh, size=19, align="c", filled=True)
                if k_enh > 0.85:
                    glow.circle(pol_x - 10, pol_y - 22, 10 + 4 * math.sin(t * 6.0), fill=GOOD, a=a2 * (1.0 - sm(t, self.t_sil, self.t_sil + 0.5)))

            # Silencer switch (BAD / STOP) at self.t_sil
            k_sil = app(t, self.t_sil - 0.2, 0.45)
            if k_sil > 0.01:
                sx_b = px + pw - 210
                sy_b = py + 94
                ui.chip("SILENCER  (OFF)", sx_b, sy_b, BAD, a=a2 * k_sil, size=19, align="c", filled=True)
                ui.arrow(sx_b, sy_b + 24, pol_x + 20, pol_y - 24, BAD, a=a2 * k_sil, sw=2.6, k=k_sil, head=11)

            # Bottom summary strip
            ui.text("Promoter = landing strip   ·   Enhancer loops to boost   ·   Silencer shuts off",
                    px + pw / 2, py + ph - 22, 20, DIM, a=a2 * k_prom, align="c", weight=600)

        # =====================================================================
        # PANEL 3 (BOTTOM-LEFT): Nuclear Pre-mRNA + 5' Cap + 3' Poly-A + Lariat Splicing
        # =====================================================================
        a3 = dim(c4 - 0.2, c7)
        if a3 > 0.01:
            px, py, pw, ph = 100, 535, 825, 422
            ui.panel(px, py, pw, ph, tint=CYAN, a=a3, r=18)
            ui.kicker("NUCLEAR PRE-mRNA EDITS", px + 28, py + 40, CYAN, a=a3, size=20)

            # Dashed nuclear envelope arc indicator at top-right
            ui.chip("INSIDE NUCLEUS", px + pw - 115, py + 34, CYAN, a=a3, size=17, align="c")

            # Pre-mRNA splicing progress: 0 = intact intron, 1 = lariat pinched off & exons stitched!
            sp_k = sm(t, self.t_lariat - 0.6, self.t_lariat + 2.4)
            my = py + 245

            # Exon 1 & Exon 2 positions slide together as sp_k goes 0 -> 1
            ex_w = 178.0
            ex_h = 46.0
            gap_0 = 164.0
            e1_x = px + 148.0 + sp_k * (gap_0 * 0.5)
            e2_x = px + 148.0 + ex_w + gap_0 - sp_k * (gap_0 * 0.5)

            # Draw Intron (transitions from straight segment to curved Lariat Loop lifting upward and staying visible!)
            int_x0 = e1_x + ex_w
            int_x1 = e2_x
            lift = sp_k * 92.0
            mid_x = (int_x0 + int_x1) * 0.5
            p_int = skia.Path()
            if sp_k < 0.25:
                p_int.moveTo(int_x0, my)
                p_int.quadTo(mid_x, my - sp_k * 160.0, int_x1, my)
            else:
                lp_cy = my - 42.0 - lift * 0.58 + 3.0 * math.sin(t * 2.2)
                rad_l = 28.0 + 4.0 * math.sin(sp_k * math.pi)
                p_int.addCircle(mid_x, lp_cy, rad_l)
                p_int.moveTo(mid_x + rad_l, lp_cy)
                p_int.lineTo(mid_x + rad_l + 24.0, lp_cy + 24.0)
            int_a = a3 * (0.95 - 0.28 * sm(t, self.t_lariat + 2.5, self.t_lariat + 3.8))
            glow.path(p_int, PINK, a=int_a * 0.75, sw=3.8)
            ui.path(p_int, PINK, a=int_a, sw=2.6)
            lbl_y = my - 16 if sp_k < 0.25 else my - 78 - lift * 0.58
            ui.text("LARIAT INTRON" if sp_k >= 0.25 else "Intron", mid_x, lbl_y, 18, PINK,
                    a=int_a, weight=700, align="c")

            # Exon 1 & Exon 2 blocks
            ui.rrect(e1_x, my - ex_h / 2, ex_w, ex_h, 10, fill=self.color, a=0.30 * a3, stroke=self.color, sw=2.2, sa=a3)
            ui.text("EXON 1", e1_x + ex_w / 2, my + 8, 22, WHITE, a=a3, fam="mono", weight=700, align="c")

            ui.rrect(e2_x, my - ex_h / 2, ex_w, ex_h, 10, fill=self.color, a=0.30 * a3, stroke=self.color, sw=2.2, sa=a3)
            ui.text("EXON 2", e2_x + ex_w / 2, my + 8, 22, WHITE, a=a3, fam="mono", weight=700, align="c")

            # Stitch glow flash when exons meet
            if sp_k > 0.85:
                st_x = e1_x + ex_w
                glow.line(st_x, my - 28, st_x, my + 28, GOOD, a=a3 * pulse(t, self.t_lariat + 2.2, 1.0), sw=5.0)
                ui.text("Mature mRNA stitched", px + pw / 2, my + 56, 22, GOOD,
                        a=a3 * sm(t, self.t_lariat + 2.0, self.t_lariat + 2.8), weight=700, align="c")

            # 1) 5' 7-mG Cap (c5)
            k_cap = app(t, self.t_cap - 0.3, 0.5)
            if k_cap > 0.01:
                cx_cap = e1_x - 36
                glow.circle(cx_cap, my, 26, stroke=WARN, sw=3.0, a=a3 * k_cap * 0.75)
                ui.circle(cx_cap, my, 24, fill=WARN, a=0.25 * a3 * k_cap, stroke=WARN, sw=2.2)
                ui.text("7-mG", cx_cap, my + 7, 17, WHITE, a=a3 * k_cap, fam="mono", weight=700, align="c")
                ui.text("5' Cap", cx_cap, my + 48, 20, WARN, a=a3 * k_cap, weight=700, align="c")

            # 2) 3' Poly-A Tail (c5 + 3.3s)
            k_pa = app(t, self.t_polya - 0.3, 0.6)
            if k_pa > 0.01:
                pa_x0 = e2_x + ex_w + 16
                for bi in range(6):
                    kb = clamp(k_pa * 7 - bi * 0.8)
                    if kb <= 0:
                        continue
                    bx_b = pa_x0 + bi * 22
                    ui.circle(bx_b, my, 9, fill=GOOD, a=0.25 * a3 * kb, stroke=GOOD, sw=1.8)
                    ui.text("A", bx_b, my + 5, 14, WHITE, a=a3 * kb, fam="mono", weight=700, align="c")
                ui.text("3' Poly-A Tail", pa_x0 + 55, my + 48, 20, GOOD, a=a3 * k_pa, weight=700, align="c")

            # 3) snRNPs spliceosome rings (c6)
            k_sn = app(t, c6 + 0.3, 0.55)
            if k_sn > 0.01:
                sn_y = my - 34 - sp_k * 20
                sn_x1 = e1_x + ex_w - 6
                sn_x2 = e2_x + 6
                for sx_r in (sn_x1, sn_x2):
                    glow.circle(sx_r, sn_y, 16, stroke=WARN, sw=2.8, a=a3 * k_sn * 0.7)
                    ui.circle(sx_r, sn_y, 14, fill=WARN, a=0.28 * a3 * k_sn, stroke=WARN, sw=2.0)
                ui.text("snRNPs", (sn_x1 + sn_x2) * 0.5, my + 86, 22, WARN, a=a3 * k_sn, weight=700, align="c")

            # 4) Anti-Smith (SLE / Lupus) callout strip at bottom of panel
            k_sm = app(t, self.t_smith - 0.6, 0.5)
            if k_sm > 0.01:
                sx, sy, sw_, sh = px + 26, py + ph - 76, pw - 52, 56
                ui.rrect(sx, sy, sw_, sh, 12, fill=BAD, a=0.12 * a3 * k_sm, stroke=BAD, sw=1.6, sa=0.75 * a3 * k_sm)
                _draw_antibody_y(ui, sx + 36, sy + 28, 34, BAD, a3 * k_sm)
                ui.text("Anti-Smith Antibodies", sx + 68, sy + 36, 23, BAD, a=a3 * k_sm, weight=700)
                ui.arrow(sx + 318, sy + 28, sx + 346, sy + 28, BAD, a=a3 * k_sm, sw=2.4, head=8)
                ui.text("target snRNPs in SLE (Lupus)", sx + 358, sy + 36, 22, INK, a=a3 * k_sm, weight=600)

        # =====================================================================
        # PANEL 4 (BOTTOM-RIGHT): Original QCard (c7..c9)
        # =====================================================================
        if t >= c7 - 0.1:
            self.q.draw(
                ui, t, t_in=c7,
                mark_times=[(self.t_q_m1, 0.6), (self.t_q_m2, 0.8)],
                t_answer=c9,
                glow=glow,
            )
