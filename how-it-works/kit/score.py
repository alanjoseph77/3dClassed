# Sound for an episode: music bed ducked under the voice + effects from episode.CUES + narration -> build/mix.wav (48 kHz stereo)
#   python3 kit/score.py <episode>
import os, sys, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
SR = 48000; rng = np.random.default_rng(7)
tl, shots, lines, epi, _ = core.load_episode(sys.argv[1]); B = os.path.join(core.EP, 'build')

def read(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1)
N = int(tl['duration'] * SR) + SR
voice = read(os.path.join(B, 'narration48.wav')); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
def lp(x, k):
    y = np.empty_like(x); s = 0.0
    for n in range(len(x)): s += k * (x[n] - s); y[n] = s
    return y
def tone(f, d, harm=(1,), decay=3.0):
    t = np.arange(int(d * SR)) / SR
    return (sum(np.sin(2 * np.pi * f * h * t) / h for h in harm) * np.exp(-decay * t)).astype(np.float32)
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)

# music: Dm Bb F C pad + pluck pulse at 100 bpm (bright but calm)
beat = 0.6; bar = 4 * beat; mf = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = getattr(epi, 'CHORDS', [(50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55)])
for k in range(int(tl['duration'] / bar) + 2):
    ch = chords[k % len(chords)]; t0 = k * bar; n = int(bar * SR * 1.15); t = np.arange(n) / SR; e = env(n, 0.6, 1.0)
    pad = sum(np.sin(2 * np.pi * mf(m) * t + 0.3 * np.sin(2 * np.pi * 0.2 * t)) + 0.3 * np.sin(2 * np.pi * mf(m) * 2.001 * t) for m in ch) / 3
    add(music, t0, (pad * e).astype(np.float32), 0.09); add(music, t0, (np.sin(2 * np.pi * mf(ch[0] - 12) * t) * e).astype(np.float32), 0.08)
    for q in range(8): add(music, t0 + q * beat / 2, tone(mf(ch[(q * 2) % 3] + (12 if q % 4 == 3 else 0)), 0.6, (1, 2, 3), 7), 0.05)
gain = np.ones(N, np.float32)
for s in tl['sections']:
    gain[int(s['start'] * SR):int(s['end'] * SR)] = {'hook': 0.75, 'payoff': 1.25, 'cta': 1.1}.get(s['sec'], 1.0)

FX = {
 'whoosh': lambda: (lambda x: x * np.sin(np.linspace(0, np.pi, len(x))) ** 2 * 2.5)(lp(noise(0.7), 0.08)),
 'thud': lambda: (lambda t: (np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 6) + 40) / SR) * np.exp(-t * 7)).astype(np.float32))(np.arange(int(0.5 * SR)) / SR),
 'pop': lambda: (tone(1200, 0.08, (1,), 40) + tone(1800, 0.08, (1,), 60)) * 0.5,
 'click': lambda: (tone(2400, 0.04, (1,), 120) + tone(900, 0.04, (1,), 60)) * 0.6,
 'type': lambda: (lp(noise(0.04), 0.5) * np.exp(-np.arange(int(0.04 * SR)) / SR * 120)).astype(np.float32) * 0.8 + tone(1500, 0.04, (1,), 100) * 0.2,
 'ding': lambda: (tone(1318, 1.2, (1, 2.01), 3.5) + tone(1760, 1.2, (1, 2.01), 3.5) * 0.8) * 0.35,
 'chime': lambda: (tone(1046, 1.6, (1, 2.01, 3.02), 2.5) + tone(1318, 1.6, (1, 2.01), 2.5) * 0.7) * 0.4,
 'buzz': lambda: (np.sign(np.sin(2 * np.pi * 140 * np.arange(int(0.35 * SR)) / SR)) * env(int(0.35 * SR), 0.01, 0.1) * 0.25).astype(np.float32),
 'clamp': lambda: (lambda t: ((np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 9) + 60) / SR) * np.exp(-t * 9)) + 0.5 * (noise(0.4) - lp(noise(0.4), 0.2)) * np.exp(-t * 30)).astype(np.float32))(np.arange(int(0.4 * SR)) / SR),
 'snap': lambda: (lambda t: (noise(0.3) * np.exp(-t * 25) + tone(2600, 0.3, (1, 2.7), 12)[:len(t)] * 0.4).astype(np.float32))(np.arange(int(0.3 * SR)) / SR),
 'tickrun': lambda: np.concatenate([np.pad((lp(noise(0.01), 0.6) * 0.8), (0, int(0.05 * SR))) for _ in range(40)]).astype(np.float32),
 'tick': lambda: (lp(noise(0.03), 0.6) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150)).astype(np.float32),
 'hum': lambda: (lambda t: (np.sin(2 * np.pi * 100 * t) * 0.5 + np.sin(2 * np.pi * 200 * t) * 0.25).astype(np.float32) * env(len(t), 0.3, 0.8))(np.arange(int(2.5 * SR)) / SR),
 'slow': lambda: (lambda t: (np.sin(2 * np.pi * np.cumsum(400 * np.exp(-t * 1.2) + 60) / SR) * env(len(t), 0.05, 1.0) * 0.5).astype(np.float32))(np.arange(int(1.8 * SR)) / SR),
}
add(fx, 0.0, FX['whoosh'](), 0.4)
for s in tl['sections'][1:]: add(fx, s['start'] - 0.55, FX['whoosh'](), 0.3)
for s in shots:
    if s['kind'] == 'title': add(fx, s['start'] + 0.1, FX['thud'](), 1.0)
for t, name, g in epi.CUES(shots): add(fx, t, FX[name](), g)

a = np.abs(voice); blk = int(0.05 * SR); nb = len(a) // blk
speak = (a[:nb * blk].reshape(nb, blk).max(1) > 0.02).astype(np.float32); sm = np.zeros_like(speak); s_ = 0.0
for i, v in enumerate(speak): s_ += (0.35 if v > s_ else 0.08) * (v - s_); sm[i] = s_
duck = np.pad(1.0 - 0.6 * np.repeat(sm, blk), (0, N - nb * blk), constant_values=1.0)
mus = music * duck * gain; tail = int(2.5 * SR); mus[-tail:] *= np.linspace(1, 0, tail)
mix = voice + mus * 0.9 + fx * 0.5
st = np.stack([mix + 0.15 * np.roll(mus, 480), mix + 0.15 * np.roll(mus, -480)], 1); st /= np.abs(st).max() / 0.89
w = wave.open(os.path.join(B, 'mix.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close(); print('mix', round(len(st) / SR, 2), 's')
