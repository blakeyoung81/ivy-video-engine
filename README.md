# Ivy Video Engine (OpenGL + Skia + Procedural Music + Lip-Synced Mascot)

A 100% Python, code-driven 1080p 60 fps animated video engine:
- **OpenGL GPU shaders** (`engine/gl.py`, `engine/swarm.py`): nebula backgrounds, thousands of HDR blooming particles, trails, and tone mapping.
- **Skia vector graphics** (`engine/ui.py`, `engine/icons.py`, `engine/qcard.py`): razor-sharp typography, animated diagrams, camera zoom shots (`self.shots`), and interactive quiz cards.
- **Lip-synced animated mascot** (`engine/ivy.py`, `assets/`): phoneme-driven mouth animation (`espeak-ng` + ElevenLabs timestamps), eye blinks, breathing, and head nods.
- **Procedural music & sound design** (`music.py`): numpy/scipy synthesized pads, piano, plucks, drums, chimes, whooshes, and automatic speech-ducked mastering (`-15 LUFS`).
- **Automated captions** (`captions.py`): generates exact-timed `out/captions.srt` from narration word timestamps.

Example output built with this exact repo:
https://www.youtube.com/watch?v=9-UiN-p69iI

---

## Quick Start (macOS / Linux)

### 1. Prerequisites
- Python 3.11+
- `ffmpeg` and `espeak-ng` (`brew install ffmpeg espeak-ng`)
- An **ElevenLabs API key** (`export ELEVENLABS_API_KEY="your_key"`)

### 2. Install dependencies
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 3. Record narration, test a scene, and render
```bash
# 1. Record narration with word-level timestamps -> vo/sNN.wav + vo/sNN.json
.venv/bin/python tts.py

# 2. Fast CPU sanity check (verifies draw speed < 25 ms/frame, no crashes)
.venv/bin/python check.py s00

# 3. Render preview stills at specific cues -> out/stills/*.png
ONLY=s00 .venv/bin/python render.py --still s00@c1+1.5 s00@c3+2.0

# 4. Build the full 1080p 60 fps film (timeline -> music -> parallel render -> mux)
bash build.sh 6

# 5. Generate exact timed YouTube captions -> out/captions.srt
.venv/bin/python captions.py
```

---

## How to Adapt This Engine for Preschool Videos

You do **not** need to rewrite the rendering engine — just swap the content layer:

### 1. Write your preschool script (`script.py`)
- Replace `CHAPTERS` with bright, playful colors (e.g., sunny yellow `(1.0, 0.85, 0.25)`, sky blue `(0.35, 0.80, 1.0)`, berry pink `(1.0, 0.45, 0.72)`, grass green `(0.40, 0.90, 0.45)`).
- Replace `SCENES` with short, joyful 20–45 second scenes (letters, phonics, counting, shapes, colors, animals, bedtime stories).
- Place `[c1]`, `[c2]`, `[c3]` cue markers right before every visual beat (e.g. `"[c1] Look! Three red apples! [c2] Let's count them together: one, two, three!"`).

### 2. Pick a warm, friendly narrator voice (`tts.py`)
- Change `VOICE = "..."` in `tts.py` to any warm, expressive ElevenLabs voice ID.
- Adjust `"speed": 0.90` in `voice_settings` for slower, clearer preschool pacing.

### 3. Swap or keep the mascot (`assets/` + `engine/ivy.py`)
- Keep Ivy the sprout mascot, **or** drop in your own transparent PNG character poses (`assets/<pose>.png`) and update `assets/ivy_manifest.json` with each pose's eye centers (`eyes`) and mouth center (`cx`, `cy`, face skin hex `col`).
- Tip: `engine/ivy.py` automatically handles blinking, breathing, swaying, and lip-syncing to whatever words are in `script.py`!

### 4. Make the music bright & playful (`music.py`)
- Update `SEC` in `music.py` to match your new `CHAPTERS` IDs.
- Use major progressions (`["I", "IV", "V", "I"]` or `["I", "V", "vi", "IV"]`), higher keys (`key=60..67`), bouncy plucks (`pluck=1.0`), and cheerful tempos (`bpm=92..112`).

### 5. Animate big, simple visuals (`scenes/sNN.py`)
- Read `AUTHORING.md` for the full drawing API (`ui.circle`, `ui.rrect`, `ui.path`, `ui.text`, `ui.rise`, `glow.*`, and `SW.text_pts` / `SW.ring` / `SW.disc` particles).
- For preschool: use **giant fonts (80–200 px)**, **1–3 big objects on screen at a time**, playful bouncing motion (`math.sin(t * 4)`), and let the OpenGL particle swarm form giant glowing letters (`SW.text_pts("A", 360, ...)`), stars, rainbows, or counting dots!
- If you use an AI coding assistant (like Antigravity / Claude Code), simply give it `AUTHORING.md` + your new `script.py` and ask it to animate each `scenes/sNN.py` and visually inspect the stills in `out/stills/`.

### 6. Render & export
- Update the output filename in `build.sh` (line 17) and run `bash build.sh 6`.
