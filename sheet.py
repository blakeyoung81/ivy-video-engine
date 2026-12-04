"""sheet.py s09 [s10 ...] -> out/sheets/<sid>.jpg : a contact sheet of the scene at each cue (+2.2 s) and near its end."""
import os, sys
os.environ.setdefault("ONLY", ",".join(sys.argv[1:]))
from PIL import Image, ImageDraw
from render import Show, W, H, HERE
show = Show(); os.makedirs(f"{HERE}/out/sheets", exist_ok=True)
for s in show.scenes:
    if s.sid not in sys.argv[1:]:
        continue
    ts = [1.6] + [v + 2.2 for k, v in sorted(s.cues.items(), key=lambda x: x[1])] + [s.dur - 1.0]
    ts = [min(t, s.dur - 0.6) for t in ts]
    cols = 3; rows = (len(ts) + cols - 1) // cols; tw, th = 640, 360
    im = Image.new("RGB", (cols * tw, rows * th)); d = ImageDraw.Draw(im)
    for i, t in enumerate(ts):
        show.R and show.R.reset_trails()
        for k in range(14, 0, -1):
            show.frame(max(0, s.t0 + t - k / 60))
        fr = Image.frombytes("RGB", (W, H), show.frame(s.t0 + t)).resize((tw, th), Image.LANCZOS)
        im.paste(fr, ((i % cols) * tw, (i // cols) * th)); d.text(((i % cols) * tw + 6, (i // cols) * th + 4), f"{s.sid} {t:.1f}s", fill=(255, 255, 0))
    im.save(f"{HERE}/out/sheets/{s.sid}.jpg", quality=82); print("sheet", s.sid, len(ts))
