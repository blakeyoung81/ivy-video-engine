"""s14: Breast & Female Reproductive — Breast duct pathology (DCIS vs Invasive Ductal),
3 Receptor-Drug Lock-and-Key switches (ER+, HER2+ w/ echo warning, Triple-Negative/BRCA1),
Phyllodes leaf-like mass, animated 28-day Menstrual Cycle with negative->positive feedback
LH surge + Combined OCP flatline, and original HER2+ QCard."""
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
LAV = (0.76, 0.58, 1.00)
PINK = (0.96, 0.50, 0.82)


def _hormone_val(day, kind):
    """Normalized 0..1 hormone curves over days 1..28."""
    if kind == "e2":
        peak1 = 0.88 * math.exp(-((day - 12.6) / 2.2) ** 2)
        peak2 = 0.46 * math.exp(-((day - 21.2) / 3.8) ** 2)
        base = 0.14 + 0.08 * sm(day, 1.0, 9.0) * (1 - sm(day, 25.5, 28.0))
        return clamp(base + peak1 + peak2, 0.06, 0.96)
    if kind == "lh":
        surge = 0.88 * math.exp(-((day - 14.0) / 0.82) ** 2)
        base = 0.12 + 0.04 * math.exp(-((day - 13.8) / 2.6) ** 2)
        return clamp(base + surge, 0.06, 0.98)
    if kind == "fsh":
        early = 0.24 * math.exp(-((day - 3.2) / 3.0) ** 2)
        mid = 0.34 * math.exp(-((day - 14.0) / 1.05) ** 2)
        late = 0.14 * sm(day, 25.0, 28.0)
        return clamp(0.11 + early + mid + late, 0.06, 0.72)
    # progesterone
    luteal = 0.76 * math.exp(-((day - 21.0) / 4.2) ** 2) * sm(day, 13.6, 15.8)
    return clamp(0.08 + luteal, 0.06, 0.90)


def _build_curve(gx, gy, gw, gh, kind, n=120):
    pts = []
    for i in range(n + 1):
        d = 1.0 + 27.0 * i / n
        v = _hormone_val(d, kind)
        pts.append((gx + gw * (d - 1.0) / 27.0, gy + gh * (1.0 - v)))
    return pts


def _build_phyllodes_path(cx, cy, rx, ry):
    """Leaf-like / frond-like fibroepithelial mass silhouette."""
    p = skia.Path()
    lobes = 7
    pts = []
    for i in range(lobes * 14):
        ang = 2 * math.pi * i / (lobes * 14)
        # Clefted leaf-like contour
        wob = 0.74 + 0.26 * abs(math.sin(ang * lobes / 2.0))
        pts.append((cx + rx * wob * math.cos(ang), cy + ry * wob * math.sin(ang)))
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


class S(Scene):
    tail = 1.2
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        # Camera shots: zoom onto each diagram, then wide for QCard + recap
        self.shots = [
            (c1 - 0.15, (86, 108, 860, 430)),    # Top-left: DCIS vs Invasive Ductal
            (c2 - 0.15, (954, 108, 880, 430)),   # Top-right: 3 Receptor-Drug switches
            (c3 - 0.15, (86, 108, 860, 430)),    # Back to Top-left for Phyllodes frond mass
            (c4 - 0.15, (86, 542, 1748, 440)),   # Bottom: Menstrual Cycle 28-day switch
            (c7 - 0.20, None),                   # Wide clean frame for QCard
        ]

        # Precompute menstrual cycle hormone polylines
        self.gx, self.gy, self.gw, self.gh = 175, 650, 1210, 260
        self.curves = {
            k: _build_curve(self.gx, self.gy, self.gw, self.gh, k)
            for k in ("e2", "lh", "fsh", "p4")
        }
        self.phyllodes = _build_phyllodes_path(186, 480, 48, 28)

        # Original QCard for [c7]-[c9]
        self.q = QCard(
            stem=(
                "A 42-year-old woman presents with a painless, rock-hard mass in the upper outer "
                "quadrant of her right breast. Mammography reveals spiculated microcalcifications, "
                "and biopsy confirms invasive ductal carcinoma with dense desmoplasia.\n"
                "Immunohistochemistry is ER-negative, PR-negative, and strongly positive for HER2 (3+)."
            ),
            vitals=[("Age", "42F"), ("Mass", "2.4 cm fixed"), ("ER / PR", "Negative"), ("HER2", "3+ Positive")],
            ask="Which targeted therapy and baseline monitoring study are most appropriate?",
            choices=[
                "Tamoxifen + pelvic ultrasound",
                "Anastrozole + DEXA bone scan",
                "Trastuzumab + transthoracic echocardiogram",
                "Olaparib + complete blood count",
                "Cyclophosphamide + urinalysis",
            ],
            answer=2,
            box=(160, 180, 1460, 720),
            marks=[("rock-hard", "clue"), ("positive for HER2", "pivot")],
            accent=self.color,
            label="Practice Question  ·  Breast Receptor Switch",
        )

        # Particle swarm choreography (SW.NS & SW.ND) — subtle behind panels, bright on curves!
        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(516, 323, 280, SW.NS, thick=38, seed=1401),
               dust=SW.cloud(SW.ND, 1402),
               scol=(0.45, 0.25, 0.42), ssize=1.8, dcol=(0.05, 0.04, 0.09), dsize=1.0, wob=8)
        # c2: subtle stars framing receptor switch board
        sw.key(self.at("c2", 0.0), 1.6,
               stars=SW.cloud(SW.NS, 1403, 70),
               scol=(0.42, 0.24, 0.48), ssize=1.7, wob=6)
        # c4: stars flow along Estrogen curve
        sw.key(self.at("c4", 0.0), 1.8,
               stars=SW.flow(self.curves["e2"], SW.NS, speed=0.09, thick=6.0, seed=1404, closed=False),
               scol=(1.65, 0.72, 1.30), ssize=2.5, wob=4)
        # c5: dramatic golden LH surge!
        sw.key(self.at("c5", 0.0), 1.5,
               stars=SW.flow(self.curves["lh"], SW.NS, speed=0.14, thick=5.5, seed=1405, closed=False),
               scol=(2.25, 1.70, 0.55), ssize=2.9, wob=3)
        # c6: emerald progesterone plateau
        sw.key(self.at("c6", 0.0), 1.6,
               stars=SW.flow(self.curves["p4"], SW.NS, speed=0.08, thick=6.5, seed=1406, closed=False),
               scol=(0.60, 1.75, 1.10), ssize=2.4, wob=4)
        # c7: calm background stars framing QCard
        sw.key(self.at("c7", -0.2), 1.6,
               stars=SW.cloud(SW.NS, 1407, 80),
               scol=(0.35, 0.22, 0.40), ssize=1.6, dcol=(0.04, 0.04, 0.08), wob=10)
        # c9: emerald outer halo on answer
        sw.key(self.at("c9", 0.0), 1.4,
               stars=SW.ring(960, 540, 580, SW.NS, thick=55, seed=1408),
               scol=(0.45, 1.45, 0.85), ssize=2.2, wob=7)

    def _draw_breast_ducts(self, t, ui, glow, a, c1, c3):
        px, py, pw, ph = 96, 118, 840, 410
        ui.panel(px, py, pw, ph, a=a, tint=self.color, r=18)
        ui.kicker("BREAST PATHOLOGY  ·  19% IN LOG", px + 26, py + 38, self.color, a=a, size=21)

        # --- Left Duct: DCIS (Intact basement membrane + microcalcifications) ---
        dcx, dcy, dr = px + 215, py + 144, 72
        k_dc = sm(t, c1 + 0.3, c1 + 1.4)
        # Outer stroma ring
        ui.circle(dcx, dcy, dr + 10, fill=(0.14, 0.08, 0.16), a=a * 0.65 * k_dc)
        # Intact glowing basement membrane
        glow.circle(dcx, dcy, dr, stroke=GOOD, sw=4.6, a=a * 0.75 * k_dc)
        ui.circle(dcx, dcy, dr, stroke=GOOD, sw=3.0, a=a * k_dc)
        # Epithelial cells neatly lining inside
        n_cells = 14
        for i in range(n_cells):
            ang = 2 * math.pi * i / n_cells + 0.08 * math.sin(t * 1.4 + i)
            cx = dcx + (dr - 14) * math.cos(ang)
            cy = dcy + (dr - 14) * math.sin(ang)
            ui.circle(cx, cy, 9, fill=PINK, a=a * 0.72 * k_dc)
            ui.circle(cx, cy, 3.2, fill=WHITE, a=a * 0.85 * k_dc)
        # Sparking microcalcifications inside lumen
        for j, (ox, oy) in enumerate([(-16, -10), (13, -7), (-4, 14), (17, 12), (-19, 9)]):
            tw = 0.65 + 0.35 * math.sin(t * 4.5 + j * 1.3)
            glow.circle(dcx + ox, dcy + oy, 4.2, fill=WHITE, a=a * k_dc * tw)
            ui.circle(dcx + ox, dcy + oy, 2.6, fill=WHITE, a=a * k_dc)

        ui.text("DCIS", dcx, py + 248, 26, GOOD, a=a * k_dc, weight=700, align="c")
        ui.text("Intact basement membrane", dcx, py + 274, 19, WHITE, a=a * k_dc, align="c")
        ui.text("Microcalcifications on mammo", dcx, py + 298, 18, DIM, a=a * k_dc, align="c")

        # --- Right Duct: Invasive Ductal Carcinoma (Broken membrane + desmoplasia) ---
        icx, icy, ir = px + 615, py + 144, 72
        k_id = sm(t, c1 + 0.1, c1 + 1.2)
        ui.circle(icx, icy, ir + 10, fill=(0.18, 0.07, 0.10), a=a * 0.65 * k_id)
        # Broken basement membrane (two arcs leaving a jagged breach at bottom-right)
        glow.arc(icx, icy, ir, 55, 315, BAD, a=a * 0.75 * k_id, sw=4.6)
        ui.arc(icx, icy, ir, 55, 315, BAD, a=a * k_id, sw=3.0)
        # Desmoplastic stromal spikes radiating outward (pulsing)
        breach = sm(t, c1 + 0.8, c1 + 2.2)
        for j in range(10):
            ang = math.radians(-42 + j * 10.5)
            r0 = ir - 6
            r1 = ir + (20 + 14 * (j % 3)) * breach + 4 * math.sin(t * 3.0 + j)
            x0, y0 = icx + r0 * math.cos(ang), icy + r0 * math.sin(ang)
            x1, y1 = icx + r1 * math.cos(ang), icy + r1 * math.sin(ang)
            glow.line(x0, y0, x1, y1, BAD, a=a * 0.65 * breach, sw=2.4)
            ui.line(x0, y0, x1, y1, WARN, a=a * 0.85 * breach, sw=1.4)
        # Escaping invasive cells marching through breach
        for j in range(7):
            ang = math.radians(-30 + j * 11)
            dist = ir - 12 + (24 + 11 * ((t * 0.6 + j * 0.27) % 1.0)) * breach
            ui.circle(icx + dist * math.cos(ang), icy + dist * math.sin(ang), 7.5, fill=BAD, a=a * 0.9 * k_id)
            ui.circle(icx + dist * math.cos(ang), icy + dist * math.sin(ang), 2.8, fill=WHITE, a=a * 0.85 * k_id)
        # Interior tumor cluster
        for j in range(9):
            ang = 2 * math.pi * j / 9
            ui.circle(icx + 36 * math.cos(ang), icy + 36 * math.sin(ang), 9, fill=BAD, a=a * 0.65 * k_id)

        ui.text("Invasive Ductal (IDC)", icx, py + 248, 26, BAD, a=a * k_id, weight=700, align="c")
        ui.text("Breaches basement membrane", icx, py + 274, 19, WHITE, a=a * k_id, align="c")
        ui.text("Rock-hard · Desmoplasia · Most common", icx, py + 298, 18, WARN, a=a * k_id, align="c")

        # --- Bottom strip inside panel (c3): Phyllodes Tumor ---
        k3 = app(t, c3, 0.55)
        if k3 > 0.01:
            sy = py + 322
            ui.line(px + 24, sy, px + pw - 24, sy, self.color, a=a * k3 * 0.35, sw=1.2)
            # Animated leaf-like fibroepithelial mass
            scale_p = 1.0 + 0.04 * math.sin(t * 2.6)
            ui.c.save()
            ui.c.translate(186, 480)
            ui.c.scale(scale_p * k3, scale_p * k3)
            ui.c.translate(-186, -480)
            ui.path(self.phyllodes, WARN, a=a * k3, sw=2.4, fill=WARN, fa=a * k3 * 0.22)
            # Leaf veins inside
            for ang_d in (-35, 0, 35, 145, 180, 215):
                ra = math.radians(ang_d)
                ui.line(186, 480, 186 + 28 * math.cos(ra), 480 + 18 * math.sin(ra), WHITE, a=a * k3 * 0.55, sw=1.2)
            ui.c.restore()
            glow.path(self.phyllodes, WARN, a=a * k3 * 0.45, sw=3.0)

            ui.text("Phyllodes Tumor", px + 170, sy + 36, 24, WARN, a=a * k3, weight=700)
            ui.chip("0/4 IN LOG", px + 382, sy + 28, BAD, a=a * k3, size=16, pad=10)
            ui.text("50s · Fast-growing · Leaf-like fibroepithelial fronds", px + 170, sy + 64, 19, INK,
                    a=a * k3, max_w=640)

    def _draw_receptors(self, t, ui, glow, a, c2):
        px, py, pw, ph = 964, 118, 860, 410
        ui.panel(px, py, pw, ph, a=a, tint=LAV, r=18)
        ui.kicker("3 RECEPTOR-DRUG LOCK-AND-KEY SWITCHES", px + 26, py + 38, LAV, a=a, size=21)

        rows = [
            (
                "ER+ / PR+",
                "Tamoxifen (pre-meno)  ·  Aromatase Inh (post)",
                "Blocks estrogen growth signal",
                GOOD, "pill", c2 + 0.5,
            ),
            (
                "HER2+",
                "Trastuzumab (anti-HER2 mAb)",
                "WATCH HEART: Cardiotoxicity  ·  Baseline Echo!",
                WARN, "heart_ecg", c2 + 7.2,
            ),
            (
                "Triple-Negative",
                "ER− / PR− / HER2−   (No receptor lock)",
                "Worst prognosis  ·  Linked to BRCA1",
                BAD, "cancer", c2 + 13.0,
            ),
        ]

        for i, (title, drug, note, col, ic, t0) in enumerate(rows):
            ki = app(t, t0, 0.55)
            if ki <= 0.01:
                continue
            ry = py + 62 + i * 112
            ui.rrect(px + 22, ry, pw - 44, 98, 14, fill=(1, 1, 1), a=a * ki * 0.045,
                     stroke=col, sw=1.6, sa=a * ki * 0.50)

            # Animated Lock-and-Key receptor socket on left
            lx, ly = px + 76, ry + 49
            # Membrane vertical bar
            ui.line(lx - 26, ly - 32, lx - 26, ly + 32, DIM, a=a * ki * 0.7, sw=3.0)
            # Receptor cup/Y-dock
            ui.line(lx - 26, ly, lx - 4, ly, col, a=a * ki, sw=3.2)
            ui.line(lx - 4, ly, lx + 10, ly - 14, col, a=a * ki, sw=3.2)
            ui.line(lx - 4, ly, lx + 10, ly + 14, col, a=a * ki, sw=3.2)

            if i < 2:
                # Sliding drug key locking into receptor!
                lock = sm(t, t0 + 0.4, t0 + 1.3)
                kx = lx + 44 - 30 * lock + 2.5 * math.sin(t * 3.0 + i)
                ui.circle(kx + 12, ly, 9, stroke=WHITE, sw=2.2, a=a * ki)
                ui.line(kx + 3, ly, kx - 12, ly, col, a=a * ki, sw=3.4)
                if lock > 0.85:
                    glow.circle(lx + 4, ly, 15, stroke=col, sw=2.6, a=a * ki * (0.45 + 0.35 * math.sin(t * 5.0 + i)))
            else:
                # Triple-negative: red X over open socket
                ui.line(lx + 16, ly - 14, lx + 42, ly + 14, BAD, a=a * ki, sw=3.0)
                ui.line(lx + 42, ly - 14, lx + 16, ly + 14, BAD, a=a * ki, sw=3.0)

            # Text labels
            ui.text(title, px + 148, ry + 34, 27, col, a=a * ki, weight=700)
            ui.text(drug, px + 148, ry + 62, 22, WHITE, a=a * ki, weight=600, max_w=540)
            ui.text(note, px + 148, ry + 86, 20, WARN if i == 1 else INK, a=a * ki * 0.92, max_w=540)

            # Right-side animated icon (beating heart warning for HER2!)
            ix, iy = px + pw - 86, ry + 49
            if i == 1:
                beat = 1.0 + 0.08 * math.sin(t * 6.5)
                glow.circle(ix, iy, 32 * beat, stroke=BAD, sw=2.4, a=a * ki * 0.55)
            icon(ui, ic, ix, iy, 52, BAD if i == 1 else col, a=a * ki,
                 k=sm(t, t0 + 0.1, t0 + 0.7), t=t + i * 0.5)

    def _draw_menstrual(self, t, ui, glow, a, c4, c5, c6):
        px, py, pw, ph = 96, 552, 1728, 420
        ui.panel(px, py, pw, ph, a=a, tint=self.color, r=18)
        ui.kicker("THE MENSTRUAL CYCLE SWITCH  ·  16% IN LOG", px + 26, py + 38, self.color, a=a, size=21)

        gx, gy, gw, gh = self.gx, self.gy, self.gw, self.gh
        # Axes
        ui.line(gx, gy + gh, gx + gw, gy + gh, DIM, a=a * 0.7, sw=2.0)
        ui.line(gx, gy, gx, gy + gh, DIM, a=a * 0.7, sw=2.0)
        for d in (1, 7, 14, 21, 28):
            dx = gx + gw * (d - 1.0) / 27.0
            ui.line(dx, gy + gh, dx, gy + gh + 8, DIM, a=a * 0.7, sw=1.5)
            ui.text(f"Day {d}", dx, gy + gh + 32, 20, WHITE if d == 14 else INK, a=a, align="c",
                    weight=700 if d == 14 else 500)

        # Day 14 Ovulation vertical line
        x14 = gx + gw * 13.0 / 27.0
        k5 = sm(t, c5, c5 + 1.0)
        glow.line(x14, gy - 8, x14, gy + gh, WARN, a=a * 0.55 * k5, sw=2.4)
        ui.line(x14, gy - 8, x14, gy + gh, WARN, a=a * 0.85 * k5, sw=1.5)

        # Draw hormone curves progressively with cues
        prog_fol = sm(t, c4 + 0.2, c4 + 4.5) * 0.45
        prog_ov = sm(t, c5 + 0.1, c5 + 3.0) * 0.13
        prog_lut = sm(t, c6 + 0.1, c6 + 3.5) * 0.42
        prog = clamp(prog_fol + prog_ov + prog_lut, 0.0, 1.0)

        # FSH (cyan)
        ui.poly(self.curves["fsh"], CYAN, a=a * 0.85, sw=3.0, k=prog)
        # Estrogen (pink)
        glow.poly(self.curves["e2"], PINK, a=a * 0.65, sw=4.6, k=prog)
        ui.poly(self.curves["e2"], PINK, a=a, sw=3.0, k=prog)
        # LH (gold) — dramatic bloom on surge!
        glow.poly(self.curves["lh"], WARN, a=a * (0.5 + 0.5 * k5), sw=6.5, k=prog)
        ui.poly(self.curves["lh"], WARN, a=a, sw=3.6, k=prog)
        # Progesterone (emerald)
        k6 = sm(t, c6, c6 + 1.0)
        glow.poly(self.curves["p4"], GOOD, a=a * 0.55 * k6, sw=5.0, k=prog)
        ui.poly(self.curves["p4"], GOOD, a=a, sw=3.4, k=prog)

        # Animated Feedback Switch pill (cleanly to the right of kicker, zero overlap!)
        flip = sm(t, c5 + 0.2, c5 + 1.1)
        swx, swy, sww, swh = px + 760, py + 12, 430, 42
        sw_col = mix(BAD, GOOD, flip)
        ui.rrect(swx, swy, sww, swh, 21, fill=sw_col, a=a * 0.18, stroke=sw_col, sw=2.0, sa=a * 0.85)
        knob_x = swx + 22 + (sww - 44) * flip
        glow.circle(knob_x, swy + swh / 2, 15, fill=sw_col, a=a * 0.85)
        ui.circle(knob_x, swy + swh / 2, 12, fill=WHITE, a=a)
        if flip < 0.5:
            ui.text("− NEGATIVE FEEDBACK", swx + sww / 2 + 12, swy + 28, 20, BAD, a=a * (1 - flip * 2),
                    weight=700, align="c")
        else:
            ui.text("+ POSITIVE (>36h E2) : LH SURGE!", swx + sww / 2 - 14, swy + 28, 19, GOOD,
                    a=a * ((flip - 0.5) * 2), weight=700, align="c")

        # Day 14 LH Surge label + animated rupturing follicle & egg!
        if k5 > 0.05:
            surge_y = gy + 24
            glow.circle(x14, surge_y, 12 + 4 * math.sin(t * 6.0), fill=WARN, a=a * k5 * 0.75)
            ui.circle(x14, surge_y, 6, fill=WHITE, a=a * k5)
            ui.text("LH SURGE", x14 + 16, surge_y + 7, 24, WARN, a=a * k5, weight=700)
            # Small animated follicle rupturing -> egg popping out (placed cleanly above Day 14)
            fx, fy = x14 + 148, surge_y + 42
            ui.arc(fx, fy, 15, 35, 325, PINK, a=a * k5, sw=2.6)
            egg_d = 9 + 12 * sm(t, c5 + 1.0, c5 + 2.5) + 2.5 * math.sin(t * 3.0)
            glow.circle(fx + egg_d, fy, 6.0, fill=WARN, a=a * k5 * 0.8)
            ui.circle(fx + egg_d, fy, 3.8, fill=WHITE, a=a * k5)
            ui.text("Ovulation", fx + 2, fy - 24, 18, WHITE, a=a * k5, weight=600, align="c")

        # c6: Corpus Luteum Progesterone plateau + Combined OCP flatline
        if k6 > 0.05:
            x22 = gx + gw * 22.8 / 27.0
            ui.text("Progesterone plateau", x22, gy + 28, 21, GOOD, a=a * k6, weight=700, align="c")
            ui.text("Corpus luteum · High Temp · Secretory", x22, gy + 52, 17, INK, a=a * k6, align="c")

            # Combined OCP steady flatline suppressing surge!
            k_ocp = sm(t, c6 + 4.5, c6 + 6.0)
            if k_ocp > 0.02:
                y_ocp = gy + gh * 0.64
                # Dashed steady horizontal line
                for seg in range(28):
                    sx0 = gx + gw * seg / 28.0
                    sx1 = sx0 + gw / 56.0
                    if (seg + 1) / 28.0 <= k_ocp:
                        ui.line(sx0, y_ocp, sx1, y_ocp, CYAN, a=a * k_ocp * 0.85, sw=2.6)
                ui.chip("COMBINED OCP: STEADY E2+P4  ·  NO LH SURGE", gx + gw * 0.25, y_ocp - 26,
                        CYAN, a=a * k_ocp, size=17, pad=11, align="c")

        # Right-hand Legend Box inside bottom panel (x=1420..1800)
        lx, ly = 1430, py + 76
        ui.rrect(lx, ly, 368, 302, 14, fill=(1, 1, 1), a=a * 0.04, stroke=DIM, sw=1.2, sa=a * 0.35)
        ui.kicker("HORMONE KEY", lx + 20, ly + 32, WHITE, a=a, size=19)
        leg = [
            ("Estrogen (E2)", "Flips − to + at >36h", PINK, c4),
            ("LH", "Triggers ovulation", WARN, c5),
            ("FSH", "Recruits follicle", CYAN, c4),
            ("Progesterone", "Secretory endometrium", GOOD, c6),
        ]
        for j, (nm, desc, col, tc) in enumerate(leg):
            yy = ly + 68 + j * 56
            hl = 0.55 + 0.45 * sm(t, tc, tc + 0.5)
            ui.circle(lx + 30, yy, 7, fill=col, a=a * hl)
            ui.text(nm, lx + 48, yy + 6, 22, col, a=a * hl, weight=700)
            ui.text(desc, lx + 48, yy + 28, 18, INK, a=a * hl * 0.9)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = (
            self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")
        )
        # Intro banner before c1
        k0 = app(t, 0.2, 0.5) * (1.0 - sm(t, c1 - 0.3, c1 + 0.2))
        if k0 > 0.01:
            ui.kicker("STEVENSON'S SHARPEST DROP", W / 2, 370, self.color, a=k0, size=26, align="c")
            ui.rise("Breast Cancer (19%)  ·  Menstrual Cycle (16%)", W / 2, 455, k0,
                    size=52, color=WHITE, weight=700, align="c")
            ui.rise("Lock-and-key receptors & the feedback flip", W / 2, 515, k0,
                    size=32, fam="serif", italic=True, color=INK, align="c")

        # Dim board cleanly when QCard arrives at c7
        q_dim = 1.0 - 0.85 * sm(t, c7 - 0.2, c7 + 0.45)

        def panel_a(t_on, t_off):
            base = app(t, t_on, 0.55) * (1.0 - 0.55 * sm(t, t_off, t_off + 0.6))
            return base * q_dim

        # Panel 1: Breast Ducts + Phyllodes (stays bright at c1 and c3)
        a1 = max(panel_a(c1 - 0.2, c2), app(t, c3 - 0.2, 0.5) * (1.0 - 0.55 * sm(t, c4, c4 + 0.6)) * q_dim)
        if a1 > 0.01:
            self._draw_breast_ducts(t, ui, glow, a1, c1, c3)

        # Panel 2: 3 Receptor-Drug Switches
        a2 = panel_a(c2 - 0.2, c3)
        if a2 > 0.01:
            self._draw_receptors(t, ui, glow, a2, c2)

        # Panel 3: Menstrual Cycle 28-day switch
        a3 = panel_a(c4 - 0.2, c7)
        if a3 > 0.01:
            self._draw_menstrual(t, ui, glow, a3, c4, c5, c6)

        # Original QCard at [c7]-[c9]
        if t >= c7 - 0.1:
            self.q.draw(
                ui, t, c7,
                mark_times=[(c8 + 1.2, 0.6), (c8 + 3.2, 0.8)],
                t_answer=c9,
                t_out=None,
                glow=glow,
            )
            # Animated heart echo badge beside answer when c9 hits
            k9 = app(t, c9 + 0.2, 0.5)
            if k9 > 0.01:
                bx, by = 1670, 520
                glow.circle(bx, by, 72 + 5 * math.sin(t * 6.0), stroke=GOOD, sw=2.6, a=k9 * 0.6)
                icon(ui, "heart_ecg", bx, by, 84, GOOD, a=k9, k=sm(t, c9 + 0.2, c9 + 0.9), t=t)
                ui.text("Baseline Echo", bx, by + 98, 24, GOOD, a=k9, weight=700, align="c")
                ui.text("HER2+ : Trastuzumab", bx, by + 126, 20, WHITE, a=k9, align="c")
