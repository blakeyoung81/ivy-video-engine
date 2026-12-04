"""Timeline + renderer driver.
  render.py --still s05@c2+0.5 s07:3.0 123.4      -> out/stills/*.png (960px wide previews; --full for 1080p)
  render.py --scene s05                            -> out/s05.mp4 (with its narration)
  render.py --range A B --out out/part.mp4         -> silent part (used by build.sh in parallel)
  render.py --timeline                             -> out/timeline.json
"""
import argparse, importlib, json, os, subprocess, sys
import numpy as np
from script import SCENES, CHAPTERS, clean
from engine import ui as U
from engine.ui import W, H, sm
from engine.swarm import Swarm

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
LEAD = 0.35          # silence before narration in each scene
CH = {c[0]: c for c in CHAPTERS}


class Scene:
    """Base class. Subclass as `class S(Scene)` in scenes/<sid>.py.
    Attributes: sid, chapter, color (chapter rgb), t0 (absolute start, s), dur (scene length, s),
    cues {'c1': seconds from scene start}, words [{'w','s','e'}] (times from scene start), text.
    Override: tail (extra seconds after narration), setup(sw), draw(t, ui, glow), trail, chrome."""
    tail = 0.7
    lead = LEAD          # silence before narration
    trail = 0.0          # particle trail persistence 0..0.92
    chrome = True        # show progress rail + chapter label
    energy = 1.0         # background nebula brightness
    focus = (0.0, 0.0)   # nebula glow centre, in screen-height units from centre

    def c(self, name, off=0.0):
        """Scene-relative time of a cue (falls back to an even spread if missing)."""
        if name in self.cues:
            return self.cues[name] + off
        n = int(name[1:]); return self.lead + (self.dur - self.lead) * n / 9.0 + off

    def at(self, name_or_t, off=0.0):
        """Absolute time for swarm keyframes: at('c2', 0.3) or at(4.0)."""
        return self.t0 + (self.c(name_or_t, off) if isinstance(name_or_t, str) else name_or_t + off)

    def word(self, w, nth=1, off=0.0):
        """Scene-relative start time of the nth occurrence of a spoken word (case-insensitive, punctuation ignored)."""
        k = 0; w = w.strip(".,:;!?")
        for x in self.words:
            if x["w"].strip(".,:;!?").lower() == w.lower():
                k += 1
                if k == nth:
                    return x["s"] + off
        raise KeyError(f"{self.sid}: word {w!r} #{nth} not spoken")

    # ---- camera: zoom the board onto what is being discussed. shots = [(scene time, (x, y, w, h) | None), ...]
    shots = ()
    board = (1.0, 0.0, 0.0)          # resting camera (zoom, tx, ty): e.g. (0.9, 0, 28) leaves a column for the narrator
    shot_dur = 1.1
    safe = (60, 105, 1500, 985)      # where a zoomed rect is fitted (left of the narrator)

    def fit(self, r):
        if r is None:
            return self.board
        x, y, w, h = r; x0, y0, x1, y1 = self.safe
        z = min((x1 - x0) / w, (y1 - y0) / h, 2.8)
        return (z, (x0 + x1) / 2 - z * (x + w / 2), (y0 + y1) / 2 - z * (y + h / 2))

    def cam(self, t):
        """-> (zoom, tx, ty): screen = zoom * board + (tx, ty)."""
        cur = self.board
        for ts, r in self.shots:
            if t <= ts:
                break
            k = (t - ts) / self.shot_dur; k = 1.0 if k >= 1 else k * k * (3 - 2 * k)
            tg = self.fit(r); cur = tuple(cur[i] + (tg[i] - cur[i]) * k for i in range(3))
        return cur

    # ---- the narrator. Return dict(x, bottom, h, a, pose) for scene time t (a = 0 hides him).
    ivy_at = (1712, 1012, 270)       # feet centre x, feet y, height
    ivy_pose = "ivy_point"
    ivy_show = None                  # None: shown while the camera is zoomed in (or always when the scene has no shots)

    def ivy(self, t):
        x, b, h = self.ivy_at
        if self.ivy_show is None:
            a = 1.0 if not self.shots else min(1.0, max(0.0, (self.cam(t)[0] - 1.04) / 0.2))
        else:
            a = float(self.ivy_show)
        return dict(x=x, bottom=b, h=h, a=a, pose=self.ivy_pose)

    def setup(self, sw):
        pass

    def draw(self, t, ui, glow):
        pass


class Placeholder(Scene):
    def draw(self, t, ui, glow):
        ui.kicker(f"{self.sid} placeholder", 120, 140, self.color)
        said = " ".join(w["w"] for w in self.words if w["s"] <= t)
        ui.para(said[-700:], 120, 240, 1680, 40, color=U.INK)


def load_timeline():
    scenes, t = [], 0.0
    for sid, ch, raw in SCENES:
        meta = json.load(open(f"{HERE}/vo/{sid}.json"))
        only = os.environ.get("ONLY")
        try:
            cls = Placeholder if (only and sid not in only.split(",")) else importlib.import_module(f"scenes.{sid}").S
        except ModuleNotFoundError:
            cls = Placeholder
        s = cls(); s.sid, s.chapter, s.color, s.text = sid, ch, CH[ch][2], clean(raw)
        L = s.lead
        s.cues = {k: v + L for k, v in meta["cues"].items()}
        s.words = [{"w": w["w"], "s": w["s"] + L, "e": w["e"] + L} for w in meta["words"]]
        s.vo = meta["dur"]; s.dur = L + meta["dur"] + s.tail; s.t0 = t
        t += s.dur; scenes.append(s)
    return scenes, t


def chapter_spans(scenes):
    spans = []
    for s in scenes:
        if spans and spans[-1][0] == s.chapter:
            spans[-1][2] = s.t0 + s.dur
        else:
            spans.append([s.chapter, s.t0, s.t0 + s.dur])
    return spans


class Show:
    def __init__(self):
        self.scenes, self.total = load_timeline()
        self.spans = chapter_spans(self.scenes)
        self.sw = Swarm()
        for s in self.scenes:
            s.setup(self.sw)
        self.ui, self.glow = U.Layer(), U.Layer()
        self.R = None
        from engine.ivy import Ivy, build_track
        self.ivyrig = Ivy(build_track(self.scenes, self.total))

    def draw_ivy(self, t, s, lt, i):
        st = dict(s.ivy(lt))
        if i > 0 and lt < 0.9:                      # glide from where the previous scene left him
            p = self.scenes[i - 1]; pv = p.ivy(p.dur); k = lt / 0.9; k = k * k * (3 - 2 * k)
            if pv["a"] > 0.01 and st["a"] > 0.01:
                for key in ("x", "bottom", "h"):
                    st[key] = pv[key] + (st[key] - pv[key]) * k
            elif pv["a"] > 0.01:
                st = dict(pv, a=pv["a"] * (1 - k))
            else:
                st["a"] *= k
        if st["a"] > 0.003:
            self.ivyrig.draw(self.ui.c, t, st["x"], st["bottom"], st["h"], pose=st.get("pose", "ivy_point"), a=st["a"],
                             flip=st.get("flip", False), pop=st.get("pop", 1.0), hop=st.get("hop", 0.0))

    def scene_at(self, t):
        for s in self.scenes:
            if t < s.t0 + s.dur:
                return s
        return self.scenes[-1]

    def resolve(self, spec):
        """'s05@c2+0.5' | 's05:3.0' | '123.4' -> absolute seconds."""
        if "@" in spec:
            sid, rest = spec.split("@"); off = 0.0
            if "+" in rest:
                rest, o = rest.split("+"); off = float(o)
            s = next(x for x in self.scenes if x.sid == sid); return s.t0 + s.c(rest, off)
        if ":" in spec:
            sid, o = spec.split(":"); s = next(x for x in self.scenes if x.sid == sid); return s.t0 + float(o)
        return float(spec)

    def chrome(self, t, s, a):
        ui = self.ui
        x0, x1, y = 96, W - 96, H - 46
        for ch, a0, a1 in self.spans:
            xa, xb = x0 + (x1 - x0) * a0 / self.total, x0 + (x1 - x0) * a1 / self.total
            col_ = CH[ch][2]; cur = a0 <= t < a1; done = t >= a1
            ui.rrect(xa + 2, y, max(xb - xa - 4, 2), 5, 2.5, fill=col_, a=a * (0.95 if cur else 0.55 if done else 0.20))
            if cur:
                ui.rrect(xa + 2, y, max((xb - xa - 4) * (t - a0) / (a1 - a0), 2), 5, 2.5, fill=(1, 1, 1), a=a * 0.55)
        xp = x0 + (x1 - x0) * t / self.total
        self.glow.circle(xp, y + 2.5, 6, fill=s.color, a=a)
        ui.kicker(CH[s.chapter][1], 96, 70, s.color, a=a * 0.9, size=19)

    def frame(self, t):
        if self.R is None:
            from engine.gl import Renderer
            self.R = Renderer(W, H, max_pts=30000)
        s = self.scene_at(t); lt = t - s.t0
        self.ui.clear(); self.glow.clear()
        fade = min(sm(lt, 0.0, 0.45), 1 - sm(lt, s.dur - 0.40, s.dur))
        layered = fade < 0.999
        z, tx, ty = s.cam(lt)
        for L in (self.ui, self.glow):
            L.c.save()
            if layered:
                L.c.saveLayerAlpha(None, int(255 * fade))
            L.c.translate(tx, ty); L.c.scale(z, z)
        s.draw(lt, self.ui, self.glow)
        for L in (self.ui, self.glow):
            L.c.restore()
            if layered:
                L.c.restore()
        i = self.scenes.index(s)
        ca = np.array(s.color); en = s.energy; fx, fy = s.focus; tr = s.trail; chrome = 1.0 if s.chrome else 0.0
        nxt = self.scenes[i + 1] if i + 1 < len(self.scenes) else None
        if nxt is not None:
            k = sm(lt, s.dur - 1.0, s.dur + 0.6) * 0.62   # start blending toward the next scene's look
            ca = ca + (np.array(nxt.color) - ca) * k; en += (nxt.energy - en) * k
        if i > 0:
            prv = self.scenes[i - 1]
            k = (1 - sm(lt, 0.0, 0.6)) * 0.38
            ca = ca + (np.array(prv.color) - ca) * k; en += (prv.energy - en) * k
        if chrome > 0:
            self.chrome(t, s, min(1.0, sm(lt, 0.0, 0.8)) if (i == 0 or not self.scenes[i - 1].chrome) else 1.0)
        cb = ca[[2, 0, 1]] * 0.6 + 0.25
        gfade = sm(t, 0.0, 1.5) * (1 - sm(t, self.total - 2.5, self.total - 0.2))
        self.draw_ivy(t, s, lt, i)
        pts = self.sw.eval(t)
        if z != 1.0 or tx or ty:
            pts[:, 0] = pts[:, 0] * z + tx; pts[:, 1] = pts[:, 1] * z + ty; pts[:, 2] *= z ** 0.8
        return self.R.frame(t, pts, self.ui.arr, self.glow.arr, dict(a=ca, b=cb, e=en, focus=(fx, fy)), trail=tr,
                            fade=gfade)

    def run(self, a, b, out, audio=None, fps=FPS):
        n0, n1 = int(round(a * fps)), int(round(b * fps))
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
               str(fps), "-i", "-"]
        if audio:
            cmd += ["-i", audio]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        if audio:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
        p = subprocess.Popen(cmd + [out], stdin=subprocess.PIPE)
        for pre in range(max(0, n0 - 24), n0):      # warm up trails
            self.frame(pre / fps)
        for n in range(n0, n1):
            p.stdin.write(self.frame(n / fps))
        p.stdin.close(); p.wait()

    def still(self, t, path, full=False):
        from PIL import Image
        self.R and self.R.reset_trails()
        for k in range(18, 0, -1):
            self.frame(max(0.0, t - k / FPS))
        im = Image.frombytes("RGB", (W, H), self.frame(t))
        if not full:
            im = im.resize((960, 540), Image.LANCZOS)
        im.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", nargs="*"); ap.add_argument("--full", action="store_true")
    ap.add_argument("--scene"); ap.add_argument("--range", nargs=2, type=float); ap.add_argument("--out")
    ap.add_argument("--timeline", action="store_true"); ap.add_argument("--fps", type=int, default=FPS)
    a = ap.parse_args()
    os.makedirs(f"{HERE}/out/stills", exist_ok=True)
    show = Show()
    if a.timeline:
        tl = {"total": show.total, "fps": FPS, "lead": LEAD,
              "scenes": [{"id": s.sid, "chapter": s.chapter, "t0": s.t0, "dur": s.dur, "vo": s.vo, "lead": s.lead,
                          "cues": {k: s.t0 + v for k, v in s.cues.items()}} for s in show.scenes],
              "chapters": [{"id": c, "t0": x, "t1": y} for c, x, y in show.spans]}
        json.dump(tl, open(f"{HERE}/out/timeline.json", "w"), indent=1)
        print(f"total {show.total:.1f}s = {show.total/60:.2f} min, {len(show.scenes)} scenes")
    if a.still:
        for spec in a.still:
            t = show.resolve(spec); name = spec.replace("@", "_").replace(":", "_").replace("+", "p")
            show.still(t, f"{HERE}/out/stills/{name}.png", a.full); print("still", spec, f"{t:.2f}s")
    if a.scene:
        s = next(x for x in show.scenes if x.sid == a.scene)
        tmp = f"{HERE}/out/_{s.sid}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{HERE}/vo/{s.sid}.wav", "-af",
                        f"adelay={int(s.lead*1000)},apad=pad_dur={s.tail}", tmp], check=True)
        show.run(s.t0, s.t0 + s.dur, a.out or f"{HERE}/out/{s.sid}.mp4", audio=tmp, fps=a.fps)
    if a.range:
        show.run(a.range[0], a.range[1], a.out, fps=a.fps)
