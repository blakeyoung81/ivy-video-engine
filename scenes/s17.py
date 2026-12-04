"""s17: Stevenson's Passing Constellation & Seamless Loop —
All SW.NS (3,854) stars transform from scattered amber/coral into a radiant emerald-and-gold
ascending constellation (45% Apr -> 61% Nov -> PASS); 68s instinct callout & 8 mastered switches;
real patient star silhouette on [c4]; glowing ivytutoring.net/step1 Pass Plan card on [c5];
and in the final seconds ([c6] to end) stars drift back into SW.cloud(SW.NS, 31, 60) and
dust into SW.cloud(SW.ND, 32) — matching s00.py's exact initial state for a seamless loop."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

GOLD = (1.00, 0.82, 0.45)

CONSTELLATION_PTS = [
    (250, 720, "Apr", "45%"),
    (460, 620, "May", "59%"),
    (660, 645, "Jun", "55%"),
    (870, 525, "Jul", "64%"),
    (1070, 575, "Aug", "50%"),
    (1280, 445, "Oct", "63%"),
    (1470, 415, "Nov", "61%"),
    (1680, 270, "STEP 1", "PASS"),
]

MASTERED = [
    ("Biostats", "monitor", (0.30, 0.92, 0.78)),
    ("Transcription", "test_tube", (0.74, 0.56, 1.00)),
    ("MHC Clasp", "shield", (0.98, 0.68, 0.28)),
    ("Hep B", "bacterium", (0.48, 0.94, 0.44)),
    ("Stroke Map", "brain", (0.45, 0.68, 1.00)),
    ("Nitrates", "heart_ecg", (1.00, 0.38, 0.40)),
    ("Breast", "cancer", (0.96, 0.50, 0.82)),
    ("Thyroid/CAH", "thyroid", (1.00, 0.78, 0.32)),
]


class S(Scene):
    tail = 1.0
    trail = 0.60
    ivy_show = 0

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # Ascending constellation polyline for particle swarm
        c_xy = [(x, y) for x, y, _, _ in CONSTELLATION_PTS]
        const_pts = SW.path_pts(c_xy, SW.NS, thick=32.0, seed=1702, closed=False)

        # Gradient emerald-to-gold colors along constellation
        col_asc = np.zeros((SW.NS, 3), "f4")
        frac = np.linspace(0.0, 1.0, SW.NS)
        col_asc[:, 0] = 0.45 + 1.85 * frac
        col_asc[:, 1] = 2.05 - 0.15 * frac
        col_asc[:, 2] = 1.25 - 0.55 * frac

        # Patient silhouette on c4
        patient_pts = SW.from_mask(SW.person_draw(960, 495, 430), SW.NS, seed=1704, jitter=1.4)

        # 1) t=0: scattered warm amber/coral attempts
        sw.key(self.at(0.0), 1.2,
               stars=SW.cloud(SW.NS, 1701, 70),
               dust=SW.cloud(SW.ND, 1700),
               scol=(2.15, 0.95, 0.55), ssize=3.2,
               dcol=(0.08, 0.06, 0.04), dsize=1.1, wob=11)

        # 2) c1: transform into ascending emerald-and-gold constellation!
        sw.key(self.at("c1", 0.0), 2.4,
               stars=const_pts,
               scol=col_asc, ssize=3.4,
               dcol=(0.05, 0.09, 0.08), dsize=1.1, wob=5.5, stag=0.5, curve=0.35)

        # 3) c3: radiant PASS burst along summit
        sw.key(self.at("c3", 0.0), 1.8,
               stars=SW.ring(960, 480, 340, SW.NS, thick=55, seed=1703),
               scol=(1.20, 2.25, 1.35), ssize=3.6, wob=6.0)

        # 4) c4: gather into calm human patient silhouette
        sw.key(self.at("c4", 0.0), 2.2,
               stars=patient_pts,
               scol=(2.05, 1.80, 1.15), ssize=3.1,
               dcol=(0.07, 0.07, 0.12), wob=2.8, stag=0.45, curve=0.30)

        # 5) c5: luminous halo cleanly framing ivytutoring.net/step1 card
        sw.key(self.at("c5", 0.0), 1.8,
               stars=SW.ring(960, 515, 485, SW.NS, thick=42, seed=1705),
               scol=(1.35, 1.70, 2.35), ssize=3.0, wob=7.0)

        # 6) c6 -> end: SEAMLESS LOOP back to s00.py's EXACT initial cloud!
        sw.key(self.at("c6", 0.0), 3.8,
               stars=SW.cloud(SW.NS, 31, 60),
               dust=SW.cloud(SW.ND, 32),
               scol=(1.8, 2.0, 2.6), ssize=3.6,
               dcol=(0.09, 0.11, 0.20), dsize=1.1, wob=14, stag=0.5, curve=0.25)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))

        # ---- Phase 1 (0 .. c4): Ascending Constellation + 68s Instinct + 8 Switches ----
        a_const = 1.0 - sm(t, c4 - 0.5, c4 + 0.3)
        if a_const > 0.01:
            k_title = app(t, 0.2, 0.6)
            ui.kicker("STEVENSON  ·  3,854 ATTEMPTS", W / 2, 140, GOLD, a=a_const * k_title, size=24, align="c")

            # Passing threshold line
            y_pass = 415
            k_line = sm(t, c1 + 0.5, c1 + 1.8)
            glow.line(180, y_pass, 1740, y_pass, GOOD, a=a_const * k_line * 0.45, sw=2.2, k=k_line)
            ui.text("PASS LINE (~61%)", 188, y_pass - 12, 20, GOOD, a=a_const * k_line * 0.85, weight=700)

            # Constellation lines & star nodes
            prog = sm(t, c1 + 0.2, c1 + 3.4)
            pts = [(x, y) for x, y, _, _ in CONSTELLATION_PTS]
            n_seg = len(pts) - 1
            for i in range(n_seg):
                sk = clamp(prog * n_seg - i)
                if sk > 0:
                    col_seg = GOOD if i >= 5 else GOLD
                    glow.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col_seg,
                              a=a_const * 0.85, sw=5.0, k=sk)
                    ui.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], WHITE,
                            a=a_const * 0.9, sw=2.2, k=sk)

            for i, (x, y, m, pct) in enumerate(CONSTELLATION_PTS):
                ki = app(t, c1 + 0.2 + i * 0.38, 0.45)
                if ki <= 0.01:
                    continue
                is_pass = (i == len(CONSTELLATION_PTS) - 1)
                col = GOOD if (is_pass or i >= 5) else GOLD
                rad = (16 + 4 * math.sin(t * 4.5)) if is_pass else 10
                glow.circle(x, y, rad * 1.5, fill=col, a=a_const * ki * 0.55)
                ui.circle(x, y, rad * 0.65, fill=WHITE, a=a_const * ki)
                ui.text(pct, x, y - (28 if is_pass else 20), 34 if is_pass else 24,
                        col, a=a_const * ki, fam="mono", weight=700, align="c")
                ui.text(m, x, y + (38 if is_pass else 30), 22 if is_pass else 20,
                        WHITE if is_pass else INK, a=a_const * ki, align="c", weight=700 if is_pass else 500)

            # c2: 68s Instinct Callout (top-left) + 8 Mastered Switches along bottom strip
            k2 = app(t, c2, 0.55)
            if k2 > 0.01:
                bx, by, bw, bh = 160, 185, 560, 148
                ui.panel(bx, by, bw, bh, a=a_const * k2, tint=GOOD, r=18)
                glow.rrect(bx, by, bw, bh, 18, stroke=GOOD, sw=2.0, a=a_const * k2 * 0.45)
                sec68 = int(round(68 * sm(t, c2 + 0.1, c2 + 1.2)))
                ui.text(f"{sec68}s", bx + 115, by + 94, 68, GOOD, a=a_const * k2, fam="mono", weight=700, align="c")
                ui.text("TRUST YOUR INSTINCT", bx + 225, by + 62, 24, WHITE, a=a_const * k2, weight=700)
                ui.text("Stop donating points to second-guessing", bx + 225, by + 98, 20, INK,
                        a=a_const * k2, max_w=315)
                ui.text("45% Apr to 61% Nov · Nearly 4,000 reps", bx + 225, by + 126, 18, GOLD,
                        a=a_const * k2, max_w=315)

                # 8 Mastered Switch Chips along bottom
                for j, (nm, ic, col) in enumerate(MASTERED):
                    kj = app(t, c2 + 2.8 + j * 0.45, 0.45)
                    if kj <= 0.01:
                        continue
                    mx = 195 + j * 218
                    my = 868
                    ui.panel(mx - 96, my - 56, 192, 112, a=a_const * kj * 0.92, tint=col, r=14)
                    icon(ui, ic, mx, my - 14, 44, col, a=a_const * kj,
                         k=sm(t, c2 + 2.8 + j * 0.45, c2 + 3.4 + j * 0.45), t=t + j * 0.4)
                    ui.text(nm, mx, my + 38, 20, WHITE, a=a_const * kj, weight=600, align="c", max_w=172)

            # c3: Radiant PASS banner
            k3 = app(t, c3, 0.6)
            if k3 > 0.01:
                ui.rise("FLIP THE SWITCHES YOU ALREADY KNOW", W / 2, 775, k3,
                        size=36, color=GOLD, weight=700, align="c", a=a_const * k3)

        # ---- Phase 2 (c4 .. c5): The Real Patient ----
        a_pat = app(t, c4, 0.65) * (1.0 - sm(t, c5 - 0.45, c5 + 0.25))
        if a_pat > 0.01:
            ui.kicker("WHY THIS MATTERS", W / 2, 155, GOLD, a=a_pat, size=24, align="c")
            ui.rise("On the other side of this exam is a real patient", W / 2, 815, a_pat,
                    size=44, fam="serif", italic=True, color=WHITE, align="c")
            ui.rise("whose family is counting on the doctor who noticed which switch flipped.",
                    W / 2, 875, app(t, c4 + 1.4, 0.6), size=32, fam="serif", italic=True,
                    color=GOLD, align="c", a=a_pat)

        # ---- Phase 3 (c5 .. c6): Glowing ivytutoring.net/step1 Pass Plan Card ----
        a_cta = app(t, c5, 0.6) * (1.0 - sm(t, c6 + 0.5, c6 + 2.2))
        if a_cta > 0.01:
            cx, cy = W / 2, 515
            bw, bh = 880, 310
            ui.panel(cx - bw / 2, cy - bh / 2, bw, bh, a=a_cta * 0.98, tint=GOLD, r=26, strength=0.86)
            glow.rrect(cx - bw / 2, cy - bh / 2, bw, bh, 26, stroke=GOLD, sw=3.2,
                       a=a_cta * (0.55 + 0.35 * math.sin(t * 3.5)))
            ui.kicker("IVY TUTORING  ·  PERSONALIZED STEP 1 PASS PLAN", cx, cy - 84, GOLD, a=a_cta, size=24, align="c")
            ui.text("ivytutoring.net/step1", cx, cy + 12, 64, WHITE, a=a_cta, weight=700, align="c")
            ui.line(cx - 260, cy + 44, cx + 260, cy + 44, GOLD, a=a_cta * 0.45, sw=1.5)
            ui.text("Like  ·  Subscribe  ·  Build Your Own Switch Map", cx, cy + 98, 28, GOOD,
                    a=a_cta, weight=600, align="c")

        # ---- Phase 4 (c6 .. end): Seamless loop whisper ----
        a_end = app(t, c6 + 0.4, 0.7) * (1.0 - sm(t, self.dur - 1.2, self.dur - 0.1))
        if a_end > 0.01:
            ui.rise("Remember where every single one of those stars began...",
                    W / 2, 920, a_end, size=34, fam="serif", italic=True, color=INK, align="c", a=a_end)
