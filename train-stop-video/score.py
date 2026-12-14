# Sound for the film: music bed (ducked under the voice) + sound effects on the same cues as the picture + narration.
#   python3 score.py   (needs build/narration48.wav; writes build/mix.wav, 48 kHz stereo)
import wave, math, os, numpy as np
import plan
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, 'build')
rng = np.random.default_rng(7)

def read(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1)
voice = read(os.path.join(B, 'narration48.wav'))
tl, shots = plan.load(); N = int(tl['duration'] * SR) + SR
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
music = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)

def env(n, a, r):
    e = np.ones(n, np.float32); na = min(n, int(a * SR)); nr = min(n - na, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[n - nr:] = np.linspace(1, 0, nr) ** 2
    return e
def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(sig) <= 0: return
    j = min(len(buf), i + len(sig)); buf[max(i, 0):j] += g * sig[max(0, -i):j - i]
def lp(x, k):  # one-pole low-pass, k in 0..1
    y = np.empty_like(x); s = 0.0
    for n in range(len(x)): s += k * (x[n] - s); y[n] = s
    return y
def tone(f, d, harm=(1,), decay=3.0):
    t = np.arange(int(d * SR)) / SR
    return sum(np.sin(2 * np.pi * f * h * t) / h for h in harm) * np.exp(-decay * t)

# --- music: Am F C G pad + soft plucked pulse, 96 bpm ---
beat = 60 / 96; bar = 4 * beat
chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = np.arange(N) / SR
for k in range(int(tl['duration'] / bar) + 2):
    ch = chords[k % 4]; t0 = k * bar; n = int(bar * SR * 1.15)
    t = np.arange(n) / SR; e = env(n, 0.6, 1.0)
    pad = sum(np.sin(2 * np.pi * mf(m) * t + 0.3 * np.sin(2 * np.pi * 0.2 * t)) + 0.3 * np.sin(2 * np.pi * mf(m) * 2.001 * t) for m in ch) / 3
    add(music, t0, (pad * e).astype(np.float32), 0.10)
    add(music, t0, (np.sin(2 * np.pi * mf(ch[0] - 12) * t) * e).astype(np.float32), 0.08)
    for q in range(8):
        m = ch[(q * 2) % 3] + (12 if q % 4 == 3 else 0)
        add(music, t0 + q * beat / 2, tone(mf(m), 0.6, (1, 2, 3), 7).astype(np.float32), 0.05)
# section energy: quieter for the hook tension and the pause card, fuller in the answer
sec_gain = np.ones(N, np.float32)
for s in tl['sections']:
    g = {'hook': 0.7, 'payoff': 1.25, 'cta': 1.1}.get(s['sec'], 1.0)
    sec_gain[int(s['start'] * SR):int(s['end'] * SR)] = g
for s in shots:
    if s['kind'] == 'pause': sec_gain[int(s['start'] * SR):int(s['end'] * SR)] = 0.25
# hook: low pulse drone
hk = tl['sections'][0]['end']; n = int(hk * SR); t = np.arange(n) / SR
add(music, 0, (np.sin(2 * np.pi * 55 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.6 * t)) * env(n, 1.0, 1.5)).astype(np.float32), 0.12)

# --- effects ---
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def whoosh(d=0.7):
    x = lp(noise(d), 0.08); n = len(x); e = np.sin(np.linspace(0, np.pi, n)) ** 2; return x * e * 2.5
def hiss(d=1.6):
    x = noise(d) - lp(noise(d), 0.3); return x * env(len(x), 0.05, d * 0.7) * 0.6
def thud():
    t = np.arange(int(0.5 * SR)) / SR; f = 90 * np.exp(-t * 6) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.3 * lp(noise(0.5), 0.05) * np.exp(-t * 20)).astype(np.float32)
def pop(): return (tone(1200, 0.08, (1,), 40) + tone(1800, 0.08, (1,), 60)).astype(np.float32) * 0.5
def chime(): return (tone(1046, 1.6, (1, 2.01, 3.02), 2.5) + tone(1318, 1.6, (1, 2.01), 2.5) * 0.7).astype(np.float32) * 0.4
def horn(d=1.4):
    t = np.arange(int(d * SR)) / SR; x = sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t) for f in (311, 370))
    return (lp(x.astype(np.float32), 0.12) * env(len(t), 0.05, 0.4) * 0.5)
def beep(): return (np.sin(2 * np.pi * 880 * np.arange(int(0.22 * SR)) / SR) * env(int(0.22 * SR), 0.01, 0.05)).astype(np.float32) * 0.5
def tick(): return (lp(noise(0.03), 0.6) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150)).astype(np.float32)

add(fx, 0.15, horn(), 0.9)
for s in tl['sections'][1:]: add(fx, s['start'] - 0.55, whoosh(), 0.35)
for s in shots:
    t0, b, k, p = s['start'], s['p']['beats'] + [s['dur']] * 4, s['kind'], s['p']
    ov = p.get('ov')
    if k == 'title': add(fx, t0 + 0.1, thud(), 1.0)
    if ov and ov[0] in ('stat', 'tag', 'q'): add(fx, t0 + 0.25, pop(), 0.6)
    if ov and ov[0] == 'stamp': add(fx, t0 + 0.5, thud(), 0.8); add(fx, t0 + 0.55, chime(), 0.8)
    if k == 'signal' and p['mode'] == 'spad': add(fx, t0 + b[1] + 1.3, thud(), 1.0)
    if k == 'pipe':
        m = p['mode']
        if m == 'pipe': add(fx, t0 + b[2] + 0.9, hiss(2.0), 0.5)
        if m == 'failsafe': add(fx, t0 + b[1] + 0.4, thud(), 0.5); add(fx, t0 + b[1] + 0.5, hiss(3.0), 0.6)
        if m == 'wave': add(fx, t0 + 0.8, hiss(3.5), 0.35); add(fx, t0 + b[1] + 0.6, thud(), 0.9)
    if k == 'platform' and p['mode'] == 'far': add(fx, t0 + 3.0, thud(), 0.7)
    if k == 'platform' and p['mode'] == 'approach': add(fx, t0 + b[3] + 1.6, chime(), 0.5)
    if k == 'pause':
        for q in range(int(s['dur'] / 0.5)): add(fx, t0 + q * 0.5, tick(), 0.5)
    if k == 'decisions':
        for q in range(20): add(fx, t0 + 0.4 + q * min(0.22, (s['dur'] - 1.2) / 20), pop(), 0.35)
    if k == 'choices':
        for q in range(3): add(fx, t0 + 0.6 + q * 0.6, pop(), 0.6)
    if k == 'alarm':
        a0, a1 = t0 + b[1] + 3.2, t0 + b[2] + 1.0; q = a0
        while q < a1: add(fx, q, beep(), 0.7); q += 0.45
        add(fx, a1, hiss(2.0), 0.5)
    if k == 'endcard': add(fx, t0 + 0.2, chime(), 0.6)

# --- duck music under the voice ---
a = np.abs(voice); blk = int(0.05 * SR); nb = len(a) // blk
lev = a[:nb * blk].reshape(nb, blk).max(1); speak = (lev > 0.02).astype(np.float32)
sm = np.zeros_like(speak); s_ = 0.0
for i, v in enumerate(speak): s_ += (0.35 if v > s_ else 0.08) * (v - s_); sm[i] = s_
duck = 1.0 - 0.6 * np.repeat(sm, blk); duck = np.pad(duck, (0, N - len(duck)), constant_values=1.0)
mus = music * duck * sec_gain
tail = int(2.5 * SR); mus[-tail:] *= np.linspace(1, 0, tail)
mix = voice * 1.0 + mus * 0.9 + fx * 0.5
L = mix + 0.15 * np.roll(mus, 480); R = mix + 0.15 * np.roll(mus, -480)
st = np.stack([L, R], 1); st /= np.abs(st).max() / 0.89
w = wave.open(os.path.join(B, 'mix.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print('mix', len(st) / SR, 's')
