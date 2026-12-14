# Episode 3 pictures: how traffic lights decide when to turn green. Left-hand traffic (as in India).
import math, random
from core import *

SPEC = [
 (0, 1, 'redwait', {}),
 (2, 2, 'seen', {}),
 (3, 3, 'box', {}),
 (4, 6, 'conflicts', {}),
 (7, 7, 'share', {}),
 (8, 9, 'box', dict(inside=True)),
 (10, 13, 'cycle', {}),
 (14, 14, 'comment', dict(q='Longest red light you ever waited at?', a='Tell me the minutes', b='…and the city')),
 (15, 15, 'amberhead', {}),
 (16, 19, 'dilemma', {}),
 (20, 21, 'allred', {}),
 (22, 25, 'loop', {}),
 (26, 26, 'camera', {}),
 (27, 30, 'actuated', {}),
 (31, 35, 'wave', {}),
 (36, 36, 'centre', {}),
 (37, 42, 'monitor', {}),
 (43, 45, 'button', {}),
 (46, 52, 'recap', {}),
 (53, 53, 'series', {}),
 (54, 54, 'choices', dict(title='What should I explain next?', opts=('How your phone\nfinds you offline', 'How a fridge\nmakes cold', 'How a microwave\nheats food'))),
 (55, 55, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('forty five seconds', '45 seconds'), ('Side road gets twenty', 'Side road gets 20')]

ROAD = (0.2, 0.22, 0.26); MARK = (0.85, 0.86, 0.88); GRASS = (0.1, 0.16, 0.12)
CX, CY, RW = 1300, 560, 220        # junction centre and road width
HALF = RW / 2; STOP = HALF + 30     # stop line distance from centre
CARCOLS = [(0.85, 0.3, 0.3), (0.3, 0.55, 0.9), (0.9, 0.9, 0.92), (0.95, 0.75, 0.25), (0.35, 0.75, 0.5), (0.6, 0.6, 0.65)]

# ---------- junction ----------
def lamp_col(s):
    return {'green': GREEN, 'amber': AMBER, 'red': RED, 'flash': AMBER, 'off': (0.2, 0.2, 0.22)}[s]

def head(c, x, y, state, sc=1.0, t=0.0):
    """small 3-lamp head (top->bottom red, amber, green)"""
    rgba(c, (0.05, 0.05, 0.06)); rrect(c, x - 16 * sc, y - 42 * sc, 32 * sc, 84 * sc, 8 * sc); c.fill()
    for k, nm in enumerate(('red', 'amber', 'green')):
        on = state == nm or (state == 'flash' and nm == 'amber' and int(t * 2) % 2 == 0)
        col = lamp_col(nm) if on else (0.18, 0.18, 0.2)
        if on:
            g = cairo.RadialGradient(x, y - 26 * sc + k * 26 * sc, 2, x, y - 26 * sc + k * 26 * sc, 34 * sc)
            g.add_color_stop_rgba(0, *col, 0.6); g.add_color_stop_rgba(1, *col, 0); c.set_source(g)
            c.arc(x, y - 26 * sc + k * 26 * sc, 34 * sc, 0, 2 * math.pi); c.fill()
        rgba(c, col); c.arc(x, y - 26 * sc + k * 26 * sc, 10 * sc, 0, 2 * math.pi); c.fill()

def car(c, x, y, horiz, col, a=1.0):
    w, h = (70, 36) if horiz else (36, 70)
    rgba(c, col, a); rrect(c, x - w / 2, y - h / 2, w, h, 9); c.fill()
    rgba(c, (0.1, 0.12, 0.16), 0.7 * a)
    if horiz: c.rectangle(x - 8, y - 14, 18, 28)
    else: c.rectangle(x - 14, y - 8, 28, 18)
    c.fill()

def junction(c, ew='red', ns='green', t=0.0, loops=(), loop_on=(), x0=None):
    rgba(c, GRASS); c.rectangle(x0 if x0 is not None else 0, 0, W, H); c.fill()
    rgba(c, ROAD); c.rectangle(x0 if x0 is not None else 0, CY - HALF, W, RW); c.rectangle(CX - HALF, 0, RW, H); c.fill()
    c.set_line_width(4); rgba(c, MARK); c.set_dash([30, 24])
    c.move_to(x0 if x0 is not None else 0, CY); c.line_to(CX - STOP, CY); c.move_to(CX + STOP, CY); c.line_to(W, CY)
    c.move_to(CX, 0); c.line_to(CX, CY - STOP); c.move_to(CX, CY + STOP); c.line_to(CX, H); c.stroke(); c.set_dash([])
    # stop lines (left-hand traffic: EB uses top lane, WB bottom, SB right, NB left)
    c.set_line_width(8)
    c.move_to(CX - STOP, CY - HALF); c.line_to(CX - STOP, CY); c.move_to(CX + STOP, CY); c.line_to(CX + STOP, CY + HALF)
    c.move_to(CX, CY - STOP); c.line_to(CX + HALF, CY - STOP); c.move_to(CX - HALF, CY + STOP); c.line_to(CX, CY + STOP); c.stroke()
    for key in loops:
        on = key in loop_on
        x, y, w, h = {'E': (CX - STOP - 130, CY - HALF + 14, 110, HALF - 28), 'S': (CX - HALF + 14, CY + STOP + 20, HALF - 28, 110),
                      'N': (CX + 14, CY - STOP - 130, HALF - 28, 110), 'W': (CX + STOP + 20, CY + 14, 110, HALF - 28)}[key]
        c.set_line_width(4); rgba(c, AMBER if on else (0.5, 0.5, 0.52)); c.rectangle(x, y, w, h); c.stroke()
    head(c, CX - STOP - 40, CY - HALF - 60, ew, 1.0, t); head(c, CX + STOP + 40, CY + HALF + 60, ew, 1.0, t)
    head(c, CX + HALF + 60, CY - STOP - 40, ns, 1.0, t); head(c, CX - HALF - 60, CY + STOP + 40, ns, 1.0, t)

LANE = {'E': (CY - HALF / 2), 'W': (CY + HALF / 2), 'S': (CX + HALF / 2), 'N': (CX - HALF / 2)}

def place(c, d, s, col, a=1.0):
    """d = direction of travel; s = distance travelled from the screen edge; returns centre"""
    if d == 'E': x, y = s, LANE['E']
    elif d == 'W': x, y = W - s, LANE['W']
    elif d == 'S': x, y = LANE['S'], s
    else: x, y = LANE['N'], H - s
    car(c, x, y, d in 'EW', col, a); return x, y

def stop_s(d, k=0):
    """distance-from-edge where the k-th queued car stops"""
    edge = {'E': CX - STOP, 'W': W - (CX + STOP), 'S': CY - STOP, 'N': H - (CY + STOP)}[d]
    return edge - 45 - k * 90

def mover(t, d, t0, k, tg, v=320):
    """car entering at t0, queuing k-th, released at green time tg (None = no green)"""
    s_stop = stop_s(d, k); s = v * max(0, t - t0)
    if tg is None or t < tg + k * 0.6: return min(s, s_stop)
    reach = t0 + s_stop / v
    start = max(tg + k * 0.6, reach)
    if t < start: return s_stop
    return s_stop + v * (t - start) * min(1, (t - start) / 0.8 + 0.2)

def timer_pill(c, s, x, y, col=INK):
    pill(c, s, x, y, 40, col, (0.03, 0.04, 0.07))

# ---------- hook ----------
def d_redwait(c, t, dur, p):
    b = p['beats'] + [dur] * 2
    junction(c, 'red', 'green', t)
    place(c, 'E', stop_s('E'), AMBER)
    rgba(c, (0.03, 0.04, 0.07), 0.85); c.rectangle(0, 0, 640, H); c.fill()
    text(c, 'you', CX - STOP - 160, LANE['E'] - 40, 28, AMBER, 1)
    secs = 30 + int(t * 3)
    text(c, 'waiting', 100, 420, 36, DIM, 1); text(c, '0:%02d' % min(59, secs), 100, 540, 130, INK, 1, disp=True)
    text(c, 'cross road: empty', 100, 620, 34, DIM, ph(t, 0.8, 0.4), bold=False)
    if t > b[1]: text(c, 'still red.', 100, 760, 80, RED, ph(t, b[1] + 0.1, 0.3), disp=True)

def d_seen(c, t, dur, p):
    ns = 'red' if t < 1.6 else 'amber' if t < 2.2 else 'green'
    junction(c, 'red', 'red' if t < 2.6 else 'green', t, loops=('S',), loop_on=('S',) if t > 1.0 else ())
    if t >= 1.6 and t < 2.6:
        head(c, CX - STOP - 40, CY - HALF - 60, 'amber' if t < 2.2 else 'red', 1.0, t)
    s = mover(t, 'N', 0.0, 0, 2.6, 380)
    place(c, 'N', s, AMBER)
    rgba(c, (0.03, 0.04, 0.07), 0.85); c.rectangle(0, 0, 640, H); c.fill()
    text(c, 'as if it', 100, 460, 70, INK, ph(t, 0.4, 0.4), disp=True)
    text(c, 'saw you', 100, 550, 70, GREEN, ph(t, 2.6, 0.3), disp=True)

def cabinet(c, x, y, a=1.0, open_=0.0, t=0.0):
    rgba(c, (0.55, 0.6, 0.55), a); rrect(c, x - 160, y - 260, 320, 520, 14); c.fill()
    rgba(c, (0.12, 0.14, 0.18), a * open_); c.rectangle(x - 140, y - 240, 280, 480); c.fill()
    if open_ > 0.3:
        aa = a * open_
        rrect(c, x - 110, y - 200, 220, 140, 10); rgba(c, (0.1, 0.35, 0.2), aa); c.fill()
        for k in range(6): rgba(c, (0.8, 0.7, 0.3), aa); c.rectangle(x - 100 + k * 36, y - 80, 20, 10); c.fill()
        text(c, 'CONTROLLER', x, y - 120, 24, INK, aa, 'center')
        for k in range(4):
            on = int(t * 2 + k) % 3 == 0; rgba(c, GREEN if on else (0.2, 0.25, 0.2), aa); c.arc(x - 60 + k * 40, y - 20, 9, 0, 2 * math.pi); c.fill()
        rgba(c, (0.25, 0.27, 0.3), aa); c.rectangle(x - 110, y + 20, 220, 180); c.fill()
        c.set_line_width(3)
        for k in range(8): rgba(c, CARCOLS[k % 6], aa); c.move_to(x - 100 + k * 28, y + 30); c.line_to(x - 100 + k * 28, y + 190); c.stroke()
        text(c, 'to the lamps', x, y + 230, 22, DIM, aa, 'center', bold=False)
    # door swings
    dw = 320 * (1 - open_ * 0.85)
    rgba(c, (0.62, 0.67, 0.62), a); c.rectangle(x - 160, y - 260, dw, 520); c.fill()
    rgba(c, (0.4, 0.44, 0.4), a); c.rectangle(x - 160 + dw - 30, y - 20, 12, 40); c.fill()

def d_box(c, t, dur, p):
    bg(c)
    inside = p.get('inside')
    heading(c, 'The box at the corner' if not inside else 'The controller', t, None if not inside else 'a small computer that runs the junction')
    op = ph(t, 1.0, 1.0) if not inside else 1.0
    cabinet(c, 1300, 600, 1, op, t)
    if inside:
        b = p['beats'] + [dur] * 2
        pill(c, 'it decides every green', 160, 600, 36, INK, PANEL, ph(t, b[0] + 1.0, 0.3))
        if len(p['beats']) > 1: pill(c, 'simplest version: a timetable', 160, 680, 36, (0.1, 0.07, 0), AMBER, ph(t, b[1] + 0.2, 0.3))
    else:
        text(c, 'is anyone watching?', 160, 600, 56, AMBER, ph(t, 0.4, 0.4), disp=True)

# ---------- problem ----------
def d_conflicts(c, t, dur, p):
    b = p['beats'] + [dur] * 3
    junction(c, 'off', 'off', t)
    rgba(c, (0.03, 0.04, 0.07), 0.85); c.rectangle(0, 0, 640, H); c.fill()
    text(c, 'one square,', 100, 420, 60, INK, ph(t, 0.3, 0.4), disp=True); text(c, 'four roads', 100, 500, 60, AMBER, ph(t, 0.6, 0.4), disp=True)
    a = ph(t, b[1], 0.4)
    if a > 0:
        c.set_line_width(6)
        for d, col in (('E', BLUE), ('W', BLUE), ('N', GREEN), ('S', GREEN)):
            rgba(c, col, 0.8 * a)
            if d == 'E': c.move_to(640, LANE['E']); c.line_to(W, LANE['E'])
            if d == 'W': c.move_to(W, LANE['W']); c.line_to(640, LANE['W'])
            if d == 'N': c.move_to(LANE['N'], H); c.line_to(LANE['N'], 0)
            if d == 'S': c.move_to(LANE['S'], 0); c.line_to(LANE['S'], H)
            c.stroke()
        # right turns (across traffic, in left-hand traffic) as curves
        rgba(c, AMBER, 0.8 * a); c.move_to(CX - STOP, LANE['E']); c.curve_to(CX, LANE['E'], LANE['S'], CY, LANE['S'], CY + STOP); c.stroke()
        for (x, y) in ((LANE['N'], LANE['E']), (LANE['S'], LANE['E']), (LANE['N'], LANE['W']), (LANE['S'], LANE['W']), (CX + 20, CY + 20)):
            rgba(c, RED, a); c.arc(x, y, 14, 0, 2 * math.pi); c.fill()
        text(c, 'paths cross', 100, 620, 40, RED, a, bold=False)
        text(c, 'people on foot cross everyone', 100, 680, 34, DIM, ph(t, b[1] + 1.5, 0.4), bold=False)
    if t > b[2]:
        aa = ph(t, b[2] + 0.2, 0.3)
        rgba(c, (0.03, 0.04, 0.07), 0.9 * aa); c.rectangle(0, 720, 640, 200); c.fill()
        text(c, 'all at once: crashes', 100, 790, 38, RED, aa)
        text(c, 'one by one: endless queues', 100, 850, 38, AMBER, ph(t, b[2] + 1.6, 0.3))

def d_share(c, t, dur, p):
    bg(c); heading(c, 'Share the square: safely, fairly', t, 'every few seconds, all day')
    x0, y0, w = 160, 480, 1600
    parts = [(45, GREEN, 'main road'), (3, AMBER, ''), (2, RED, ''), (20, BLUE, 'side road'), (3, AMBER, ''), (2, RED, '')]
    tot = sum(q[0] for q in parts); x = x0; rv = eout((t - 0.4) / 2.0)
    for d, col, lab in parts:
        ww = w * d / tot * rv; rgba(c, col); rrect(c, x, y0, max(0, ww - 4), 90, 10); c.fill()
        if lab and rv > 0.9: text(c, lab, x + 20, y0 + 58, 32, BG, 1)
        x += w * d / tot * rv

# ---------- the plan ----------
PLAN = [('main', 45, 'green'), ('main', 3, 'amber'), ('all', 2, 'red'), ('side', 20, 'green'), ('side', 3, 'amber'), ('all', 2, 'red')]
CYCLE = sum(q[1] for q in PLAN)

def plan_state(tc):
    tc %= CYCLE; acc = 0
    for who, d, st in PLAN:
        if tc < acc + d:
            ew = st if who == 'main' else 'red'; ns = st if who == 'side' else 'red'; return ew, ns, who, st
        acc += d
    return 'red', 'red', 'all', 'red'

def cycle_bar(c, x0, y0, w, tc, a=1.0, label=True):
    x = x0
    for who, d, st in PLAN:
        ww = w * d / CYCLE; col = lamp_col(st) if who != 'all' else RED
        rgba(c, col if who == 'main' or st != 'green' else BLUE, a); rrect(c, x, y0, ww - 3, 60, 8); c.fill()
        if label and d >= 20: text(c, ('MAIN %d s' if who == 'main' else 'SIDE %d s') % d, x + 16, y0 + 40, 26, BG, a)
        x += ww
    px = x0 + w * (tc % CYCLE) / CYCLE
    rgba(c, INK, a); c.rectangle(px - 2, y0 - 16, 4, 92); c.fill()

def d_cycle(c, t, dur, p):
    b = p['beats'] + [dur] * 4
    tc = t * 6.0
    ew, ns, who, st = plan_state(tc)
    junction(c, ew, ns, t, x0=700)
    rgba(c, (0.03, 0.04, 0.07), 0.92); c.rectangle(0, 0, 760, H); c.fill()
    text(c, 'A fixed plan', 80, 190, 60, INK, ph(t, 0.2, 0.4), disp=True)
    cycle_bar(c, 80, 260, 600, tc, ph(t, 0.4, 0.4))
    text(c, '1 cycle = %d s' % CYCLE, 80, 380, 34, DIM, ph(t, b[1], 0.4))
    if t > b[1]:
        text(c, 'phase:', 80, 450, 30, DIM, 1, bold=False); text(c, ('MAIN ' if who == 'main' else 'SIDE ' if who == 'side' else 'ALL ') + st.upper(), 190, 450, 34, lamp_col(st), 1)
    if t > b[2]:
        for k, s in enumerate(('morning rush plan', 'evening plan', 'night plan')):
            pill(c, s, 80, 540 + k * 64, 30, INK, PANEL, ph(t, b[2] + 0.4 + k * 0.4, 0.3))
    if t > b[3]:
        aa = ph(t, b[3] + 0.2, 0.3)
        rgba(c, (0.03, 0.04, 0.07), 0.95 * aa); c.rectangle(0, 720, 760, 200); c.fill()
        text(c, "it isn't looking.", 80, 800, 50, RED, aa, disp=True)
        text(c, "it's following the clock.", 80, 860, 40, INK, ph(t, b[3] + 1.0, 0.3), bold=False)
    # cars on the plan
    for k in range(3):
        place(c, 'E', mover(t % 12, 'E', k * 1.0, k, None if ew == 'red' else 0.0), CARCOLS[k])

# ---------- amber ----------
def d_amberhead(c, t, dur, p):
    bg(c)
    head(c, W / 2, 520, 'amber', 4.0, t)
    text(c, "Amber isn't decoration.", W / 2, 900, 56, INK, ph(t, 0.4, 0.4), 'center', disp=True)

def d_dilemma(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 5
    heading(c, "Amber is maths", t, 'time to react + distance to stop: grows with speed')
    ry = 520; sx = 1500
    rgba(c, ROAD); c.rectangle(0, ry - 60, W, 120); c.fill()
    rgba(c, MARK); c.rectangle(sx, ry - 60, 10, 120); c.fill()
    head(c, sx + 60, ry - 140, 'amber' if t > b[0] + 1.0 else 'green', 1.2, t)
    xcar = lerp(200, sx - 150, clamp(t / 6))
    car(c, xcar, ry, True, AMBER)
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.4)
        react, stop = 180, 300
        rgba(c, BLUE, 0.6 * a); c.rectangle(sx - react - stop, ry + 80, react, 30); c.fill()
        rgba(c, AMBER, 0.6 * a); c.rectangle(sx - stop, ry + 80, stop, 30); c.fill()
        text(c, 'react', sx - stop - react / 2, ry + 150, 28, BLUE, a, 'center'); text(c, 'brake to a stop', sx - stop / 2, ry + 150, 28, AMBER, a, 'center')
    if t > b[2]:
        a = ph(t, b[2] + 0.2, 0.4)
        for k, (v, am) in enumerate(((30, 3.0), (50, 3.5), (70, 4.5))):
            x = 160 + k * 300
            rrect(c, x, 740, 260, 130, 20); rgba(c, PANEL, ph(t, b[2] + 0.4 + k * 0.4, 0.3)); c.fill()
            text(c, '%d km/h' % v, x + 30, 790, 30, DIM, ph(t, b[2] + 0.4 + k * 0.4, 0.3))
            text(c, '≈ %.1f s' % am, x + 30, 850, 50, AMBER, ph(t, b[2] + 0.4 + k * 0.4, 0.3), disp=True)
        text(c, 'typical amber times', 1100, 820, 30, DIM, a, bold=False)
    if t > b[3]:
        a = ph(t, b[3] + 0.2, 0.4)
        rgba(c, RED, 0.35 * a); c.rectangle(sx - 420, ry - 60, 260, 120); c.fill()
        text(c, 'DILEMMA ZONE', sx - 290, ry - 90, 34, RED, a, 'center', disp=True)
        text(c, "can't stop in time, can't clear in time", sx - 290, ry + 230, 28, INK, a, 'center', bold=False)

def d_allred(c, t, dur, p):
    b = p['beats'] + [dur] * 2
    junction(c, 'red', 'red', t)
    # last car clearing the middle
    x = lerp(CX - STOP, W + 60, eout(t / 2.5)); car(c, x, LANE['E'], True, AMBER)
    for k in range(2): place(c, 'N', stop_s('N', k), CARCOLS[k + 1])
    rgba(c, (0.03, 0.04, 0.07), 0.88); c.rectangle(0, 0, 640, H); c.fill()
    text(c, 'ALL RED', 100, 460, 90, RED, ph(t, 0.2, 0.3), disp=True)
    text(c, 'for a second or two', 100, 530, 34, DIM, ph(t, 0.5, 0.3), bold=False)
    if t > b[1]: text(c, 'lets the last car clear', 100, 640, 40, INK, ph(t, b[1] + 0.2, 0.3), bold=False)

# ---------- sensing ----------
def d_loop(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A loop of wire under the road', t)
    ry, lx, lw = 600, 760, 420
    rgba(c, ROAD); c.rectangle(0, ry - 130, W, 260); c.fill()
    rgba(c, MARK); c.rectangle(1300, ry - 130, 10, 260); c.fill(); text(c, 'stop line', 1320, ry - 150, 26, DIM, 1, bold=False)
    a1 = ph(t, 0.4, 0.4)
    c.set_line_width(3); rgba(c, (0.05, 0.05, 0.06), a1); c.rectangle(lx, ry - 90, lw, 180); c.stroke()
    carx = lerp(-100, lx + lw / 2, eout((t - b[3] - 0.2) / 1.6)) if t > b[3] else -200
    on = abs(carx - (lx + lw / 2)) < 120
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.4)
        c.set_line_width(6); rgba(c, AMBER, a); c.rectangle(lx, ry - 90, lw, 180); c.stroke()
        # current dots
        per = 2 * (lw + 180); k0 = (t * 300) % per
        for k in range(10):
            d = (k0 + k * per / 10) % per
            if d < lw: x, y = lx + d, ry - 90
            elif d < lw + 180: x, y = lx + lw, ry - 90 + d - lw
            elif d < 2 * lw + 180: x, y = lx + lw - (d - lw - 180), ry + 90
            else: x, y = lx, ry + 90 - (d - 2 * lw - 180)
            rgba(c, INK, a); c.arc(x, y, 6, 0, 2 * math.pi); c.fill()
    if t > b[2]:
        a = ph(t, b[2] + 0.2, 0.5)
        for k in range(4):
            r = 60 + k * 50 + (t * 20) % 50; squash = 0.55 if on else 1.0
            c.save(); c.translate(lx + lw / 2, ry); c.scale(1.6, 0.6 * squash); c.set_line_width(3)
            rgba(c, BLUE, a * (0.8 - k * 0.15)); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.stroke()
        text(c, 'invisible magnetic field', lx + lw / 2, ry - 160, 30, BLUE, a, 'center')
    if t > b[3]:
        car(c, carx, ry, True, AMBER)
        led = GREEN if on else (0.2, 0.22, 0.25)
        rrect(c, 1500, 260, 300, 120, 16); rgba(c, PANEL); c.fill()
        rgba(c, led); c.arc(1560, 320, 22, 0, 2 * math.pi); c.fill()
        text(c, 'CAR' if on else 'empty', 1600, 334, 40, led if on else DIM, 1)
        text(c, 'detector', 1650, 410, 24, DIM, 1, 'center', bold=False)

def d_camera(c, t, dur, p):
    bg(c); heading(c, 'Or cameras and radars', t, 'same question: is anyone waiting?')
    rgba(c, (0.35, 0.37, 0.42)); c.rectangle(300, 300, 20, 600); c.rectangle(300, 300, 300, 16); c.fill()
    rgba(c, (0.15, 0.17, 0.2)); rrect(c, 540, 316, 90, 50, 10); c.fill()
    g = cairo.LinearGradient(600, 360, 1400, 760); g.add_color_stop_rgba(0, 0.36, 0.62, 0.98, 0.35); g.add_color_stop_rgba(1, 0.36, 0.62, 0.98, 0)
    c.set_source(g); c.move_to(600, 360); c.line_to(1700, 640); c.line_to(1100, 900); c.close_path(); c.fill()
    rgba(c, ROAD); c.rectangle(700, 700, 1220, 160); c.fill()
    for k in range(3):
        x = 900 + k * 260 + (t * 40 if k == 2 else 0) % 200
        car(c, x, 780, True, CARCOLS[k]); a = ph(t, 0.6 + k * 0.4, 0.2)
        c.set_line_width(4); rgba(c, GREEN, a); c.rectangle(x - 46, 752, 92, 56); c.stroke()

def d_actuated(c, t, dur, p):
    b = p['beats'] + [dur] * 5
    # main road rests on green until a side car is detected at b[1]
    det = b[1] + 0.4; ns_go = det + 2.6
    arrivals = [ns_go - 1.2 + k * 1.3 for k in range(4)] if t > b[2] - 1 else []
    last = (arrivals[-1] if arrivals else ns_go) + 2.5
    gapout = max(ns_go + 3.0, last + 1.2) if t > b[2] else 1e9
    if t < det: ew, ns = 'green', 'red'
    elif t < det + 1.6: ew, ns = 'amber', 'red'
    elif t < ns_go: ew, ns = 'red', 'red'
    elif t < gapout: ew, ns = 'red', 'green'
    elif t < gapout + 1.5: ew, ns = 'red', 'amber'
    else: ew, ns = 'green' if t > gapout + 2.5 else 'red', 'red'
    first = mover(t, 'N', det - 1.4, 0, ns_go if ns == 'green' or t > ns_go else None, 380)
    loop_on = ('S',) if (t > det - 0.3 and t < ns_go + 0.4) else ()
    junction(c, ew, ns, t, loops=('S',), loop_on=loop_on, x0=700)
    for k in range(3): place(c, 'E', (t * 300 + k * 420) % 1300 if ew == 'green' else stop_s('E', k), CARCOLS[(k + 2) % 6])
    if t > det - 1.4: place(c, 'N', first, AMBER)
    for k, ta in enumerate(arrivals):
        if t > ta: place(c, 'N', 380 * (t - ta) if ns == 'green' or t < gapout else min(380 * (t - ta), stop_s('N', 0)), CARCOLS[k % 6])
    rgba(c, (0.03, 0.04, 0.07), 0.92); c.rectangle(0, 0, 760, H); c.fill()
    text(c, 'A smart controller', 80, 190, 56, INK, ph(t, 0.2, 0.4), disp=True)
    lines_ = [(b[0] + 0.5, 'nobody on the side road: main stays green', INK), (det, 'car detected → give it a turn', AMBER),
              (b[2] + 0.4, 'cars keep coming → stretch the green', GREEN), (b[3] + 0.4, 'gap too long → move on', BLUE)]
    for k, (t0, s, col) in enumerate(lines_):
        text(c, s, 80, 320 + k * 70, 30, col, ph(t, t0, 0.3))
    for k, ta in enumerate(arrivals):
        if ta < gapout and t > ta + 0.4: pill(c, '+3 s', 120 + k * 120, 650, 34, (0, 0.1, 0.03), GREEN, ph(t, ta + 0.4, 0.2))
    if t > b[4]: text(c, 'It did see you.', 80, 820, 64, GREEN, ph(t, b[4] + 0.2, 0.3), disp=True)

# ---------- green wave ----------
def d_wave(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The green wave', t, 'distance along the road vs time')
    gx, gy, gw, gh = 240, 300, 1400, 560
    rgba(c, DIM, 0.6); c.set_line_width(3); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    text(c, 'time →', gx + gw, gy + gh + 45, 28, DIM, 1, 'right'); text(c, 'road', gx - 20, gy - 20, 28, DIM, 1, 'right')
    synced = t > b[3]
    nj = 4; cyc = 300; green = 120; travel = 140
    for j in range(nj):
        y = gy + gh - 70 - j * 140
        text(c, 'light %d' % (j + 1), gx - 20, y + 8, 24, DIM, 1, 'right', bold=False)
        off = (j * travel if synced else 0) % cyc
        for k in range(-1, 6):
            x0 = gx + k * cyc + off
            for (xa, xb, col) in ((x0, x0 + green, GREEN), (x0 + green, x0 + cyc, RED)):
                xa2, xb2 = max(gx, xa), min(gx + gw, xb)
                if xb2 > xa2: rgba(c, col, 0.85); c.rectangle(xa2, y - 8, xb2 - xa2, 16); c.fill()
    if t > b[1]:
        # trajectory: drive one light-spacing per `travel` px of time, wait at reds
        pts = [(gx + 20, gy + gh - 70)]; x = gx + 20
        for j in range(1, nj):
            x += travel; off = (j * travel if synced else 0)
            ph_ = (x - gx - off) % cyc
            y = gy + gh - 70 - j * 140
            pts.append((x, y))
            if ph_ >= green: x += cyc - ph_; pts.append((x, y))
        pts.append((x + 60, gy + gh - 70 - (nj - 1) * 140 - 60))
        L = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1))
        rv = clamp((t - (b[3] if synced else b[1]) - 0.3) / 2.5) * L
        c.set_line_width(6); rgba(c, AMBER); c.move_to(*pts[0]); acc = 0
        for k in range(len(pts) - 1):
            seg = math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
            if acc + seg <= rv: c.line_to(*pts[k + 1]); acc += seg
            else:
                u = (rv - acc) / seg; c.line_to(lerp(pts[k][0], pts[k + 1][0], u), lerp(pts[k][1], pts[k + 1][1], u)); break
        c.stroke()
        lab = 'every light changes together: stop, stop, stop' if not synced else 'each light a little later: green, green, green'
        pill(c, lab, gx, 930 - 30, 32, INK, (0.4, 0.06, 0.06) if not synced else (0.06, 0.3, 0.12), ph(t, b[1] + 0.5 if not synced else b[3] + 0.4, 0.3))

def d_centre(c, t, dur, p):
    bg(c); heading(c, 'A control centre watches the city', t, 'timings adjust through the day')
    cx, cy = 1200, 600; rnd = random.Random(4)
    pts = [(cx + rnd.uniform(-650, 650), cy + rnd.uniform(-260, 280)) for _ in range(16)]
    rrect(c, cx - 110, cy - 60, 220, 120, 18); rgba(c, PANEL); c.fill(); c.set_line_width(3); rgba(c, AMBER); rrect(c, cx - 110, cy - 60, 220, 120, 18); c.stroke()
    text(c, 'CONTROL', cx, cy + 12, 30, AMBER, 1, 'center', disp=True)
    for k, (x, y) in enumerate(pts):
        a = ph(t, 0.3 + k * 0.08, 0.3)
        c.set_line_width(2); rgba(c, DIM, 0.4 * a); c.move_to(cx, cy); c.line_to(x, y); c.stroke()
        f = (t * 0.7 + k * 0.17) % 1; rgba(c, INK, a); c.arc(lerp(x, cx, f), lerp(y, cy, f), 4, 0, 2 * math.pi); c.fill()
        st = ('green', 'amber', 'red')[int(t * 0.8 + k) % 3]; rgba(c, lamp_col(st), a); c.arc(x, y, 12, 0, 2 * math.pi); c.fill()

# ---------- conflict monitor ----------
MOVES = ['Main road', 'Side road', 'Right turn', 'Walk']
NEVER = {(0, 1), (0, 3), (1, 3), (1, 2), (0, 2)}

def d_monitor(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The guard in the box', t, 'a conflict monitor')
    x0, y0, cs = 380, 360, 110
    a = ph(t, b[2] + 0.2, 0.4) if len(p['beats']) > 2 else ph(t, 0.3, 0.4)
    if t < b[2]:
        text(c, 'the part that keeps', 160, 460, 60, INK, ph(t, 0.3, 0.4) * (1 - ph(t, b[1] - 0.2, 0.3)), disp=True)
        text(c, 'everyone alive', 160, 540, 60, GREEN, ph(t, 0.6, 0.4) * (1 - ph(t, b[1] - 0.2, 0.3)), disp=True)
        text(c, 'what if the computer', 160, 460, 60, INK, ph(t, b[1], 0.4), disp=True)
        text(c, 'shows two crossing greens?', 160, 540, 60, RED, ph(t, b[1] + 1.0, 0.4), disp=True)
        return
    for i, m in enumerate(MOVES):
        text(c, m, x0 - 20, y0 + 70 + i * cs, 26, INK, a, 'right')
        c.save(); c.translate(x0 + 55 + i * cs, y0 - 10); c.rotate(-0.6); text(c, m, 0, 0, 24, INK, a); c.restore()
        for j in range(len(MOVES)):
            bad = (min(i, j), max(i, j)) in NEVER
            rgba(c, (0.4, 0.08, 0.08) if bad else (0.14, 0.18, 0.24), a); rrect(c, x0 + j * cs, y0 + 15 + i * cs, cs - 8, cs - 8, 10); c.fill()
            if bad: text(c, '✕', x0 + j * cs + (cs - 8) / 2, y0 + 15 + i * cs + 68, 46, RED, a, 'center')
    text(c, 'never green together', x0, y0 + 15 + 4 * cs + 50, 30, RED, a, bold=False)
    # lamps it watches
    fault = t > b[4] + 0.4
    mode = 'flash' if t > b[4] + 1.2 else None
    jx = 1500
    for k, nm in enumerate(('Main', 'Side')):
        st = 'flash' if mode else ('green' if (k == 0 or fault) else 'red')
        head(c, jx + k * 160, 470, st, 1.8, t); text(c, nm, jx + k * 160, 620, 30, INK, 1, 'center')
    if t > b[3]: pill(c, 'it watches the real lamps', 1580, 720, 30, INK, PANEL, ph(t, b[3] + 0.2, 0.3), 'center')
    if fault:
        rgba(c, RED, 0.15 * (0.5 + 0.5 * math.sin(t * 10))); c.paint()
        pill(c, 'TWO GREENS DETECTED', 1580, 300, 34, INK, (0.45, 0.06, 0.06), ph(t, b[4] + 0.4, 0.2), 'center')
    if mode: pill(c, 'takes over: flashing / all red', 1580, 800, 32, (0.1, 0.07, 0), AMBER, ph(t, b[4] + 1.2, 0.3), 'center')
    if t > b[5]: stamp(c, 'FAIL-SAFE', 1580, 920 - 40, b[5] + 0.3, t, GREEN, 80, -0.06)

def stamp(c, s, x, y, t0, t, col=RED, size=110, rot=-0.12):
    a = ph(t, t0, 0.15); sc = lerp(1.8, 1, eout((t - t0) / 0.25))
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w = tw(c, s, size, disp=True) + 80
    rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); rgba(c, (0.03, 0.04, 0.03), 0.8 * a); c.fill()
    c.set_line_width(10); rgba(c, col, a); rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); c.stroke()
    text(c, s, 0, size * 0.18, size, col, a, 'center', disp=True); c.restore()

# ---------- walk button ----------
def d_button(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'The walk button', t)
    bx, by = 1400, 560
    rgba(c, (0.85, 0.8, 0.3)); rrect(c, bx - 150, by - 230, 300, 460, 26); c.fill()
    rgba(c, (0.1, 0.1, 0.12)); rrect(c, bx - 110, by - 190, 220, 120, 14); c.fill()
    walk = t > b[1] + 2.5 and t < b[2]
    person_col = GREEN if walk else RED
    rgba(c, person_col); c.arc(bx, by - 155, 12, 0, 2 * math.pi); c.fill(); c.set_line_width(8); c.move_to(bx, by - 140); c.line_to(bx, by - 100); c.stroke()
    pressed = (t > b[1] + 0.3 and t < b[1] + 0.6) or (t > b[2] + 1.0 and int((t - b[2]) * 6) % 2 == 0)
    rgba(c, (0.25, 0.25, 0.28)); c.arc(bx, by + 60, 70, 0, 2 * math.pi); c.fill()
    rgba(c, (0.75, 0.75, 0.78) if not pressed else (0.55, 0.55, 0.58)); c.arc(bx, by + 60, 50 if not pressed else 44, 0, 2 * math.pi); c.fill()
    text(c, 'PUSH', bx, by + 180, 34, (0.15, 0.12, 0.02), 1, 'center', disp=True)
    if len(p['beats']) > 1 and t > b[1]:
        a = ph(t, b[1] + 0.2, 0.3)
        text(c, 'sometimes it works:', 160, 400, 40, GREEN, a, disp=True)
        text(c, 'adds a walk phase to the next cycle', 160, 460, 32, INK, a, bold=False)
    if len(p['beats']) > 2 and t > b[2]:
        a = ph(t, b[2] + 0.2, 0.3)
        text(c, 'busy fixed-plan junction:', 160, 620, 40, AMBER, a, disp=True)
        n = min(15, int(max(0, t - b[2] - 1.0) * 3))
        text(c, 'pressed ×%d  →  changes nothing' % n, 160, 680, 32, INK, a, bold=False)

# ---------- payoff ----------
RECAP = [('Controller', 'follows a plan, phase by phase', AMBER), ('Amber + all-red', 'set from the speed of the road', RED),
         ('Loops, cameras, radar', 'tell it who is waiting', GREEN), ('Green wave', 'neighbouring lights timed together', BLUE),
         ('Conflict monitor', 'never two crossing greens', RED)]

def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'Who decides when it turns green', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 330 + k * 105
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 860, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[6] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        head(c, W / 2, 360, 'red', 2.4, t)
        text(c, "It's not ignoring you.", W / 2, 640, 70, INK, ph(t, b[6] + 1.2, 0.4), 'center', disp=True)
        text(c, "It's just not that kind of light.", W / 2, 740, 60, AMBER, ph(t, b[6] + 2.6, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 3 · TRAFFIC LIGHTS', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(redwait=d_redwait, seen=d_seen, box=d_box, conflicts=d_conflicts, share=d_share, cycle=d_cycle, amberhead=d_amberhead,
            dilemma=d_dilemma, allred=d_allred, loop=d_loop, camera=d_camera, actuated=d_actuated, wave=d_wave, centre=d_centre,
            monitor=d_monitor, button=d_button, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'redwait': out += [(t0 + i * 1.0, 'tick', 0.25) for i in range(int(s['dur']))]
        if k == 'seen': out += [(t0 + 1.0, 'click', 0.7), (t0 + 2.6, 'ding', 0.6)]
        if k == 'box': out += [(t0 + 1.0, 'clamp', 0.4)] if not s['p'].get('inside') else []
        if k == 'conflicts': out += [(t0 + b[2] + 0.2, 'thud', 0.7)]
        if k == 'cycle': out += [(t0 + b[3] + 0.2, 'thud', 0.5)]
        if k == 'amberhead': out += [(t0 + 0.2, 'pop', 0.6)]
        if k == 'dilemma': out += [(t0 + b[3] + 0.2, 'buzz', 0.5)]
        if k == 'allred': out += [(t0 + 0.1, 'whoosh', 0.4)]
        if k == 'loop': out += [(t0 + b[1] + 0.2, 'hum', 0.5), (t0 + b[3] + 1.4, 'click', 0.8)]
        if k == 'actuated': out += [(t0 + b[1] + 0.4, 'click', 0.8)]
        if k == 'wave': out += [(t0 + b[1] + 0.3, 'whoosh', 0.4), (t0 + b[3] + 0.3, 'whoosh', 0.5)]
        if k == 'monitor': out += [(t0 + b[4] + 0.4, 'buzz', 0.8), (t0 + b[5] + 0.3, 'thud', 0.8)]
        if k == 'button':
            out += [(t0 + b[1] + 0.3, 'click', 0.8)] + [(t0 + b[2] + 1.0 + i / 3, 'click', 0.4) for i in range(15)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(5)] + [(t0 + b[6] + 0.2, 'thud', 0.5)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
        if k in ('series', 'endcard'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
