# Authoring a scene

The video: "The Border" (Step 2 CK internal medicine: asthma, COPD, lung cancer, HIV, travel infections, overdose, clinic), ~21 min, 1920x1080 @ 60 fps,
rendered by our own Python engine: OpenGL shaders (nebula background, HDR particles, bloom, tone mapping) + Skia
(all text and diagrams). Narration is already recorded; scenes are timed to it.

Read first: `script.py` (narration with [cN] cue marks), `render.py` (class Scene), `engine/ui.py` (drawing API),
`engine/swarm.py` (particles), and the finished examples `scenes/s01.py`, `scenes/s02.py`.
Python: `.venv/bin/python` from the project root `~/Desktop/Coding/YouTube-Classes/IM-PulmID-Point`.

## A scene file: scenes/sNN.py
```python
from render import Scene
from engine import ui as U
from engine.ui import W, H, sm, app, pulse, ease, back, mix, WHITE, INK, DIM, GOOD, BAD, WARN
from engine import swarm as SW
class S(Scene):
    tail = 0.8                      # seconds held after narration ends
    def setup(self, sw): ...        # add particle keyframes (absolute times via self.at(...)), precompute geometry
    def draw(self, t, ui, glow): ...  # t = seconds from scene start; called 60x per second
```
- `self.c('c2', 0.3)` = scene time of cue c2 + 0.3 s. `self.word('creatinine')` = when that word is spoken (nth=2 for
  the second time). `self.dur`, `self.color` (chapter accent), `self.words`. Print the cue times you need with:
  `.venv/bin/python -c "import json;m=json.load(open('vo/s09.json'));print(m['cues']);print([(w['w'],round(w['s'],1)) for w in m['words']])"`
  (add 0.35 s lead to those raw times; self.c / self.word already include it).
- `ui` = crisp layer, `glow` = emissive layer that blooms (use for thin bright strokes, pulses, traces, key numbers'
  halos; never body text). Same API on both (class Layer in engine/ui.py): text, rise, para, rrect, panel, circle, line,
  poly, path, arc, arrow, bar, chip, kicker. Text y is the BASELINE. `max_w=` shrinks a line to fit.
- Animation idiom: `k = app(t, t0, 0.5)` (0→1 ease-out from t0), `sm(t, a, b)` smoothstep, `pulse(t, t0, 0.6)`.
  Elements fade/rise in when the narrator reaches them, stay lit while discussed, then dim to ~0.35 (do not vanish)
  so the board builds up; in the last ~1.5 s everything returns to full brightness as a recap.
- The frame fades in/out by itself at scene boundaries (0.45 s). The progress rail (y≈1034) and chapter label
  (top-left, y≈70, x 96–520) are drawn by the engine: keep your content inside x 96..1824, y 110..985.

## Particles (engine/swarm.py)
One swarm lives through the whole film: 497 "stars" (one per practice question; slice SW.S) + 22,000 dust (SW.D).
In `setup` add keyframes in time order, all inside your scene's time span:
`sw.key(self.at('c1', 0.2), dur=1.8, stars=<[497,2] array | f(t) | None>, dust=<[22000,2] | f(t) | None>, scol=(r,g,b),
dcol=..., ssize=..., dsize=..., stag=0.5, wob=<px of idle drift>, order=<[N] 0..1 launch order>)`. None = hold.
Colours are HDR (stars ~ (1.5..3), dust ~ (0.1..0.6)); sizes: stars 4–7, dust 1–2.5. Per-particle arrays are allowed.
Generators: cloud, grid_pts, blocks, rect_pts, ring, disc, path_pts, flow (particles streaming along a path, e.g.
blood round a circuit), galaxy, text_pts, from_mask (any Skia drawing -> points), person_draw.
Every scene must key BOTH stars and dust within its first second (they arrive from wherever the previous scene left them)
and should keep them moving: re-key every 5–12 s so the particles illustrate what is being said (form an organ outline,
flow through a pipe, pile into bars, gather on the right answer). Set `trail = 0.5..0.8` on the class for streaks when
particles flow. Do not let bright particles sit behind text: move them to free space or dim them (dcol 0.05, ssize 3).

## House style (the director's rules; all are checked before delivery)
1. Animate everything, every second. Nothing static for more than ~3 s: draw lines on, count numbers up, pulse the item
   being spoken, flow particles, sweep traces. No emoji, no stock icons: draw diagrams with Skia paths.
2. Timing: every label must be readable: on screen at least 0.45 s + 0.27 s per word. Show an item when the narrator
   says it (not seconds before), never after the narrator has moved on.
3. Text always fits: use max_w / para; minimum 24 px; body 28–40; headings 56–90. Check for overlaps in stills.
4. Extreme detail is the brief: the screen may carry more than the narration (thresholds, doses, look-alikes, the trap
   answer) as small precise annotations, but every on-screen fact must be correct and current US practice and must not
   contradict the narration. Check anything you add with `shelf query internal_medicine "<question>" 4` (a local textbook
   search; `shelf help`). Never mention or cite it. Never name any book, question bank or exam company; say "practice forms".
5. Colour: `self.color` accent; GOOD = the right move; BAD = the trap / what kills; WARN = the deciding finding.
   Fonts: sans (Avenir Next) for everything, `fam="serif", italic=True` (Baskerville) for the few emotional lines,
   `fam="mono"` for lab values and numbers in tables.
6. Performance: precompute in setup(); draw() must stay under ~25 ms. No from_mask/text_pts/large numpy in draw().

## Verify (required before you finish)
- `.venv/bin/python check.py sNN` → must print ok (runs the whole scene without the GPU).
- `ONLY=sNN .venv/bin/python render.py --still sNN@c1+1.5 sNN@c3+2 sNN:40.0` → PNGs in out/stills/ (960 px previews; add
  --full for 1080p). LOOK at them with the Read tool at 6+ moments including the final recap state; fix overlap,
  overflow, clutter, dead empty areas, anything static, anything unreadable. Iterate until it looks like a finished
  premium film frame at every cue. Edit only your own scenes/sNN.py files (not the engine, script or other scenes); if
  you need an engine helper, write it inside your scene file.

## Camera (added 2026-12-03)
A scene can zoom its board onto what is being discussed, so the viewer sees one big picture at a time instead of a
whole dense board. Set `shots` in `setup` (or as a class attribute): `self.shots = [(self.c('c1'), (x, y, w, h)),
(self.c('c2'), (x2, y2, w2, h2)), ..., (self.dur - 2.6, None)]`. Each entry starts a 1.1 s glide (`shot_dur`) to that
board rectangle, fitted into the window `safe = (60, 105, 1500, 985)` (left of the narrator); `None` = the whole board.
Everything the scene draws (ui, glow, particles) moves with the camera; the progress rail, chapter label and narrator
do not. Draw exactly as before, in board coordinates. Zoom is capped at 2.8x. Keep shots at least 1.3 s apart.
Override `cam(self, t)` -> (zoom, tx, ty) for anything fancier.

## The narrator (added 2026-12-03)
Ivy (the mascot, `engine/ivy.py`) narrates the film: he stands at the bottom right (`ivy_at = (1712, 1012, 270)`: feet
centre x, feet y, height; he covers roughly x 1590..1840, y 740..1012) with his mouth moving to the narration. In a
scene with `shots` he is shown while the camera is zoomed in and steps out on wide shots; in a scene without shots he
is always shown. Override per scene with `ivy_at`, `ivy_pose` (ivy_point | ivy_explain | ivy_thumb | ivy_peace),
`ivy_show = 0/1`, or `def ivy(self, t)` returning dict(x, bottom, h, a, pose). Nothing important may sit behind him
while he is visible: check in stills.

## Show, don't tell (Blake's review of the first cut, 2026-12-03)
"When explaining the actual topics it'd be helpful to see a real picture. I love the diagrams: those stick with me.
Show, not tell. Better to stay less busy while being more animated than to have tons of text on the screen."
So: each sub-topic's main element is a real picture (the organ, the vessel, the cell, the trace, the mechanism), drawn
large with Skia paths and animated to show what happens (flow stops, a tube blocks, cells break, a curve bends). Text
is the label on the picture: the diagnosis, the deciding finding, the move. A fact that is not narrated and not on the
picture is usually cut. At most ~25 words lit in the frame at once; nothing under 26 px at the size it is seen.

## Obsess over the small details (Blake's review of the second cut, 2026-12-03)
"You're not obsessing enough over insanely small details. You need to go the extra mile in your animation."
Two rules follow, and both are part of every scene brief from now on:

1. **Every named thing gets its own picture, at the moment it appears.** If a list, bar chart, table or ladder names
   things (organ systems, diseases, drugs, tests), each row has a small drawn, animated picture beside its label that
   arrives in the same beat as the row (same stagger, same cue), never a bare word. "There's no reason not to, so you
   should do it." Use `engine/icons.py` (`icon(layer, name, cx, cy, size, color, a, k, t)`: line art that draws on with
   `k` and keeps moving with `t`); add a new icon there when a row has none. Before finishing a scene ask of every
   label: could a picture sit next to this? If yes, it does.
2. **A vague point gets a real example on screen.** When the narration makes a general claim about questions ("the
   diagnosis is hidden", "the deciding finding is in the last line", "two answers are both true"), show an actual
   practice question that does exactly that: the full stem, the vital signs and labs, the answer choices, with the
   phrase the narrator means lit up as it is said, then the right answer. Use `engine/qcard.py` (`QCard`). The question
   is our own original item written in exam style (never copied from a practice form, book or bank), checked for
   correct current practice like every other on-screen fact. It may stay on screen as small text while the narrator
   talks: it is the proof, not something the viewer must read in full; the lit phrase is what they read.

Then the usual pass, done properly: look at every still at full size and fix anything a careful viewer would notice
(an icon 3 px off its row, a label that pops while its neighbours fade, a line that ends before its arrowhead, uneven
gaps, a number that does not count up, a pause where nothing moves).
