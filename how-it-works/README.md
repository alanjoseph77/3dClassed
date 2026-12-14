# How It Works — explainer series

Short 16:9 YouTube explainers made entirely in code: AI narration, animated diagrams, burned-in captions, a coded music bed and sound effects.

| Episode | Topic | Video |
|---|---|---|
| 1 | What happens in the 2 seconds after you scan a UPI QR code | `ep01-upi/ep01-upi.mp4` |
| 2 | How a lift stops exactly at your floor | `ep02-lift/ep02-lift.mp4` |
| 3 | Who decides when the light turns green? | `ep03-signals/ep03-signals.mp4` |
| 4 | How does a fridge make things cold? | `ep04-fridge/ep04-fridge.mp4` |
| 5 | How does your phone find you offline? | `ep05-gps/ep05-gps.mp4` |
| 6 | How does a microwave heat your food? | `ep06-microwave/ep06-microwave.mp4` |
| 7 | How does a touchscreen feel your finger? | `ep07-touch/ep07-touch.mp4` |
| 8 | How do headphones cancel noise? | `ep08-anc/ep08-anc.mp4` |
| 9 | What is inside your phone battery? | `ep09-battery/ep09-battery.mp4` |

## Make a new episode
1. Copy an episode folder (e.g. `ep01-upi/` → `ep02-lift/`), empty its `build/`.
2. Write `lines.py`: `LINES` (section id, sentence), `SECTIONS` (id → on-screen chapter title), `TITLE` (3 lines for the title card after the hook). The first section must be `hook`.
3. Narrate: `python3 kit/tts.py ep02-lift <model_quantized.onnx> <voices.bin>` → `build/narration.wav` + `build/timeline.json`.
   Model: Kokoro-82M (Apache-2.0), `onnx-community/Kokoro-82M-v1.0-ONNX` on Hugging Face (`pip install kokoro-onnx`); `voices.bin` is an npz of the voice `.bin` files reshaped to (-1,1,256). `VOICE=am_michael SPEED=1.0` by default.
4. Write `episode.py`: `SPEC` (which diagram sits under which narration lines), the diagram functions in `DRAW`, `CUES(shots)` for sound effects, optional `CAPTION_SUBS` (e.g. "fifty rupees" → "₹50" in captions).
5. Before narration is ready, `python3 kit/preview.py <ep> sheet.png` draws every scene with stand-in timings (6 s per line).
6. Check frames: `python3 kit/render.py ep02-lift --scale 0.5 --at 42 --png f.png`; workprint: `kit/build.sh ep02-lift 0.5`; master: `kit/build.sh ep02-lift`.

`kit/core.py` holds the shared pieces: drawing helpers, title/comment/choices/next-episode/end cards, section chip, progress bar with chapter ticks, captions, crossfades and the frame loop. `kit/score.py` mixes voice, ducked music and effects; `kit/build.sh` renders in parallel and masters to −14 LUFS.

Needs: python3 with pycairo, numpy, pillow, soundfile; ffmpeg; the Inter font (OFL) installed. Rules: no brand logos or app names; real institutions may be named as facts; facts are rounded and stated as typical.
