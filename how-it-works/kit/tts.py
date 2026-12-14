"""Narration: Kokoro (open model, Apache-2.0) voice for every line -> narration.wav + timeline.json (start/end of
each line and section). Pauses: 0.35 s between lines, 0.9 s between sections, 2.2 s for the title card after the hook.
   python3 kit/tts.py <episode dir> <model.onnx> <voices.bin>   (writes <episode>/build)"""
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import os
sys.path.insert(0, sys.argv[1]); from lines import LINES, SECTIONS
ep, model, voices = sys.argv[1:4]; out = os.path.join(ep, "build")
k = Kokoro(model, voices); SR = 24000
VOICE, SPEED = os.environ.get('VOICE', 'am_michael'), float(os.environ.get('SPEED', '1.0'))
t = 0.6; parts = [np.zeros(int(0.6 * SR))]; tl = []; prev = None
for i, (sec, text) in enumerate(LINES):
    gap = 0.0 if prev is None else (0.9 if sec != prev else 0.35)
    if prev == 'hook' and sec != 'hook': gap = 2.4            # the title card sits here
    parts.append(np.zeros(int(gap * SR))); t += gap
    s, sr = k.create(text, voice=VOICE, speed=SPEED, lang='en-us'); assert sr == SR
    s = s / max(1e-6, np.abs(s).max()) * 0.8
    tl.append({'i': i, 'sec': sec, 'text': text, 'start': round(t, 3), 'end': round(t + len(s) / SR, 3)}); parts.append(s); t += len(s) / SR; prev = sec
    print(f'{i:02d} {sec:8s} {t:7.2f}s', flush=True)
parts.append(np.zeros(int(2.5 * SR))); t += 2.5
sf.write(f'{out}/narration.wav', np.concatenate(parts), SR)
secs = []
for sec in dict.fromkeys(l['sec'] for l in tl):
    ls = [l for l in tl if l['sec'] == sec]; secs.append({'sec': sec, 'title': SECTIONS[sec], 'start': ls[0]['start'], 'end': ls[-1]['end']})
json.dump({'duration': round(t, 3), 'lines': tl, 'sections': secs}, open(f'{out}/timeline.json', 'w'), indent=1)
print('total', round(t, 1), 's')
