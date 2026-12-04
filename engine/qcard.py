"""QCard: a real practice question on screen, as the proof of a general claim about how questions are written.

    from engine.qcard import QCard
    # in setup(): lay it out once
    self.q = QCard(stem="A 54-year-old woman ... each time she breathes in.",
                   choices=["Acute pulmonary embolism", "Cardiac tamponade", ...], answer=1,
                   box=(700, 340, 1124, 520),
                   vitals=[("Pulse", "118/min"), ("BP", "96/60 mm Hg"), "ECG: sinus tachycardia"],
                   marks=[("systolic pressure falls 15 mm Hg", "pivot"), ("heart sounds are faint", "clue")],
                   ask="Which of the following is the most likely diagnosis?", accent=self.color)
    # in draw():
    self.q.draw(ui, t, t_in, mark_times=[26.6, (30.2, 0.5), None], t_answer=32.9, t_out=34.4, glow=glow)

What it does
- Layout happens once, in the constructor. The text always fits the box: the type starts at `size` and shrinks in
  half-pixel steps (choices go to two columns before the type shrinks) down to `min_size` (22 px: the stem is
  supporting evidence, the lit phrase is what the viewer reads). If it still does not fit, the constructor raises
  ValueError: give it a bigger box or a shorter stem. `rect` is the card actually used (it can be shorter than the box).
- draw(): the card rises in at t_in, the stem wipes on word by word behind a cursor (about 1.2 s), the vital signs,
  the question line and the choices follow. Each mark lights at its time: a highlight bar and an underline sweep
  across the phrase and the words turn brighter and heavier. An entry of mark_times is a time, a (time, sweep seconds)
  pair (use a long sweep to follow the narrator through a long phrase) or None (never lit). At t_answer the wrong
  choices dim, the right one turns GOOD and a tick draws on. t_out fades the card.
- A "\n" in the stem starts a new line (items often put the last finding in its own paragraph).
- marks = [(phrase, role), ...]: the phrase is looked up in the stem, then the question line, then the vitals.
  role is "pivot" (WARN), "clue" (the accent), "trap" (BAD), "good" (GOOD) or an (r, g, b) colour.
- mark_pos(i) -> (x, y, w, h) of the lit phrase, mark_segs(i) -> one rect per line, choice_pos(i) -> the choice row,
  rect -> the card. All in board coordinates at the card's resting place; lift(t, t_in, t_out) gives the few pixels
  the card is displaced while it rises in or leaves. leader(layer, i, x, y, k) draws a thin line from an outside
  label to mark i.
- Works on a U.Layer and on the Fix proxy of scenes s03-s06 (everything goes through the layer's own methods).
  Cost: about 1-2 ms per frame for a 60-word stem.
The question must be our own original item, in exam style, clinically correct. Never copy one."""
import skia
from engine import ui as U
from engine.ui import app, sm, pulse, mix, clamp, WHITE, INK, DIM, GOOD, BAD, WARN

ROLES = {"pivot": WARN, "clue": None, "trap": BAD, "good": GOOD}
STEM = (0.80, 0.84, 0.93)
PANEL = (0.030, 0.040, 0.075)
_TRAIL = ".,;:!?)"


def _wrap(tokens, x, w, sp, brk=()):
    """tokens [(text, width)] -> [(x, line, width)] and the number of lines. brk = word indexes that start a new line."""
    out, cx, line = [], x, 0
    for i, (_, ww) in enumerate(tokens):
        if cx > x and (cx + ww > x + w + 0.5 or i in brk):
            cx, line = x, line + 1
        out.append((cx, line, ww)); cx += ww + sp
    return out, line + 1


class QCard:
    def __init__(self, stem, choices, answer, box, vitals=(), marks=(), ask="Which of the following is the most likely diagnosis?",
                 size=28.0, min_size=22.0, accent=(0.45, 0.80, 1.0), label="Example question", cols=None):
        self.stem, self.choices, self.answer, self.box = stem, list(choices), int(answer), tuple(float(v) for v in box)
        self.vitals = [v if isinstance(v, (tuple, list)) else ("", v) for v in vitals]
        self.ask, self.accent, self.label = ask, tuple(accent), label
        self.marks = [(p, self._role(r)) for p, r in marks]
        if not 0 <= self.answer < len(self.choices):
            raise ValueError("QCard: answer must be an index into choices")
        self._find_marks()
        bx, by, bw, bh = self.box
        S = float(size); fit = None
        while S >= min_size - 1e-6 and fit is None:
            for nc in ((1, 2) if cols is None else (cols,)):
                lay = self._layout(S, nc)
                if lay is not None and lay["h"] <= bh + 0.5:
                    fit = lay; break
            if fit is None:
                S -= 0.5
        if fit is None:
            need = self._layout(min_size, 2 if cols is None else cols)
            raise ValueError(f"QCard: does not fit {bw:.0f}x{bh:.0f} at {min_size:.0f} px "
                             f"(needs about {need['h'] if need else float('nan'):.0f} px of height): enlarge the box or cut the stem")
        self.__dict__.update(fit)
        self.size = fit["S"]; self.rect = (bx, by, bw, fit["h"])

    # ------------------------------------------------------------------ setup helpers
    def _role(self, r):
        if isinstance(r, str):
            if r not in ROLES:
                raise ValueError(f"QCard: unknown mark role {r!r} (use {', '.join(ROLES)} or an rgb tuple)")
            return ROLES[r] or self.accent
        return tuple(r)

    def _find_marks(self):
        """Each mark -> ('stem' | 'ask' | 'vital', first word, last word) by matching the phrase against the words."""
        self.sw_, self.brk = [], set()                    # "\n" in the stem starts a new line (a new paragraph of the item)
        for para in self.stem.split("\n"):
            if self.sw_ and para.split():
                self.brk.add(len(self.sw_))
            self.sw_ += para.split()
        self.aw_ = self.ask.split() if self.ask else []
        self.where = []

        def find(words, phrase):
            pw = phrase.split(); n = len(pw)
            norm = lambda s: s.strip(_TRAIL + "(").lower()
            for i in range(len(words) - n + 1):
                if all(norm(words[i + j]) == norm(pw[j]) for j in range(n)):
                    return i, i + n - 1
            return None
        for phrase, _ in self.marks:
            hit = find(self.sw_, phrase)
            if hit:
                self.where.append(("stem",) + hit); continue
            hit = find(self.aw_, phrase)
            if hit:
                self.where.append(("ask",) + hit); continue
            for vi, (_, val) in enumerate(self.vitals):
                hit = find(val.split(), phrase)
                if hit:
                    self.where.append(("vital", vi) + hit); break
            else:
                raise ValueError(f"QCard: mark {phrase!r} is not in the stem, the question line or the vitals")

    def _layout(self, S, ncols):
        bx, by, bw, bh = self.box
        pad = S * 0.95; x0 = bx + pad; iw = bw - 2 * pad
        if iw < S * 8:
            return None
        L = dict(S=S, pad=pad, ncols=ncols)
        y = by + pad * 0.80
        # header
        hs = max(18.0, S * 0.66); L["hs"] = hs; L["head_y"] = y + hs * 0.80
        y += hs * 1.55; L["rule_y"] = y; y += S * 0.42
        # stem
        lh = S * 1.42; sp = U.measure(" ", S)
        lit = set()
        for (kind, *rest) in self.where:
            if kind == "stem":
                lit.update(range(rest[0], rest[1] + 1))
        toks = [(w, U.measure(w, S, weight=600 if i in lit else 500)) for i, w in enumerate(self.sw_)]
        pos, nl = _wrap(toks, x0, iw, sp, self.brk)
        base = y + S * 0.98
        L["words"] = [(w, px, base + ln * lh, ww) for (w, ww), (px, ln, _) in zip(toks, pos)]
        y = base + (nl - 1) * lh + S * 0.42
        # vitals: mono cells flowing in rows on a faint strip
        L["cells"] = []; L["strip"] = None
        if self.vitals:
            V = max(S * 0.84, min(21.0, S)); L["V"] = V
            y += S * 0.40; top = y; vp = V * 0.62; cx = x0 + vp; row = 0; rh = V * 1.62; gap = V * 1.5
            for lab, val in self.vitals:
                lw = U.measure(lab + " ", V, "mono") if lab else 0.0
                vw = U.measure(val, V, "mono", 600)
                if lw + vw > iw - 2 * vp:
                    return None
                if cx > x0 + vp and cx + lw + vw > x0 + iw - vp:
                    cx, row = x0 + vp, row + 1
                L["cells"].append((lab, val, cx, cx + lw, top + V * 1.14 + row * rh, vw)); cx += lw + vw + gap
            sh = (row + 1) * rh + V * 0.24; L["strip"] = (x0, top, iw, sh); y = top + sh
        # the question line
        L["askw"] = []
        if self.ask:
            y += S * 0.62
            toks = [(w, U.measure(w, S, weight=600)) for w in self.aw_]
            pos, nl = _wrap(toks, x0, iw, U.measure(" ", S, weight=600)); base = y + S * 0.80
            L["askw"] = [(w, px, base + ln * lh, ww) for (w, ww), (px, ln, _) in zip(toks, pos)]
            y = base + (nl - 1) * lh + S * 0.30
        # choices
        y += S * 0.52
        n = len(self.choices); rh = S * 1.60; chip = S * 1.16; tick = S * 1.2
        per = n if ncols == 1 else (n + 1) // 2
        colw = iw if ncols == 1 else (iw - S) / 2
        tw = [U.measure(c, S, weight=600) for c in self.choices]
        if max(tw) + chip + S * 0.5 + tick > colw:
            return None
        L["rows"] = []
        for i, c in enumerate(self.choices):
            col, r = divmod(i, per)
            cx = x0 + col * (colw + S); cy = y + r * rh + rh / 2
            L["rows"].append(dict(text=c, letter=chr(65 + i), x=cx, cy=cy, chip=chip, tx=cx + chip + S * 0.42, tw=tw[i],
                                  rect=(cx - S * 0.30, cy - rh / 2 + 2, min(colw + S * 0.3, chip + S * 0.42 + tw[i] + tick + S * 0.6),
                                        rh - 4)))
        y += per * rh
        L["h"] = y + pad * 0.72 - by
        # mark geometry: one rect per line of the phrase
        L["segs"] = []
        for (kind, *rest) in self.where:
            if kind == "vital":
                vi, a, b = rest; lab, val, cx, vx, vy, vw = L["cells"][vi]; V = L["V"]
                ws = val.split(); pre = U.measure(" ".join(ws[:a]) + (" " if a else ""), V, "mono", 600)
                core = " ".join(ws[a:b + 1]).rstrip(_TRAIL)
                L["segs"].append([(vx + pre - 4, vy - V * 0.86, U.measure(core, V, "mono", 600) + 8, V * 1.18)])
                continue
            a, b = rest; words = L["words"] if kind == "stem" else L["askw"]; segs = []
            for i in range(a, b + 1):
                w, px, py, ww = words[i]
                if i == b:
                    ww = U.measure(w.rstrip(_TRAIL), S, weight=600)
                if segs and abs(segs[-1][1] - (py - S * 0.82)) < 1:
                    segs[-1][2] = px + ww + 4 - segs[-1][0]
                else:
                    segs.append([px - 4, py - S * 0.82, ww + 8, S * 1.14])
            L["segs"].append([tuple(s) for s in segs])
        tk = skia.Path(); tk.moveTo(-0.42, 0.02); tk.lineTo(-0.10, 0.34); tk.lineTo(0.46, -0.34)
        L["tick"] = tk
        return L

    # ------------------------------------------------------------------ geometry for outside labels
    def mark_segs(self, i):
        return list(self.segs[i])

    def mark_pos(self, i):
        s = self.segs[i]
        x0 = min(r[0] for r in s); y0 = min(r[1] for r in s)
        x1 = max(r[0] + r[2] for r in s); y1 = max(r[1] + r[3] for r in s)
        return (x0, y0, x1 - x0, y1 - y0)

    def choice_pos(self, i):
        return self.rows[i]["rect"]

    def lift(self, t, t_in, t_out=None):
        """vertical offset of the card at time t (it rises in from below and lifts slightly as it leaves)."""
        dy = (1 - app(t, t_in, 0.55)) * 28.0
        if t_out is not None:
            dy -= sm(t, t_out, t_out + 0.45) * 14.0
        return dy

    def alpha(self, t, t_in, t_out=None):
        a = app(t, t_in, 0.55)
        return a * (1 - sm(t, t_out, t_out + 0.45)) if t_out is not None else a

    def leader(self, layer, i, x, y, k=1.0, color=None, a=1.0, sw=1.5, seg=0, dy=0.0):
        """Thin line from an outside label at (x, y) to the nearest edge of mark i (segment `seg`), with a dot on the phrase."""
        if k <= 0 or a <= 0.003:
            return
        rx, ry, rw, rh = self.segs[i][seg]; ry += dy
        px = clamp(x, rx + 8, rx + rw - 8); py = ry if y < ry else ry + rh if y > ry + rh else ry + rh / 2
        color = color or self.marks[i][1]
        layer.line(x, y, px, py, color, a=a * 0.85, sw=sw, k=k)
        if k >= 0.98:
            layer.circle(px, py, 3.2, fill=color, a=a)

    # ------------------------------------------------------------------ drawing
    @staticmethod
    def _mt(m):
        if m is None:
            return None, 0.5
        if isinstance(m, (tuple, list)):
            return m[0], max(float(m[1]), 0.05)
        return m, 0.5

    def draw(self, layer, t, t_in, mark_times=(), t_answer=None, t_out=None, glow=None, a=1.0):
        A = a * self.alpha(t, t_in, t_out)
        if A <= 0.003:
            return
        S = self.size; x, y, w, h = self.rect; x0 = x + self.pad; iw = w - 2 * self.pad
        dy = self.lift(t, t_in, t_out)
        layers = [layer] + ([glow] if glow is not None else [])
        for L in layers:
            L.c.save(); L.c.translate(0, dy)
        try:
            self._draw(layer, glow, t, t_in, mark_times, t_answer, A, S, x, y, w, h, x0, iw)
        finally:
            for L in layers:
                L.c.restore()

    def _draw(self, layer, glow, t, t_in, mark_times, t_answer, A, S, x, y, w, h, x0, iw):
        acc = self.accent
        # ---- the card
        layer.rrect(x, y, w, h, 20, fill=PANEL, a=0.90 * A)
        layer.rrect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, 20, stroke=acc, sw=1.5, sa=0.42 * A)
        kh = app(t, t_in + 0.10, 0.6)
        layer.text(self.label.upper(), x0, self.head_y, self.hs, acc, a=A * kh, weight=600, track=self.hs * 0.20)
        layer.line(x0, self.rule_y, x0 + iw, self.rule_y, acc, a=0.40 * A, sw=1.5, k=app(t, t_in + 0.15, 0.9))
        if glow is not None:
            p = pulse(t, t_in + 0.15, 0.9)
            if p > 0:
                xe = x0 + iw * app(t, t_in + 0.15, 0.9)
                glow.line(max(x0, xe - 90), self.rule_y, xe, self.rule_y, acc, a=A * p * 0.8, sw=2)
        # ---- marks: how far each has swept (0..1) and the lit length in px
        prog = []
        for i in range(len(self.marks)):
            tm, d = self._mt(mark_times[i] if i < len(mark_times) else None)
            if tm is None or t <= tm:
                prog.append(0.0); continue
            hgt = clamp((t - tm) / d)
            prog.append(hgt if d > 0.9 else 1 - (1 - hgt) ** 2)      # long sweeps run evenly so they follow the voice
        any_lit = max(prog) if prog else 0.0
        for i, (phrase, colr) in enumerate(self.marks):
            if prog[i] <= 0:
                continue
            tm, d = self._mt(mark_times[i])
            total = sum(s[2] for s in self.segs[i]); run = prog[i] * total; done = 0.0
            flash = pulse(t, tm + d - 0.1, 0.8) if prog[i] >= 1 else 0.0
            for (sx, sy, sww, sh) in self.segs[i]:
                part = clamp((run - done) / sww) * sww; done += sww
                if part <= 0.5:
                    continue
                layer.rrect(sx, sy, part, sh, min(S * 0.2, part / 2), fill=colr, a=A * (0.20 + 0.10 * flash))
                uy = sy + sh - 2.0
                layer.line(sx + 3, uy, sx + max(part - 3, 3.5), uy, colr, a=A * 0.95, sw=2.4)
                if glow is not None:
                    if prog[i] < 1 and part < sww - 0.5:               # the bright front of the sweep
                        glow.line(max(sx + 3, sx + part - 46), uy, sx + part, uy, colr, a=A * 0.9, sw=3)
                    elif flash > 0:
                        glow.line(sx + 3, uy, sx + sww - 3, uy, colr, a=A * flash * 0.7, sw=3)
        # ---- stem: wipes on word by word behind a cursor
        n = len(self.words); p = clamp((t - (t_in + 0.20)) / 1.2); front = p * (n + 9)
        base_a = 0.94 - 0.20 * any_lit
        wl = [0.0] * n; wc = [None] * n
        for i, (kind, *rest) in enumerate(self.where):
            if kind != "stem" or prog[i] <= 0:
                continue
            segs = self.segs[i]; run = prog[i] * sum(s[2] for s in segs)
            for j in range(rest[0], rest[1] + 1):
                wd, px, py, ww = self.words[j]; off = 0.0
                for (sx, sy, sww, sh) in segs:                  # distance of this word along the phrase
                    if sy < py < sy + sh:
                        off += px - sx; break
                    off += sww
                wl[j] = clamp((run - off) / max(ww * 0.6, 1.0)); wc[j] = self.marks[i][1]
        for j, (wd, px, py, ww) in enumerate(self.words):
            ka = clamp((front - j) / 9.0)
            if ka <= 0:
                break
            yy = py + (1 - ka) * 7
            if wl[j] > 0:
                if wl[j] < 1:
                    layer.text(wd, px, yy, S, STEM, a=A * ka * base_a * (1 - wl[j]))
                layer.text(wd, px, yy, S, mix(wc[j], WHITE, 0.30), a=A * ka * wl[j], weight=600)
            else:
                layer.text(wd, px, yy, S, STEM, a=A * ka * base_a)
        if 0 < p < 1:
            j = int(clamp(front - 4.5, 0, n - 1)); wd, px, py, ww = self.words[j]
            layer.line(px + ww + 4, py - S * 0.78, px + ww + 4, py + S * 0.18, acc, a=A * 0.9, sw=2.2)
        # ---- vitals
        if self.strip:
            sx, sy, sw_, sh = self.strip; kv = app(t, t_in + 0.80, 0.5); V = self.V
            layer.rrect(sx, sy, sw_, sh, 10, fill=(1, 1, 1), a=0.055 * A * kv)
            layer.line(sx, sy + 9, sx, sy + sh - 9, acc, a=0.7 * A * kv, sw=2.5, k=kv)
            for ci, (lab, val, cx, vx, vy, vw) in enumerate(self.cells):
                kc = app(t, t_in + 0.85 + ci * 0.06, 0.45)
                if kc <= 0:
                    continue
                colr, lit = INK, 0.0
                for i, (kind, *rest) in enumerate(self.where):
                    if kind == "vital" and rest[0] == ci and prog[i] > 0:
                        colr, lit = mix(self.marks[i][1], WHITE, 0.3), prog[i]
                if lab:
                    layer.text(lab, cx, vy + (1 - kc) * 6, V, DIM, a=A * kc * (0.95 - 0.15 * any_lit), fam="mono")
                layer.text(val, vx, vy + (1 - kc) * 6, V, mix(INK, colr, lit), a=A * kc * (0.96 - 0.2 * any_lit * (1 - lit)),
                           fam="mono", weight=600)
        # ---- question line
        ka_ = app(t, t_in + 1.25, 0.5)
        for (wd, px, py, ww) in self.askw:
            layer.text(wd, px, py + (1 - ka_) * 8, S, WHITE, a=A * ka_ * 0.96, weight=600)
        # ---- choices, then the answer
        ans = app(t, t_answer, 0.5) if t_answer is not None else 0.0
        for i, r in enumerate(self.rows):
            kc = app(t, t_in + 1.38 + i * 0.07, 0.45)
            if kc <= 0:
                continue
            right = i == self.answer; cx = r["x"] + r["chip"] / 2; cy = r["cy"] + (1 - kc) * 8; rad = r["chip"] / 2
            dim = 1 - 0.58 * ans if not right else 1.0
            if right and ans > 0:
                rx, ry, rw, rh = r["rect"]
                layer.rrect(rx, ry, rw, rh, rh / 2, fill=GOOD, a=A * 0.10 * ans)
                layer.rrect(rx + 0.75, ry + 0.75, rw - 1.5, rh - 1.5, rh / 2, stroke=GOOD, sw=1.5, sa=A * 0.75 * ans)
                if glow is not None:
                    glow.rrect(rx, ry, rw, rh, rh / 2, stroke=GOOD, sw=2.5, sa=A * pulse(t, t_answer, 1.3))
                layer.circle(cx, cy, rad * (0.6 + 0.4 * ans), fill=GOOD, a=A * ans)
            layer.circle(cx, cy, rad - 0.75, stroke=mix(DIM, acc, 0.35), sw=1.5, a=A * kc * dim * (1 - ans if right else 0.9))
            lc = mix(INK, (0.03, 0.05, 0.08), ans) if right else INK
            layer.text(r["letter"], cx, cy + S * 0.25, S * 0.72, lc, a=A * kc * dim, weight=700, align="c")
            if right and ans > 0:
                if ans < 1:
                    layer.text(r["text"], r["tx"], cy + S * 0.34, S, INK, a=A * kc * (1 - ans))
                layer.text(r["text"], r["tx"], cy + S * 0.34, S, GOOD, a=A * kc * ans, weight=600)
                kt = app(t, t_answer + 0.18, 0.4)
                if kt > 0:
                    ts = S * 0.95; c = layer.c
                    c.save(); c.translate(r["tx"] + r["tw"] + S * 0.75, cy); c.scale(ts, ts)
                    layer.path(self.tick, GOOD, a=A, sw=3.2 / ts, k=kt)
                    c.restore()
                    if glow is not None:
                        g = glow.c; g.save(); g.translate(r["tx"] + r["tw"] + S * 0.75, cy); g.scale(ts, ts)
                        glow.path(self.tick, GOOD, a=A * pulse(t, t_answer + 0.18, 0.9), sw=3.2 / ts, k=kt)
                        g.restore()
            else:
                layer.text(r["text"], r["tx"], cy + S * 0.34, S, INK, a=A * kc * dim * 0.96)
