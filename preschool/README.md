# IvySprouts Preschool Episode Template (`preschool/`)

This folder is a complete, working preschool episode (**"First, Next & Last with Ivy!"**) that reuses the shared `../engine` and `../assets` (Ivy the mascot!) from the root repo.

## How to Make Your Next Preschool Episode
1. **Copy this folder** and give it a new name (e.g., `preschool-ep02-before-and-after/` or `preschool-ep03-same-and-different/`).
2. **Edit `script.py`** with your new lesson's narration and `[c1]`, `[c2]` visual cues.
3. **Edit `scenes/s00.py` ... `s03.py`** (or ask your AI assistant to animate your new `script.py` following `../AUTHORING.md`).
4. **Run**:
   ```bash
   ../.venv/bin/python tts.py
   bash build.sh 6
   ```
Your finished 1080p 60 fps video lands in `out/IvySprouts-First-Next-Last.mp4` (plus exact timed subtitles in `out/captions.srt`)!
