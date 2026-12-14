# Episode 6 pictures: how a microwave oven heats food.
import math, random
from core import *

SPEC = [
 (0, 2, 'plate', {}),
 (3, 3, 'selfheat', {}),
 (4, 5, 'oven', dict(stage='mag')),
 (6, 6, 'spectrum', {}),
 (7, 7, 'wavelength', {}),
 (8, 8, 'oven', dict(stage='bounce')),
 (9, 10, 'molecule', {}),
 (11, 12, 'flip', {}),
 (13, 13, 'jostle', {}),
 (14, 14, 'through', {}),
 (15, 17, 'depth', {}),
 (18, 18, 'stand', {}),
 (19, 20, 'ice', {}),
 (21, 21, 'comment', dict(q='Worst cold-in-the-middle food?', a='Leftover rice', b='A frozen pie')),
 (22, 23, 'standing', {}),
 (24, 25, 'cheese', {}),
 (26, 29, 'door', {}),
 (30, 30, 'off', {}),
 (31, 31, 'spark', {}),
 (32, 37, 'recap', {}),
 (38, 38, 'series', {}),
 (39, 39, 'nextup', dict(text='How a touchscreen\nfeels your finger')),
 (40, 40, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('two and a half billion', '2.5 billion'), ('twelve centimetres', '12 cm'), ('twelve centimetre', '12 cm')]

HOT = (0.98, 0.4, 0.25); COLDC = (0.35, 0.6, 1.0); STEEL = (0.55, 0.58, 0.64); CAV = (0.16, 0.17, 0.2); WAVE = (0.75, 0.55, 1.0)
OX = (0.93, 0.3, 0.3); HY = (0.92, 0.93, 0.96)

def heat_col(u): return mix(COLDC, HOT, clamp(u))

def wave(c, x0, x1, y, lam, amp, ph_, col, a=1.0, lw=5):
    rgba(c, col, a); c.set_line_width(lw)
    n = int((x1 - x0) / 4)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; yy = y + amp * math.sin(2 * math.pi * (x - x0) / lam - ph_)
        (c.move_to if k == 0 else c.line_to)(x, yy)
    c.stroke()

def food_blob(c, cx, cy, rx, ry, heat, t, a=1.0, edge_only=True):
    """plate of food seen from above; edge hot, middle by `heat` profile"""
    for k in range(30, 0, -1):
        u = k / 30
        hu = heat(u)
        rgba(c, heat_col(hu), a); c.save(); c.translate(cx, cy); c.scale(rx * u, ry * u); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def water_mol(c, x, y, ang, sc=1.0, a=1.0, signs=False):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    for s in (-1, 1):
        rgba(c, HY, a); c.arc(s * 38, 30, 20, 0, 2 * math.pi); c.fill()
    rgba(c, OX, a); c.arc(0, 0, 34, 0, 2 * math.pi); c.fill()
    if signs:
        text(c, '−', 0, -48, 40, OX, a, 'center'); text(c, '+', 0, 92, 40, HY, a, 'center')
    c.restore()

# ---------- hook ----------
def d_plate(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    u = ease(t / max(2, b[1]))
    rgba(c, (0.92, 0.93, 0.95)); c.save(); c.translate(760, 580); c.scale(1, 0.62); c.arc(0, 0, 420, 0, 2 * math.pi); c.restore(); c.fill()
    food_blob(c, 760, 580, 300, 186, lambda r: u * (0.2 + 0.8 * r ** 3) if t < b[1] else u * (0.15 + 0.85 * r ** 3), t)
    if u > 0.6:
        r = random.Random(1)
        for k in range(10):
            ang = r.random() * 2 * math.pi; life = (t * 0.8 + r.random()) % 1
            x = 760 + 270 * math.cos(ang); y = 580 + 166 * math.sin(ang)
            rgba(c, (1, 1, 1), 0.6 * (1 - life)); c.arc(x, y - life * 30, 6 + 4 * life, 0, 2 * math.pi); c.fill()
    text(c, '2:00', 760, 260, 80, INK, ph(t, 0.4, 0.4), 'center', disp=True)
    if t > b[1]:
        a = ph(t, b[1], 0.3)
        pill(c, 'edges: bubbling', 1240, 420, 38, BG, HOT, a); pill(c, 'middle: cold', 1240, 520, 38, BG, COLDC, ph(t, b[1] + 0.5, 0.3))
    if t > b[2]:
        for k, (s, v) in enumerate((('plate', 'barely warm'), ('air inside', 'not hot'), ('food', 'hot'))):
            a = ph(t, b[2] + 0.6 + k * 1.0, 0.4); y = 700 + k * 70
            text(c, s, 1240, y, 36, DIM, a, bold=False); text(c, v, 1480, y, 38, HOT if k == 2 else INK, a)

def d_selfheat(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08))
    text(c, 'The food is', W / 2, 470, 96, INK, ph(t, 0.2, 0.4), 'center', disp=True)
    text(c, 'heating itself.', W / 2, 600, 120, HOT, ph(t, 0.8, 0.4), 'center', disp=True)

def oven_box(c, x0=260, y0=260, w=1100, h=620, a=1.0):
    rgba(c, STEEL, a); rrect(c, x0 - 30, y0 - 30, w + 60, h + 60, 26); c.fill()
    rgba(c, CAV, a); c.rectangle(x0, y0, w, h); c.fill()

def d_oven(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4; st = p['stage']
    x0, y0, w, h = 260, 300, 1000, 580
    oven_box(c, x0, y0, w, h)
    # turntable + bowl
    rgba(c, (0.8, 0.85, 0.9), 0.5); c.save(); c.translate(x0 + w / 2, y0 + h - 60); c.scale(1, 0.2); c.arc(0, 0, 300, 0, 2 * math.pi); c.restore(); c.fill()
    rgba(c, (0.95, 0.95, 0.95)); c.move_to(x0 + w / 2 - 160, y0 + h - 230); c.line_to(x0 + w / 2 + 160, y0 + h - 230); c.line_to(x0 + w / 2 + 110, y0 + h - 70); c.line_to(x0 + w / 2 - 110, y0 + h - 70); c.close_path(); c.fill()
    rgba(c, HOT); c.rectangle(x0 + w / 2 - 150, y0 + h - 228, 300, 30); c.fill()
    # magnetron + waveguide on the right
    mx = x0 + w + 140
    rgba(c, (0.35, 0.36, 0.4)); rrect(c, mx - 70, y0 + 60, 140, 160, 16); c.fill()
    for k in range(5): rgba(c, STEEL); c.rectangle(mx - 80, y0 + 80 + k * 26, 160, 10); c.fill()
    rgba(c, (0.4, 0.42, 0.47)); c.rectangle(x0 + w, y0 + 100, 70, 80); c.fill()
    hl = st == 'mag'
    text(c, 'magnetron', mx, y0 + 270, 38, AMBER if hl else DIM, ph(t, 0.5, 0.4), 'center')
    text(c, 'electricity → radio waves', mx, y0 + 320, 30, INK, ph(t, 1.3, 0.4) if hl else 0, 'center', bold=False)
    if hl:
        heading(c, 'The magnetron', t)
        if t > b[1]:
            text(c, 'the waveguide', x0 + w - 120, y0 + 60, 30, AMBER, ph(t, b[1] + 0.3, 0.4), 'center')
        for k in range(3):
            s = (t * 0.7 + k / 3) % 1; x = lerp(x0 + w + 60, x0 + w - 300, s)
            wave(c, x - 80, x, y0 + 140, 40, 14, t * 10, WAVE, 1 - s, 4)
    else:
        heading(c, 'Bouncing off the walls', t, 'metal reflects microwaves')
        rays = [((x0 + w, y0 + 140), (x0 + 300, y0), (x0, y0 + 300), (x0 + 420, y0 + h - 200), (x0 + w, y0 + 220)),
                ((x0 + w, y0 + 140), (x0 + 700, y0 + h), (x0 + 180, y0), (x0, y0 + 480), (x0 + 600, y0 + h - 200))]
        for r_, pts in enumerate(rays):
            L = [0]
            for i in range(1, len(pts)): L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
            sv = (t * 500 + r_ * 400) % (L[-1] + 300)
            rgba(c, WAVE, 0.85); c.set_line_width(5); c.move_to(*pts[0])
            for i in range(1, len(pts)):
                if L[i] <= sv: c.line_to(*pts[i])
                else:
                    u = (sv - L[i - 1]) / (L[i] - L[i - 1]); c.line_to(lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)); break
            c.stroke()

def d_spectrum(c, t, dur, p):
    bg(c)
    heading(c, 'Radio waves, just stronger', t, 'the same family as Wi-Fi and mobile signals')
    bands = [('FM radio', 0.1, DIM), ('mobile', 0.9, BLUE), ('Wi-Fi', 2.4, GREEN), ('microwave oven', 2.45, WAVE), ('visible light', 500000, AMBER)]
    y = 600
    rgba(c, DIM, 0.4); c.set_line_width(3); c.move_to(160, y); c.line_to(1760, y); c.stroke()
    X = lambda g: 160 + (math.log10(g) + 2) / 8 * 1600
    for k, (s, g, col) in enumerate(bands):
        a = ph(t, 0.4 + k * 0.5, 0.4); x = X(g)
        rgba(c, col, a); c.arc(x, y, 14 if k == 3 else 10, 0, 2 * math.pi); c.fill()
        dy = 170 if k == 3 else (-1) ** k * 70
        text(c, s, x, y + dy + (14 if dy > 0 else 0), 34 if k != 3 else 44, col, a, 'center', disp=k == 3)
    text(c, 'billions of wiggles per second →', 1760, y + 260, 30, DIM, ph(t, 1.0, 0.4), 'right', bold=False)
    a = ph(t, 3.0, 0.4)
    wave(c, 300, 1600, 380, 110, 30, t * 12, WAVE, a, 4)
    text(c, '2,450,000,000 times a second', W / 2, 320, 40, WAVE, a, 'center', disp=True)

def d_wavelength(c, t, dur, p):
    bg(c)
    heading(c, 'Each wave: about 12 cm long', t, 'peak to peak · remember this number')
    lam = 480
    wave(c, 200, 1720, 560, lam, 150, t * 3, WAVE, 1, 7)
    # ruler between two peaks
    ph0 = (t * 3) / (2 * math.pi) * lam
    xp = 200 + lam / 4 + ph0 % lam
    while xp + lam > 1720: xp -= lam
    a = ph(t, 0.8, 0.4)
    rgba(c, AMBER, a); c.set_line_width(4); c.move_to(xp, 380); c.line_to(xp + lam, 380); c.stroke()
    for x in (xp, xp + lam): c.move_to(x, 360); c.line_to(x, 400); c.stroke()
    text(c, '≈ 12 cm', xp + lam / 2, 350, 56, AMBER, a, 'center', disp=True)

# ---------- water ----------
def d_molecule(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A lopsided molecule', t, 'water: one oxygen, two hydrogens')
    water_mol(c, 960, 560, 0.15 * math.sin(t), 3.0, ph(t, 0.4, 0.4), t > b[1])
    if t > b[1]:
        a = ph(t, b[1] + 0.5, 0.4)
        text(c, 'slightly negative', 1300, 420, 40, OX, a); text(c, 'slightly positive', 1300, 760, 40, HY, ph(t, b[1] + 1.2, 0.4))
        text(c, 'a tiny magnet for electric fields', 960, 940 - 30, 40, AMBER, ph(t, b[1] + 2.5, 0.4), 'center', disp=True)

MOLS = [(random.Random(k).uniform(260, 1660), random.Random(k + 99).uniform(330, 880)) for k in range(26)]
def d_flip(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'The water dance', t, 'the field flips · the molecules try to follow')
    f = math.sin(t * 2.2)
    # field arrows on the left edge
    for k in range(5):
        y = 380 + k * 120; L = 70 * f
        if abs(L) > 8: arrow(c, 130, y, 130 + 0.001, y - L, WAVE, 6, 18, 0.9)
    text(c, 'field', 130, 1000 - 60, 30, WAVE, 1, 'center', bold=False)
    jig = 0.25 if t > b[1] else 0.0
    for k, (x, y) in enumerate(MOLS):
        target = -math.pi / 2 * (1 if f > 0 else -1) + math.pi / 2
        ang = lerp(0, math.pi, (f + 1) / 2) + jig * math.sin(t * 17 + k)
        dx = (jig * 12) * math.sin(t * 23 + k * 3)
        water_mol(c, x + dx, y, ang + math.pi / 2, 0.8, 1)
    if t > b[1]:
        pill(c, '2.5 billion flips a second · bumping neighbours', W / 2 + 80, 960 - 60, 36, INK, PANEL, ph(t, b[1] + 0.3, 0.4), 'center')

def d_jostle(c, t, dur, p):
    bg(c)
    heading(c, 'All that jostling is heat', t, 'made inside the food · fats and sugars join in')
    r = random.Random(4)
    for k in range(40):
        x = 300 + r.random() * 900; y = 350 + r.random() * 500
        water_mol(c, x + 10 * math.sin(t * 20 + k), y + 10 * math.cos(t * 17 + k), t * 9 + k, 0.55, 1)
    u = ease(t / max(dur, 1))
    rgba(c, (0.03, 0.04, 0.07)); rrect(c, 1480, 330, 60, 520, 30); c.fill(); c.arc(1510, 880, 56, 0, 2 * math.pi); c.fill()
    rgba(c, heat_col(u)); c.arc(1510, 880, 42, 0, 2 * math.pi); c.fill(); c.rectangle(1497, 840 - 470 * u, 26, 470 * u + 20); c.fill()
    text(c, '%d °C' % lerp(5, 75, u), 1620, 600, 56, heat_col(u), 1, disp=True)

def d_through(c, t, dur, p):
    bg(c)
    heading(c, 'Why the plate stays cooler', t, 'no free water to spin · the waves pass through')
    rgba(c, (0.92, 0.93, 0.95)); c.rectangle(200, 640, 1520, 60); c.fill()
    rgba(c, HOT); rrect(c, 700, 470, 520, 170, 40); c.fill()
    text(c, 'food', 960, 570, 40, BG, 1, 'center', disp=True); text(c, 'plate', 300, 780, 34, INK, 1, bold=False)
    for k in range(4):
        s = (t * 0.5 + k / 4) % 1; y = lerp(240, 980, s)
        a = 1 - s
        rgba(c, WAVE, a); c.set_line_width(5)
        for j in range(3): c.move_to(260 + j * 120, y); c.line_to(320 + j * 120, y)
        c.stroke()
    text(c, 'warms only from the hot food on top', 960, 860, 38, DIM, ph(t, 1.2, 0.4), 'center', bold=False)

# ---------- cold middle ----------
def d_depth(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Only the outside gets the waves', t, 'microwaves soak in a centimetre or two')
    x0, y0, w, h = 460, 330, 1000, 560
    spread = clamp((t - b[1]) / max(1, b[2] - b[1] + 2)) if t > b[1] else 0
    N = 60
    for i in range(N):
        for j in range(N // 2):
            px = (i + 0.5) / N; py = (j + 0.5) / (N // 2)
            d = min(px, 1 - px, py, 1 - py) * 2
            heat = math.exp(-d / 0.12) + spread * 0.7 * math.exp(-d / (0.12 + 0.6 * spread))
            rgba(c, heat_col(min(1, heat))); c.rectangle(x0 + px * w - w / N / 2, y0 + py * h - h / N, w / N + 1, h / (N // 2) + 1); c.fill()
    for k in range(6):
        s = (t * 0.6 + k / 6) % 1
        for (xa, ya, dx, dy) in ((x0 - 140, y0 + h / 2, 1, 0), (x0 + w + 140, y0 + h / 2, -1, 0)):
            x = xa + dx * 140 * s
            rgba(c, WAVE, 1 - s); c.set_line_width(4); c.move_to(x, ya - 60); c.line_to(x, ya + 60); c.stroke()
    if t > b[1]:
        for k in range(4):
            ang = k * math.pi / 2; cx, cy = x0 + w / 2, y0 + h / 2
            arrow(c, cx + 300 * math.cos(ang) * 0.9, cy + 200 * math.sin(ang) * 0.9, cx + 120 * math.cos(ang), cy + 80 * math.sin(ang), INK, 5, 18, ph(t, b[1] + 0.3, 0.4) * 0.8)
        text(c, 'heat creeps inward, slowly', 960, 960 - 20, 38, INK, ph(t, b[1] + 0.6, 0.4), 'center')

def d_stand(c, t, dur, p):
    bg(c)
    heading(c, 'Standing time is cooking time', t)
    for k, (s, col) in enumerate((('stir halfway', AMBER), ('let it stand 1 minute', GREEN))):
        a = ph(t, 0.5 + k * 1.2, 0.4); y = 480 + k * 180
        rrect(c, 360, y - 80, 1200, 140, 30); rgba(c, PANEL, a); c.fill()
        text(c, s, 960, y + 14, 64, col, a, 'center', disp=True)

def d_ice(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    if t < b[1]:
        heading(c, 'Ice barely heats', t, 'frozen molecules are locked in place')
        for i in range(5):
            for j in range(4):
                x = 280 + i * 120 + (j % 2) * 60; y = 400 + j * 110
                water_mol(c, x, y, 0.5 + (i + j) % 2 * 2.5, 0.6, 1)
        rgba(c, (0.8, 0.9, 1), 0.15); rrect(c, 200, 330, 760, 520, 30); c.fill()
        text(c, 'ice: locked', 580, 920 - 10, 44, COLDC, 1, 'center', disp=True)
        for k in range(10):
            x = 1150 + (k % 5) * 120; y = 460 + (k // 5) * 160
            water_mol(c, x, y, t * 12 + k, 0.6, 1)
        text(c, 'melted: spins fast, heats fast', 1390, 920 - 10, 40, HOT, ph(t, 2.0, 0.4), 'center', disp=True)
        return
    heading(c, 'Defrost: on, off, on, off', t, 'pauses let the heat spread before the edges cook')
    gx, gy = 260, 420
    for k in range(10):
        on = k % 2 == 0; a = ph(t, b[1] + 0.3 + k * 0.25, 0.2)
        rgba(c, WAVE if on else PANEL, a); c.rectangle(gx + k * 140, gy + (0 if on else 180), 130, 200 if on else 20); c.fill()
    text(c, 'power', gx - 20, gy + 120, 32, DIM, 1, 'right', bold=False)
    text(c, 'time →', gx + 1400, gy + 280, 30, DIM, 1, 'right', bold=False)

def d_standing(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Waves overlap in a box', t, 'some places add up, some cancel')
    lam = 380
    a1 = 1 - ph(t, b[1] - 0.5, 0.6) if len(p['beats']) > 1 else 1
    wave(c, 200, 1720, 460, lam, 70, t * 4, WAVE, 0.6, 4)
    wave(c, 200, 1720, 460, lam, 70, -t * 4, BLUE, 0.6, 4)
    # sum: standing wave
    amp = 140 * math.cos(t * 4)
    rgba(c, AMBER); c.set_line_width(7)
    for k in range(381):
        x = 200 + 1520 * k / 380; y = 750 + amp * math.sin(2 * math.pi * (x - 200) / lam)
        (c.move_to if k == 0 else c.line_to)(x, y)
    c.stroke()
    a = ph(t, 1.0, 0.4)
    for n in range(9):
        x = 200 + n * lam / 2
        if x > 1720: break
        rgba(c, COLDC, a); c.arc(x, 750, 12, 0, 2 * math.pi); c.fill()
    text(c, 'still points = cold spots', 200, 940 - 30, 36, COLDC, a)
    text(c, 'big swings = hot spots', 1720, 940 - 30, 36, AMBER, a, 'right')

def d_cheese(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    turn = t > b[1]
    heading(c, 'The turntable' if turn else 'A fixed pattern of hot spots', t, 'carries food through the hot spots' if turn else 'melted where the waves are strongest')
    cx, cy, R = 960, 590, 300
    ang = (t - b[1]) * 0.8 if turn else 0
    spots = [(cx + 180 * math.cos(k * 1.3) * (k % 3) / 2, cy + 180 * math.sin(k * 1.9) * (k % 3) / 2) for k in range(9)]
    rgba(c, (0.92, 0.93, 0.95)); c.arc(cx, cy, R + 20, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(cx, cy); c.rotate(ang); c.translate(-cx, -cy)
    rgba(c, (0.98, 0.85, 0.4)); c.arc(cx, cy, R, 0, 2 * math.pi); c.fill()
    if not turn:
        for (x, y) in spots:
            rgba(c, (0.75, 0.4, 0.15), 0.85); c.arc(x, y, 48, 0, 2 * math.pi); c.fill()
    else:
        for k, r in enumerate((80, 170, 260)):
            rgba(c, (0.85, 0.55, 0.2), 0.5); c.set_line_width(40); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()
    c.restore()
    if not turn:
        pass
    else:
        arrow(c, cx + R + 60, cy - 120, cx + R + 60, cy + 120, AMBER, 6, 22, ph(t, b[1] + 0.2, 0.4))

# ---------- safety ----------
def d_door(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The door: a metal net', t, 'holes a few millimetres wide')
    x0, y0, w, h = 200, 300, 640, 600
    rgba(c, (0.2, 0.21, 0.25)); c.rectangle(x0, y0, w, h); c.fill()
    rgba(c, BG)
    for i in range(16):
        for j in range(15): c.arc(x0 + 20 + i * 40, y0 + 20 + j * 40, 13, 0, 2 * math.pi); c.fill()
    if t > b[1]:
        a = ph(t, b[1], 0.4)
        for k in range(5):
            x = ((t * 400 + k * 160) % 900) + 900 - 700; y = 420 + k * 20
            rgba(c, AMBER, a); c.arc(min(x + 700, 1750), y, 6, 0, 2 * math.pi); c.fill()
        text(c, 'light: tiny waves, pass through', 980, 380, 40, AMBER, a)
    if t > b[2]:
        a = ph(t, b[2], 0.4); s = (t * 0.5) % 1
        x = 1500 - 650 * min(1, s * 2) if s < 0.5 else 850 + 650 * (s - 0.5) * 2
        wave(c, x, x + 300, 700, 300, 60, 0, WAVE, a, 6)
        text(c, 'microwaves: 12 cm, far too big', 980, 860 - 30, 40, WAVE, a)
        text(c, 'to them, the net is a solid wall', 980, 920 - 30, 34, INK, ph(t, b[3] if len(b) > 3 else b[2] + 3, 0.4), bold=False)

def d_off(c, t, dur, p):
    bg(c)
    heading(c, 'Door open: power off', t, 'and no, it does not make food radioactive')
    a = ph(t, 0.4, 0.4); on = t < 1.5
    rgba(c, PANEL, a); rrect(c, 360, 380, 520, 420, 30); c.fill()
    rgba(c, WAVE if on else (0.3, 0.3, 0.35), a); c.arc(620, 590, 90, 0, 2 * math.pi); c.fill()
    text(c, 'ON' if on else 'OFF', 620, 610, 50, BG if on else INK, a, 'center', disp=True)
    text(c, 'like turning off a torch', 1360, 560, 50, INK, ph(t, 2.0, 0.4), 'center', disp=True)
    text(c, 'when the power stops, the waves are gone', 1360, 630, 34, DIM, ph(t, 2.8, 0.4), 'center', bold=False)

def d_spark(c, t, dur, p):
    bg(c)
    heading(c, 'Why forks spark', t, 'thin edges and points pile up charge')
    rgba(c, STEEL); rrect(c, 400, 560, 600, 50, 20); c.fill()
    for k in range(4): rrect(c, 1000, 520 + k * 34, 240, 18, 9); c.fill()
    for k in range(3):
        if (int(t * 6) + k) % 3 == 0:
            rgba(c, (0.85, 0.75, 1.0)); c.set_line_width(4); x, y = 1250, 520 + k * 50; c.move_to(x, y)
            r = random.Random(int(t * 12) + k)
            for j in range(6): x += 20; y += r.uniform(-18, 18); c.line_to(x, y)
            c.stroke()
    text(c, 'smooth, thick metal mostly just reflects', 960, 900 - 40, 36, DIM, ph(t, 1.5, 0.4), 'center', bold=False)

RECAP = [('Magnetron', 'makes radio waves, the box bounces them', WAVE), ('Water dance', 'molecules twist billions of times a second', OX),
         ('Heat from inside', 'in the outer few centimetres', HOT), ('Stir and stand', 'the middle warms by heat spreading in', COLDC)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How a microwave heats food', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 360 + k * 115
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 760, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[5] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        text(c, 'Not heated by the microwave.', W / 2, 500, 70, INK, ph(t, b[5] + 0.6, 0.4), 'center', disp=True)
        text(c, 'Made to heat itself.', W / 2, 620, 90, HOT, ph(t, b[5] + 2.2, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 6 · THE MICROWAVE', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(plate=d_plate, selfheat=d_selfheat, oven=d_oven, spectrum=d_spectrum, wavelength=d_wavelength, molecule=d_molecule,
            flip=d_flip, jostle=d_jostle, through=d_through, depth=d_depth, stand=d_stand, ice=d_ice, standing=d_standing,
            cheese=d_cheese, door=d_door, off=d_off, spark=d_spark, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'plate': out += [(t0 + 0.3, 'hum', 0.4), (t0 + b[1], 'ding', 0.6)]
        if k == 'selfheat': out += [(t0 + 0.8, 'thud', 0.6)]
        if k == 'oven' and s['p']['stage'] == 'mag': out += [(t0 + 0.5, 'hum', 0.5)]
        if k == 'molecule': out += [(t0 + b[1] + 0.5, 'pop', 0.5)]
        if k == 'ice': out += [(t0 + b[1] + 0.3 + i * 0.5, 'click', 0.3) for i in range(5)]
        if k == 'cheese': out += [(t0 + b[1] + 0.2, 'whoosh', 0.4)]
        if k == 'off': out += [(t0 + 1.5, 'click', 0.8)]
        if k == 'spark': out += [(t0 + 0.3 + i * 0.7, 'click', 0.2) for i in range(int(s['dur'] / 0.7) - 1)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(4)] + [(t0 + b[5] + 0.2, 'thud', 0.5)]
        if k in ('series', 'endcard', 'nextup'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
