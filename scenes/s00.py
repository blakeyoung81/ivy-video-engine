"""s00: Cold open — 3,854 stars (one per graded attempt by Stevenson) gather into Ivy,
then announce the Pass Plan, ivytutoring.net/step1, and Stevenson's personalized Step 1 review."""
import math
import numpy as np
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
from engine.ivy import portrait_points
from engine.icons import icon

IX, IB, IH = 960, 930, 640

CLUSTERS = [
    ("Biostatistics", "monitor", (0.30, 0.92, 0.78)),
    ("Genetics", "test_tube", (0.74, 0.56, 1.00)),
    ("Immunology", "shield", (0.98, 0.68, 0.28)),
    ("Micro & ID", "bacterium", (0.48, 0.94, 0.44)),
    ("Neurology", "brain", (0.45, 0.68, 1.00)),
    ("Cardio & Pulm", "heart_ecg", (1.00, 0.38, 0.40)),
    ("Breast & Endo", "thyroid", (0.96, 0.50, 0.82)),
]


class S(Scene):
    chrome = False
    energy = 0.75
    lead = 4.6
    tail = 1.0
    trail = 0.55
    focus = (0.0, 0.05)

    def setup(self, sw):
        g = np.random.default_rng(7)
        sp, sc = portrait_points("ivy_point", IX, IB, IH, SW.NS, seed=3, edge=0.92)
        dp, dc = portrait_points("ivy_point", IX, IB, IH, SW.ND, seed=4, edge=0.0)
        self.sp = sp
        # Initial cloud (matches s17 finale for seamless loop)
        sw.key(self.at(0.0), 0.01, ssize=0.0, dsize=0.0, wob=14,
               stars=SW.cloud(SW.NS, 31, 60), dust=SW.cloud(SW.ND, 32))
        sw.key(self.at(0.15), 1.2, ssize=4.2, scol=(1.8, 2.0, 2.6),
               dsize=1.0 + 1.2 * sw.rnd[SW.D, 2], dcol=(0.09, 0.11, 0.20), stag=0.7)
        # Stars gather into Ivy's silhouette
        order = np.concatenate([1 - (sp[:, 1] - sp[:, 1].min()) / (np.ptp(sp[:, 1]) + 1), sw.rnd[SW.D, 0]])
        sw.key(self.at(1.1), 2.1, stars=sp, scol=np.clip(sc * 2.2 + 0.5, 0, 3.0),
               ssize=3.8, wob=1.0, stag=0.55, order=order, curve=0.35)
        sw.key(self.at(2.6), 1.4, dust=dp, dcol=dc * 0.40 + 0.02, dsize=1.8, wob=0.8, stag=0.6, curve=0.2)
        sw.key(self.at(3.9), 0.7, scol=np.clip(sc * 0.65, 0, 1.0), ssize=1.8, dcol=dc * 0.05, dsize=1.0)
        # On c1: expand into starry sky framing right panel
        sw.key(self.at("c1", 0.0), 2.0, stars=SW.cloud(SW.NS, 3, 70), dust=SW.cloud(SW.ND, 4),
               scol=(1.4, 1.6, 2.2), ssize=3.2, dcol=(0.08, 0.11, 0.20),
               dsize=1.0 + 1.1 * sw.rnd[SW.D, 2], wob=11, stag=0.5, curve=0.3)
        # On c3: split 3,854 stars into two clean hollow rings (2,046 right emerald + 1,808 missed coral)
        right_pts = SW.ring(1090, 575, 145, 2046, thick=22, seed=11)
        miss_pts = SW.ring(1530, 575, 138, SW.NS - 2046, thick=22, seed=12)
        both_pts = np.vstack([right_pts, miss_pts])
        col_arr = np.zeros((SW.NS, 3), "f4")
        col_arr[:2046] = (0.35, 1.40, 0.85)
        col_arr[2046:] = (1.50, 0.50, 0.38)
        sw.key(self.at("c3", 0.0), 2.0, stars=both_pts, scol=col_arr, ssize=2.2,
               dcol=(0.05, 0.07, 0.13), wob=4.0, stag=0.45, curve=0.35)
        # Constellation lines on Ivy outline
        idx = list(g.choice(SW.NS, 150, replace=False))
        segs = []
        for i in idx:
            d = np.hypot(*(sp[idx] - sp[i]).T); d[d < 14] = 1e9
            j = idx[int(np.argmin(d))]
            if d.min() < 70:
                segs.append((sp[i], sp[j], float(1 - (sp[i][1] - sp[:, 1].min()) / (np.ptp(sp[:, 1]) + 1))))
        self.segs = segs

    def ivy(self, t):
        c1 = self.c("c1")
        k = sm(t, c1 - 0.2, c1 + 1.0)
        return dict(x=IX + (380 - IX) * k, bottom=IB, h=IH, a=sm(t, 3.6, 4.5), pose="ivy_point",
                    hop=18 * math.sin(math.pi * min(1.0, max(0.0, (t - 4.3) / 0.4))))

    def draw(self, t, ui, glow):
        L = self.lead
        c1, c2, c3, c4 = self.c("c1"), self.c("c2"), self.c("c3"), self.c("c4")
        # Constellation lines during Ivy materialization
        a = sm(t, 2.0, 3.0) * (1 - sm(t, 3.5, 4.2))
        if a > 0.01:
            for p, q, o in self.segs:
                k = sm(t, 2.0 + o * 0.8, 2.6 + o * 0.8)
                glow.line(p[0], p[1], q[0], q[1], (0.7, 0.9, 1.0), a=0.45 * a, sw=1.4, k=k)

        # Pass Plan header & URL pill
        kn = app(t, L + 0.1, 0.6) * (1 - sm(t, c1 - 0.25, c1 + 0.25))
        ui.kicker("IVY TUTORING  ·  STEP 1 PASS PLAN", W / 2, 1005, self.color, a=kn, size=26, align="c")

        k1 = app(t, c1, 0.6)
        if k1 > 0.01:
            ui.kicker("PASS PLAN PERSONALIZED REVIEW", 1310, 170, self.color, a=k1, size=26, align="c")
            # URL badge
            bx, by, bw, bh = 1010, 198, 600, 74
            ui.panel(bx, by, bw, bh, tint=self.color, a=k1 * 0.95, r=18)
            glow.rrect(bx, by, bw, bh, 18, stroke=self.color, sw=2.4, a=k1 * (0.45 + 0.35 * pulse(t, c1 + 0.8, 1.0)))
            ui.text("ivytutoring.net/step1", 1310, by + 48, 36, WHITE, a=k1, weight=700, align="c")

        # c2: Stevenson + 3,854 counter (fades cleanly out when c3 rings arrive)
        k2 = app(t, c2, 0.6)
        if k2 > 0.01:
            fade2 = 1.0 - sm(t, c3 - 0.1, c3 + 0.6)
            ui.rise("Stevenson", 1310, 355, k2, size=66, color=WHITE, weight=700, align="c", a=k2)
            cnt = int(round(3854 * sm(t, c2 + 0.2, c2 + 2.2)))
            ui.text(f"{cnt:,}", 1310, 495, 84, WARN, a=k2 * fade2, fam="mono", weight=700, align="c")
            ui.text("Step 1 practice attempts analyzed", 1310, 542, 28, INK, a=k2 * fade2, align="c")

        # c3: Dual galaxy labels inside clean dark circles
        k3 = app(t, c3 + 0.4, 0.7)
        if k3 > 0.01:
            ui.circle(1090, 575, 118, fill=(0.03, 0.04, 0.08), a=k3 * 0.78)
            ui.circle(1530, 575, 112, fill=(0.03, 0.04, 0.08), a=k3 * 0.78)
            ui.text("2,046", 1090, 575, 50, GOOD, a=k3, fam="mono", weight=700, align="c")
            ui.text("Answered Right", 1090, 614, 24, INK, a=k3, align="c")
            ui.text("1,808", 1530, 575, 50, BAD, a=k3, fam="mono", weight=700, align="c")
            ui.text("Tonight's Targets", 1530, 614, 24, WHITE, a=k3, align="c")

        # c4: 7 weakness cluster icons along bottom strip
        k4 = app(t, c4, 0.6)
        if k4 > 0.01:
            for i, (lab, ic, col) in enumerate(CLUSTERS):
                ki = app(t, c4 + i * 0.14, 0.5)
                if ki <= 0:
                    continue
                x = 800 + i * 168
                y = 850
                glow.circle(x, y, 42, stroke=col, sw=2.2, a=ki * 0.55)
                icon(ui, ic, x, y, 56, col, a=ki, k=sm(t, c4 + i * 0.14, c4 + i * 0.14 + 0.55), t=t)
                ui.rise(lab, x, y + 72, ki, size=22, color=WHITE, weight=600, align="c", max_w=155)
            ui.rise("Turning your weakest clusters into your fastest points", 1310, 975, k4,
                    size=34, fam="serif", italic=True, color=INK, align="c", max_w=960)
