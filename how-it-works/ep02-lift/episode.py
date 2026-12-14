# Episode 2 pictures: how a lift stops exactly at your floor. Shot list (SPEC), diagrams (DRAW), sound cues (CUES).
import math, random
from core import *

SPEC = [
 (0, 1, 'ride', {}),
 (2, 2, 'zoom', {}),
 (3, 3, 'ask', {}),
 (4, 5, 'loads', {}),
 (6, 6, 'feel', {}),
 (7, 7, 'stretch', {}),
 (8, 8, 'nodriver', {}),
 (9, 15, 'counter', {}),
 (16, 16, 'comment', dict(q='Ever spotted it?', a='The counterweight sliding past', b='through a gap in the doors')),
 (17, 23, 'machine', {}),
 (24, 27, 'encoder', {}),
 (28, 30, 'markers', {}),
 (31, 34, 'profile', {}),
 (35, 38, 'level', {}),
 (39, 41, 'ropes', {}),
 (42, 44, 'governor', {}),
 (45, 46, 'history', {}),
 (47, 47, 'buffer', {}),
 (48, 54, 'recap', {}),
 (55, 55, 'series', {}),
 (56, 56, 'choices', dict(title='What should I explain next?', opts=('How traffic lights\nturn green', 'How your phone\nfinds you offline', 'How a fridge\nmakes cold'))),
 (57, 57, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]

CAPTION_SUBS = [('a hundred and fifty years', '150 years')]

STEEL = (0.62, 0.66, 0.72); CAR = (0.86, 0.88, 0.92); CW = (0.45, 0.48, 0.55); WALL = (0.16, 0.19, 0.25)

# ---------- the shaft (cross-section) ----------
FLOORS = [940, 790, 640, 490, 340]          # y of each landing floor (car floor level)
SX0, SX1, CARX0, CARX1, SHEAVE, SR = 1260, 1600, 1280, 1480, (1450, 165), 70
CARH = 125

def s_curve(u):
    u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10)

def person(c, x, y, h=60, col=INK, a=1.0):
    rgba(c, col, a); c.arc(x, y - h + 9, 9, 0, 2 * math.pi); c.fill()
    rrect(c, x - 10, y - h + 20, 20, h - 20, 8); c.fill()

def shaft(c, t, car_y, people=0, cw_hi=0.0, ropes=1, magnets=False, highlight_car=0.0, sheave_ang=None, a=1.0):
    """Building + shaft + machine room. car_y = y of the car floor."""
    rgba(c, WALL, a); c.rectangle(1100, 90, 620, 870); c.fill()
    rgba(c, (0.06, 0.07, 0.1), a); c.rectangle(SX0, 240, SX1 - SX0, 720); c.fill()
    for k, y in enumerate(FLOORS):
        rgba(c, (0.3, 0.33, 0.4), a); c.rectangle(1100, y, SX0 - 1100, 14); c.rectangle(SX1, y, 1720 - SX1, 14); c.fill()
        text(c, 'G' if k == 0 else str(k), 1140, y - 30, 30, DIM, a, 'center')
        rgba(c, (0.4, 0.43, 0.5), a); c.rectangle(SX0 - 8, y - 110, 8, 110); c.fill()
        if magnets:
            rgba(c, AMBER, a); c.rectangle(SX0 + 4, y - 70, 12, 30); c.fill()
    # machine room
    rgba(c, (0.12, 0.14, 0.19), a); c.rectangle(1220, 90, 420, 150); c.fill()
    text(c, 'machine room', 1240, 120, 22, DIM, a, bold=False)
    ang = sheave_ang if sheave_ang is not None else (940 - car_y) / SR
    cx, cy = SHEAVE
    rgba(c, STEEL, a); c.arc(cx, cy, SR, 0, 2 * math.pi); c.fill()
    rgba(c, (0.3, 0.32, 0.36), a); c.arc(cx, cy, SR - 14, 0, 2 * math.pi); c.fill()
    c.set_line_width(6); rgba(c, STEEL, a)
    for k in range(4):
        q = ang + k * math.pi / 2; c.move_to(cx, cy); c.line_to(cx + math.cos(q) * (SR - 16), cy + math.sin(q) * (SR - 16)); c.stroke()
    # counterweight
    cw_top = 250 + (940 - car_y)
    c.set_line_width(3)
    for r in range(ropes):
        dx = (r - (ropes - 1) / 2) * 5
        rgba(c, (0.8, 0.82, 0.86), a)
        c.move_to(cx - SR + dx, cy); c.line_to(cx - SR + dx, car_y - CARH); c.stroke()
        c.move_to(cx + SR + dx * 0.5, cy); c.line_to(cx + SR + dx * 0.5, cw_top); c.stroke()
    rgba(c, mix(CW, AMBER, cw_hi), a); c.rectangle(SR + cx - 30, cw_top, 60, 170); c.fill()
    rgba(c, (0, 0, 0), 0.25 * a)
    for k in range(1, 6): c.rectangle(SR + cx - 30, cw_top + k * 28, 60, 3)
    c.fill()
    # car
    rgba(c, mix(CAR, AMBER, highlight_car), a); rrect(c, CARX0, car_y - CARH, CARX1 - CARX0, CARH, 6); c.fill()
    rgba(c, (0.25, 0.28, 0.34), a); c.rectangle(CARX0 + 8, car_y - CARH + 10, CARX1 - CARX0 - 16, CARH - 18); c.fill()
    rnd = random.Random(2)
    for k in range(people):
        person(c, CARX0 + 24 + (k % 10) * 17 + rnd.random() * 3, car_y - 8, 52 + rnd.random() * 14, mix(INK, (0.6, 0.7, 0.9), rnd.random()), a)
    return cw_top

def ride_y(t, f0, f1, t0, d):
    return lerp(FLOORS[f0], FLOORS[f1], s_curve((t - t0) / d))

# ---------- hook ----------
def d_ride(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    y = ride_y(t, 0, 4, 0.4, max(3.0, dur - 1.0))
    shaft(c, t, y, people=10)
    text(c, '10 people', 160, 360, 70, INK, ph(t, 0.3, 0.4), disp=True)
    text(c, '≈ 800 kg', 160, 430, 44, DIM, ph(t, 0.6, 0.4), bold=False)
    text(c, 'hanging from ropes', 160, 520, 44, AMBER, ph(t, 1.2, 0.4), bold=False)
    if t > b[1]:
        v = (ride_y(t + 0.02, 0, 4, 0.4, max(3.0, dur - 1.0)) - y) / -0.02
        frac = clamp(v / ((FLOORS[0] - FLOORS[4]) * 1.875 / max(3.0, dur - 1.0)))
        text(c, '%.1f m/s' % (6.0 * frac), 160, 700, 90, AMBER, ph(t, b[1], 0.3), disp=True)
        text(c, 'fast lifts in tall towers: up to ~6 m/s', 160, 760, 30, DIM, ph(t, b[1] + 0.3, 0.3), bold=False)

def d_zoom(c, t, dur, p):
    bg(c, (0.05, 0.06, 0.09))
    heading(c, 'Level to within a few millimetres', t)
    gap = lerp(40, 3, eout((t - 0.3) / 3.0))
    yb = 640; yc = yb + gap * 2.2
    rgba(c, (0.35, 0.38, 0.45)); c.rectangle(160, yb, 760, 120); c.fill(); text(c, 'building floor', 200, yb + 70, 34, INK)
    rgba(c, CAR); c.rectangle(960, yc, 800, 120); c.fill(); text(c, 'lift floor', 1000, yc + 70, 34, (0.15, 0.15, 0.2))
    rgba(c, AMBER); c.set_line_width(4); c.move_to(940, yb); c.line_to(940, yc); c.stroke()
    text(c, '%d mm' % round(gap), 940, yb - 40, 60, AMBER, 1, 'center', disp=True)
    a = ph(t, 3.0, 0.4); cx, cy = 1450, 400
    rgba(c, (0.85, 0.7, 0.35), a); c.save(); c.translate(cx, cy); c.scale(1, 0.25); c.arc(0, 0, 90, 0, 2 * math.pi); c.restore(); c.fill()
    rgba(c, (0.7, 0.55, 0.25), a); c.rectangle(cx - 90, cy, 180, 8); c.fill()
    text(c, 'about the thickness of a coin', cx, cy + 80, 32, INK, a, 'center', bold=False)

def d_ask(c, t, dur, p):
    bg(c)
    y = ride_y(t % 4, 1, 3, 0.2, 3.0) if (int(t / 4) % 2 == 0) else ride_y(t % 4, 3, 1, 0.2, 3.0)
    shaft(c, t, y, people=4)
    text(c, 'How does it know', 160, 470, 80, INK, ph(t, 0.3, 0.4), disp=True)
    text(c, 'where to stop?', 160, 570, 80, AMBER, ph(t, 0.6, 0.4), disp=True)
    text(c, 'thousands of times a day', 160, 650, 36, DIM, ph(t, 1.0, 0.4), bold=False)

# ---------- problem ----------
def mini_car(c, x, y, n, label, sub, a=1.0, col=CAR):
    rgba(c, STEEL, a); c.set_line_width(3); c.move_to(x + 110, y - 260); c.line_to(x + 110, y - 150); c.stroke()
    rgba(c, col, a); rrect(c, x, y - 150, 220, 150, 8); c.fill()
    rgba(c, (0.25, 0.28, 0.34), a); c.rectangle(x + 10, y - 138, 200, 128); c.fill()
    for k in range(n): person(c, x + 22 + k * 19, y - 12, 62, INK, a)
    text(c, label, x + 110, y + 60, 40, INK, a, 'center', disp=True); text(c, sub, x + 110, y + 105, 30, DIM, a, 'center', bold=False)

def d_loads(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 2
    heading(c, 'Empty or full: same motor, same ropes', t)
    mini_car(c, 440, 620, 0, 'empty', 'car only', ph(t, 0.4, 0.4))
    mini_car(c, 1180, 620, 10, 'full', '10 people', ph(t, b[1] + 0.2, 0.4))
    text(c, '+ 750 kg', W / 2, 540, 90, AMBER, ph(t, b[1] + 1.2, 0.4), 'center', disp=True)

def d_feel(c, t, dur, p):
    bg(c); heading(c, 'The stop has to feel right', t, 'speed as the lift arrives')
    for k, (x0, title, col) in enumerate(((150, 'Too sudden', RED), (1010, 'Too gentle', AMBER))):
        a = ph(t, 0.3 + k * 1.5, 0.4); gw, gh, gy = 760, 360, 330
        text(c, title, x0, gy - 30, 44, col, a, disp=True)
        rgba(c, DIM, 0.6 * a); c.set_line_width(3); c.move_to(x0, gy); c.line_to(x0, gy + gh); c.line_to(x0 + gw, gy + gh); c.stroke()
        rv = clamp((t - 0.5 - k * 1.5) / 1.6); c.set_line_width(8); rgba(c, col, a); c.move_to(x0, gy + 40)
        for i in range(int(100 * rv) + 1):
            u = i / 100
            v = (1 if u < 0.8 else max(0, 1 - (u - 0.8) * 20)) if k == 0 else (1 - u * 0.9)
            c.line_to(x0 + gw * u, gy + 40 + (gh - 40) * (1 - v))
        c.stroke()
        if k == 0: text(c, 'knees buckle', x0 + gw * 0.55, gy + gh + 60, 32, RED, ph(t, 2.0, 0.3))
        else: text(c, 'still moving at the floor: drifts past', x0, gy + gh + 60, 32, AMBER, ph(t, 3.4, 0.3))

def d_stretch(c, t, dur, p):
    bg(c); heading(c, 'Steel ropes stretch, a little', t)
    n = min(6, int(max(0, t - 0.8) / 0.45)); sink = n * 1.2
    x, y0 = 700, 280
    c.set_line_width(5); rgba(c, STEEL); c.move_to(x + 110, 140); c.line_to(x + 110, y0 + 60 + sink * 4); c.stroke()
    mini_car(c, x, y0 + 360 + sink * 4, n, '', '')
    rgba(c, (0.35, 0.38, 0.45)); c.rectangle(200, y0 + 360, 480, 30); c.fill(); text(c, 'floor', 220, y0 + 420, 28, DIM)
    text(c, 'car sinks %.0f mm' % sink, 1100, 520, 64, AMBER, ph(t, 1.0, 0.3), disp=True)
    text(c, '(drawn bigger than real)', 1100, 580, 28, DIM, ph(t, 1.0, 0.3), bold=False)

def d_nodriver(c, t, dur, p):
    bg(c)
    shaft(c, t, FLOORS[1], people=2)
    a = ph(t, 0.3, 0.4)
    rrect(c, 160, 360, 560, 300, 28); rgba(c, PANEL, a); c.fill()
    rrect(c, 300, 420, 280, 180, 18); rgba(c, (0.1, 0.12, 0.16), a); c.fill()
    c.set_line_width(5); rgba(c, AMBER, a); rrect(c, 300, 420, 280, 180, 18); c.stroke()
    for k in range(6):
        c.move_to(300 - 30, 440 + k * 28); c.line_to(300, 440 + k * 28); c.move_to(580, 440 + k * 28); c.line_to(610, 440 + k * 28)
    c.stroke()
    text(c, 'CONTROLLER', 440, 520, 30, AMBER, a, 'center', disp=True)
    text(c, 'no driver: a computer', 440, 720, 38, INK, a, 'center')
    arrow(c, 740, 400, 1210, 170, DIM, 4, 16, ph(t, 1.0, 0.4))

# ---------- counterweight ----------
def d_counter(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'The secret partner', t)
    y = FLOORS[2] + 60 * math.sin(t * 0.5) * (t > b[5])
    cwh = ph(t, b[2] + 0.3, 0.4)
    shaft(c, t, y, people=5, cw_hi=cwh, ropes=1)
    if t > b[1] and t < b[2]:
        pill(c, 'ropes go up, over the wheel, and down', 160, 380, 34, INK, PANEL, ph(t, b[1] + 0.3, 0.3))
    if t > b[2]:
        pill(c, 'counterweight: stacked iron blocks', 160, 380, 34, (0.1, 0.07, 0), AMBER, ph(t, b[2] + 0.4, 0.3))
    if t > b[3]:
        rows = [('car', '1,000 kg', INK), ('+ half a full load', '+ 400 kg', INK), ('counterweight', '≈ 1,400 kg', AMBER)]
        for k, (l, v, col) in enumerate(rows):
            aa = ph(t, b[3] + 0.3 + k * 0.7, 0.3); yy = 480 + k * 70
            text(c, l, 160, yy, 36, col, aa, bold=k < 2); text(c, v, 980, yy, 40, col, aa, 'right', disp=True)
        rgba(c, DIM, ph(t, b[3] + 1.6, 0.3)); c.rectangle(160, 600, 820, 3); c.fill()
    if t > b[4] and t < b[5]:
        # seesaw
        aa = ph(t, b[4] + 0.2, 0.3); tilt = 0.08 * math.sin(t * 2)
        c.save(); c.translate(570, 820); c.rotate(tilt)
        rgba(c, AMBER, aa); c.rectangle(-330, -10, 660, 20); c.fill()
        person(c, -280, -10, 70, BLUE, aa); person(c, 280, -10, 70, GREEN, aa); c.restore()
        rgba(c, DIM, aa); c.move_to(540, 880); c.line_to(570, 825); c.line_to(600, 880); c.close_path(); c.fill()
    if t > b[5]:
        aa = ph(t, b[5] + 0.2, 0.3)
        for k, (l, v, col) in enumerate((('without counterweight', 1800, RED), ('with counterweight', 400, GREEN))):
            yy = 720 + k * 90; text(c, l, 160, yy, 30, col, aa)
            rgba(c, col, aa); rrect(c, 560, yy - 30, 420 * v / 1800 * ph(t, b[5] + 0.4 + k * 0.6, 0.6), 36, 8); c.fill()
            text(c, '%s kg' % format(v, ','), 990, yy, 30, INK, ph(t, b[5] + 1.0 + k * 0.6, 0.3), 'right')
        text(c, 'the motor moves only the difference', 160, 900, 34, INK, aa, bold=False)

# ---------- motor and brake ----------
def d_machine(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'Motor, wheel and brake', t)
    power = 1 - ph(t, b[4] + 0.6, 0.15)
    spd = (1 - ph(t, b[4] + 0.6, 0.6)) * (0.5 + 0.5 * ph(t, b[1] + 0.3, 1.5))
    ang = getattr(d_machine, 'ang', 0); d_machine.ang = ang = (t * 3.0 * spd) if power > 0.5 else getattr(d_machine, 'frozen', t * 3.0)
    if power > 0.5: d_machine.frozen = ang
    # motor
    rrect(c, 260, 440, 360, 240, 30); rgba(c, (0.3, 0.45, 0.7)); c.fill()
    for k in range(6): rgba(c, (0.2, 0.32, 0.52)); c.rectangle(280 + k * 56, 450, 30, 220)
    c.fill()
    text(c, 'MOTOR', 440, 730, 34, INK, 1, 'center')
    rgba(c, STEEL); c.rectangle(620, 545, 200, 30); c.fill()
    # sheave
    cx, cy, r = 980, 560, 160
    rgba(c, STEEL); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill(); rgba(c, (0.3, 0.32, 0.36)); c.arc(cx, cy, r - 24, 0, 2 * math.pi); c.fill()
    c.set_line_width(10); rgba(c, STEEL)
    for k in range(5):
        q = ang + k * 2 * math.pi / 5; c.move_to(cx, cy); c.line_to(cx + math.cos(q) * (r - 26), cy + math.sin(q) * (r - 26)); c.stroke()
    c.set_line_width(4); rgba(c, (0.8, 0.82, 0.86)); c.move_to(cx - r, cy); c.line_to(cx - r, 1000); c.move_to(cx + r, cy); c.line_to(cx + r, 1000); c.stroke()
    text(c, 'to the car', cx - r - 20, 860, 26, DIM, 1, 'right', bold=False); text(c, 'to the counterweight', cx + r + 20, 860, 26, DIM, 1, 'left', bold=False)
    # brake drum + jaws (drum on shaft between motor and wheel)
    if t > b[2]:
        aa = ph(t, b[2] + 0.2, 0.4); dx = 720
        rgba(c, (0.5, 0.5, 0.55), aa); c.rectangle(dx - 40, 480, 80, 160); c.fill()
        gap = 28 * power
        rgba(c, RED, aa); c.rectangle(dx - 30, 480 - 40 - gap, 60, 36); c.rectangle(dx - 30, 640 + 4 + gap, 60, 36); c.fill()
        text(c, 'BRAKE', dx, 420 - gap, 28, RED, aa, 'center')
        if t > b[3]:
            a3 = ph(t, b[3] + 0.2, 0.4)
            # springs push in, magnet pulls out
            c.set_line_width(4); rgba(c, INK, a3)
            for s, y0 in ((1, 400 - gap), (-1, 720 + gap)):
                c.move_to(dx, y0 - s * 40)
                for k in range(7): c.line_to(dx - 15 + (k % 2) * 30, y0 - s * (40 - k * 6))
                c.stroke()
            col = AMBER if power > 0.5 else (0.3, 0.3, 0.3)
            pill(c, 'magnet: holds it OPEN' if power > 0.5 else 'magnet: OFF', 1300, 400, 32, (0.1, 0.07, 0) if power > 0.5 else INK, col, a3)
            pill(c, 'springs: always squeezing', 1300, 470, 32, INK, PANEL, ph(t, b[3] + 1.2, 0.3))
    # power indicator
    pc = GREEN if power > 0.5 else RED
    rgba(c, pc); c.arc(1650, 200, 22, 0, 2 * math.pi); c.fill(); text(c, 'POWER ' + ('ON' if power > 0.5 else 'OFF'), 1620, 212, 32, pc, 1, 'right')
    if t > b[4] + 0.6: pill(c, 'springs win: brake clamps the wheel', 1300, 560, 32, INK, (0.4, 0.06, 0.06), ph(t, b[4] + 0.9, 0.3))
    if t > b[5]: text(c, 'power cut  →  lift STOPS', 1300, 680, 50, INK, ph(t, b[5] + 0.2, 0.4), disp=True)
    if t > b[6]: stamp(c, 'FAIL-SAFE', 1500, 820, b[6] + 0.3, t, GREEN, 90, -0.08)

def stamp(c, s, x, y, t0, t, col=RED, size=110, rot=-0.12):
    a = ph(t, t0, 0.15); sc = lerp(1.8, 1, eout((t - t0) / 0.25))
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w = tw(c, s, size, disp=True) + 80
    rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); rgba(c, (0.03, 0.04, 0.03), 0.8 * a); c.fill()
    c.set_line_width(10); rgba(c, col, a); rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); c.stroke()
    text(c, s, 0, size * 0.18, size, col, a, 'center', disp=True); c.restore()

# ---------- knowing where it is ----------
def d_encoder(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The encoder counts ticks', t, 'a slotted disc on the motor shaft')
    cx, cy, r = 560, 580, 240; ang = t * 1.2
    rgba(c, (0.2, 0.23, 0.3)); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    rgba(c, (0.85, 0.87, 0.9))
    for k in range(64):
        q = ang + k * 2 * math.pi / 64
        c.save(); c.translate(cx + math.cos(q) * (r - 30), cy + math.sin(q) * (r - 30)); c.rotate(q); c.rectangle(-14, -5, 28, 10); c.restore()
    c.fill()
    rgba(c, BG); c.arc(cx, cy, 60, 0, 2 * math.pi); c.fill()
    # sensor + light
    sx = cx + r - 30; rgba(c, AMBER); c.rectangle(sx - 30, cy - r - 60, 60, 50); c.fill()
    on = (int(ang * 64 / (2 * math.pi) * 2) % 2) == 0
    if on:
        g = cairo.RadialGradient(sx, cy - r + 40, 2, sx, cy - r + 40, 40); g.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.8); g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
        c.set_source(g); c.arc(sx, cy - r + 40, 40, 0, 2 * math.pi); c.fill()
    ticks = int(t * 1.2 / (2 * math.pi) * 4096)
    text(c, 'ticks', 1050, 420, 32, DIM, ph(t, b[1], 0.3)); text(c, '{:,}'.format(ticks), 1050, 520, 100, INK, ph(t, b[1], 0.3), disp=True)
    if t > b[1]: text(c, 'thousands per turn of the wheel', 1050, 580, 30, DIM, ph(t, b[1] + 0.4, 0.3), bold=False)
    if t > b[2]:
        mm = ticks * 0.3
        text(c, 'distance moved', 1050, 700, 32, DIM, ph(t, b[2] + 0.2, 0.3))
        text(c, '%.2f m' % (mm / 1000), 1050, 790, 80, AMBER, ph(t, b[2] + 0.2, 0.3), disp=True)
    if t > b[3]: pill(c, 'but counting drifts: ropes slip and stretch', 1050, 880, 30, INK, (0.4, 0.28, 0.04), ph(t, b[3] + 0.2, 0.3))

def d_markers(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Markers at every floor', t, 'the car checks itself as it passes')
    T = max(4.0, dur - 1.0); y = ride_y(t, 0, 4, 0.3, T)
    shaft(c, t, y, people=3, magnets=t > b[1] - 0.3)
    # error that grows and snaps back at markers
    last = max(k for k, fy in enumerate(FLOORS) if fy >= y)
    err = min(9.0, (FLOORS[last] - y) / 150 * 8) if t > b[1] else min(9.0, (FLOORS[0] - y) / 150 * 8)
    a = ph(t, 0.3, 0.3)
    text(c, 'count error', 160, 460, 34, DIM, a)
    col = GREEN if err < 2 else AMBER if err < 6 else RED
    text(c, '%+.0f mm' % err, 160, 570, 110, col, a, disp=True)
    if t > b[2]: pill(c, 'pass a marker → correct the count', 160, 700, 34, (0.1, 0.07, 0), AMBER, ph(t, b[2] + 0.2, 0.3))

# ---------- the stop ----------
def d_profile(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The trip is planned before it starts', t)
    gx, gy, gw, gh = 160, 340, 1000, 460
    rgba(c, DIM, 0.6); c.set_line_width(3); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    text(c, 'speed', gx, gy - 20, 28, DIM); text(c, 'time →', gx + gw, gy + gh + 45, 28, DIM, 1, 'right')
    def v(u):
        if u < 0.25: return s_curve(u / 0.25)
        if u < 0.65: return 1
        return 1 - s_curve((u - 0.65) / 0.35)
    T0, T1 = 0.6, max(4.0, dur - 1.5)
    rv = clamp((t - T0) / (T1 - T0)) if t > b[1] else 0
    c.set_line_width(9); rgba(c, AMBER); c.move_to(gx, gy + gh)
    for i in range(int(200 * rv) + 1):
        u = i / 200; c.line_to(gx + gw * u, gy + gh - (gh - 40) * v(u))
    c.stroke()
    for k, (u, s) in enumerate(((0.12, 'speed up gently'), (0.45, 'cruise'), (0.82, 'smooth slow-down'))):
        text(c, s, gx + gw * u, gy + 20 if k == 1 else gy + 120, 30, INK, ph(rv, u + 0.03, 0.06), 'center')
    if rv >= 0.99: text(c, 'zero speed, exactly at the floor', gx + gw, gy + gh - 20, 30, GREEN, ph(t, T1, 0.3), 'right')
    # mini shaft on right
    pos = 0.0
    if rv > 0:
        n = int(200 * rv); pos = sum(v(i / 200) for i in range(n)) / sum(v(i / 200) for i in range(200))
    x0 = 1400; rgba(c, (0.06, 0.07, 0.1)); c.rectangle(x0, 280, 220, 620); c.fill()
    for k in range(5): rgba(c, (0.3, 0.33, 0.4)); c.rectangle(x0 - 40, 880 - k * 140, 40, 8); c.fill()
    cy = 880 - 560 * pos; rgba(c, CAR); rrect(c, x0 + 30, cy - 110, 160, 110, 6); c.fill()
    if t > b[3]: pill(c, 'your body feels the CHANGE in speed', gx, 900, 32, INK, PANEL, ph(t, b[3] + 0.2, 0.3))

def d_level(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The last few centimetres', t)
    # gap: creeping until level at b[1]
    creep = 1 - eout((t - 0.3) / max(1.0, b[1] - 0.3 + 0.8))
    gap = 60 * creep
    sink = 6 * ph(t, b[2] + 1.0, 1.2) * (1 - ph(t, b[3] + 0.8, 0.8))
    gap_mm = gap + sink
    yb = 600; yc = yb + gap_mm * 3
    rgba(c, (0.35, 0.38, 0.45)); c.rectangle(160, yb, 760, 120); c.fill(); text(c, 'building floor', 200, yb + 70, 34, INK)
    rgba(c, CAR); c.rectangle(960, yc, 800, 120); c.fill(); text(c, 'lift floor', 1000, yc + 70, 34, (0.15, 0.15, 0.2))
    if t > b[2] + 0.6:
        for k in range(min(8, int((t - b[2] - 0.6) / 0.25))): person(c, 1050 + k * 70, yc, 120, INK)
    lv = gap_mm < 0.6
    text(c, '%d mm' % round(gap_mm), 940, yb - 40, 60, GREEN if lv else AMBER, 1, 'center', disp=True)
    if lv and t > b[1] - 0.3: pill(c, 'LEVEL', 940, 840, 40, (0, 0.1, 0.03), GREEN, 1, 'center')
    if t > b[1]: pill(c, 'brake closes → doors open', 160, 330, 34, INK, PANEL, ph(t, b[1] + 0.2, 0.3))
    if t > b[2] + 1.2: pill(c, 'people step in: ropes stretch, car sinks', 160, 400, 34, INK, (0.4, 0.28, 0.04), ph(t, b[2] + 1.2, 0.3))
    if t > b[3]: pill(c, 're-levelling: a tiny nudge back up', 160, 470, 34, (0, 0.1, 0.03), GREEN, ph(t, b[3] + 0.6, 0.3))

# ---------- safety ----------
def d_ropes(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'What if the ropes snap?', t)
    n = 6; fall = 0.0
    snap = t > b[2] + 0.6
    if snap: fall = 40 * (t - b[2] - 0.6) ** 2
    x, top = 1200, 160
    for k in range(n):
        xx = x + 60 + k * 20; rgba(c, STEEL); c.set_line_width(4)
        if snap: c.move_to(xx, top); c.line_to(xx, top + 200); c.stroke(); c.move_to(xx, top + 260 + fall); c.line_to(xx, 520 + fall); c.stroke()
        else: c.move_to(xx, top); c.line_to(xx, 520); c.stroke()
    mini_car(c, x, 670 + fall, 3, '', '')
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.3)
        text(c, 'several ropes', 160, 420, 64, INK, a, disp=True)
        text(c, 'each one alone can hold the car', 160, 490, 36, AMBER, ph(t, b[1] + 0.8, 0.3), bold=False)
    if snap: text(c, 'suppose they all fail…', 160, 640, 50, RED, ph(t, b[2] + 0.6, 0.2), disp=True)

def d_governor(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'The safety gear', t)
    trip = b[1] + 0.3; grab = b[2] + 0.6
    # car speed: falling accel until grab, then stop
    over = clamp((t - 0.5) / max(0.5, trip - 0.5))
    if t < grab: v = 1.0 + 0.32 * over
    else: v = (1.0 + 0.32) * (1 - ph(t, grab, 0.5))
    yoff = min(300, 25 * min(t, grab) + 10 * ph(t, grab, 0.5))
    spd = 40 * over if t < grab else 0
    # rails
    rgba(c, (0.4, 0.43, 0.5)); c.rectangle(1110, 120, 16, 900); c.rectangle(1514, 120, 16, 900); c.fill()
    # governor wheel top-left of shaft
    gx, gy, gr = 1000, 220, 70; ang = t * (2 + spd * 0.15) if t < trip else (trip * 4)
    rgba(c, STEEL); c.arc(gx, gy, gr, 0, 2 * math.pi); c.fill(); rgba(c, (0.25, 0.27, 0.3)); c.arc(gx, gy, gr - 12, 0, 2 * math.pi); c.fill()
    fly = 30 + 25 * clamp(spd / 40)
    for k in range(2):
        q = ang + k * math.pi; rgba(c, RED if t > trip else AMBER); c.arc(gx + math.cos(q) * fly, gy + math.sin(q) * fly, 14, 0, 2 * math.pi); c.fill()
    text(c, 'governor', gx, gy - gr - 20, 28, INK, 1, 'center')
    # governor rope to car lever
    cy = 420 + yoff
    c.set_line_width(3); rgba(c, AMBER); c.move_to(gx - gr, gy); c.line_to(gx - gr, 1000); c.move_to(gx + gr, gy); c.line_to(1140, cy - 120); c.stroke()
    # car
    rgba(c, CAR); rrect(c, 1140, cy - 180, 360, 220, 8); c.fill()
    rgba(c, (0.25, 0.28, 0.34)); c.rectangle(1152, cy - 168, 336, 196); c.fill()
    # wedges
    wg = 1.0 if t > grab - 0.2 else 0.0
    for sx, sgn in ((1126, 1), (1514, -1)):
        rgba(c, RED if wg else (0.55, 0.3, 0.3)); c.move_to(sx + sgn * (14 - 10 * wg), cy + 40); c.line_to(sx + sgn * (40), cy + 40); c.line_to(sx + sgn * 40, cy - 10); c.close_path(); c.fill()
    text(c, 'speed', 160, 400, 32, DIM); text(c, '%.2f m/s' % v, 160, 500, 90, RED if v > 1.25 else INK, 1, disp=True)
    text(c, 'normal: 1.00 m/s', 160, 550, 28, DIM, 1, bold=False)
    if t > trip: pill(c, 'too fast → governor grabs its rope', 160, 600, 32, INK, (0.4, 0.06, 0.06), ph(t, trip, 0.3))
    if t > b[2]: pill(c, 'lever pulls steel wedges onto the rails', 160, 670, 32, INK, PANEL, ph(t, b[2] + 0.3, 0.3))
    if t > grab: pill(c, 'car stops, gripping the rails', 160, 740, 32, (0, 0.1, 0.03), GREEN, ph(t, grab + 0.3, 0.3))

def d_history(c, t, dur, p):
    bg(c, (0.07, 0.06, 0.05)); b = p['beats'] + [dur] * 3
    sepia = (0.85, 0.75, 0.55)
    text(c, '1850s', 160, 220, 80, sepia, ph(t, 0.2, 0.4), disp=True)
    # tower + platform
    rgba(c, sepia, 0.5); c.rectangle(1000, 160, 14, 800); c.rectangle(1400, 160, 14, 800); c.fill()
    cut = t > 2.4; py = 520 + (12 if cut else 0)
    c.set_line_width(4); rgba(c, sepia)
    if not cut: c.move_to(1207, 160); c.line_to(1207, py - 80); c.stroke()
    else: c.move_to(1207, 160); c.line_to(1207, 300); c.stroke()
    rgba(c, sepia); c.rectangle(1014, py, 386, 20); c.fill()
    person(c, 1207, py, 110, sepia)
    if cut:
        a = ph(t, 2.4, 0.15)
        cross(c, 1207, 330, 18, a)
        text(c, 'rope cut', 1240, 340, 30, RED, a)
        for sx, sg in ((1014, 1), (1400, -1)): rgba(c, RED, a); c.move_to(sx, py + 20); c.line_to(sx + sg * 30, py + 20); c.line_to(sx, py - 20); c.close_path(); c.fill()
    text(c, 'an inventor stood on the platform', 160, 420, 38, INK, ph(t, 0.6, 0.4), bold=False)
    text(c, '…and had the rope cut', 160, 480, 38, INK, ph(t, 1.8, 0.4), bold=False)
    if t > b[1]: text(c, "He didn't fall.", 160, 640, 80, AMBER, ph(t, b[1] + 0.2, 0.3), disp=True)

def cross(c, x, y, r, a=1.0, col=RED):
    c.set_line_width(8); rgba(c, col, a); c.move_to(x - r, y - r); c.line_to(x + r, y + r); c.move_to(x + r, y - r); c.line_to(x - r, y + r); c.stroke()

def d_buffer(c, t, dur, p):
    bg(c); heading(c, 'The last cushion', t, 'buffers in the pit at the bottom of the shaft')
    rgba(c, (0.06, 0.07, 0.1)); c.rectangle(700, 250, 520, 720); c.fill()
    rgba(c, (0.3, 0.33, 0.4)); c.rectangle(660, 960, 600, 20); c.fill()
    for bx in (820, 1100):
        rgba(c, AMBER); c.set_line_width(6)
        squash = 0.35 * ph(t, 1.6, 0.5) * (1 - ph(t, 2.4, 0.8))
        top = 760 + 120 * squash
        for k in range(8): c.line_to(bx - 30 + (k % 2) * 60, 950 - k * (950 - top) / 7)
        c.stroke()
    cy = lerp(500, 760, ease((t - 0.4) / 1.2)) + 120 * 0.35 * ph(t, 1.6, 0.5) * (1 - ph(t, 2.4, 0.8))
    rgba(c, CAR); rrect(c, 740, cy - 200, 440, 200, 8); c.fill()
    text(c, 'springs or oil buffers', 160, 560, 44, AMBER, ph(t, 0.8, 0.4), disp=True)
    text(c, 'just in case', 160, 620, 34, DIM, ph(t, 1.4, 0.4), bold=False)

# ---------- payoff ----------
RECAP = [('Counterweight', 'does most of the lifting', AMBER), ('Motor', 'moves only the difference', BLUE), ('Encoder + markers', 'know where it is, to millimetres', GREEN),
         ('Speed curve', 'reaches zero right at the floor', AMBER), ('Spring brake', 'clamps shut when power is off', RED)]

def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How a lift stops exactly', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 330 + k * 105
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 760, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[6] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        x, y = W / 2, 430; presses = min(12, int(max(0, t - b[6] - 0.4) / 0.18))
        rgba(c, (0.4, 0.42, 0.48), a); rrect(c, x - 90, y - 130, 180, 260, 20); c.fill()
        lit = presses > 0
        g = cairo.RadialGradient(x, y - 40, 5, x, y - 40, 90); g.add_color_stop_rgba(0, 1, 0.8, 0.3, 0.6 * lit * a); g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
        c.set_source(g); c.arc(x, y - 40, 90, 0, 2 * math.pi); c.fill()
        rgba(c, AMBER if lit else (0.7, 0.7, 0.72), a); c.arc(x, y - 40, 44, 0, 2 * math.pi); c.fill()
        rgba(c, (0.1, 0.1, 0.12), a); c.move_to(x - 20, y - 30); c.line_to(x, y - 60); c.line_to(x + 20, y - 30); c.close_path(); c.fill()
        text(c, 'pressed ×%d' % presses, x, y + 90, 40, INK, a, 'center')
        text(c, 'it heard you the first time', x, 700, 64, AMBER, ph(t, b[6] + 2.4, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 2 · THE LIFT', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(ride=d_ride, zoom=d_zoom, ask=d_ask, loads=d_loads, feel=d_feel, stretch=d_stretch, nodriver=d_nodriver, counter=d_counter,
            machine=d_machine, encoder=d_encoder, markers=d_markers, profile=d_profile, level=d_level, ropes=d_ropes, governor=d_governor,
            history=d_history, buffer=d_buffer, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'ride': out += [(t0 + 0.4, 'whoosh', 0.4)]
        if k == 'zoom': out += [(t0 + 3.0, 'ding', 0.6)]
        if k == 'loads': out += [(t0 + b[1] + 1.2, 'thud', 0.6)]
        if k == 'feel': out += [(t0 + 1.9, 'thud', 0.7)]
        if k == 'stretch': out += [(t0 + 0.8 + i * 0.45, 'type', 0.5) for i in range(6)]
        if k == 'counter': out += [(t0 + b[2] + 0.3, 'thud', 0.6), (t0 + b[5] + 0.4, 'pop', 0.5)]
        if k == 'machine': out += [(t0 + b[4] + 0.6, 'clamp', 1.0), (t0 + b[6] + 0.3, 'thud', 0.8)]
        if k == 'encoder': out += [(t0 + b[1], 'tickrun', 0.3)]
        if k == 'markers': out += [(t0 + b[2] + 0.2, 'pop', 0.5)]
        if k == 'profile': out += [(t0 + 0.6, 'whoosh', 0.4)]
        if k == 'level': out += [(t0 + b[1] - 0.2, 'ding', 0.8), (t0 + b[1] + 0.2, 'clamp', 0.5), (t0 + b[3] + 0.6, 'click', 0.7)]
        if k == 'ropes': out += [(t0 + b[2] + 0.6, 'snap', 1.0)]
        if k == 'governor': out += [(t0 + b[1] + 0.3, 'clamp', 0.8), (t0 + b[2] + 0.6, 'thud', 1.0)]
        if k == 'history': out += [(t0 + 2.4, 'snap', 0.8), (t0 + 2.5, 'clamp', 0.7)]
        if k == 'buffer': out += [(t0 + 1.6, 'thud', 0.6)]
        if k == 'recap':
            out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(5)]
            out += [(t0 + b[6] + 0.4 + i * 0.18, 'click', 0.35) for i in range(12)] + [(t0 + b[6] + 2.4, 'ding', 0.7)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
        if k in ('series', 'endcard'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
