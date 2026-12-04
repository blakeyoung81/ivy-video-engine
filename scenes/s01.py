"""s01: Your data — Stevenson's 3,854 attempts, monthly climb (45% -> 61%),
the 90-second wall (68s right vs 91s wrong), 522 second-guesses, easy-miss leak, and 7 weakest clusters."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

MONTHS = [("Apr", 45.1), ("May", 58.8), ("Jun", 55.2), ("Jul", 64.1), ("Aug", 49.6), ("Oct", 62.7), ("Nov", 60.7)]

WEAK_BARS = [
    ("Molecular Genetics",   25.8, 46,  "test_tube", (0.74, 0.56, 1.00)),
    ("Biostatistics",        37.1, 78,  "monitor",   (0.30, 0.92, 0.78)),
    ("Immunology",           40.4, 59,  "shield",    (0.98, 0.68, 0.28)),
    ("Micro & ID",           45.0, 99,  "bacterium", (0.48, 0.94, 0.44)),
    ("Neurology",            46.4, 209, "brain",     (0.45, 0.68, 1.00)),
    ("Cardio & Pulm",        50.3, 240, "heart_ecg", (1.00, 0.38, 0.40)),
    ("Breast & Endocrine",   55.0, 180, "thyroid",   (0.96, 0.50, 0.82)),
]


class S(Scene):
    tail = 1.0
    trail = 0.45
    ivy_pose = "ivy_explain"

    def setup(self, sw):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        # Camera shots: 4 quadrants + wide recap
        self.shots = [
            (c1 - 0.1, (100, 130, 820, 420)),   # Top-left: trajectory curve
            (c2 - 0.1, (960, 130, 820, 420)),   # Top-right: 90-second wall + second-guessing
            (c4 - 0.1, (100, 560, 820, 410)),   # Bottom-left: easy-miss leak
            (c5 - 0.1, (940, 550, 860, 425)),   # Bottom-right: 7 weakest clusters
            (c6 - 0.3, None),                   # Wide recap
        ]
        # Particle choreography: keep soft and never behind text
        sw.key(self.at(0.0), 1.4,
               stars=SW.ring(510, 340, 290, SW.NS, thick=28, seed=101),
               dust=SW.cloud(SW.ND, 102),
               scol=(0.25, 0.55, 0.80), ssize=1.8, dcol=(0.04, 0.06, 0.11), dsize=1.0, wob=6)
        sw.key(self.at("c2", 0.0), 1.6,
               stars=SW.ring(1370, 340, 270, SW.NS, thick=25, seed=103),
               scol=(0.80, 0.35, 0.25), ssize=1.8, wob=5)
        sw.key(self.at("c4", 0.0), 1.6,
               stars=SW.ring(510, 765, 250, SW.NS, thick=25, seed=104),
               scol=(0.80, 0.65, 0.22), ssize=1.8, wob=5)
        sw.key(self.at("c5", 0.0), 1.8,
               stars=SW.ring(1370, 765, 270, SW.NS, thick=25, seed=105),
               scol=(0.30, 0.65, 0.90), ssize=1.8, wob=5)
        sw.key(self.at("c6", 0.0), 1.6,
               stars=SW.ring(W / 2, H / 2, 540, SW.NS, thick=50, seed=106),
               scol=(0.45, 0.55, 0.85), ssize=1.9, wob=6)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5, c6 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5", "c6"))
        recap = sm(t, c6, c6 + 1.0)

        def dim(t_on, t_off):
            return max(recap, 1.0 - 0.58 * sm(t, t_off, t_off + 0.7)) * app(t, t_on, 0.6)

        # ---- Panel 1: Trajectory (Top-Left) ----
        a1 = dim(c1 - 0.3, c2)
        if a1 > 0.01:
            px, py, pw, ph = 120, 145, 780, 390
            ui.panel(px, py, pw, ph, tint=self.color, a=a1, r=18)
            ui.kicker("YOUR CLIMB  ·  3,854 ATTEMPTS", px + 28, py + 42, self.color, a=a1, size=22)
            # Passing line at 61%
            gx, gy, gw, gh = px + 68, py + 82, pw - 110, 235
            def pt(i, pct):
                x = gx + gw * i / (len(MONTHS) - 1)
                y = gy + gh * (1.0 - (pct - 35.0) / 40.0)
                return x, y
            _, y_pass = pt(0, 61.0)
            glow.line(gx, y_pass, gx + gw, y_pass, GOOD, a=a1 * 0.75, sw=2.2, k=sm(t, c1 + 0.8, c1 + 2.0))
            ui.text("STEP 1 PASS LINE (~61%)", gx + 6, y_pass - 14, 20, GOOD, a=a1 * sm(t, c1 + 1.0, c1 + 1.8),
                    align="l", weight=700)
            # Curve
            pts = [pt(i, p) for i, (_, p) in enumerate(MONTHS)]
            prog = sm(t, c1 + 0.4, c1 + 3.2)
            for i in range(len(pts) - 1):
                seg_k = max(0.0, min(1.0, prog * (len(pts) - 1) - i))
                if seg_k > 0:
                    glow.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], self.color, a=a1, sw=4.2, k=seg_k)
                    ui.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], WHITE, a=a1 * 0.85, sw=2.0, k=seg_k)
            for i, (m, pct) in enumerate(MONTHS):
                x, y = pts[i]
                ki = app(t, c1 + 0.4 + i * 0.35, 0.35)
                if ki > 0:
                    col = GOOD if pct >= 60 else (WARN if pct >= 55 else BAD)
                    glow.circle(x, y, 8, fill=col, a=a1 * ki)
                    ui.circle(x, y, 5, fill=WHITE, a=a1 * ki)
                    ui.text(f"{pct:.0f}%", x, y - 16, 20, WHITE, a=a1 * ki, fam="mono", weight=700, align="c")
                    ui.text(m, x, gy + gh + 30, 22, INK, a=a1 * ki, align="c")

        # ---- Panel 2: The 90-Second Wall & Second-Guessing (Top-Right) ----
        a2 = dim(c2 - 0.2, c4)
        if a2 > 0.01:
            px, py, pw, ph = 980, 145, 780, 390
            ui.panel(px, py, pw, ph, tint=BAD, a=a2, r=18)
            ui.kicker("THE 90-SECOND WALL", px + 28, py + 42, BAD, a=a2, size=22)
            # Two animated clocks/bars: 68s Right vs 91s Wrong
            k_bar = sm(t, c2 + 0.4, c2 + 2.4)
            # Right bar
            y1 = py + 112
            ui.text("Correct", px + 32, y1 + 26, 28, GOOD, a=a2, weight=700)
            ui.bar(px + 185, y1, 430, 34, 68 / 110 * k_bar, GOOD, a=a2, r=8)
            ui.text(f"{int(round(68 * k_bar))}s", px + 635, y1 + 26, 32, GOOD, a=a2, fam="mono", weight=700)
            # Wrong bar
            y2 = py + 180
            ui.text("Missed", px + 32, y2 + 26, 28, BAD, a=a2, weight=700)
            ui.bar(px + 185, y2, 430, 34, 91 / 110 * k_bar, BAD, a=a2, r=8)
            ui.text(f"{int(round(91 * k_bar))}s", px + 635, y2 + 26, 32, BAD, a=a2, fam="mono", weight=700)
            # c3: Second-guessing stat strip
            k3 = app(t, c3, 0.6)
            if k3 > 0.01:
                ui.panel(px + 28, py + 248, pw - 56, 114, tint=WARN, a=a2 * k3, r=14)
                sg = int(round(522 * sm(t, c3 + 0.1, c3 + 1.5)))
                ui.text(f"{sg}", px + 140, py + 314, 52, WARN, a=a2 * k3, fam="mono", weight=700, align="c")
                ui.text("Second-guesses", px + 140, py + 344, 22, INK, a=a2 * k3, align="c")
                ui.line(px + 275, py + 268, px + 275, py + 342, DIM, a=a2 * k3 * 0.5, sw=1.5)
                ui.text("48.4%", px + 425, py + 314, 52, BAD, a=a2 * k3, fam="mono", weight=700, align="c")
                ui.text("Flagged accuracy", px + 425, py + 344, 22, INK, a=a2 * k3, align="c")
                ui.line(px + 555, py + 268, px + 555, py + 342, DIM, a=a2 * k3 * 0.5, sw=1.5)
                ui.text("Trust 1st", px + 650, py + 310, 28, GOOD, a=a2 * k3, weight=700, align="c")
                ui.text("read < 70s", px + 650, py + 342, 22, INK, a=a2 * k3, align="c")

        # ---- Panel 3: Easy-Miss Leak (Bottom-Left) ----
        a3 = dim(c4 - 0.2, c5)
        if a3 > 0.01:
            px, py, pw, ph = 120, 570, 780, 390
            ui.panel(px, py, pw, ph, tint=WARN, a=a3, r=18)
            ui.kicker("THE FASTEST POINTS ON THE BOARD", px + 28, py + 42, WARN, a=a3, size=22)
            # Ring gauge: 26.3% missed on >=70% peer-correct
            cx, cy, rr = px + 180, py + 225, 112
            ui.circle(cx, cy, rr, stroke=DIM, sw=18, a=a3 * 0.35)
            ang = 360.0 * 0.263 * sm(t, c4 + 0.3, c4 + 2.0)
            glow.arc(cx, cy, rr, -90.0, -90.0 + ang, WARN, sw=20, a=a3)
            ui.arc(cx, cy, rr, -90.0, -90.0 + ang, WHITE, sw=6, a=a3 * 0.7)
            ui.text("26%", cx, cy + 12, 54, WARN, a=a3, fam="mono", weight=700, align="c")
            ui.text("missed", cx, cy + 44, 24, INK, a=a3, align="c")
            # Callout right side
            ui.para("Missed on questions that ≥ 70% of students get right.", px + 345, py + 150, 395, 32,
                    lh=1.35, color=WHITE, a=a3, weight=600)
            ui.para("Not a talent problem. Seven specific blind spots.", px + 345, py + 265, 395, 28,
                    lh=1.35, color=GOOD, a=a3 * sm(t, c4 + 2.5, c4 + 3.5), weight=600)

        # ---- Panel 4: 7 Weakest Clusters (Bottom-Right) ----
        a4 = dim(c5 - 0.2, c6)
        if a4 > 0.01:
            px, py, pw, ph = 980, 570, 780, 390
            ui.panel(px, py, pw, ph, tint=self.color, a=a4, r=18)
            ui.kicker("TONIGHT'S 7 WEAKEST CLUSTERS", px + 28, py + 42, self.color, a=a4, size=22)
            for i, (name, pct, missed, ic, col) in enumerate(WEAK_BARS):
                ki = app(t, c5 + i * 0.55, 0.45)
                if ki <= 0:
                    continue
                ry = py + 76 + i * 44
                icon(ui, ic, px + 46, ry + 12, 30, col, a=a4 * ki, k=sm(t, c5 + i * 0.55, c5 + i * 0.55 + 0.5), t=t)
                ui.text(name, px + 76, ry + 20, 24, WHITE, a=a4 * ki, weight=600, max_w=245)
                bar_k = sm(t, c5 + i * 0.55 + 0.1, c5 + i * 0.55 + 0.9)
                ui.bar(px + 335, ry + 2, 260, 22, (pct / 100.0) * bar_k, col, a=a4 * ki, r=6)
                ui.text(f"{pct:.0f}%", px + 612, ry + 20, 24, col, a=a4 * ki, fam="mono", weight=700)
                ui.text(f"-{missed}", px + 748, ry + 20, 22, BAD, a=a4 * ki, fam="mono", align="r")
