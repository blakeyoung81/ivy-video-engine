"""s02: Title flash — all 3,854 stars collapse into one glowing switch pivot while 22,000 dust particles spell THE SWITCH."""
import numpy as np
from render import Scene
from engine.ui import W, H, sm, app, WHITE, INK, WARN
from engine import swarm as SW


class S(Scene):
    chrome = False
    ivy_show = 0
    energy = 1.25
    tail = 4.8
    trail = 0.72

    def setup(self, sw):
        pt = np.tile([[W / 2, 330.0]], (SW.NS, 1)) + np.random.default_rng(1).normal(0, 2.5, (SW.NS, 2))
        sw.key(self.at(0.0), 1.5, stars=pt, scol=(3.2, 2.9, 2.2), ssize=4.2, stag=0.35, wob=0.6, curve=0.5,
               dust=SW.text_pts("THE SWITCH", 205, W / 2, 560, SW.ND, weight=700, seed=4),
               dcol=(0.36, 0.42, 0.65), dsize=1.7)
        sw.key(self.at(1.6), 0.5, ssize=8.0, scol=(4.5, 4.1, 3.2))
        sw.key(self.at(2.2), 1.6, ssize=4.2, scol=(3.0, 2.7, 2.1))

    def draw(self, t, ui, glow):
        # Glowing switch toggle arc above title
        r = 4 + 24 * sm(t, 1.4, 1.75) * (1 - sm(t, 1.75, 3.2))
        glow.circle(W / 2, 330, r, fill=(1.0, 0.95, 0.8), a=0.9 * sm(t, 1.4, 1.7) * (1 - sm(t, 1.8, 3.4)))
        k = app(t, 2.3, 1.0)
        ui.kicker("STEVENSON  ·  STEP 1 PASS PLAN", W / 2, 705, self.color, a=k, size=26, align="c")
        ui.text("3,854 attempts, seven blind spots, and the one rule behind all of them",
                W / 2, 770, 38, INK, a=app(t, 3.0, 1.0), fam="serif", italic=True, align="c")
