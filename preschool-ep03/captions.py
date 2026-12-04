"""Exact captions from the narration: out/timeline.json + vo/<scene>.json word times -> out/captions.srt.
Upload it in YouTube Studio (Languages -> Upload manual -> With timing -> Publish); it reads better than auto-captions
and gives search the real words. No API, no cost."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
MAXC, LINE, ORPHAN = 84, 44, 16      # characters per caption, per line, and the shortest caption allowed to stand alone


def L(ws):
    return len(" ".join(w["w"] for w in ws))


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build():
    T = json.load(open(f"{HERE}/out/timeline.json")); cues = []
    for sc in T["scenes"]:
        words = json.load(open(f"{HERE}/vo/{sc['id']}.json"))["words"]; off = sc["t0"] + sc["lead"]; segs, cur = [], []
        for w in words:
            if cur and w["s"] - cur[-1]["e"] > 0.8:                      # a real pause ends the caption
                segs.append(cur); cur = []
            if cur and L(cur + [w]) > MAXC:                              # too long: break at the last comma if there is one
                k = max((i for i, x in enumerate(cur) if x["w"][-1] in ",;:" and L(cur[:i + 1]) > 30), default=None)
                if k is None: segs.append(cur); cur = []
                else: segs.append(cur[:k + 1]); cur = cur[k + 1:]
            cur.append(w)
            if w["w"][-1] in ".?!" and L(cur) > 30:                      # end of a sentence
                segs.append(cur); cur = []
        if cur: segs.append(cur)
        i = 1
        while i < len(segs):                                             # no one-word orphans
            if L(segs[i]) < ORPHAN and L(segs[i - 1]) + L(segs[i]) < 96 and segs[i][0]["s"] - segs[i - 1][-1]["e"] < 0.8:
                segs[i - 1] += segs.pop(i)
            else: i += 1
        for s in segs:
            ws = [w["w"] for w in s]; txt = " ".join(ws)
            if len(txt) > LINE:                                          # two balanced lines
                k = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
                txt = " ".join(ws[:k]) + "\n" + " ".join(ws[k:])
            cues.append((off + s[0]["s"], off + s[-1]["e"], txt))
    out = []
    for i, (a, b, t) in enumerate(cues):
        b = max(b + 0.25, a + 1.0)
        if i + 1 < len(cues): b = min(b, cues[i + 1][0] - 0.02)
        out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n")
    open(f"{HERE}/out/captions.srt", "w").write("\n".join(out))
    return len(cues)


if __name__ == "__main__":
    print(build(), "captions -> out/captions.srt")
