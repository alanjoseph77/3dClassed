# Episode 4 pictures: how a fridge makes things cold. One refrigerant loop diagram reused for each step.
import math, random
from core import *

SPEC = [
 (0, 3, 'warmback', {}),
 (4, 5, 'lessheat', {}),
 (6, 6, 'teacup', {}),
 (7, 7, 'uphill', {}),
 (8, 8, 'loop', dict(stage='all', intro=True)),
 (9, 11, 'pool', {}),
 (12, 13, 'boil', {}),
 (14, 15, 'loop', dict(stage='evap')),
 (16, 18, 'loop', dict(stage='comp')),
 (19, 19, 'pump', {}),
 (20, 20, 'loop', dict(stage='comp', hot=True)),
 (21, 24, 'loop', dict(stage='cond')),
 (25, 26, 'tube', {}),
 (27, 27, 'pressure', {}),
 (28, 29, 'loop', dict(stage='exp')),
 (30, 30, 'comment', dict(q='When does your fridge hum loudest?', a='At night', b='In the day')),
 (31, 35, 'thermo', {}),
 (36, 40, 'frost', {}),
 (41, 44, 'box', {}),
 (45, 48, 'gas', {}),
 (49, 55, 'recap', {}),
 (56, 56, 'series', {}),
 (57, 57, 'choices', dict(title='What should I explain next?', opts=('How your phone\nfinds you offline', 'How a microwave\nheats food', 'How a touchscreen\nfeels your finger'))),
 (58, 58, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('a hundred degrees', '100 °C'), ('minus twelve', '−12 °C'), ('fifty or sixty degrees', '50 or 60 °C'),
                ('about five degrees', 'about 5 °C'), ('about three', 'about 3 °C'), ('minus eighteen', '−18 °C')]

ICE = (0.55, 0.8, 1.0); COLD = (0.3, 0.6, 1.0); HOT = (0.98, 0.4, 0.25); WARM = (0.98, 0.62, 0.25)
METAL = (0.62, 0.66, 0.72); BODY = (0.86, 0.88, 0.91); FOAM = (0.93, 0.85, 0.55)

def thermo(c, x, y, val, lo, hi, col, a=1.0, lab=None, h=260):
    """vertical thermometer, bulb at (x, y)"""
    u = clamp((val - lo) / (hi - lo))
    rgba(c, (0.03, 0.04, 0.07), a); rrect(c, x - 20, y - h - 20, 40, h + 40, 20); c.fill(); c.arc(x, y, 36, 0, 2 * math.pi); c.fill()
    rgba(c, col, a); c.arc(x, y, 26, 0, 2 * math.pi); c.fill(); c.rectangle(x - 9, y - 20 - (h - 20) * u, 18, (h - 20) * u + 20); c.fill()
    if lab: text(c, lab, x, y + 90, 44, col, a, 'center', disp=True)

def wavy(c, x0, y0, x1, y1, col, a=1.0, t=0.0, lw=5, amp=9):
    """heat arrow: wavy line with head"""
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    rgba(c, col, a); c.set_line_width(lw); c.move_to(x0, y0)
    for k in range(1, 41):
        s = k / 40 * (L - 16); w = amp * math.sin(s / 14 - t * 8) * min(1, (L - 16 - s) / 30)
        c.line_to(x0 + ux * s + nx * w, y0 + uy * s + ny * w)
    c.stroke()
    c.move_to(x1, y1); c.line_to(x1 - 20 * ux + 11 * nx, y1 - 20 * uy + 11 * ny); c.line_to(x1 - 20 * ux - 11 * nx, y1 - 20 * uy - 11 * ny)
    c.close_path(); c.fill()

# ---------- the loop ----------
FX0, FY0, FX1, FY1 = 160, 250, 700, 930          # fridge box
def loop_pts():
    p = [(760, 300), (760, 330), (650, 330),          # capillary into the box (thin)
         (250, 330), (250, 380), (650, 380), (650, 430), (250, 430), (250, 480), (650, 480),   # evaporator
         (810, 480), (810, 860), (845, 860),          # suction line down to the compressor
         (915, 860), (960, 860), (960, 800)]          # out of the compressor, up to the condenser
    yy = 800; side = 1
    while yy > 320:
        p.append((1060 if side else 960, yy)); yy -= 60; p.append((1060 if side else 960, yy)); side ^= 1
    p += [(900, yy), (900, 300), (760, 300)]
    return p
PTS = loop_pts()
CUM = [0.0]
for i in range(1, len(PTS)): CUM.append(CUM[-1] + math.hypot(PTS[i][0] - PTS[i - 1][0], PTS[i][1] - PTS[i - 1][1]))
TOT = CUM[-1]

def at_s(s):
    s %= TOT
    for i in range(1, len(PTS)):
        if CUM[i] >= s:
            u = (s - CUM[i - 1]) / max(1e-6, CUM[i] - CUM[i - 1])
            return lerp(PTS[i - 1][0], PTS[i][0], u), lerp(PTS[i - 1][1], PTS[i][1], u)
    return PTS[-1]

# segment boundaries along the path
_ev0 = CUM[2]; _ev1 = CUM[PTS.index((810, 480))]; _cp0 = CUM[PTS.index((845, 860))]; _cp1 = CUM[PTS.index((915, 860))]
_cd0 = CUM[PTS.index((960, 800))]; _cd1 = CUM[len(PTS) - 3]
def stage_of(s):
    s %= TOT
    if s < _ev0: return 'exp'
    if s < _ev1: return 'evap'
    if s < _cd0: return 'comp'
    if s < _cd1: return 'cond'
    return 'exp'
def col_of(s):
    s %= TOT
    if s < _ev0: return mix(WARM, ICE, ease(s / _ev0))
    if s < _ev1: return mix(ICE, COLD, (s - _ev0) / (_ev1 - _ev0))
    if s < _cp0: return COLD
    if s < _cd0: return mix(COLD, HOT, (s - _cp0) / (_cd0 - _cp0))
    if s < _cd1: return mix(HOT, WARM, (s - _cd0) / (_cd1 - _cd0))
    return WARM

STAGE_INFO = {
 'evap': ('1  BOIL', 'evaporator · inside', [('state', 'liquid  →  gas'), ('temperature', 'about −20 °C'), ('pressure', 'low')], ICE),
 'comp': ('2  SQUEEZE', 'compressor · bottom back', [('state', 'gas  →  hot gas'), ('temperature', '−15  →  55 °C'), ('pressure', 'low  →  high')], HOT),
 'cond': ('3  COOL', 'condenser · back or sides', [('state', 'hot gas  →  liquid'), ('temperature', '55  →  35 °C'), ('pressure', 'high')], WARM),
 'exp': ('4  RELEASE', 'thin tube', [('state', 'liquid  →  icy mix'), ('temperature', '35  →  −20 °C'), ('pressure', 'high  →  low')], COLD),
}

def draw_fridge(c, t, a=1.0, door_open=0.0):
    # foam walls and inside
    rgba(c, BODY, a); rrect(c, FX0 - 6, FY0 - 6, FX1 - FX0 + 12, FY1 - FY0 + 12, 22); c.fill()
    rgba(c, FOAM, 0.9 * a); c.rectangle(FX0 + 10, FY0 + 10, FX1 - FX0 - 20, FY1 - FY0 - 20); c.fill()
    rgba(c, (0.12, 0.2, 0.32), a); c.rectangle(FX0 + 40, FY0 + 40, FX1 - FX0 - 80, FY1 - FY0 - 80); c.fill()
    # shelves and food
    rgba(c, (0.5, 0.6, 0.7), 0.6 * a); c.set_line_width(4)
    for y in (560, 720): c.move_to(FX0 + 40, y); c.line_to(FX1 - 40, y)
    c.stroke()
    rgba(c, (0.95, 0.95, 0.9), a); rrect(c, 260, 610, 50, 110, 10); c.fill(); rrect(c, 272, 590, 26, 30, 6); c.fill()   # milk
    rgba(c, (0.9, 0.5, 0.3), a); rrect(c, 360, 650, 140, 70, 10); c.fill()                                             # box
    rgba(c, (0.4, 0.75, 0.4), a); c.arc(560, 850, 36, 0, 2 * math.pi); c.fill(); c.arc(480, 856, 30, 0, 2 * math.pi); c.fill()
    text(c, 'door', FX0 - 20, FY0 + 360, 26, DIM, a, 'right', bold=False)
    text(c, 'back', FX1 + 10, FY1 + 50, 26, DIM, a, 'center', bold=False)

def draw_loop(c, t, stage='all', a=1.0, flow=1.0, hi=None):
    # pipe
    for i in range(1, len(PTS)):
        s0 = CUM[i - 1]; st = stage_of(s0 + 1)
        on = hi is None or st == hi
        thin = s0 < _ev0 or s0 >= _cd1
        rgba(c, METAL, a * (1 if on else 0.3)); c.set_line_width(6 if thin else 16)
        c.move_to(*PTS[i - 1]); c.line_to(*PTS[i]); c.stroke()
    # compressor
    on = hi is None or hi == 'comp'
    sh = 2.5 * math.sin(t * 60) if (hi == 'comp' and flow > 0) else 0
    rgba(c, (0.24, 0.25, 0.29), a * (1 if on else 0.4)); c.save(); c.translate(880 + sh, 870)
    c.move_to(-75, 50); c.line_to(-75, -10); c.curve_to(-75, -80, 75, -80, 75, -10); c.line_to(75, 50); c.close_path(); c.fill(); c.restore()
    # fluid dots
    n = 70
    for k in range(n):
        s = (k / n * TOT + t * 110 * flow) % TOT; x, y = at_s(s); st = stage_of(s)
        on = hi is None or st == hi
        if 840 < x < 925 and y > 840: continue      # hidden inside the compressor
        rgba(c, col_of(s), a * (1 if on else 0.25)); c.arc(x, y, 7 if on else 5, 0, 2 * math.pi); c.fill()

def stage_card(c, t, st, a, extra=None):
    nm, where, rows, col = STAGE_INFO[st]
    x0 = 1170
    for k, s in enumerate(('evap', 'comp', 'cond', 'exp')):
        on = s == st; w = 145
        rrect(c, x0 + k * 160, 250, w, 56, 28); rgba(c, STAGE_INFO[s][3] if on else PANEL, a); c.fill()
        text(c, STAGE_INFO[s][0].split()[1], x0 + k * 160 + w / 2, 287, 24, BG if on else DIM, a, 'center')
    text(c, nm, x0, 410, 76, col, a, disp=True)
    text(c, where, x0, 465, 34, DIM, a, bold=False)
    for k, (h, v) in enumerate(rows):
        aa = a * ph(t, 0.3 + k * 0.25, 0.3); y = 560 + k * 92
        rrect(c, x0, y - 48, 620, 78, 18); rgba(c, PANEL, aa); c.fill()
        text(c, h, x0 + 30, y + 3, 28, DIM, aa, bold=False); text(c, v, x0 + 250, y + 5, 36, INK, aa)
    if extra: text(c, extra[0], x0, 900, 40, extra[1], a * extra[2], disp=True)

def d_loop(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8; st = p['stage']
    hi = None if st == 'all' else st
    draw_fridge(c, t)
    # heat arrows
    if st == 'evap':
        for k, (x, y) in enumerate(((285, 600), (430, 640), (560, 800))):
            wavy(c, x, y, x + 20, 500, WARM, 0.9 * ph(t, 0.6 + k * 0.2, 0.4), t + k)
    if st == 'cond':
        for k, y in enumerate((380, 520, 660, 790)):
            wavy(c, 1075, y, 1130 + 20 * ph(t, 0.3, 1), y - 20, HOT, 0.9 * ph(t, 0.5 + k * 0.2, 0.4), t + k)
    draw_loop(c, t, st, 1.0, 1.0, hi)
    if st == 'comp':
        a = 0.5 + 0.5 * math.sin(t * 6)
        for r in (100, 130, 160):
            rgba(c, INK, 0.12 * a * (1 - (r - 100) / 90)); c.set_line_width(3); c.arc(880, 850, r, math.pi * 1.1, math.pi * 1.9); c.stroke()
    if st == 'exp':
        # flag the thin tube
        rgba(c, AMBER, 0.9 * (0.6 + 0.4 * math.sin(t * 5))); c.set_line_width(4); c.arc(830, 300, 34, 0, 2 * math.pi); c.stroke()
    if st == 'all':
        heading(c, 'One fluid, one loop', t, 'round and round, for years')
        lab = [('evaporator', 450, 305, ICE), ('compressor', 880, 980, INK), ('condenser', 1010, 290, WARM), ('thin tube', 790, 262, AMBER)]
        for k, (s, x, y, col) in enumerate(lab):
            text(c, s, x, y, 30, col, ph(t, 0.8 + k * 0.5, 0.4), 'center')
        aa = ph(t, 1.0, 0.5)
        text(c, 'cold inside', 1300, 560, 60, ICE, aa, disp=True)
        text(c, '→  heat moved  →', 1300, 650, 44, DIM, ph(t, 1.6, 0.5), bold=False)
        text(c, 'warm outside', 1300, 740, 60, HOT, ph(t, 2.2, 0.5), disp=True)
        return
    heading(c, {'evap': 'The evaporator', 'comp': 'The compressor', 'cond': 'The condenser', 'exp': 'The thin tube'}[st], t)
    extra = None
    if st == 'evap' and t > b[1]: extra = ('heat goes into the fluid', WARM, ph(t, b[1] + 0.2, 0.4))
    if st == 'comp' and not p.get('hot'):
        if t > b[1] and t < b[2]: extra = ('−15 °C gas vs 25 °C kitchen: stuck', DIM, ph(t, b[1] + 0.2, 0.4))
        if t > b[2]: extra = ('that black lump hums', INK, ph(t, b[2] + 0.2, 0.4))
    if st == 'comp' and p.get('hot'): extra = ('hotter than the kitchen now', HOT, ph(t, 0.5, 0.4))
    if st == 'cond' and t > b[2]: extra = ('heat flows out, the natural way', HOT, ph(t, b[2] + 0.2, 0.4))
    if st == 'cond' and t > b[3]: extra = ('gas turns back to liquid', WARM, ph(t, b[3] + 0.2, 0.4))
    if st == 'exp' and t > b[1]: extra = ('boil · squeeze · cool · release', AMBER, ph(t, b[1] + 0.2, 0.4))
    stage_card(c, t, st, ph(t, 0.2, 0.4), extra)

# ---------- hook ----------
def d_warmback(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    # fridge seen from the side, back facing right
    rgba(c, BODY); rrect(c, 520, 160, 520, 820, 26); c.fill()
    rgba(c, (0.75, 0.77, 0.8)); c.rectangle(520, 160, 40, 820); c.fill()
    rgba(c, (0.3, 0.32, 0.36)); rrect(c, 534, 360, 12, 150, 6); c.fill()
    # condenser grid on the back
    c.set_line_width(6); rgba(c, (0.25, 0.27, 0.3))
    for k in range(9): y = 230 + k * 70; c.move_to(1050, y); c.line_to(1120, y); c.stroke()
    c.move_to(1085, 220); c.line_to(1085, 800); c.stroke()
    rgba(c, (0.24, 0.25, 0.29)); c.move_to(980, 980); c.line_to(980, 900); c.curve_to(980, 850, 1110, 850, 1110, 900); c.line_to(1110, 980); c.fill()
    for k in range(5):
        wavy(c, 1140, 280 + k * 120, 1260 + 15 * math.sin(t + k), 250 + k * 120, HOT, 0.8 * ph(t, b[1] - 0.6 + k * 0.1, 0.5), t + k)
    # hand
    u = eout((t - 0.6) / 1.4); hx = lerp(1700, 1330, u)
    rgba(c, (0.85, 0.65, 0.5)); rrect(c, hx, 470, 300, 110, 50); c.fill()
    for k in range(4): rrect(c, hx - 70 + k * 4, 470 + k * 26, 110, 26, 13); c.fill()
    thermo(c, 330, 760, 4, -20, 60, ICE, ph(t, 1.0, 0.4), 'inside 4 °C')
    thermo(c, 1600, 940, 38, -20, 60, HOT, ph(t, b[1], 0.4), 'back: warm', h=200)
    if t > b[2]:
        aa = ph(t, b[2], 0.4) * (1 - ph(t, b[3] - 0.3, 0.3))
        pill(c, 'a cold machine, warm on the outside?', W / 2, 110, 40, INK, (0.03, 0.04, 0.07), aa, 'center')
    if t > b[3]:
        aa = ph(t, b[3], 0.4); rgba(c, (0.03, 0.04, 0.06), 0.88 * aa); c.paint()
        text(c, "A fridge doesn't", W / 2, 470, 96, INK, aa, 'center', disp=True)
        text(c, 'make cold.', W / 2, 590, 120, ICE, ph(t, b[3] + 0.8, 0.4), 'center', disp=True)

def particles(c, x0, y0, w, h, n, speed, col, t, seed, a=1.0):
    r = random.Random(seed)
    for k in range(n):
        px, py = r.random(), r.random(); vx, vy = r.uniform(-1, 1), r.uniform(-1, 1)
        x = x0 + 14 + (w - 28) * abs(((px + vx * speed * t) % 2) - 1); y = y0 + 14 + (h - 28) * abs(((py + vy * speed * t) % 2) - 1)
        rgba(c, col, a); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()

def d_lessheat(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Cold is just less heat', t, 'heat = how fast the tiny particles jiggle')
    for k, (lab, sp, col, x) in enumerate((('hot', 0.5, HOT, 260), ('warm', 0.22, WARM, 760), ('cold', 0.06, ICE, 1260))):
        a = ph(t, 0.5 + k * 0.4, 0.4)
        rrect(c, x, 360, 400, 400, 30); rgba(c, PANEL, a); c.fill()
        particles(c, x, 360, 400, 400, 22, sp, col, t, k, a)
        text(c, lab, x + 200, 830, 50, col, a, 'center', disp=True)
    if t > b[1]:
        a = ph(t, b[1] + 0.3, 0.4)
        wavy(c, 1460, 350, 1700, 200, WARM, a, t)
        text(c, 'cool it = take heat out', 1720, 190, 36, WARM, a, 'right')
        text(c, '…and put it somewhere else', 1720, 920, 40, INK, ph(t, b[1] + 1.8, 0.4), 'right', disp=True)

def d_teacup(c, t, dur, p):
    bg(c)
    heading(c, 'Heat flows one way on its own', t, 'from hot to cold')
    temp = lerp(80, 30, ease(t / dur))
    rgba(c, (0.95, 0.95, 0.95)); c.move_to(420, 480); c.line_to(700, 480); c.line_to(670, 780); c.line_to(450, 780); c.close_path(); c.fill()
    c.set_line_width(22); c.arc(712, 600, 60, -math.pi / 2, math.pi / 2); c.stroke()
    rgba(c, (0.55, 0.33, 0.18)); c.rectangle(435, 495, 250, 30); c.fill()
    for k in range(3):
        wavy(c, 500 + k * 60, 460, 520 + k * 60, 300, mix(HOT, DIM, 1 - (temp - 30) / 50), 0.8, t + k * 0.6, 4)
    text(c, '%d °C' % temp, 560, 880, 64, mix(HOT, WARM, 1 - (temp - 30) / 50), 1, 'center', disp=True)
    a = ph(t, 1.0, 0.4)
    text(c, 'hot  →  cold', 1050, 520, 70, INK, a, disp=True)
    text(c, 'cold  →  hot', 1050, 700, 70, DIM, ph(t, 2.4, 0.4), disp=True)
    aa = ph(t, 3.0, 0.3)
    if aa > 0:
        rgba(c, RED, aa); c.set_line_width(10); c.move_to(1030, 640); c.line_to(1480, 680); c.stroke()
        text(c, 'never by itself', 1050, 780, 36, RED, aa, bold=False)

def d_uphill(c, t, dur, p):
    bg(c)
    heading(c, 'A fridge pushes heat uphill', t, 'from the cold inside to the warmer kitchen')
    # hill: low left (inside 4 °C), high right (kitchen 25 °C)
    rgba(c, PANEL); c.move_to(160, 900); c.line_to(160, 800); c.curve_to(700, 800, 1100, 420, 1760, 420); c.line_to(1760, 900); c.close_path(); c.fill()
    text(c, 'inside · 4 °C', 200, 870, 40, ICE, ph(t, 0.4, 0.4))
    text(c, 'kitchen · 25 °C', 1720, 390, 40, HOT, ph(t, 0.7, 0.4), 'right')
    u = (t * 0.25 + 0.15) % 1; uu = ease(u)
    def hill(x): s = (x - 160) / 1600; return 800 - 380 * (3 * s * s - 2 * s * s * s)
    x = lerp(300, 1600, uu); y = hill(x)
    rgba(c, WARM); c.arc(x, y - 40, 36, 0, 2 * math.pi); c.fill(); text(c, 'heat', x, y - 30, 24, BG, 1, 'center')
    rgba(c, ICE); rrect(c, x - 150, y - 80, 70, 70, 14); c.fill(); text(c, 'pump', x - 115, y - 110, 26, ICE, 1, 'center')
    text(c, 'water flows downhill · heat flows hot → cold', W / 2, 1000 - 40, 34, DIM, ph(t, 2.0, 0.4), 'center', bold=False)

def d_pool(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Why wet skin feels cold', t, 'evaporation takes heat')
    rgba(c, (0.85, 0.65, 0.5)); c.rectangle(0, 760, W, 320); c.fill()
    text(c, 'your skin', 160, 850, 40, (0.35, 0.2, 0.12), 1)
    r = random.Random(3)
    for k in range(9):
        x = 300 + k * 160 + r.uniform(-30, 30); ph0 = r.random()
        life = ((t * 0.35 + ph0) % 1)
        size = 40 * (1 - life)
        rgba(c, BLUE, 0.85); c.arc(x, 760 - size * 0.6, size, math.pi, 2 * math.pi); c.fill()
        vy = 760 - 80 - life * 380
        rgba(c, ICE, 0.6 * (1 - life)); c.arc(x + 20 * math.sin(life * 6), vy, 10, 0, 2 * math.pi); c.fill()
        if t > b[2]: wavy(c, x, 880, x, 780, WARM, 0.7 * ph(t, b[2] + 0.1 * k, 0.4), t + k, 4, 6)
    if t > b[1]: pill(c, 'liquid → gas needs energy', 1400, 340, 40, INK, PANEL, ph(t, b[1] + 0.2, 0.4), 'center')
    if t > b[2]: pill(c, 'it takes it as heat, from you', 1400, 440, 40, WARM, PANEL, ph(t, b[2] + 0.6, 0.4), 'center')

def pot(c, x, y, col, t, a, label, temp, sub):
    rgba(c, METAL, a); rrect(c, x - 180, y - 160, 360, 260, 24); c.fill()
    rgba(c, col, a); rrect(c, x - 160, y - 140, 320, 220, 16); c.fill()
    r = random.Random(int(x))
    for k in range(14):
        px = x - 140 + r.random() * 280; life = (t * 0.9 + r.random()) % 1
        rgba(c, (1, 1, 1), 0.7 * a * (1 - life)); c.arc(px, y + 60 - life * 190, 6 + 6 * life, 0, 2 * math.pi); c.fill()
    text(c, label, x, y - 210, 44, INK, a, 'center', disp=True)
    text(c, temp, x, y + 210, 90, col, a, 'center', disp=True); text(c, sub, x, y + 270, 32, DIM, a, 'center', bold=False)

def d_boil(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A fluid that boils below zero', t, 'the refrigerant')
    pot(c, 620, 560, BLUE, t, ph(t, 0.5, 0.4), 'water', '100 °C' if t > b[1] else '', 'boils at' if t > b[1] else '')
    pot(c, 1300, 560, ICE, t, ph(t, 1.0, 0.4), 'refrigerant', '−12 °C' if t > b[1] else '', 'boils at (typical)' if t > b[1] else '')

def d_pump(c, t, dur, p):
    bg(c)
    heading(c, 'Squeeze a gas, it gets hot', t, 'like a bicycle pump after a few hard strokes')
    u = 0.5 - 0.5 * math.cos(t * 2.2); x0, x1 = 360, 1300
    px = lerp(500, 1000, u)
    rgba(c, METAL); c.set_line_width(10); rrect(c, x0, 440, x1 - x0, 240, 20); c.stroke()
    heat = clamp(t / max(dur - 1, 1))
    rgba(c, mix(COLD, HOT, heat), 0.25 + 0.25 * u); c.rectangle(px + 12, 452, x1 - px - 24, 216); c.fill()
    r = random.Random(1)
    for k in range(26):
        fx, fy = r.random(), r.random(); vx = r.uniform(-1, 1)
        sp = 0.2 + 0.8 * heat
        x = px + 30 + (x1 - px - 60) * abs(((fx + vx * sp * t) % 2) - 1); y = 470 + 180 * fy
        rgba(c, mix(COLD, HOT, heat)); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    rgba(c, (0.4, 0.43, 0.5)); c.rectangle(px - 10, 450, 22, 220); c.fill(); c.rectangle(200, 545, px - 200, 30); c.fill()
    rrect(c, 140, 470, 60, 180, 14); c.fill()
    thermo(c, 1560, 760, lerp(20, 60, heat), 0, 70, mix(COLD, HOT, heat), 1, '%d °C' % lerp(20, 60, heat))

def d_tube(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Through a tube thinner than a straw', t, 'the capillary tube')
    rgba(c, METAL); c.rectangle(100, 470, 620, 120, ); c.fill(); c.rectangle(720, 518, 520, 24); c.fill(); c.rectangle(1240, 470, 600, 120); c.fill()
    for k in range(30):
        s = (k / 30 + t * 0.12) % 1; x = 120 + s * 1700
        if x < 720: y = 485 + (k * 37 % 90); col = WARM; rr = 9
        elif x < 1240: y = 530; col = mix(WARM, ICE, (x - 720) / 520); rr = 6
        else: y = 485 + (k * 53 % 90); col = ICE; rr = 9
        rgba(c, col); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
    a = ph(t, 0.6, 0.4)
    text(c, 'warm liquid', 410, 430, 40, WARM, a, 'center'); text(c, 'high pressure', 410, 660, 36, INK, a, 'center', bold=False)
    a2 = ph(t, b[1] + 0.2, 0.4)
    text(c, 'icy cold', 1540, 430, 40, ICE, a2, 'center'); text(c, 'low pressure', 1540, 660, 36, INK, a2, 'center', bold=False)
    text(c, 'pressure drops', 980, 760, 44, AMBER, a2, 'center', disp=True)

def d_pressure(c, t, dur, p):
    bg(c)
    heading(c, 'Lower pressure, lower boiling point', t, 'boiling point of a typical refrigerant (approx.)')
    gx, gy, gw, gh = 300, 320, 1200, 560
    rgba(c, DIM, 0.6); c.set_line_width(3); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    pts = [(0.6, -24), (1, -12), (2, 7), (3, 19), (4, 28), (5, 35.5), (6, 42)]
    X = lambda bar: gx + (bar - 0.5) / 5.7 * gw; Y = lambda T: gy + gh - (T + 30) / 80 * gh
    rgba(c, INK, 0.25); c.set_line_width(2); c.move_to(gx, Y(0)); c.line_to(gx + gw, Y(0)); c.stroke()
    text(c, '0 °C', gx - 20, Y(0) + 10, 28, DIM, 1, 'right', bold=False)
    text(c, 'pressure →', gx + gw, gy + gh + 50, 30, DIM, 1, 'right', bold=False)
    u = ease((t - 0.4) / 2.0); n = int(1 + u * (len(pts) - 1) * 10)
    rgba(c, AMBER); c.set_line_width(7)
    for k in range(n):
        f = k / 10; i = min(int(f), len(pts) - 2); v = f - i
        x = X(lerp(pts[i][0], pts[i + 1][0], v)); y = Y(lerp(pts[i][1], pts[i + 1][1], v))
        (c.move_to if k == 0 else c.line_to)(x, y)
    c.stroke()
    a1 = ph(t, 2.6, 0.4); rgba(c, ICE, a1); c.arc(X(0.6), Y(-24), 16, 0, 2 * math.pi); c.fill()
    text(c, 'inside: low pressure, boils far below zero', X(0.6) + 40, Y(-24) + 10, 32, ICE, a1)
    a2 = ph(t, 3.4, 0.4); rgba(c, HOT, a2); c.arc(X(6), Y(42), 16, 0, 2 * math.pi); c.fill()
    text(c, 'back: high pressure, turns liquid at ~40 °C', X(6) - 30, Y(42) - 30, 32, HOT, a2, 'right')

# ---------- control ----------
def d_thermo(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'The thermostat', t, 'switch on at 5 °C, off at 3 °C (typical)')
    gx, gy, gw, gh = 220, 330, 1480, 360
    Y = lambda T: gy + gh - (T - 1) / 6 * gh
    rgba(c, DIM, 0.5); c.set_line_width(2); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    for T in (3, 5):
        rgba(c, INK, 0.2); c.set_dash([10, 10]); c.move_to(gx, Y(T)); c.line_to(gx + gw, Y(T)); c.stroke(); c.set_dash([])
        text(c, '%d °C' % T, gx - 16, Y(T) + 10, 30, DIM, 1, 'right', bold=False)
    inv = t > b[3]
    span = clamp((t - b[1] + 1) / 4) if not inv else 1
    # simulate
    T = 4.0; on = False; pts = []; ons = []
    for k in range(400):
        x = k / 400
        if not inv or x < 0.5:
            if T >= 5: on = True
            if T <= 3: on = False
            T += (-0.09 if on else 0.035)
        else:
            on = True; T += (4.0 - T) * 0.05 + 0.02 * math.sin(k * 0.3)
        pts.append((gx + x * gw, Y(T))); ons.append(on)
    m = int(400 * (span if not inv else 1))
    rgba(c, ICE); c.set_line_width(5)
    for k in range(m): (c.move_to if k == 0 else c.line_to)(*pts[k])
    c.stroke()
    # compressor strip
    text(c, 'compressor', gx - 16, 800, 28, DIM, ph(t, b[1], 0.4), 'right', bold=False)
    for k in range(m):
        if ons[k]:
            spd = 1.0 if (not inv or k < 200) else 0.45 + 0.1 * math.sin(k * 0.3)
            rgba(c, GREEN, 0.8 * ph(t, b[1], 0.4)); c.rectangle(pts[k][0], 810 - 50 * spd, gw / 400 + 0.5, 50 * spd); c.fill()
    if inv:
        a = ph(t, b[3] + 0.3, 0.4)
        rgba(c, AMBER, a); c.set_line_width(3); c.move_to(gx + gw / 2, gy - 20); c.line_to(gx + gw / 2, 830); c.stroke()
        pill(c, 'inverter: slows down instead of stopping', gx + gw / 2 + 30, gy - 10, 32, (0.1, 0.07, 0), AMBER, a)
    if t > b[4]:
        a = ph(t, b[4] + 0.2, 0.4); pill(c, 'freezer: about −18 °C, same loop', W / 2, 930, 40, INK, (0.1, 0.25, 0.45), a, 'center')

# ---------- frost ----------
def d_frost(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'Frost: a blanket on the pipe', t)
    fr = clamp((t - 1.0) / max(1, b[2] - 1)) * (1 - clamp((t - b[3] - 1.5) / 3))
    for k in range(4):
        y = 360 + k * 90
        if fr > 0:
            rgba(c, (0.92, 0.96, 1.0), 0.9); c.set_line_width(16 + 46 * fr); c.move_to(300, y); c.line_to(1100, y); c.stroke()
        rgba(c, METAL); c.set_line_width(16); c.move_to(300, y); c.line_to(1100, y); c.stroke()
    # damp air
    if t < b[3]:
        r = random.Random(5)
        for k in range(16):
            s = (t * 0.4 + r.random()) % 1; x = 1500 - s * 600; y = 330 + r.random() * 300
            rgba(c, (0.8, 0.85, 0.9), 0.5 * (1 - s)); c.arc(x, y, 8, 0, 2 * math.pi); c.fill()
        text(c, 'warm, damp air', 1500, 300, 34, DIM, ph(t, 0.6, 0.4), 'center', bold=False)
    if t > b[2] and t < b[3]:
        a = ph(t, b[2] + 0.2, 0.4)
        for k in range(3): wavy(c, 500 + k * 200, 800, 500 + k * 200, 720 - 40 * fr, WARM, 0.6 * a, t + k)
        rgba(c, RED, a); c.set_line_width(8); c.move_to(420, 740); c.line_to(980, 640); c.stroke()
        text(c, 'heat can’t reach the pipe', 1200, 760, 40, RED, a)
    if t > b[3]:
        a = ph(t, b[3] + 0.2, 0.4)
        rgba(c, (0.3, 0.33, 0.4), 0.55 * a); c.rectangle(1140, 300, 30, 380); c.fill()
        text(c, 'panel', 1155, 290, 26, DIM, a, 'center', bold=False)
        c.save(); c.translate(1300, 500); c.rotate(t * 8)
        for k in range(3): rgba(c, INK, 0.8 * a); c.rotate(2 * math.pi / 3); c.move_to(0, 0); c.arc(0, 0, 70, -0.25, 0.25); c.close_path(); c.fill()
        c.restore(); text(c, 'fan', 1300, 620, 28, DIM, a, 'center', bold=False)
        glow = a * (0.5 + 0.5 * math.sin(t * 4)) * clamp((t - b[3] - 1) / 0.5)
        rgba(c, RED, glow); c.set_line_width(10); c.move_to(300, 690); c.line_to(1100, 690); c.stroke()
        text(c, 'defrost heater · a few minutes, a few times a day', 300, 740, 32, RED, glow)
    if t > b[4]:
        a = ph(t, b[4] + 0.2, 0.4)
        rgba(c, BLUE, a); c.set_line_width(6); c.move_to(700, 760); c.line_to(700, 880); c.line_to(1450, 880); c.line_to(1450, 920); c.stroke()
        rgba(c, (0.08, 0.08, 0.1), a); c.move_to(1330, 1040); c.line_to(1330, 990); c.curve_to(1330, 950, 1570, 950, 1570, 990); c.line_to(1570, 1040); c.fill()
        rgba(c, METAL, a); rrect(c, 1360, 920, 180, 40, 8); c.fill()
        for k in range(3): wavy(c, 1400 + k * 40, 910, 1410 + k * 40, 820, (0.8, 0.85, 0.9), 0.6 * a, t + k, 3, 5)
        text(c, 'tray on the warm compressor', 1300, 850, 30, INK, a, 'right')

# ---------- the box ----------
def d_box(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'The box', t, 'foam walls · magnetic seal · cold air falls')
    if t < b[3]:
        # wall cross-section
        a = ph(t, b[1], 0.4)
        rgba(c, BODY, a); c.rectangle(300, 330, 40, 560); c.fill(); rgba(c, (0.85, 0.9, 0.95), a); c.rectangle(660, 330, 30, 560); c.fill()
        rgba(c, FOAM, a); c.rectangle(340, 330, 320, 560); c.fill()
        r = random.Random(2)
        for k in range(140):
            rgba(c, (1, 1, 1), 0.5 * a); c.arc(350 + r.random() * 300, 340 + r.random() * 540, 4 + r.random() * 9, 0, 2 * math.pi); c.fill()
        text(c, 'kitchen', 200, 300, 32, HOT, a, 'center'); text(c, 'inside', 780, 300, 32, ICE, a, 'center')
        for k in range(3):
            y = 430 + k * 160; u = ((t * 0.6 + k * 0.3) % 1)
            x = lerp(120, 330, min(1, u * 1.6)) if u < 0.62 else lerp(330, 160, (u - 0.62) / 0.38)
            rgba(c, HOT, a); c.arc(x, y, 14, 0, 2 * math.pi); c.fill()
        text(c, 'foam full of gas bubbles', 500, 950, 34, FOAM, a, 'center')
        if t > b[2]:
            a2 = ph(t, b[2] + 0.2, 0.4)
            rgba(c, BODY, a2); c.rectangle(1050, 330, 60, 560); c.fill()          # cabinet edge
            rgba(c, BODY, a2); c.rectangle(1330, 330, 60, 560); c.fill()          # door
            rgba(c, (0.25, 0.27, 0.3), a2); rrect(c, 1180, 520, 150, 160, 30); c.fill()
            rgba(c, RED, a2); c.rectangle(1130, 560, 40, 80); c.fill()
            text(c, 'N', 1150, 612, 30, INK, a2, 'center'); text(c, 'rubber seal, magnet inside', 1220, 950, 34, INK, a2, 'center')
            for k in range(3): arrow(c, 1300, 560 + k * 40, 1180, 560 + k * 40, AMBER, 4, 14, a2 * (0.5 + 0.5 * math.sin(t * 4)))
    else:
        tt = t - b[3]; a = ph(tt, 0, 0.4)
        rgba(c, BODY, a); rrect(c, 700, 260, 520, 720, 22); c.fill()
        rgba(c, (0.12, 0.2, 0.32), a); c.rectangle(740, 300, 440, 640); c.fill()
        rgba(c, BODY, a); c.move_to(700, 260); c.line_to(480, 330); c.line_to(480, 910); c.line_to(700, 980); c.close_path(); c.fill()
        r = random.Random(4)
        for k in range(40):
            s = (tt * 0.35 + r.random()) % 1; x0 = 760 + r.random() * 400
            x = x0 - s * s * 500; y = 600 + r.random() * 300 + s * 200
            if y > 990: continue
            rgba(c, ICE, 0.6 * (1 - s) * a); c.arc(x, y, 10, 0, 2 * math.pi); c.fill()
        text(c, 'cold air falls out the bottom', 1300, 900, 40, ICE, ph(tt, 0.8, 0.4), disp=True)
        text(c, 'cold air is heavier', 1300, 960, 32, DIM, ph(tt, 1.4, 0.4), bold=False)

# ---------- the fluid ----------
GAS = [('1900s', 'ammonia & co.', 'works well, dangerous if it leaks', RED),
       ('1930s', 'CFCs', 'safe to breathe, “perfect”', BLUE),
       ('1987', 'phase-out agreed', 'they were thinning the ozone layer', AMBER),
       ('today', 'isobutane', 'tiny amount, sealed for life', GREEN)]
def d_gas(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'The fluid in the pipes', t)
    rgba(c, DIM, 0.5); c.set_line_width(4); c.move_to(200, 560); c.line_to(1720, 560); c.stroke()
    starts = [b[1], b[2], b[2] + 3.0, b[3] + 1.5]
    for k, (yr, nm, sub, col) in enumerate(GAS):
        a = ph(t, starts[k], 0.4); x = 300 + k * 440
        rgba(c, col, a); c.arc(x, 560, 22, 0, 2 * math.pi); c.fill()
        text(c, yr, x, 500, 44, col, a, 'center', disp=True)
        rrect(c, x - 200, 620, 400, 200, 24); rgba(c, PANEL, a); c.fill()
        text(c, nm, x, 700, 40, INK, a, 'center', disp=True)
        for j, ln in enumerate(chunks(sub, 22)): text(c, ln, x, 760 + j * 40, 28, DIM, a, 'center', bold=False)

# ---------- payoff ----------
RECAP = [('It moves heat', 'it doesn’t make cold', INK), ('1 · Boil', 'soaks up heat inside', ICE), ('2 · Squeeze', 'compressor makes it hot', HOT),
         ('3 · Cool', 'the back lets heat out', WARM), ('4 · Release', 'thin tube, icy again', COLD)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How a fridge makes things cold', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 330 + k * 105
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 860, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[6] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        for k in range(4): wavy(c, 760 + k * 120, 500, 790 + k * 120, 300, HOT, a * 0.8, t + k)
        text(c, 'That warm back?', W / 2, 640, 70, INK, ph(t, b[6] + 1.0, 0.4), 'center', disp=True)
        text(c, "It's the inside of your fridge.", W / 2, 740, 60, ICE, ph(t, b[6] + 2.4, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 4 · THE FRIDGE', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(loop=d_loop, warmback=d_warmback, lessheat=d_lessheat, teacup=d_teacup, uphill=d_uphill, pool=d_pool, boil=d_boil,
            pump=d_pump, tube=d_tube, pressure=d_pressure, thermo=d_thermo, frost=d_frost, box=d_box, gas=d_gas, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'warmback': out += [(t0 + b[3] + 0.1, 'thud', 0.7)]
        if k == 'teacup': out += [(t0 + 3.0, 'buzz', 0.4)]
        if k == 'loop' and s['p'].get('intro'): out += [(t0 + 0.8 + i * 0.5, 'pop', 0.5) for i in range(4)]
        if k == 'loop' and s['p']['stage'] == 'comp' and not s['p'].get('hot'): out += [(t0 + b[2] + 0.1, 'hum', 0.6)]
        if k == 'pump': out += [(t0 + 0.7 + i * 2 * math.pi / 2.2, 'whoosh', 0.25) for i in range(int(s['dur'] / 2.86) + 1)]
        if k == 'tube': out += [(t0 + b[1] + 0.2, 'whoosh', 0.4)]
        if k == 'boil': out += [(t0 + b[1] + 0.1, 'pop', 0.6)]
        if k == 'thermo': out += [(t0 + b[1] + 0.2, 'click', 0.7), (t0 + b[3] + 0.3, 'pop', 0.5)]
        if k == 'frost': out += [(t0 + b[3] + 1.2, 'hum', 0.4), (t0 + b[4] + 0.4, 'ding', 0.3)]
        if k == 'box': out += [(t0 + b[2] + 0.4, 'snap', 0.5), (t0 + b[3] + 0.2, 'whoosh', 0.4)]
        if k == 'gas': out += [(t0 + x, 'pop', 0.5) for x in (b[1], b[2], b[2] + 3.0, b[3] + 1.5)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(5)] + [(t0 + b[6] + 0.2, 'thud', 0.5)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
        if k in ('series', 'endcard'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
