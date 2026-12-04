"""s12: Cardiovascular II — Infective Endocarditis (Valve/Bug matrix + Janeway/Osler/Roth),
Atrial Septal Defect (4-chamber L->R shunt, Wide Fixed Split S2 phonocardiogram,
Paradoxical Embolus & Eisenmenger reversal), and original QCard."""
import math
import numpy as np
import skia
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine import icons as IC
from engine.icons import icon
from engine.qcard import QCard

CYAN = (0.38, 0.88, 1.00)
BLUE_R = (0.34, 0.64, 1.00)
PURPLE = (0.76, 0.56, 1.00)


class S(Scene):
    tail = 1.2
    trail = 0.52
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        IC.warm()
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        self.shots = [
            (c1 - 0.2, (95, 118, 850, 430)),     # Endocarditis bug matrix
            (c3 - 0.2, (95, 553, 850, 430)),     # Peripheral clues (Janeway/Osler/Roth)
            (c4 - 0.2, (950, 118, 875, 515)),    # ASD 4-chamber heart
            (c5 - 0.2, (950, 560, 875, 425)),    # Wide fixed split S2 phonocardiogram
            (c6 - 0.2, (950, 118, 875, 515)),    # Paradoxical embolus & Eisenmenger on heart
            (c7 - 0.15, (200, 155, 1300, 780)),  # QCard
        ]

        # Original practice question QCard
        self.q = QCard(
            stem=(
                "A 40-year-old man presents with sudden right-sided weakness and slurred speech "
                "two hours after a 10-hour international flight. He has a swollen, tender left calf.\n"
                "Cardiac auscultation reveals a wide, fixed split S2 at the left upper sternal border."
            ),
            vitals=[("BP", "134/82 mm Hg"), ("HR", "96/min"), ("SpO2", "97%"), ("Head CT", "No bleed")],
            ask="Which mechanism best explains this patient's acute neurologic deficit?",
            choices=[
                "Carotid artery plaque rupture",
                "Paradoxical embolus across an atrial septal defect",
                "Left atrial appendage thrombus",
                "Septic embolus from infective endocarditis",
                "Acute aortic arch dissection",
            ],
            answer=1,
            box=(225, 180, 1250, 730),
            marks=[
                ("wide, fixed split S2", "pivot"),
                ("sudden right-sided weakness", "clue"),
                ("swollen, tender left calf", "pivot"),
            ],
            accent=self.color,
            label="Step 1 Practice Item",
        )

        # Particle paths
        shunt_lr = [(1520, 320), (1410, 320), (1290, 320), (1290, 455), (1380, 510)]
        embolus_path = [(1265, 545), (1285, 325), (1410, 320), (1535, 325), (1535, 455), (1450, 200)]

        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(960, 520, 290, SW.NS, thick=38, seed=121),
               dust=SW.cloud(SW.ND, 122),
               scol=(1.45, 0.50, 0.52), ssize=3.0, dcol=(0.06, 0.05, 0.10), dsize=1.1, wob=8)
        sw.key(self.at("c1", 0.0), 1.6,
               stars=SW.ring(250, 345, 115, SW.NS, thick=20, seed=123),
               dust=SW.rect_pts(110, 130, 820, 405, SW.ND, seed=124),
               scol=(1.55, 0.52, 0.48), ssize=2.6, dcol=(0.05, 0.05, 0.10), dsize=1.0, wob=5)
        sw.key(self.at("c3", 0.0), 1.5,
               stars=SW.rect_pts(130, 620, 780, 330, SW.NS, seed=125),
               dust=SW.rect_pts(110, 565, 820, 405, SW.ND, seed=126),
               scol=(1.50, 0.95, 0.45), ssize=2.4, dcol=(0.05, 0.05, 0.09), dsize=1.0, wob=5)
        sw.key(self.at("c4", 0.0), 1.5,
               stars=SW.flow(shunt_lr, SW.NS, speed=0.22, thick=14, seed=127, closed=False),
               dust=SW.rect_pts(965, 130, 845, 485, SW.ND, seed=128),
               scol=(0.55, 0.95, 1.65), ssize=2.7, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=4)
        sw.key(self.at("c6", 0.0), 1.5,
               stars=SW.flow(embolus_path, SW.NS, speed=0.18, thick=12, seed=129, closed=False),
               scol=(1.45, 0.55, 1.55), ssize=2.8, wob=4)
        sw.key(self.at("c7", 0.0), 1.4,
               stars=SW.rect_pts(180, 140, 1340, 800, SW.NS, seed=130),
               dust=SW.cloud(SW.ND, 131),
               scol=(0.55, 0.72, 1.15), ssize=2.0, dcol=(0.03, 0.04, 0.07), dsize=0.9, wob=4)
        sw.key(self.at("c9", 0.0), 1.0,
               stars=SW.ring(850, 540, 620, SW.NS, thick=34, seed=132),
               scol=(0.35, 1.05, 0.58), ssize=1.8, wob=5)

    def _draw_phonogram(self, ui, glow, x0, y0, w, label, t, a, k_split, phase_off=0.0):
        """Draw one phonocardiogram strip with S1 and wide fixed split A2-P2."""
        ui.text(label, x0, y0 + 6, 20, CYAN, a=a, weight=700)
        bx = x0 + 135
        bw = w - 145
        ui.line(bx, y0, bx + bw, y0, DIM, a=a * 0.45, sw=1.5)
        # S1 burst at 0.18, A2 at 0.56, P2 at 0.72 (fixed in both insp and exp!)
        bursts = [(0.18, 28, "S1", WHITE), (0.56, 24, "A2", WARN), (0.56 + 0.18 * k_split, 22, "P2", self.color)]
        pts = []
        n = 110
        for i in range(n):
            u = i / (n - 1)
            val = 0.0
            for pos, amp, _, _ in bursts:
                d = (u - pos) / 0.028
                if abs(d) < 3.0:
                    val += amp * math.exp(-d * d) * math.sin((u * 90 + t * 14 + phase_off) * 1.4)
            pts.append((bx + u * bw, y0 + val))
        glow.poly(pts, CYAN, a=a * 0.65, sw=3.2)
        ui.poly(pts, WHITE, a=a * 0.9, sw=1.6)
        for pos, _, txt, col in bursts:
            px_b = bx + pos * bw
            ui.text(txt, px_b, y0 + 44, 19, col, a=a, fam="mono", weight=700, align="c")
        # Fixed split bracket between A2 and P2
        if k_split > 0.25:
            x_a2 = bx + 0.56 * bw
            x_p2 = bx + (0.56 + 0.18 * k_split) * bw
            by_br = y0 - 34
            glow.line(x_a2, by_br, x_p2, by_br, WARN, a=a * k_split, sw=3.0)
            ui.line(x_a2, by_br, x_a2, by_br + 8, WARN, a=a * k_split, sw=2.0)
            ui.line(x_p2, by_br, x_p2, by_br + 8, WARN, a=a * k_split, sw=2.0)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        q_dim = 1.0 - 0.82 * sm(t, c7 - 0.25, c7 + 0.35)

        def dim(t_on, t_off):
            return q_dim * (1.0 - 0.50 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.55)

        # ---- Intro Hero Card (0 .. c1) ----
        a_intro = app(t, 0.1, 0.6) * (1.0 - sm(t, c1 - 0.55, c1 - 0.05))
        if a_intro > 0.01:
            ix, iy, iw, ih = 380, 275, 1160, 445
            ui.panel(ix, iy, iw, ih, a=a_intro, tint=self.color, r=24, strength=0.74)
            icon(ui, "heart_valve", ix + 135, iy + 145, 110, self.color, a=a_intro, k=sm(t, 0.2, 1.4), t=t)
            ui.kicker("CARDIOVASCULAR II", ix + 235, iy + 112, self.color, a=a_intro, size=24)
            ui.rise("Endocarditis & Atrial Septal Defect", ix + 235, iy + 185, app(t, 0.4, 0.6), size=56, color=WHITE, a=a_intro, weight=700, max_w=870)

            k_ie = app(t, 2.2, 0.5)
            ui.panel(ix + 65, iy + 250, 485, 138, a=a_intro * k_ie, tint=BAD, r=16)
            icon(ui, "bacterium", ix + 125, iy + 318, 52, BAD, a=a_intro * k_ie, k=sm(t, 2.3, 3.2), t=t)
            ui.text("33%", ix + 235, iy + 338, 60, BAD, a=a_intro * k_ie, fam="mono", weight=700, align="c")
            ui.text("Endocarditis", ix + 325, iy + 312, 26, WHITE, a=a_intro * k_ie, weight=700)
            ui.text("Bug + Setting + Clues", ix + 325, iy + 346, 20, DIM, a=a_intro * k_ie)

            k_asd = app(t, 5.0, 0.5)
            ui.panel(ix + 590, iy + 250, 505, 138, a=a_intro * k_asd, tint=BLUE_R, r=16)
            icon(ui, "heart_ecg", ix + 650, iy + 318, 52, BLUE_R, a=a_intro * k_asd, k=sm(t, 5.1, 6.0), t=t)
            ui.text("29%", ix + 755, iy + 338, 60, BLUE_R, a=a_intro * k_asd, fam="mono", weight=700, align="c")
            ui.text("Atrial Septal Defect", ix + 840, iy + 312, 25, WHITE, a=a_intro * k_asd, weight=700, max_w=240)
            ui.text("Fixed split S2 + Shunt", ix + 840, iy + 346, 20, DIM, a=a_intro * k_asd)

        # ---- Panel 1: Endocarditis Valve & Bug Matrix (Top-Left) ----
        a1 = dim(c1 - 0.1, c3)
        if a1 > 0.01:
            px, py, pw, ph = 110, 130, 820, 405
            ui.panel(px, py, pw, ph, a=a1, tint=self.color, r=20)
            icon(ui, "heart_valve", px + 46, py + 42, 34, self.color, a=a1, k=sm(t, c1, c1 + 0.8), t=t)
            ui.kicker("1. INFECTIVE ENDOCARDITIS  ·  BUG MATRIX", px + 76, py + 48, self.color, a=a1, size=22)

            # Left animated valve cross-section with vegetations
            vcx, vcy = px + 115, py + 235
            beat = math.sin(t * 4.5)
            ui.circle(vcx, vcy, 76, fill=(0.06, 0.04, 0.08), a=a1 * 0.9, stroke=self.color, sw=3.0)
            # Valve leaflets opening/closing
            gap = 12 + 10 * max(0.0, beat)
            ui.line(vcx - 66, vcy - 18, vcx - gap, vcy + 14, WHITE, a=a1 * 0.9, sw=5.0)
            ui.line(vcx + 66, vcy - 18, vcx + gap, vcy + 14, WHITE, a=a1 * 0.9, sw=5.0)
            # Pulsing bacterial vegetation cluster on leaflet
            kv = app(t, self.word("Staphylococcus"), 0.6)
            if kv > 0:
                for dx, dy, r_v in ((-22, 6, 9), (-12, 13, 7), (-28, 12, 6)):
                    glow.circle(vcx + dx, vcy + dy, r_v + 3, fill=WARN, a=a1 * kv * 0.45)
                    ui.circle(vcx + dx, vcy + dy, r_v, fill=BAD, a=a1 * kv * 0.95)
            ui.text("VALVE", vcx, vcy + 106, 20, WHITE, a=a1, weight=700, align="c")
            ui.text("Vegetations", vcx, vcy + 130, 18, WARN, a=a1 * kv, align="c")

            # 4 Bug rows
            bugs = [
                ("S. aureus",        "Acute · Normal valve · Tricuspid (IVDU)",  "syringe",   BAD,    self.word("Staphylococcus")),
                ("S. viridans",      "Subacute · Damaged valve · Dental work",   "bacterium", WARN,   c2),
                ("S. gallolyticus",  "Colon cancer -> Order Colonoscopy",        "gut_liver", CYAN,   self.word("gallolyticus")),
                ("Enterococcus",     "Follows GI or GU procedures",              "kidney",    PURPLE, self.word("Enterococcus")),
            ]
            rx = px + 220
            for i, (bug, desc, ic_name, col, tb) in enumerate(bugs):
                kb = app(t, tb - 0.15, 0.45)
                if kb <= 0:
                    continue
                ry = py + 82 + i * 76
                ui.rrect(rx, ry, 574, 64, 12, fill=(0.05, 0.06, 0.11), a=a1 * kb * 0.9, stroke=col, sw=1.6, sa=a1 * kb * 0.8)
                icon(ui, ic_name, rx + 34, ry + 32, 34, col, a=a1 * kb, k=sm(t, tb - 0.1, tb + 0.5), t=t + i * 0.35)
                ui.text(bug, rx + 66, ry + 28, 24, col, a=a1 * kb, weight=700, italic=True)
                ui.text(desc, rx + 66, ry + 53, 20, INK, a=a1 * kb, max_w=494)

        # ---- Panel 2: Peripheral Endocarditis Clues (Bottom-Left) ----
        a2 = dim(c3 - 0.1, c4)
        if a2 > 0.01:
            px, py, pw, ph = 110, 565, 820, 405
            ui.panel(px, py, pw, ph, a=a2, tint=WARN, r=20)
            icon(ui, "magnifier", px + 46, py + 42, 34, WARN, a=a2, k=sm(t, c3, c3 + 0.8), t=t)
            ui.kicker("2. PERIPHERAL CLUES  ·  EXAM FINDINGS", px + 76, py + 48, WARN, a=a2, size=22)

            t_jan = self.word("painless")
            t_osl = self.word("painful")
            t_rot = self.word("retinal")

            cw, ch, cy_c = 246, 298, py + 80
            # Card 1: Janeway Lesions (Palm with flat painless red macules)
            k1 = app(t, t_jan - 0.1, 0.5)
            if k1 > 0:
                cx1 = px + 26
                ui.rrect(cx1, cy_c, cw, ch, 14, fill=(0.04, 0.06, 0.11), a=a2 * k1 * 0.9, stroke=CYAN, sw=1.8)
                # Stylized palm
                mx, my = cx1 + cw / 2, cy_c + 102
                ui.rrect(mx - 42, my - 30, 84, 82, 24, fill=(0.14, 0.12, 0.18), a=a2 * k1, stroke=INK, sw=2.0)
                for fx in (-30, -10, 10, 30):
                    ui.line(mx + fx, my - 30, mx + fx, my - 66, INK, a=a2 * k1, sw=8.0)
                # Flat erythematous macules
                for dx, dy in ((-16, 4), (12, 18), (-4, 30), (20, -4)):
                    ui.circle(mx + dx, my + dy, 6.5, fill=BAD, a=a2 * k1 * 0.9)
                ui.text("Janeway Lesions", mx, cy_c + 206, 24, WHITE, a=a2 * k1, weight=700, align="c")
                ui.chip("PAINLESS", mx, cy_c + 242, GOOD, a=a2 * k1, size=18, align="c", filled=True)
                ui.text("Palms & Soles (macules)", mx, cy_c + 280, 18, DIM, a=a2 * k1, align="c")

            # Card 2: Osler Nodes (Finger pad with painful pulsing red nodule)
            k2 = app(t, t_osl - 0.1, 0.5)
            if k2 > 0:
                cx2 = px + 287
                ui.rrect(cx2, cy_c, cw, ch, 14, fill=(0.04, 0.06, 0.11), a=a2 * k2 * 0.9, stroke=BAD, sw=1.8)
                mx, my = cx2 + cw / 2, cy_c + 102
                # Finger tip silhouette
                ui.rrect(mx - 28, my - 58, 56, 112, 28, fill=(0.14, 0.12, 0.18), a=a2 * k2, stroke=INK, sw=2.0)
                # Pulsing painful nodule + pain rays
                pr = 11 + 3 * math.sin(t * 6.5)
                glow.circle(mx, my - 12, pr + 6, fill=BAD, a=a2 * k2 * 0.55)
                ui.circle(mx, my - 12, pr, fill=BAD, a=a2 * k2)
                for ang in (0, 60, 120, 180, 240, 300):
                    rad = math.radians(ang)
                    ui.line(mx + 20 * math.cos(rad), my - 12 + 20 * math.sin(rad),
                            mx + 32 * math.cos(rad), my - 12 + 32 * math.sin(rad), WARN, a=a2 * k2 * 0.8, sw=2.0)
                ui.text("Osler Nodes", mx, cy_c + 206, 24, WHITE, a=a2 * k2, weight=700, align="c")
                ui.chip("PAINFUL", mx, cy_c + 242, BAD, a=a2 * k2, size=18, align="c", filled=True)
                ui.text("Tender Finger Pads", mx, cy_c + 280, 18, DIM, a=a2 * k2, align="c")

            # Card 3: Roth Spots (Retinal fundus with pale-centered hemorrhages)
            k3 = app(t, t_rot - 0.1, 0.5)
            if k3 > 0:
                cx3 = px + 548
                ui.rrect(cx3, cy_c, cw, ch, 14, fill=(0.04, 0.06, 0.11), a=a2 * k3 * 0.9, stroke=WARN, sw=1.8)
                mx, my = cx3 + cw / 2, cy_c + 96
                # Retinal disc
                ui.circle(mx, my, 56, fill=(0.24, 0.08, 0.06), a=a2 * k3, stroke=WARN, sw=2.2)
                # Optic disc
                ui.circle(mx - 22, my + 4, 12, fill=(0.98, 0.85, 0.52), a=a2 * k3 * 0.9)
                # Retinal hemorrhages with pale centers!
                for dx, dy in ((18, -18), (22, 16), (-6, -28)):
                    ui.circle(mx + dx, my + dy, 10, fill=BAD, a=a2 * k3)
                    ui.circle(mx + dx, my + dy, 4.2, fill=WHITE, a=a2 * k3)
                ui.text("Roth Spots", mx, cy_c + 206, 24, WHITE, a=a2 * k3, weight=700, align="c")
                ui.chip("RETINAL", mx, cy_c + 242, WARN, a=a2 * k3, size=18, align="c", filled=True)
                ui.text("Hemorrhages + Pale Center", mx, cy_c + 280, 17, DIM, a=a2 * k3, align="c")

        # ---- Right Side: ASD 4-Chamber Heart & Fixed Split S2 (Top & Bottom Right) ----
        a3 = q_dim * app(t, c4 - 0.15, 0.55)
        if a3 > 0.01:
            # Top-Right: 4-Chamber Heart with ASD
            hx, hy, hw, hh = 965, 130, 845, 480
            ui.panel(hx, hy, hw, hh, a=a3, tint=BLUE_R, r=20)
            icon(ui, "heart_ecg", hx + 46, hy + 42, 34, BLUE_R, a=a3, k=sm(t, c4, c4 + 0.8), t=t)
            ui.kicker("3. ATRIAL SEPTAL DEFECT (ASD)", hx + 76, hy + 48, BLUE_R, a=a3, size=22)

            t_par = self.word("paradoxical")
            t_eis = self.word("Eisenmenger")
            k_shunt = sm(t, c4 + 1.5, c4 + 3.0)
            k_par = sm(t, t_par - 1.5, t_par + 0.5) * (1.0 - sm(t, t_eis - 0.8, t_eis))
            k_eis = sm(t, t_eis - 1.2, t_eis + 0.6)

            # 4-Chamber Heart schematic centered at (hx + 405, hy + 280)
            cx, cy = hx + 390, hy + 285
            rv_swell = 14 * ease(k_shunt)
            # Outer chambers: RA (top-left), RV (bottom-left), LA (top-right), LV (bottom-right)
            ra_col = mix(BLUE_R, PURPLE, k_eis)
            la_col = mix(self.color, PURPLE, k_eis * 0.7)
            # RA
            ui.rrect(cx - 175 - rv_swell * 0.4, cy - 155, 165 + rv_swell * 0.4, 145, 28,
                     fill=(0.06, 0.12, 0.24), a=a3 * 0.9, stroke=ra_col, sw=3.5)
            # RV (dilated from volume overload!)
            ui.rrect(cx - 175 - rv_swell, cy + 2, 165 + rv_swell, 160, 32,
                     fill=(0.06, 0.12, 0.24), a=a3 * 0.9, stroke=ra_col, sw=3.5)
            # LA
            ui.rrect(cx + 10, cy - 155, 165, 145, 28,
                     fill=(0.22, 0.06, 0.08), a=a3 * 0.9, stroke=la_col, sw=3.5)
            # LV
            ui.rrect(cx + 10, cy + 2, 165, 160, 32,
                     fill=(0.22, 0.06, 0.08), a=a3 * 0.9, stroke=la_col, sw=3.5)

            # Erase septum gap (ASD opening) between RA and LA!
            ui.rrect(cx - 16, cy - 108, 32, 54, 4, fill=(0.035, 0.045, 0.085), a=a3)
            glow.line(cx, cy - 155, cx, cy - 108, WHITE, a=a3 * 0.7, sw=3.5)
            glow.line(cx, cy - 54, cx, cy + 162, WHITE, a=a3 * 0.7, sw=3.5)
            ui.text("ASD", cx, cy - 166, 20, WARN, a=a3, weight=700, align="c")

            # Chamber labels
            ui.text("RA", cx - 95, cy - 72, 32, ra_col, a=a3, weight=700, align="c")
            ui.text("RV", cx - 95 - rv_swell * 0.4, cy + 92, 32, ra_col, a=a3, weight=700, align="c")
            ui.text("LA", cx + 95, cy - 72, 32, la_col, a=a3, weight=700, align="c")
            ui.text("LV", cx + 95, cy + 92, 32, la_col, a=a3, weight=700, align="c")

            # Left -> Right shunt arrow (default) OR Right -> Left reversal (Eisenmenger)
            if k_eis < 0.5:
                a_lr = a3 * k_shunt * (1 - k_eis) * (1 - 0.85 * k_par)
                glow.arrow(cx + 52, cy - 82, cx - 52, cy - 82, CYAN, a=a_lr, sw=5.5, k=k_shunt, head=15)
                ui.arrow(cx + 52, cy - 82, cx - 52, cy - 82, WHITE, a=a_lr, sw=2.4, k=k_shunt, head=14)
                ui.chip("L -> R Shunt", cx - 285, cy - 82, CYAN, a=a3 * k_shunt * (1 - k_eis), size=20, align="c")
                ui.text("RV Volume", cx - 285, cy + 56, 21, BLUE_R, a=a3 * k_shunt * (1 - k_eis), weight=700, align="c")
                ui.text("Overload", cx - 285, cy + 84, 21, BLUE_R, a=a3 * k_shunt * (1 - k_eis), weight=700, align="c")
            else:
                glow.arrow(cx - 52, cy - 82, cx + 52, cy - 82, PURPLE, a=a3 * k_eis, sw=6.0, k=k_eis, head=16)
                ui.arrow(cx - 52, cy - 82, cx + 52, cy - 82, WHITE, a=a3 * k_eis, sw=2.4, k=k_eis, head=14)
                ui.chip("R -> L REVERSAL", cx + 295, cy - 82, PURPLE, a=a3 * k_eis, size=19, align="c", filled=True)
                ui.text("Eisenmenger", cx + 295, cy - 28, 23, PURPLE, a=a3 * k_eis, weight=700, align="c")
                ui.text("HIGH PA Pressure", cx + 295, cy + 2, 19, BAD, a=a3 * k_eis, weight=600, align="c")
                ui.text("Cyanosis", cx + 295, cy + 30, 19, CYAN, a=a3 * k_eis, align="c")

            # Paradoxical Embolus animated clot traveling from Leg Vein -> RA -> ASD -> LA -> LV -> Brain!
            if k_par > 0.01:
                pts_clot = [(cx - 120, cy + 185), (cx - 95, cy - 82), (cx + 95, cy - 82), (cx + 95, cy + 80), (cx + 185, cy - 135)]
                glow.poly(pts_clot, WARN, a=a3 * k_par * 0.75, sw=4.0, k=k_par)
                # Moving clot dot along path
                ph_c = (t * 0.55) % 1.0
                idx = min(len(pts_clot) - 2, int(ph_c * (len(pts_clot) - 1)))
                frac = ph_c * (len(pts_clot) - 1) - idx
                ex = pts_clot[idx][0] + (pts_clot[idx + 1][0] - pts_clot[idx][0]) * frac
                ey = pts_clot[idx][1] + (pts_clot[idx + 1][1] - pts_clot[idx][1]) * frac
                glow.circle(ex, ey, 14, fill=BAD, a=a3 * k_par * 0.65)
                ui.circle(ex, ey, 9, fill=WARN, a=a3 * k_par)
                ui.chip("Paradoxical Embolus", cx + 295, cy + 105, WARN, a=a3 * k_par, size=19, align="c", filled=True)
                ui.text("DVT -> ASD -> Stroke", cx + 295, cy + 144, 19, INK, a=a3 * k_par, align="c")

            # Bottom-Right: Wide Fixed Split S2 Phonocardiogram
            a4 = q_dim * app(t, c5 - 0.15, 0.55)
            if a4 > 0.01:
                px2, py2, pw2, ph2 = 965, 628, 845, 342
                ui.panel(px2, py2, pw2, ph2, a=a4, tint=WARN, r=20)
                icon(ui, "stethoscope", px2 + 46, py2 + 42, 34, WARN, a=a4, k=sm(t, c5, c5 + 0.8), t=t)
                ui.kicker("4. WIDE, FIXED SPLIT S2  ·  PHONOCARDIOGRAM", px2 + 76, py2 + 48, WARN, a=a4, size=22)
                k_sp = sm(t, c5 + 1.2, c5 + 3.0)
                self._draw_phonogram(ui, glow, px2 + 28, py2 + 132, pw2 - 56, "INSPIRATION", t, a4, k_sp, 0.0)
                self._draw_phonogram(ui, glow, px2 + 28, py2 + 245, pw2 - 56, "EXPIRATION", t, a4, k_sp, 1.7)
                ui.chip("Pulmonic valve ALWAYS closes late", px2 + pw2 / 2, py2 + 314, WARN, a=a4 * k_sp, size=19, align="c")

        # ---- QCard Practice Item (c7 .. end) ----
        if t >= c7 - 0.2:
            m1 = self.word("fixed") - 0.25
            m2 = self.word("weakness") - 0.35
            m3 = self.word("swollen") - 0.20
            self.q.draw(ui, t, c7, mark_times=[m1, m2, m3], t_answer=c9, glow=glow)
