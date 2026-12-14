"""The sound of Fluffy, synthesised on the film's clock (48 kHz stereo WAV): a soft plucked score in C major pentatonic,
birdsong, the sparrow's chirp, the chick's peeps, wing flutters, a falling whistle, the bush 'boing' and leaf rustle,
the gust, dandelion sparkles, the fluff 'fwoomp' and a lift-off swell.   python3 score.py out.wav"""
import sys, math
import numpy as np
SR = 48000; DUR = 16.0; N = int(SR * DUR)
L = np.zeros(N); Rch = np.zeros(N); rng = np.random.default_rng(3)
def put(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N or j <= 0: return
    s = sig[: j - i] * gain; L[i:j] += s * math.cos((pan + 1) * math.pi / 4); Rch[i:j] += s * math.sin((pan + 1) * math.pi / 4)
def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def pluck(f, dur=1.2, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) for k in range(5)); return s * env(n, 0.004, dur * 0.35)
def chirp(f0, f1, dur, shape=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / dur) ** shape
    ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.sin(np.pi * t / dur) ** 0.6
def noise(dur): return rng.standard_normal(int(dur * SR))
def lowpass(x, a): y = np.empty_like(x); acc = 0.0
def lp(x, k):   # one-pole low-pass, k in (0,1): smaller = darker
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
def lp_fast(x, k):   # vectorised approximation: moving average of length ~1/k
    m = max(1, int(1 / k)); c = np.cumsum(np.concatenate([[0], x])); y = (c[m:] - c[:-m]) / m; return np.concatenate([y, np.zeros(len(x) - len(y))])
NOTE = {'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'G4': 392.0, 'A4': 440.0, 'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'G5': 783.99, 'A5': 880.0, 'C3': 130.81, 'G3': 196.0, 'A3': 220.0, 'F3': 174.61, 'F4': 349.23}

# ---- score: a light plucked tune; it stumbles at the fall, hushes in the bush, and opens up at lift-off
beat = 0.375   # 160 bpm eighths
tune1 = ['E5', 'G5', 'A5', 'G5', 'E5', 'D5', 'E5', 'G5']          # 0-3 s: bright, perky
for i, n in enumerate(tune1): put(pluck(NOTE[n], 0.9, 0.45), 0.1 + i * beat, pan=0.2 * (-1) ** i, gain=0.16)
for i, n in enumerate(['C4', 'G3', 'A3', 'G3']): put(pluck(NOTE[n], 1.6, 0.3), 0.1 + i * beat * 2, pan=-0.2, gain=0.14)
put(pluck(NOTE['A5'], 0.5), 3.25, 0.2, 0.14); put(pluck(NOTE['C5'] * 1.06, 0.5), 3.6, -0.2, 0.12)        # hopeful
for i, n in enumerate(['G4', 'E4', 'D4', 'C4']): put(pluck(NOTE[n], 0.7, 0.35), 5.4 + i * 0.45, 0.0, 0.11)   # deflated
for i, n in enumerate(['C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'A5', 'C5' ]): put(pluck(NOTE[n], 1.4, 0.4), 8.6 + i * 0.16, 0.3 * ((i % 3) - 1), 0.1)   # rising arpeggio as the fluff puffs
tune2 = ['C5', 'E5', 'G5', 'A5', 'G5', 'E5', 'G5', 'C5', 'D5', 'E5', 'G5', 'A5', 'C5', 'A5', 'G5', 'E5']
for i, n in enumerate(tune2): put(pluck(NOTE[n] * (2 if i % 8 == 7 else 1), 1.0, 0.5), 10.0 + i * beat, 0.25 * (-1) ** i, 0.15)
for i, n in enumerate(['C3', 'G3', 'A3', 'F3', 'C3', 'G3']): put(pluck(NOTE[n], 2.4, 0.3), 10.0 + i * beat * 2, -0.25, 0.16)
for n, p in [('C4', -0.4), ('E4', 0.0), ('G4', 0.4), ('C5', 0.1)]: put(pluck(NOTE[n], 3.5, 0.35), 15.0, p, 0.12)   # final chord
# soft pad under the flight
n = int(6 * SR); t = np.arange(n) / SR; pad = sum(np.sin(2 * np.pi * NOTE[k] * t + i) for i, k in enumerate(['C4', 'G4', 'E5'])) * np.minimum(1, t / 1.5) * np.minimum(1, (6 - t) / 1.5) * 0.05
put(pad, 9.8, 0.0, 1.0)

# ---- birdsong ambience and the sparrow
for k in range(12): put(chirp(3200 + 600 * rng.random(), 4200 + 800 * rng.random(), 0.08), 0.2 + k * 1.2 + rng.random() * 0.5, rng.uniform(-0.8, 0.8), 0.025)
put(chirp(2600, 4200, 0.12), 0.25, 0.8, 0.12); put(chirp(3000, 4600, 0.1), 0.45, 0.4, 0.12); put(chirp(2800, 4000, 0.12), 0.7, -0.2, 0.1)   # sparrow zips past, right to left
put(chirp(2800, 4400, 0.1), 12.3, -0.5, 0.08); put(chirp(3000, 4600, 0.1), 12.55, -0.3, 0.08)
# ---- the chick
put(chirp(1800, 2600, 0.14), 1.75, 0.1, 0.12)                                   # determined peep
def flutter(t0, dur, rate, gain, pan=0.1):
    k = 0
    while k / rate < dur: put(lp_fast(noise(0.03), 0.2) * env(int(0.03 * SR), 0.002, 0.012), t0 + k / rate, pan, gain); k += 1
flutter(2.2, 0.95, 14, 0.18); flutter(3.2, 1.75, 22, 0.25)                    # practice wiggle, then frantic flapping
put(chirp(2400, 600, 0.7, 0.8) * 0.8, 4.3, 0.0, 0.16)                           # falling whistle
n = int(0.6 * SR); t = np.arange(n) / SR; boing = np.sin(2 * np.pi * np.cumsum(140 + 260 * np.exp(-t * 6) * (1 + 0.3 * np.sin(t * 60))) / SR) * env(n, 0.003, 0.25)
put(boing, 5.0, 0.0, 0.35)
put(lp_fast(noise(0.9), 0.08) * env(int(0.9 * SR), 0.01, 0.3), 5.0, 0.1, 0.5)   # leaf rustle
put(chirp(1700, 1100, 0.35, 1.5), 6.3, 0.0, 0.1)                                # sad peep
put(chirp(1500, 3000, 0.12), 8.65, 0.0, 0.12)                                   # "huh?"
n = int(0.6 * SR); t = np.arange(n) / SR; fw = lp_fast(noise(0.6), 0.03) * np.sin(np.pi * t / 0.6) ** 2; put(fw, 8.7, 0.0, 0.9)   # the fluff 'fwoomp'
put(chirp(2000, 3600, 0.12), 10.7, 0.1, 0.12); put(chirp(2200, 3800, 0.1), 10.9, 0.1, 0.11)   # happy peeps
k = 0
while 12.2 + k / 3.2 < 15.6: put(lp_fast(noise(0.08), 0.12) * env(int(0.08 * SR), 0.005, 0.03), 12.2 + k / 3.2, 0.2, 0.2); k += 1   # steady wingbeats
# ---- the gust and the seeds
n = int(8.5 * SR); t = np.arange(n) / SR
gust = lp_fast(noise(8.5), 0.01) * np.minimum(1, t / 1.0) * (1 - 0.55 * np.clip((t - 5.5) / 3, 0, 1)) * (0.8 + 0.2 * np.sin(t * 1.7))
put(gust, 6.9, -0.3, 1.6); put(lp_fast(noise(8.5), 0.012) * np.minimum(1, t / 1.0) * 0.8, 6.9, 0.4, 1.0)
for k in range(18): put(pluck(NOTE['C5'] * 2 ** (rng.integers(0, 3)) * [1, 1.25, 1.5][k % 3], 0.4, 0.2), 7.2 + k * 0.17 + rng.random() * 0.05, rng.uniform(-0.6, 0.6), 0.035)   # seed sparkle

mix = np.stack([L, Rch], 1)
peak = np.abs(mix).max(); mix = mix / peak * 0.7                                 # headroom: peaks at -3 dBFS before encoding
pcm = (mix * 32767).astype('<i2')
import wave
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', sys.argv[1], f'{DUR}s', 'peak before normalise', round(float(peak), 3))
