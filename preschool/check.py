"""check.py s09 [s10 ...]: run setup + draw for every 0.1 s of the scenes without the GPU.
Reports exceptions, slow frames, and text timing (labels that would flash by cannot be detected here: look at stills)."""
import os, sys, time
os.environ["ONLY"] = ",".join(sys.argv[1:])
from render import Show
show = Show()
for s in show.scenes:
    if s.sid not in sys.argv[1:]:
        continue
    worst, n, t = 0.0, 0, 0.0
    while t < s.dur:
        show.ui.clear(); show.glow.clear()
        a = time.time(); s.draw(t, show.ui, show.glow); show.sw.eval(s.t0 + t); worst = max(worst, time.time() - a)
        t += 0.1; n += 1
    print(f"{s.sid}: ok, {n} samples, dur {s.dur:.1f}s, worst frame {worst*1000:.0f} ms (keep under ~25 ms)")
