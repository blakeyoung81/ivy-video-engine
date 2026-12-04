"""s16: The Point — 'The Switch'. Mind-expanding visual unification:
All 7 animated chapter switches in a glowing circular circuit around a central master toggle
that flips on [c3]; animated 91s paragraph-search vs 45s switch-recognition on [c4],
and 5 answer circuits on [c5] where 4 distractors dim and 1 golden circuit closes the loop."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, clamp, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.icons import icon

GOLD = (1.00, 0.82, 0.45)

SWITCHES = [
    ("Biostatistics", "2×2 Cutoff Slider", "monitor", (0.30, 0.92, 0.78)),
    ("Genetics", "DNA Promoter & Splice", "test_tube", (0.74, 0.56, 1.00)),
    ("Immunology", "MHC–TCR Clasp", "shield", (0.98, 0.68, 0.28)),
    ("Micro & ID", "HBsAg Window", "bacterium", (0.48, 0.94, 0.44)),
    ("Neurology", "Brainstem Artery", "brain", (0.45, 0.68, 1.00)),
    ("Cardio & Pulm", "Nitrate : Preload", "heart_ecg", (1.00, 0.38, 0.40)),
    ("Repro & Endo", "E2 Flip & CAH Grid", "thyroid", (0.96, 0.50, 0.82)),
]


class S(Scene):
    tail = 1.2
    trail = 0.60
    ivy_show = 0

    def setup(self, sw):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        # Precompute 7 switch coordinates on an ellipse around (960, 540)
        self.cx, self.cy = 960.0, 545.0
        self.rx, self.ry = 560.0, 325.0
        self.nodes = []
        for i in range(len(SWITCHES)):
            ang = -math.pi / 2 + 2 * math.pi * i / len(SWITCHES)
            nx = self.cx + self.rx * math.cos(ang)
            ny = self.cy + self.ry * math.sin(ang)
            self.nodes.append((nx, ny, ang))

        # Orbit path for flowing particles
        orbit = [(self.cx + self.rx * math.cos(2 * math.pi * k / 96),
                  self.cy + self.ry * math.sin(2 * math.pi * k / 96)) for k in range(96)]

        # Particle choreography (SW.NS & SW.ND)
        sw.key(self.at(0.0), 1.4,
               stars=SW.flow(orbit, SW.NS, speed=0.05, thick=16.0, seed=1601, closed=True),
               dust=SW.cloud(SW.ND, 1602),
               scol=(0.95, 0.78, 0.40), ssize=2.2, dcol=(0.06, 0.05, 0.03), dsize=1.0, wob=6)
        # c2: stars converge into bright core around master switch
        sw.key(self.at("c2", 0.0), 2.2,
               stars=SW.ring(self.cx, self.cy, 210, SW.NS, thick=32, seed=1603),
               scol=(1.85, 1.45, 0.55), ssize=2.8, wob=4)
        # c3: shockwave expansion when THE SWITCH flips!
        sw.key(self.at("c3", 0.0), 1.0,
               stars=SW.ring(self.cx, self.cy, 440, SW.NS, thick=44, seed=1604),
               scol=(2.20, 1.75, 0.70), ssize=3.1, wob=5)
        # c4: subtle framing cloud for 91s vs 45s comparison
        sw.key(self.at("c4", 0.0), 1.6,
               stars=SW.cloud(SW.NS, 1605, 70),
               scol=(0.45, 0.40, 0.28), ssize=1.7, dcol=(0.04, 0.04, 0.07), wob=9)
        # c5: golden current flowing ONLY along the left wire of winning closed loop (row C)!
        win_loop = [(202, 792), (968, 792), (968, 796), (202, 796)]
        sw.key(self.at("c5", 0.6), 1.6,
               stars=SW.flow(win_loop, SW.NS, speed=0.18, thick=4.5, seed=1606, closed=True),
               scol=(2.20, 1.75, 0.55), ssize=2.6, wob=2)

    def _draw_circuit_hub(self, t, ui, glow, a, c1, c2, c3):
        cx, cy = self.cx, self.cy
        # Outer elliptical circuit bus
        k_ring = sm(t, 0.4, 2.2)
        ring_pts = [(cx + self.rx * math.cos(2 * math.pi * k / 96),
                     cy + self.ry * math.sin(2 * math.pi * k / 96)) for k in range(97)]
        glow.poly(ring_pts, GOLD, a=a * 0.35 * k_ring, sw=3.0, k=k_ring)
        ui.poly(ring_pts, GOLD, a=a * 0.45 * k_ring, sw=1.5, k=k_ring)

        # Header above circuit
        k_h = app(t, 0.3, 0.6)
        ui.kicker("ALL SEVEN CHAPTERS  ·  3,854 ATTEMPTS", cx, 142, GOLD, a=a * k_h, size=24, align="c")

        # 7 animated switch nodes around the circuit
        step = (c2 - c1 - 1.5) / 7.0
        for i, (chap, label, ic, col) in enumerate(SWITCHES):
            t0 = c1 + i * step
            ki = app(t, t0, 0.55)
            if ki <= 0.01:
                continue
            nx, ny, ang = self.nodes[i]
            # Radial circuit spoke from node to central hub
            ux, uy = (cx - nx), (cy - ny)
            dist = math.hypot(ux, uy)
            ux, uy = ux / dist, uy / dist
            sx0, sy0 = nx + ux * 62, ny + uy * 48
            sx1, sy1 = cx - ux * 165, cy - uy * 165
            k_spoke = sm(t, t0 + 0.15, t0 + 0.8)
            glow.line(sx0, sy0, sx1, sy1, col, a=a * ki * 0.55, sw=3.2, k=k_spoke)
            ui.line(sx0, sy0, sx1, sy1, col, a=a * ki * 0.85, sw=1.6, k=k_spoke)

            # Traveling electrical pulse along spoke toward center
            u = ((t * 0.55 + i * 0.14) % 1.0)
            px_p = sx0 + (sx1 - sx0) * u
            py_p = sy0 + (sy1 - sy0) * u
            glow.circle(px_p, py_p, 7, fill=WHITE, a=a * ki * 0.85)
            ui.circle(px_p, py_p, 3.5, fill=WHITE, a=a * ki)

            # Node glass pill (opaque dark glass so labels stay crisp over ring)
            nw, nh = 264, 86
            ui.panel(nx - nw / 2, ny - nh / 2, nw, nh, a=a * ki * 0.98, tint=col, r=16, strength=0.86)
            glow.rrect(nx - nw / 2, ny - nh / 2, nw, nh, 16, stroke=col, sw=2.0,
                       a=a * ki * (0.35 + 0.45 * pulse(t, t0 + 0.3, 0.9)))
            icon(ui, ic, nx - nw / 2 + 40, ny, 44, col, a=a * ki, k=sm(t, t0, t0 + 0.55), t=t + i * 0.4)
            ui.text(chap, nx - nw / 2 + 74, ny - 6, 20, col, a=a * ki, weight=700)
            ui.text(label, nx - nw / 2 + 74, ny + 22, 18, WHITE, a=a * ki, max_w=178)

        # Central Master Toggle Switch ("THE SWITCH")
        flip = sm(t, c3 - 0.05, c3 + 0.65)
        hub_col = mix(GOLD, GOOD, flip * 0.45)
        # Expanding shockwave ring on c3!
        sw_p = sm(t, c3, c3 + 1.1)
        if 0.01 < sw_p < 0.99:
            glow.circle(cx, cy, 150 + 420 * sw_p, stroke=GOLD, sw=5.0 * (1 - sw_p), a=a * (1 - sw_p) * 0.9)

        # Hub medallion
        glow.circle(cx, cy, 148, stroke=hub_col, sw=4.0, a=a * (0.45 + 0.4 * flip))
        ui.circle(cx, cy, 148, fill=(0.035, 0.045, 0.085), a=a * 0.94, stroke=hub_col, sw=2.6)

        # Master toggle track inside medallion
        tw, th = 166, 74
        tx, ty = cx - tw / 2, cy - th / 2 - 14
        ui.rrect(tx, ty, tw, th, th / 2, fill=hub_col, a=a * (0.16 + 0.28 * flip),
                 stroke=hub_col, sw=2.6, sa=a * 0.95)
        knob_x = tx + th / 2 + (tw - th) * flip
        glow.circle(knob_x, ty + th / 2, 30, fill=hub_col, a=a * (0.65 + 0.35 * flip))
        ui.circle(knob_x, ty + th / 2, 26, fill=WHITE, a=a)

        # Center label
        k3 = sm(t, c3 - 0.1, c3 + 0.4)
        ui.text("THE SWITCH" if k3 > 0.3 else "ONE OBJECT", cx, cy + 72, 28,
                GOLD if k3 > 0.3 else INK, a=a, weight=700, align="c")
        if k3 > 0.1:
            ui.text("ON", cx - 34, ty + th / 2 + 8, 22, WHITE, a=a * k3, weight=700, align="c")

    def _draw_comparison(self, t, ui, glow, a, c4, c5):
        # ---- Top-Left: 91s Paragraph Search (BAD) ----
        lx, ly, lw, lh = 110, 145, 810, 420
        ui.panel(lx, ly, lw, lh, a=a, tint=BAD, r=18)
        ui.kicker("SLOW PATH  ·  MEMORY SEARCH", lx + 28, ly + 40, BAD, a=a, size=21)
        sec91 = int(round(91 * sm(t, c4 + 0.2, c4 + 1.4)))
        ui.text(f"{sec91}s", lx + lw - 32, ly + 72, 60, BAD, a=a, fam="mono", weight=700, align="r")

        # Animated tangled paragraph lines with frantic scanning bar
        scan_x = lx + 40 + (lw - 120) * (0.5 + 0.5 * math.sin(t * 4.2))
        for r in range(6):
            yy = ly + 112 + r * 36
            w_line = (lw - 120) * (0.68 + 0.25 * math.sin(r * 2.1 + 0.5))
            ui.rrect(lx + 36, yy, w_line, 16, 8, fill=DIM, a=a * 0.26)
        # Scanning red beam
        glow.line(scan_x, ly + 100, scan_x, ly + 324, BAD, a=a * 0.75, sw=4.0)
        ui.line(scan_x, ly + 100, scan_x, ly + 324, BAD, a=a, sw=2.0)
        ui.text("Trying to remember a whole paragraph", lx + 36, ly + 372, 26, INK, a=a, weight=600)
        ui.text("Second-guessing · Flagging · Running out of time", lx + 36, ly + 400, 20, BAD, a=a * 0.9)

        # ---- Top-Right: 45s Switch Recognition (GOOD/GOLD) ----
        rx, ry, rw, rh = 960, 145, 850, 420
        k_r = app(t, c4 + 3.2, 0.55)
        if k_r > 0.01:
            ui.panel(rx, ry, rw, rh, a=a * k_r, tint=GOOD, r=18)
            ui.kicker("FAST PATH  ·  SWITCH RECOGNITION", rx + 28, ry + 40, GOOD, a=a * k_r, size=21)
            sec45 = int(round(45 * sm(t, c4 + 3.4, c4 + 4.6)))
            ui.text(f"{sec45}s", rx + rw - 32, ry + 72, 60, GOOD, a=a * k_r, fam="mono", weight=700, align="r")

            # Clean single animated toggle flipping ON
            fl = sm(t, c4 + 4.0, c4 + 4.8)
            swx, swy, sww, swh = rx + 260, ry + 150, 260, 96
            ui.rrect(swx, swy, sww, swh, swh / 2, fill=GOOD, a=a * k_r * (0.14 + 0.24 * fl),
                     stroke=GOOD, sw=2.8, sa=a * k_r * 0.95)
            kx = swx + swh / 2 + (sww - swh) * fl
            glow.circle(kx, swy + swh / 2, 38, fill=GOOD, a=a * k_r * (0.55 + 0.4 * fl))
            ui.circle(kx, swy + swh / 2, 32, fill=WHITE, a=a * k_r)
            ui.text("FLIPPED", swx + 76, swy + swh / 2 + 9, 24, WHITE, a=a * k_r * fl, weight=700, align="c")

            ui.text("Which switch flipped in this patient?", rx + 36, ry + 340, 28, WHITE, a=a * k_r, weight=700)
            ui.text("Instant pattern lock  ·  2× faster  ·  Zero second-guessing", rx + 36, ry + 378, 21, GOOD, a=a * k_r)

        # ---- Bottom Full-Width: [c5] 5 Answer Circuits (4 open/dim, 1 golden closed loop!) ----
        k5 = app(t, c5 - 0.1, 0.55)
        if k5 > 0.01:
            bx, by, bw, bh = 110, 594, 1700, 366
            ui.panel(bx, by, bw, bh, a=a * k5, tint=GOLD, r=18)
            ui.kicker("5 ANSWER CHOICES  ·  4 WRONG CIRCUITS, 1 CLOSED LOOP", bx + 28, by + 38, GOLD, a=a * k5, size=21)

            close_k = sm(t, c5 + 2.8, c5 + 4.2)
            labels = [
                ("A", "Wrong mechanism — open circuit", False),
                ("B", "Different organ switch — open circuit", False),
                ("C", "MATCHES THE FLIPPED SWITCH  ·  CLOSES THE LOOP", True),
                ("D", "Opposite direction — open circuit", False),
                ("E", "Unrelated pathway — open circuit", False),
            ]
            for i, (ltr, txt, win) in enumerate(labels):
                ry_row = by + 64 + i * 56
                row_a = (1.0 if win else 1.0 - 0.68 * close_k) * a * k5
                col = GOLD if win else DIM
                # Letter badge
                ui.circle(bx + 54, ry_row + 22, 18, fill=col if win else None,
                          a=row_a * (0.95 if win else 0.7), stroke=col, sw=2.0)
                ui.text(ltr, bx + 54, ry_row + 29, 20, (0.04, 0.05, 0.09) if win else col,
                        a=row_a, weight=700, align="c")

                # Circuit wire across row
                wx0, wx1 = bx + 92, bx + 860
                mid = (wx0 + wx1) / 2
                if win:
                    # Snaps closed into glowing golden bridge!
                    gap = 46 * (1.0 - close_k)
                    glow.line(wx0, ry_row + 22, mid - gap, ry_row + 22, GOLD, a=row_a * 0.85, sw=4.5)
                    glow.line(mid + gap, ry_row + 22, wx1, ry_row + 22, GOLD, a=row_a * 0.85, sw=4.5)
                    ui.line(wx0, ry_row + 22, mid - gap, ry_row + 22, WHITE, a=row_a, sw=2.2)
                    ui.line(mid + gap, ry_row + 22, wx1, ry_row + 22, WHITE, a=row_a, sw=2.2)
                    if close_k > 0.7:
                        # Animated golden pulse racing across closed circuit
                        u = ((t * 0.9) % 1.0)
                        px_c = wx0 + (wx1 - wx0) * u
                        glow.circle(px_c, ry_row + 22, 10, fill=GOOD, a=row_a)
                        ui.circle(px_c, ry_row + 22, 5, fill=WHITE, a=row_a)
                else:
                    # Open broken circuit switch
                    ui.line(wx0, ry_row + 22, mid - 38, ry_row + 22, DIM, a=row_a, sw=2.2)
                    ui.line(mid + 38, ry_row + 22, wx1, ry_row + 22, DIM, a=row_a, sw=2.2)
                    # Open switch lever tilted up
                    ui.line(mid - 38, ry_row + 22, mid + 24, ry_row + 4, BAD, a=row_a, sw=2.4)
                    ui.circle(mid - 38, ry_row + 22, 4, fill=DIM, a=row_a)
                    ui.circle(mid + 38, ry_row + 22, 4, fill=DIM, a=row_a)

                # Right-side label
                ui.text(txt, bx + 892, ry_row + 29, 23 if win else 20,
                        GOOD if (win and close_k > 0.5) else (WHITE if win else DIM),
                        a=row_a, weight=700 if win else 500, max_w=770)

    def draw(self, t, ui, glow):
        c1, c2, c3, c4, c5 = (self.c(k) for k in ("c1", "c2", "c3", "c4", "c5"))
        # Phase 1: Circular 7-switch circuit around central master toggle
        a_hub = 1.0 - sm(t, c4 - 0.35, c4 + 0.30)
        if a_hub > 0.01:
            self._draw_circuit_hub(t, ui, glow, a_hub, c1, c2, c3)

        # Phase 2: 91s vs 45s comparison + 5 answer circuits
        a_cmp = sm(t, c4 - 0.15, c4 + 0.45)
        if a_cmp > 0.01:
            self._draw_comparison(t, ui, glow, a_cmp, c4, c5)
