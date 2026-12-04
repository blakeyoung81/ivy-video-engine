# Scene brief: "The Switch" — Stevenson's Personalized Step 1 Pass Plan Film

You are animating scenes of a ~21-minute personalized USMLE Step 1 review film for Pass Plan student **Stevenson** in our Python engine (OpenGL HDR particles + Skia vector diagrams & typography). Narration is already recorded (`vo/sNN.json`); you write `scenes/sNN.py` timed to it.

Project root: `/Users/sep8/Desktop/Coding/YouTube-Classes/Stevenson-Step1-Point`
Python: `.venv/bin/python` from the project root.

## Read first
1. `AUTHORING.md` — full rule book (scene API, particles, camera `shots`, Ivy narrator, house style, "Show, don't tell", "Obsess over the small details").
2. `script.py` — your scene's narration and `[cN]` cue marks.
3. `engine/ui.py`, `engine/swarm.py` (note: `SW.NS = 3854` stars — one per graded attempt by Stevenson! — plus `SW.ND = 22000` dust), `engine/icons.py`, `engine/qcard.py`.
4. Reference scenes for quality bar: `scenes/s00.py`, `scenes/s01.py`, `../IM-Point-Of-It-All/scenes/s05.py` (QCard).

## Non-negotiable visual & quality rules
- **Show, don't tell.** Every sub-topic's main element is a LARGE animated Skia diagram drawn with paths/circles/arcs/lines showing the mechanism (overlapping bell curves with sliding cutoff, DNA runway with polymerase & lariat splicing, MHC I/II docking clasp with CD8/CD4, Hepatitis B serology timeline curves, brainstem/vascular cross-section, visual pathway with light rays, vascular smooth muscle NO→cGMP cascade, heart chambers with ASD shunt, CFTR chloride channel, menstrual hormone curves with LH surge, thyroid-adrenal feedback grid). Text is only the label on the picture.
- **Every named item gets its own small animated picture** (`engine/icons.py` or custom Skia line art drawn on with `k` and animated with `t`) arriving in the same beat as its label.
- **Original QCard example question** wherever the narration says "Watch it happen in a question", "Try one", "One for you", or "Your turn" — use `engine/qcard.py` `QCard` with 5 choices A–E, vitals/labs, deciding phrase lit via `marks` when spoken, then the right answer highlighted! Never copy from any bank or name any bank/exam company.
- **Camera `shots`**: Zoom onto each big diagram/panel one at a time (`self.shots`), then pull back to `None` in the last ~2.5s for a clean wide recap. Keep content inside x 96..1824, y 110..985, and off Ivy (`x 1590..1840, y 740..1012` when visible).
- **Particle swarm**: Key BOTH `stars` (using `SW.NS`, NOT hardcoded 497!) and `dust` (`SW.ND`) in `setup(self, sw)` within the first second, and re-key at major cues so particles actively illustrate the mechanism without obscuring text.
- **Performance**: Precompute heavy geometry in `setup()`; keep `draw()` well under 25 ms/frame.

## Mandatory verification before finishing
1. Run `.venv/bin/python check.py sNN` — must exit 0 with `ok` and fast frame time.
2. Run `ONLY=sNN .venv/bin/python render.py --still sNN@c1+1.5 sNN@c3+1.5 sNN@c5+1.5 sNN@c7+1.5` (covering 4–6 key cues + final recap) and **visually inspect the PNGs in `out/stills/` with `read_file`** to fix any overlap, clipping, overflow, or text behind Ivy!
3. Edit ONLY your assigned `scenes/sNN.py` file(s). Never modify `script.py`, `engine/`, or other scenes.
