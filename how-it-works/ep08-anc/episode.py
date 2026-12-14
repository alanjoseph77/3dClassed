# Episode 8 pictures: how noise-cancelling headphones work.
import math, random
from core import *

SPEC = [
 (0, 1, 'bus', {}),
 (2, 3, 'added', {}),
 (4, 5, 'air', {}),
 (6, 6, 'wavegraph', {}),
 (7, 7, 'kinds', {}),
 (8, 8, 'eardrum', {}),
 (9, 10, 'flipwave', {}),
 (11, 12, 'sum', {}),
 (13, 13, 'job', {}),
 (14, 16, 'cup', dict(stage='mics')),
 (17, 17, 'cup', dict(stage='chip')),
 (18, 18, 'late', {}),
 (19, 19, 'adjust', {}),
 (20, 20, 'comment', dict(q='Which noise would you switch off?', a='Traffic outside', b='Someone snoring')),
 (21, 23, 'bands', {}),
 (24, 24, 'sudden', {}),
 (25, 26, 'team', {}),
 (27, 27, 'pressure', {}),
 (28, 30, 'transparency', {}),
 (31, 36, 'recap', {}),
 (37, 37, 'series', {}),
 (38, 38, 'nextup', dict(text="What's inside\nyour phone battery")),
 (39, 39, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('a third of a metre', '⅓ of a metre')]

NOISE = (0.98, 0.45, 0.35); ANTI = (0.35, 0.65, 1.0); SUM = (0.27, 0.83, 0.46); CUPC = (0.22, 0.24, 0.3); PAD = (0.36, 0.38, 0.46)

def wv(c, x0, x1, y, lam, amp, ph_, col, a=1.0, lw=5, f=None):
    rgba(c, col, a); c.set_line_width(lw)
    n = max(2, int((x1 - x0) / 4))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        v = f(x) if f else math.sin(2 * math.pi * (x - x0) / lam - ph_)
        (c.move_to if k == 0 else c.line_to)(x, y - amp * v)
    c.stroke()

def engine(x, t): return 0.75 * math.sin(2 * math.pi * x / 420 - t * 4) + 0.3 * math.sin(2 * math.pi * x / 160 - t * 9)

# ---------- hook ----------
def d_bus(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    rgba(c, PANEL); rrect(c, 160, 300, 1600, 420, 60); c.fill()
    rgba(c, (0.3, 0.4, 0.55), 0.6)
    for k in range(6): rrect(c, 230 + k * 250, 360, 200, 150, 18); c.fill()
    rgba(c, (0.08, 0.08, 0.1)); c.arc(420, 730, 70, 0, 2 * math.pi); c.arc(1500, 730, 70, 0, 2 * math.pi); c.fill()
    on = t > b[1] - 0.3
    k = 1 - ph(t, b[1] - 0.3, 1.2)
    wv(c, 160, 1760, 870, 0, 60 * max(k, 0.03), 0, NOISE, 1, 5, lambda x: engine(x, t))
    text(c, 'engine drone', 160, 960 - 40, 34, NOISE, 1 - ph(t, b[1], 0.5), bold=False)
    if on:
        pill(c, 'NOISE CANCELLING  ON', W / 2, 220, 40, BG, SUM, ph(t, b[1] - 0.3, 0.3), 'center')

def d_added(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); b = p['beats'] + [dur] * 4
    if t < b[1]:
        text(c, "They didn't block more sound.", W / 2, 470, 76, INK, ph(t, 0.3, 0.4), 'center', disp=True)
        text(c, 'They added more.', W / 2, 600, 110, ANTI, ph(t, 2.0, 0.4), 'center', disp=True)
    else:
        text(c, 'Cancel noise', W / 2, 480, 100, INK, ph(t, b[1], 0.4), 'center', disp=True)
        text(c, 'with noise?', W / 2, 610, 110, NOISE, ph(t, b[1] + 0.6, 0.4), 'center', disp=True)

PX = [random.Random(k).random() for k in range(700)]
PY = [random.Random(k + 1000).random() for k in range(700)]
def air(c, x0, x1, y0, y1, lam, t, a=1.0, n=700, amp=34):
    for k in range(n):
        bx = x0 + PX[k] * (x1 - x0); y = y0 + PY[k] * (y1 - y0)
        x = bx - amp * math.sin(2 * math.pi * bx / lam - t * 4)
        rgba(c, INK, 0.75 * a); c.arc(x, y, 4, 0, 2 * math.pi); c.fill()

def ear(c, x, y, a=1.0, sc=1.0):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, (0.88, 0.68, 0.55), a); c.move_to(0, -120); c.curve_to(110, -140, 130, 40, 40, 90); c.curve_to(10, 110, 0, 150, -20, 120); c.close_path(); c.fill()
    rgba(c, (0.7, 0.5, 0.4), a); c.arc(30, 0, 28, 0, 2 * math.pi); c.fill()
    c.restore()

def d_air(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Sound is air, pushed and pulled', t, 'squeeze · stretch · squeeze, travelling to your ear')
    air(c, 160, 1500, 380, 820, 300, t)
    ear(c, 1640, 600, 1, 1.3)
    if t > b[1] or len(p['beats']) == 1:
        a = ph(t, (b[1] if len(p['beats']) > 1 else 1) + 0.3, 0.4)
        for k in range(4):
            x = 160 + (300 * k + (t * 4) / (2 * math.pi) * 300) % 1340
            text(c, 'squeeze', x, 360, 26, NOISE, a, 'center')

def d_wavegraph(c, t, dur, p):
    bg(c)
    heading(c, 'Drawn as a wave', t, 'up = squeezed · down = stretched')
    air(c, 160, 1760, 640, 900, 300, t, 0.6, 500, 30)
    a = ph(t, 0.6, 0.6)
    rgba(c, DIM, 0.4 * a); c.set_line_width(2); c.move_to(160, 460); c.line_to(1760, 460); c.stroke()
    wv(c, 160, 1760, 460, 300, 120, t * 4 - math.pi / 2 * 0, NOISE, a, 6, lambda x: -math.cos(2 * math.pi * x / 300 - t * 4 + math.pi / 2) * -1)
    text(c, 'squeezed', 140, 350, 30, NOISE, a, 'right'); text(c, 'stretched', 140, 590, 30, ANTI, a, 'right')

def d_kinds(c, t, dur, p):
    bg(c)
    heading(c, 'Low, high, loud', t)
    rows = [('low hum', 600, 60, NOISE), ('high whistle', 110, 60, AMBER), ('loud', 300, 130, RED)]
    for k, (s, lam, amp, col) in enumerate(rows):
        a = ph(t, 0.4 + k * 0.9, 0.4); y = 380 + k * 200 + (30 if k == 2 else 0)
        text(c, s, 160, y + 12, 40, col, a, disp=True)
        wv(c, 560, 1760, y, lam, amp * (0.6 if k < 2 else 1), t * 5, col, a, 5)

def d_eardrum(c, t, dur, p):
    bg(c)
    heading(c, 'Your eardrum just follows', t, "that's all hearing is")
    air(c, 160, 1100, 380, 820, 300, t, 1, 500)
    off = 34 * math.sin(2 * math.pi * 1100 / 300 - t * 4)
    rgba(c, (0.88, 0.68, 0.55)); c.set_line_width(14)
    c.move_to(1220, 380); c.curve_to(1220 - off * 2, 520, 1220 - off * 2, 680, 1220, 820); c.stroke()
    text(c, 'eardrum', 1260, 900 - 40, 40, (0.88, 0.68, 0.55), ph(t, 0.6, 0.4))

# ---------- anti-noise ----------
def d_flipwave(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'The same wave, upside down', t)
    f = lambda x: engine(x, t)
    wv(c, 160, 1760, 430, 0, 90, 0, NOISE, 1, 6, f); text(c, 'noise', 160, 330, 34, NOISE, 1)
    a = ph(t, 1.0, 0.6)
    wv(c, 160, 1760, 720, 0, 90, 0, ANTI, a, 6, lambda x: -f(x)); text(c, 'flipped', 160, 620, 34, ANTI, a)
    if t > b[1]:
        for k in range(5):
            x = 300 + k * 300; v = f(x)
            aa = ph(t, b[1] + 0.3, 0.4)
            rgba(c, INK, 0.3 * aa); c.set_dash([6, 6]); c.set_line_width(2); c.move_to(x, 430 - 90 * v); c.line_to(x, 720 + 90 * v); c.stroke(); c.set_dash([])
        text(c, 'squeeze meets stretch', 1760, 900 - 30, 36, INK, ph(t, b[1] + 0.5, 0.4), 'right')

def d_sum(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Add them together', t)
    f = lambda x: engine(x, t)
    m = ph(t, 0.6, 1.4)
    wv(c, 160, 1760, lerp(380, 560, m), 0, 70, 0, NOISE, 1 - 0.6 * m, 5, f)
    wv(c, 160, 1760, lerp(740, 560, m), 0, 70, 0, ANTI, 1 - 0.6 * m, 5, lambda x: -f(x))
    a = ph(t, 1.9, 0.4)
    wv(c, 160, 1760, 560, 0, 0, 0, SUM, a, 8, lambda x: 0.02 * math.sin(x / 30 + t * 9))
    text(c, '= nothing', 1760, 650, 50, SUM, a, 'right', disp=True)
    if t > b[1]:
        pill(c, 'destructive interference', 160, 860, 36, BG, SUM, ph(t, b[1], 0.4))
        pill(c, 'anti-noise', 760, 860, 36, BG, ANTI, ph(t, b[1] + 1.8, 0.4))

def d_job(c, t, dur, p):
    bg(c)
    heading(c, 'The job, in three steps', t)
    for k, (s, col) in enumerate((('hear the noise', NOISE), ('flip it', ANTI), ('play it at exactly the right moment', SUM))):
        a = ph(t, 0.5 + k * 1.0, 0.4); y = 420 + k * 170
        rrect(c, 260, y - 75, 1400, 130, 30); rgba(c, PANEL, a); c.fill()
        text(c, '%d' % (k + 1), 320, y + 20, 60, col, a, disp=True); text(c, s, 420, y + 16, 50, INK, a, disp=True)

def cup(c, t, a=1.0, hi=None):
    # ear cup cross-section, head on the left
    rgba(c, (0.88, 0.68, 0.55), a); c.rectangle(0, 250, 520, 700); c.fill()
    ear(c, 520, 600, a, 1.5)
    rgba(c, CUPC, a); c.move_to(560, 330); c.curve_to(1060, 300, 1060, 900, 560, 870); c.line_to(560, 820); c.curve_to(980, 840, 980, 360, 560, 380); c.close_path(); c.fill()
    rgba(c, PAD, a); rrect(c, 520, 320, 70, 80, 20); rrect(c, 520, 800, 70, 80, 20); c.fill()
    # speaker
    rgba(c, (0.5, 0.52, 0.58), a); c.move_to(860, 520); c.line_to(760, 480); c.line_to(760, 720); c.line_to(860, 680); c.close_path(); c.fill()
    for nm, (x, y), col in (('outside', (905, 450), AMBER), ('inside', (680, 540), BLUE)):
        on = hi in (None, 'mics', 'chip')
        rgba(c, col, a); c.arc(x, y, 16, 0, 2 * math.pi); c.fill()
    rgba(c, (0.15, 0.3, 0.2), a); rrect(c, 840, 760, 90, 60, 8); c.fill()

def d_cup(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6; st = p['stage']
    heading(c, 'Inside the ear cup', t)
    cup(c, t)
    wv(c, 1080, 1800, 420, 0, 40, 0, NOISE, 1, 5, lambda x: engine(x * 1.0, t))
    text(c, 'bus engine', 1800, 360, 32, NOISE, 1, 'right')
    if st == 'mics':
        a1 = ph(t, b[1], 0.4) if len(p['beats']) > 1 else 1
        c.new_path(); rgba(c, AMBER, a1); c.set_line_width(4); c.arc(905, 450, 34 + 8 * math.sin(t * 6), 0, 2 * math.pi); c.stroke()
        text(c, 'outside mic: hears it first', 1100, 520, 36, AMBER, a1)
        a2 = ph(t, b[2], 0.4) if len(p['beats']) > 2 else 0
        c.new_path(); rgba(c, BLUE, a2); c.set_line_width(4); c.arc(680, 540, 34 + 8 * math.sin(t * 6), 0, 2 * math.pi); c.stroke()
        text(c, 'inside mic: hears what got past', 1100, 600, 36, BLUE, a2)
    else:
        a = ph(t, 0.3, 0.4)
        for (x0, y0) in ((905, 450), (680, 540)):
            rgba(c, INK, 0.5 * a); c.set_dash([8, 8]); c.set_line_width(3); c.move_to(x0, y0); c.line_to(885, 790); c.stroke(); c.set_dash([])
        rgba(c, SUM, a); c.set_line_width(4); c.move_to(885, 760); c.line_to(820, 690); c.stroke()
        text(c, 'chip: works out the anti-noise', 1100, 600, 36, SUM, a)
        text(c, '→ speaker, mixed with your music', 1100, 660, 36, INK, ph(t, 1.6, 0.4))
        wv(c, 600, 760, 600, 60, 30, t * 9, ANTI, ph(t, 1.6, 0.4), 4)

def d_late(c, t, dur, p):
    bg(c)
    heading(c, 'Late anti-noise makes it worse', t, 'sound moves about 34 cm every thousandth of a second')
    lag = ph(t, 1.4, 1.2) * 1.0
    f = lambda x: math.sin(2 * math.pi * x / 400 - t * 3)
    g = lambda x: -math.sin(2 * math.pi * x / 400 - t * 3 - lag * math.pi)
    wv(c, 160, 1760, 400, 0, 60, 0, NOISE, 0.8, 4, f)
    wv(c, 160, 1760, 560, 0, 60, 0, ANTI, 0.8, 4, g)
    wv(c, 160, 1760, 760, 0, 50, 0, RED if lag > 0.5 else SUM, 1, 7, lambda x: f(x) + g(x))
    text(c, 'on time: silence' if lag < 0.5 else 'late: it adds instead', 1760, 310, 44, SUM if lag < 0.5 else RED, 1, 'right', disp=True)

def d_adjust(c, t, dur, p):
    bg(c)
    heading(c, 'Checking, thousands of times a second', t, 'the inside mic tells the chip how well it is doing')
    e = math.exp(-t * 0.9)
    wv(c, 160, 1760, 560, 0, 160 * e + 6, 0, NOISE, 1, 6, lambda x: math.sin(2 * math.pi * x / 300 - t * 6))
    text(c, 'left over at your ear', 160, 820, 36, DIM, 1, bold=False)
    text(c, '%d%%' % max(2, round(100 * e)), 1760, 820, 60, NOISE if e > 0.2 else SUM, 1, 'right', disp=True)

# ---------- limits ----------
def d_bands(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'Best at low, steady sounds', t, 'engines · air conditioning · plane hum')
    gx, gy, gw, gh = 260, 340, 1400, 460
    rgba(c, DIM, 0.5); c.set_line_width(2); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    text(c, 'low pitch', gx, gy + gh + 50, 30, DIM, 1, bold=False); text(c, 'high pitch', gx + gw, gy + gh + 50, 30, DIM, 1, 'right', bold=False)
    text(c, 'how much is cancelled', gx - 20, gy + 20, 28, DIM, 1, 'right', bold=False)
    u = ease((t - 0.5) / 2)
    rgba(c, ANTI); c.set_line_width(7)
    for k in range(101):
        x = k / 100
        if x > u: break
        v = 1 / (1 + math.exp((x - 0.35) * 14)) * 0.9
        (c.move_to if k == 0 else c.line_to)(gx + x * gw, gy + gh - v * gh)
    c.stroke()
    if t > b[1]:
        wv(c, gx + 760, gx + 1240, gy + 120, 260, 40, t * 3, NOISE, ph(t, b[1], 0.4), 4)
        text(c, 'long, predictable waves', gx + 760, gy + 210, 32, INK, ph(t, b[1], 0.4))

def d_sudden(c, t, dur, p):
    bg(c)
    heading(c, 'Sudden, high sounds are too quick', t, 'a voice · a clap · a baby crying')
    f = lambda x: math.sin(2 * math.pi * x / 70 - t * 12) * math.exp(-((x - 960) / 400) ** 2)
    g = lambda x: -math.sin(2 * math.pi * x / 70 - t * 12 - 1.6) * math.exp(-((x - 960) / 400) ** 2)
    wv(c, 160, 1760, 420, 0, 80, 0, AMBER, 1, 4, f)
    wv(c, 160, 1760, 600, 0, 80, 0, ANTI, 0.8, 4, g)
    wv(c, 160, 1760, 800, 0, 80, 0, RED, 1, 5, lambda x: f(x) + g(x))
    text(c, 'a tiny timing error ruins the match', 1760, 310, 36, RED, ph(t, 1.0, 0.4), 'right')

def d_team(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A team of two', t)
    for k, (h, s, col) in enumerate((('padding and seal', 'blocks the highs', PAD), ('anti-noise', 'cancels the lows', ANTI))):
        a = ph(t, 0.5 + k * 1.2, 0.4); x = 260 + k * 720
        rrect(c, x, 380, 680, 360, 36); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(x + 340, 500, 70, 0, 2 * math.pi); c.fill()
        text(c, h, x + 340, 640, 48, INK, a, 'center', disp=True); text(c, s, x + 340, 700, 36, DIM, a, 'center', bold=False)

def d_pressure(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08))
    heading(c, 'That odd pressure feeling', t)
    text(c, 'nothing is pushing', W / 2, 500, 80, INK, ph(t, 0.6, 0.4), 'center', disp=True)
    text(c, 'your brain notices the hum is missing', W / 2, 610, 50, ANTI, ph(t, 2.0, 0.4), 'center', disp=True)

def d_transparency(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Transparency mode', t, 'the same mics · played straight through · no flip')
    cup(c, t)
    a = ph(t, b[1], 0.4) if len(p['beats']) > 1 else 1
    wv(c, 1080, 1800, 420, 0, 40, 0, AMBER, 1, 5, lambda x: math.sin(x / 40 - t * 6) * (0.5 + 0.5 * math.sin(x / 200)))
    text(c, 'train announcement', 1800, 360, 32, AMBER, 1, 'right')
    if t > b[1]:
        wv(c, 600, 760, 600, 50, 30, t * 6, AMBER, a, 4)
        text(c, 'heard without taking them off', 1100, 640, 36, INK, ph(t, b[2] if len(p['beats']) > 2 else b[1] + 2, 0.4))

RECAP = [('Sound is a wave', 'squeezes and stretches of air', NOISE), ('Mic + chip', 'make the exact opposite wave', ANTI),
         ('They cancel', 'squeeze meets stretch', SUM), ('Lows, not highs', 'padding blocks the rest', PAD)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How noise cancelling works', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 360 + k * 115
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 860, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[5] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        f = lambda x: engine(x, t)
        wv(c, 360, 1560, 330, 0, 50, 0, NOISE, a * 0.8, 4, f); wv(c, 360, 1560, 330, 0, 50, 0, ANTI, a * 0.8, 4, lambda x: -f(x))
        text(c, 'That silence?', W / 2, 560, 76, INK, ph(t, b[5] + 0.8, 0.4), 'center', disp=True)
        text(c, 'Two sounds, perfectly fighting.', W / 2, 680, 76, SUM, ph(t, b[5] + 2.4, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 8 · NOISE CANCELLING', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(bus=d_bus, added=d_added, air=d_air, wavegraph=d_wavegraph, kinds=d_kinds, eardrum=d_eardrum, flipwave=d_flipwave,
            sum=d_sum, job=d_job, cup=d_cup, late=d_late, adjust=d_adjust, bands=d_bands, sudden=d_sudden, team=d_team,
            pressure=d_pressure, transparency=d_transparency, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'bus': out += [(t0 + 0.1 + i * 2.2, 'hum', 0.6) for i in range(int(max(0, b[1] - 0.4) / 2.2) + 1)] + [(t0 + b[1] - 0.3, 'click', 0.8)]
        if k == 'added': out += [(t0 + 2.0, 'pop', 0.5)]
        if k == 'sum': out += [(t0 + 1.9, 'ding', 0.5)]
        if k == 'job': out += [(t0 + 0.5 + i, 'pop', 0.5) for i in range(3)]
        if k == 'late': out += [(t0 + 2.2, 'buzz', 0.4)]
        if k == 'sudden': out += [(t0 + 0.5 + i * 1.2, 'click', 0.3) for i in range(int(s['dur'] / 1.2))]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(4)] + [(t0 + b[5] + 0.2, 'chime', 0.4)]
        if k in ('series', 'endcard', 'nextup'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
