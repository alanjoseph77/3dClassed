# The Hardest 30 Seconds of a Loco Pilot's Job

A 5 min 36 s, 1920×1080 YouTube explainer: how a loco pilot stops a 600-tonne passenger train with the engine at the stopping board.
Hook → why trains can't just stop → learning the road → signals (yellow, red, SPAD) → air brakes (fail-safe, brake in steps) →
the last 300 metres (pause & guess) → the answer → bonus: the alertness alarm → soft CTA (comment, next job, like).

**Watch:** `train-stop.mp4` · poster: `poster.jpg`

## How it's made (all in code, CPU only)
| Step | File | What it does |
|---|---|---|
| Narration | `lines.py`, `tts.py` | 60 lines read by Kokoro-82M (Apache-2.0, voice `am_michael`, speed 1.05) → `build/narration.wav` + `build/timeline.json` (start/end of every line) |
| Shot list | `plan.py` | which picture sits under which lines; shared by picture and sound so cuts and effects land on the words |
| Picture | `render.py` | pycairo at 30 fps: Ken Burns on stills from the Loco Pilot game (`stills/`, from `../train/train.html`), animated diagrams, section chip, progress bar with chapter ticks, burned-in captions |
| Sound | `score.py` | numpy music bed (Am–F–C–G pad + pluck pulse, ducked under the voice), horn, whooshes, air hiss, thuds, alarm beeps, chimes |
| Build | `build.sh [scale]` | parallel render → concat → two-pass loudnorm (−14 LUFS) + limiter → AAC 192k. `./build.sh 0.5` = 960×540 workprint (~1.5 min), `./build.sh` = master (~3 min on 4 cores) |

Rebuild from the saved narration: `./build.sh`. To change the words: edit `lines.py`, then
`python3 tts.py <model_quantized.onnx> <voices.bin> build` (model from `onnx-community/Kokoro-82M-v1.0-ONNX` on Hugging Face; voices.bin = npz of the voice `.bin` files reshaped to (-1,1,256)). Needs the Inter font installed (OFL).

## Checked
Picture and sound both 336.0 s; decodes with no errors; −14.5 LUFS integrated, true peak −1.4 dB; decoded frames viewed for every shot (contact sheet) plus close-ups.
**Not checked:** the mix was never listened to (no speakers here), and the narration wasn't speech-to-text checked.

## Honest notes
- The voice is AI (Kokoro). Say so in the YouTube description if the platform asks about synthetic voices.
- Figures are rounded, typical values (≈1 km stopping distance from 110 km/h, 5 kg/cm² brake pipe, 30 km/h platform entry); rules differ by railway and train.
- Station names are real places (Thane, Diva, Kalyan, Titwala); no railway logos, liveries or real train numbers.
