# Episode 5 pictures: how your phone finds you without internet (satellite positioning).
import math, random
from core import *

SPEC = [
 (0, 1, 'bluedot', {}),
 (2, 3, 'lookup', {}),
 (4, 6, 'orbits', {}),
 (7, 9, 'broadcast', {}),
 (10, 14, 'delay', {}),
 (15, 15, 'comment', dict(q='Ever seen your blue dot jump?', a='Into a building', b='Across the road')),
 (16, 20, 'circles', {}),
 (21, 25, 'clockfix', {}),
 (26, 26, 'einstein', {}),
 (27, 28, 'weak', {}),
 (29, 29, 'canyon', {}),
 (30, 32, 'indoor', {}),
 (33, 38, 'recap', {}),
 (39, 39, 'series', {}),
 (40, 40, 'nextup', dict(text='How a microwave\nheats your food')),
 (41, 41, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('twenty thousand kilometres', '20,000 km'), ('three hundred thousand kilometres', '300,000 km'),
                ('seven hundredths of a second', '0.07 s'), ('one millionth of a second', '1 µs'), ('three hundred metres', '300 m'),
                ("twelve o'clock", '12:00'), ('after twelve', 'after 12:00')]

SKY = (0.05, 0.07, 0.14); SAT = (0.85, 0.88, 0.92); PANELBLUE = (0.25, 0.45, 0.85); MAPBG = (0.9, 0.91, 0.88)

def sat(c, x, y, sc=1.0, a=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    rgba(c, PANELBLUE, a); c.rectangle(-70, -14, 46, 28); c.rectangle(24, -14, 46, 28); c.fill()
    rgba(c, INK, 0.35 * a); c.set_line_width(1.5)
    for k in range(1, 3): c.move_to(-70 + k * 15, -14); c.line_to(-70 + k * 15, 14); c.move_to(24 + k * 15, -14); c.line_to(24 + k * 15, 14)
    c.stroke()
    rgba(c, SAT, a); rrect(c, -22, -20, 44, 40, 6); c.fill()
    rgba(c, AMBER, a); c.arc(0, 0, 6, 0, 2 * math.pi); c.fill()
    c.restore()

def phone(c, x, y, sc=1.0, a=1.0, dot=True, t=0.0, offline=True):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, (0.08, 0.08, 0.1), a); rrect(c, -160, -320, 320, 640, 40); c.fill()
    rgba(c, MAPBG, a); rrect(c, -145, -300, 290, 600, 30); c.fill()
    rgba(c, (1, 1, 1), a); c.set_line_width(22)
    c.move_to(-145, 60); c.line_to(145, -20); c.move_to(-40, -300); c.line_to(20, 300); c.stroke()
    rgba(c, (0.98, 0.85, 0.5), a); c.set_line_width(12); c.move_to(-145, -160); c.line_to(145, -200); c.stroke()
    rgba(c, (0.7, 0.86, 0.68), a); rrect(c, 40, 120, 90, 120, 10); c.fill()
    rgba(c, (0.62, 0.78, 0.95), a); rrect(c, -130, -280, 80, 70, 10); c.fill()
    if dot:
        r = 40 + 12 * math.sin(t * 3)
        rgba(c, BLUE, 0.2 * a); c.arc(-10, 20, r, 0, 2 * math.pi); c.fill()
        rgba(c, (1, 1, 1), a); c.arc(-10, 20, 17, 0, 2 * math.pi); c.fill(); rgba(c, BLUE, a); c.arc(-10, 20, 12, 0, 2 * math.pi); c.fill()
    if offline:
        for k, s in enumerate(('data off', 'Wi-Fi off')):
            pill(c, s, -130 + k * 130, -255, 20, INK, (0.15, 0.16, 0.2), a)
    c.restore()

def stars(c, a=1.0, seed=1):
    r = random.Random(seed)
    for k in range(120):
        rgba(c, INK, a * r.uniform(0.15, 0.6)); c.arc(r.uniform(0, W), r.uniform(0, H), r.uniform(1, 2.5), 0, 2 * math.pi); c.fill()

# ---------- hook ----------
def d_bluedot(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    phone(c, 560, 560, 1.15, 1, True, t)
    text(c, 'no internet', 1000, 420, 64, INK, ph(t, 1.0, 0.4), disp=True)
    text(c, 'still knows where you are', 1000, 500, 44, BLUE, ph(t, b[1], 0.4), disp=True)
    text(c, 'give or take a few metres', 1000, 570, 34, DIM, ph(t, b[1] + 1.4, 0.4), bold=False)

def d_lookup(c, t, dur, p):
    b = p['beats'] + [dur] * 4
    u = ease((t - b[1] + 0.3) / 2.5)
    rgba(c, mix(BG, SKY, u)); c.paint(); stars(c, u)
    y = lerp(560, 1400, u)
    phone(c, 960, y, 0.8, 1, True, t)
    if t < b[1]:
        for k, s in enumerate(('no internet', 'no phone signal needed', 'so who tells it?')):
            text(c, s, 1300, 380 + k * 90, 52 if k < 2 else 60, AMBER if k == 2 else INK, ph(t, 0.4 + k * 1.2, 0.4), disp=k == 2)
    else:
        sat(c, 960, lerp(-100, 260, u), 1.4, 1, 0.2)
        rgba(c, DIM, u * 0.6); c.set_dash([10, 12]); c.set_line_width(3); c.move_to(960, 330); c.line_to(960, 800); c.stroke(); c.set_dash([])
        text(c, 'about 20,000 km up', 1010, 560, 50, AMBER, ph(t, b[1] + 1.6, 0.4), disp=True)

def d_orbits(c, t, dur, p):
    rgba(c, SKY); c.paint(); stars(c, 0.7); b = p['beats'] + [dur] * 4
    cx, cy, R = 960, 590, 170
    g = cairo.RadialGradient(cx - 50, cy - 50, 20, cx, cy, R)
    g.add_color_stop_rgb(0, 0.3, 0.55, 0.85); g.add_color_stop_rgb(1, 0.1, 0.25, 0.5); c.set_source(g); c.arc(cx, cy, R, 0, 2 * math.pi); c.fill()
    rgba(c, (0.3, 0.6, 0.35), 0.8); c.arc(cx - 40, cy - 20, 70, 0, 2 * math.pi); c.fill(); c.arc(cx + 60, cy + 60, 50, 0, 2 * math.pi); c.fill()
    for k in range(6):
        tilt = k * math.pi / 6
        rgba(c, INK, 0.12); c.set_line_width(2); c.save(); c.translate(cx, cy); c.rotate(tilt); c.scale(1, 0.38); c.arc(0, 0, 420, 0, 2 * math.pi); c.restore(); c.stroke()
        for j in range(5):
            ang = t * 0.25 + j * 2 * math.pi / 5 + k
            x, y = 420 * math.cos(ang), 0.38 * 420 * math.sin(ang)
            X = cx + x * math.cos(tilt) - y * math.sin(tilt); Y = cy + x * math.sin(tilt) + y * math.cos(tilt)
            front = math.sin(ang) > 0
            sat(c, X, Y, 0.3, 1 if front else 0.45, ang)
    heading(c, 'About 30 satellites', t, '20,000 km up · each orbits twice a day')
    if t > b[1]:
        for k, (s, col) in enumerate((('GPS', AMBER), ('Galileo', BLUE), ('NavIC', GREEN), ('and others', DIM))):
            pill(c, s, 1500, 400 + k * 90, 38, BG if k < 3 else INK, col if k < 3 else PANEL, ph(t, b[1] + 0.4 + k * 0.5, 0.3))
    if t > b[2]:
        text(c, 'your phone listens to several', 1800, 800, 34, INK, ph(t, b[2] + 0.3, 0.4), 'right', bold=False)

def d_broadcast(c, t, dur, p):
    rgba(c, SKY); c.paint(); stars(c, 0.5, 3); b = p['beats'] + [dur] * 4
    heading(c, 'A clock that shouts', t, 'atomic clocks · accurate to billionths of a second')
    sat(c, 600, 520, 2.0, 1, 0.0)
    for k in range(4):
        r = ((t * 140 + k * 140) % 560) + 60
        rgba(c, AMBER, 0.6 * (1 - r / 620)); c.set_line_width(4); c.arc(600, 520, r, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    ns = int((t * 1e9) % 1e9)
    clk = '12:00:%02d.%09d' % (int(t) % 60, ns)
    rrect(c, 1080, 360, 700, 110, 20); rgba(c, PANEL, ph(t, 0.4, 0.4)); c.fill()
    text(c, clk, 1120, 435, 56, AMBER, ph(t, 0.4, 0.4), disp=True)
    if t > b[1]:
        a = ph(t, b[1], 0.4)
        rrect(c, 1080, 510, 700, 170, 20); rgba(c, PANEL, a); c.fill()
        text(c, '1  what time it is', 1120, 575, 40, INK, a); text(c, '2  where I am', 1120, 640, 40, INK, ph(t, b[1] + 1.5, 0.4))
    if t > b[2]:
        a = ph(t, b[2], 0.4)
        phone(c, 600, 820, 0.28, a, False, t, False)
        arrow(c, 600, 620, 600, 700, AMBER, 6, 22, a)
        rgba(c, RED, a); c.set_line_width(6); c.move_to(680, 760); c.line_to(740, 620); c.stroke()
        text(c, 'one-way · never hears from you', 1080, 780, 44, INK, a, disp=True)
        text(c, 'like a radio station', 1080, 840, 34, DIM, ph(t, b[2] + 1.5, 0.4), bold=False)

def d_delay(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'Delay × speed of light = distance', t)
    # sent vs received
    y0 = 380
    text(c, 'sent', 200, y0 + 12, 36, DIM, ph(t, b[2], 0.4), bold=False)
    text(c, '12:00:00.000', 400, y0 + 14, 56, AMBER, ph(t, b[2], 0.4), disp=True)
    text(c, 'arrived', 200, y0 + 112, 36, DIM, ph(t, b[2] + 1.6, 0.4), bold=False)
    text(c, '12:00:00.067', 400, y0 + 114, 56, BLUE, ph(t, b[2] + 1.6, 0.4), disp=True)
    if t < b[2]:
        a = ph(t, 0.3, 0.4)
        text(c, '300,000 km', 960, 470, 120, INK, a, 'center', disp=True); text(c, 'every second', 960, 550, 44, DIM, a, 'center', bold=False)
        for k in range(7):
            x = ((t * 900 + k * 260) % 1700) + 110
            rgba(c, AMBER, 0.8); c.arc(x, 660, 10, 0, 2 * math.pi); c.fill()
        return
    if t > b[3]:
        a = ph(t, b[3], 0.4)
        rrect(c, 960, 340, 820, 230, 24); rgba(c, PANEL, a); c.fill()
        text(c, '0.067 s  ×  300,000 km/s', 1000, 430, 48, INK, a, disp=True)
        text(c, '≈ 20,000 km', 1000, 520, 64, GREEN, ph(t, b[3] + 1.4, 0.4), disp=True)
    if t > b[4]:
        a = ph(t, b[4], 0.4)
        rgba(c, RED, 0.15 * a); rrect(c, 200, 660, 1520, 220, 24); c.fill()
        text(c, '1 millionth of a second off', 260, 750, 52, RED, a, disp=True)
        text(c, '=  300 metres wrong', 260, 830, 52, INK, ph(t, b[4] + 1.2, 0.4), disp=True)

# ---------- circles ----------
SATS = [(930, 500), (1400, 470), (1180, 860)]
YOU = (1150, 640)
def other_cross():
    (x1, y1), (x2, y2) = SATS[0], SATS[1]
    r1 = math.hypot(x1 - YOU[0], y1 - YOU[1]); r2 = math.hypot(x2 - YOU[0], y2 - YOU[1])
    d = math.hypot(x2 - x1, y2 - y1); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = math.sqrt(max(0, r1 * r1 - a * a))
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    pts = [(mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d), (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)]
    return max(pts, key=lambda q: math.hypot(q[0] - YOU[0], q[1] - YOU[1]))
def circ(c, cx, cy, r, col, a, lw=4):
    rgba(c, col, 0.1 * a); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    rgba(c, col, a); c.set_line_width(lw); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()

def d_circles(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'Distances to a point', t, 'trilateration · drawn flat here')
    cols = (AMBER, BLUE, GREEN)
    starts = (0.5, b[2], b[3])
    for k, (sx, sy) in enumerate(SATS):
        a = ph(t, starts[k], 0.4)
        if a <= 0: continue
        r = math.hypot(sx - YOU[0], sy - YOU[1]) * ease((t - starts[k]) / 1.2)
        circ(c, sx, sy, r, cols[k], a); sat(c, sx, sy, 0.6, a)
    if b[2] < t < b[3]:
        # two crossings
        a = ph(t, b[2] + 1.2, 0.4)
        for P in (YOU, other_cross()):
            rgba(c, INK, a); c.arc(P[0], P[1], 12, 0, 2 * math.pi); c.fill()
        text(c, 'two places fit', 160, 760, 44, INK, a, disp=True)
    if t > b[3]:
        a = ph(t, b[3] + 1.2, 0.4)
        rgba(c, (1, 1, 1), a); c.arc(*YOU, 16, 0, 2 * math.pi); c.fill(); rgba(c, BLUE, a); c.arc(*YOU, 11, 0, 2 * math.pi); c.fill()
        text(c, 'you', YOU[0] + 30, YOU[1] - 20, 44, INK, a, disp=True)
    if t > b[4]:
        pill(c, 'TRILATERATION', 420, 860, 40, (0.1, 0.07, 0), AMBER, ph(t, b[4], 0.4), 'center')

def d_clockfix(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'A fourth fixes the clock', t)
    cols = (AMBER, BLUE, GREEN)
    err = 0.0
    if t > b[2]: err = 90 * ph(t, b[2], 0.6)
    if t > b[4]: err = 90 * (1 - ease((t - b[4] - 0.5) / 3.0))
    for k, (sx, sy) in enumerate(SATS):
        r = math.hypot(sx - YOU[0], sy - YOU[1]) + err
        circ(c, sx, sy, r, cols[k], 1); sat(c, sx, sy, 0.6, 1)
    if t > b[3]:
        a = ph(t, b[3], 0.4); sat(c, 1660, 820, 0.7, a); text(c, '+1', 1660, 760, 40, RED, a, 'center', disp=True)
    if err > 5:
        rgba(c, RED, 0.25); c.arc(*YOU, err * 0.9, 0, 2 * math.pi); c.fill()
        text(c, "don't meet", YOU[0] + 120, YOU[1] + 20, 40, RED, 1, disp=True)
    elif t > b[4]:
        rgba(c, (1, 1, 1)); c.arc(*YOU, 16, 0, 2 * math.pi); c.fill(); rgba(c, BLUE); c.arc(*YOU, 11, 0, 2 * math.pi); c.fill()
    # clock readout
    off = err / 90 * 0.0003
    rrect(c, 120, 860, 760, 100, 20); rgba(c, PANEL, ph(t, b[1], 0.4)); c.fill()
    text(c, 'phone clock off by', 150, 922, 34, DIM, ph(t, b[1], 0.4), bold=False)
    text(c, '%.7f s' % off if t > b[1] else '', 480, 925, 44, RED if off > 1e-6 else GREEN, ph(t, b[1], 0.4), disp=True)

def d_einstein(c, t, dur, p):
    rgba(c, SKY); c.paint(); stars(c, 0.5, 4)
    heading(c, 'A correction for Einstein', t, 'clocks in orbit run slightly fast')
    for k, (x, lab, rate) in enumerate(((560, 'in orbit', 1.0), (1360, 'on the ground', 0.0))):
        a = ph(t, 0.5 + k * 0.6, 0.4)
        rgba(c, PANEL, a); c.arc(x, 580, 170, 0, 2 * math.pi); c.fill()
        ang = -math.pi / 2 + t * 2 * math.pi / 3 * (1.0 + 0.04 * rate)
        rgba(c, AMBER if k == 0 else INK, a); c.set_line_width(8); c.move_to(x, 580); c.line_to(x + 130 * math.cos(ang), 580 + 130 * math.sin(ang)); c.stroke()
        text(c, lab, x, 820, 44, INK, a, 'center', disp=True)
    a = ph(t, 2.4, 0.4)
    text(c, '+38 millionths of a second a day', W / 2, 930 - 40, 40, AMBER, a, 'center')
    text(c, 'uncorrected: about 10 km of error per day', W / 2, 400 - 40, 34, DIM, ph(t, 3.4, 0.4), 'center', bold=False)

def d_weak(c, t, dur, p):
    rgba(c, (0.02, 0.02, 0.04)); c.paint(); b = p['beats'] + [dur] * 4
    heading(c, 'Very, very faint', t)
    if t < b[1]:
        u = ease(t / 3)
        sat(c, 960, lerp(300, 200, u), 1.2, 1)
        rgba(c, AMBER, 0.6 * (1 - u)); c.set_line_width(5); c.arc(960, 300, 120 + 600 * u, 0.2 * math.pi, 0.8 * math.pi); c.stroke()
        text(c, 'travels 20,000 km, spreading out', 960, 900, 40, DIM, ph(t, 1, 0.4), 'center', bold=False)
    else:
        a = ph(t, b[1], 0.4); fl = 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 7)
        g = cairo.RadialGradient(960, 500, 2, 960, 500, 30)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, a * fl); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0); c.set_source(g); c.arc(960, 500, 30, 0, 2 * math.pi); c.fill()
        text(c, 'like a candle', 960, 660, 60, INK, a, 'center', disp=True)
        text(c, 'seen from thousands of kilometres away', 960, 730, 38, DIM, ph(t, b[1] + 1.0, 0.4), 'center', bold=False)

def d_canyon(c, t, dur, p):
    bg(c)
    heading(c, 'Echoes in the city', t, 'a bounced signal takes a longer path')
    for x, h in ((300, 480), (520, 380), (1260, 620), (1500, 430)):
        rgba(c, PANEL); c.rectangle(x, 900 - h, 200, h); c.fill()
        rgba(c, (0.95, 0.85, 0.5), 0.3)
        for j in range(int(h / 60)):
            for i in range(3): c.rectangle(x + 25 + i * 60, 920 - h + j * 60, 30, 30)
        c.fill()
    sat(c, 180, 330, 0.7)
    a = ph(t, 0.6, 0.4)
    rgba(c, GREEN, a * 0.4); c.set_dash([12, 10]); c.set_line_width(4); c.move_to(180, 330); c.line_to(950, 880); c.stroke(); c.set_dash([])
    rgba(c, RED, a); c.set_line_width(5); c.move_to(180, 330); c.line_to(1260, 560); c.line_to(950, 880); c.stroke()
    rgba(c, BLUE); c.arc(950, 880, 14, 0, 2 * math.pi); c.fill()
    text(c, 'direct path: blocked', 1500, 300, 34, GREEN, a, 'right')
    text(c, 'echo: longer, so you look further away', 1880, 900, 36, RED, ph(t, 1.6, 0.4), 'right')
    jx = 950 + 70 * math.sin(t * 2.3) * ph(t, 2.4, 0.4)
    rgba(c, BLUE, 0.6); c.arc(jx, 860, 10, 0, 2 * math.pi); c.fill()

def d_indoor(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    if t < b[1]:
        heading(c, 'Indoors: best guess', t, 'nearby Wi-Fi and mobile towers fill in')
        rgba(c, PANEL); c.move_to(500, 900); c.line_to(500, 520); c.line_to(960, 330); c.line_to(1420, 520); c.line_to(1420, 900); c.close_path(); c.fill()
        rgba(c, BLUE); c.arc(960, 700, 14, 0, 2 * math.pi); c.fill()
        rgba(c, BLUE, 0.15); c.arc(960, 700, 120, 0, 2 * math.pi); c.fill()
        for k, (x, y, s) in enumerate(((650, 620, 'Wi-Fi'), (1270, 760, 'Wi-Fi'), (1700, 420, 'tower'))):
            a = ph(t, 1 + k * 0.5, 0.4); rgba(c, GREEN, a); c.arc(x, y, 10, 0, 2 * math.pi); c.fill()
            for r in (30, 55): c.set_line_width(3); c.arc(x, y, r, -2.3, -0.8); c.stroke()
            text(c, s, x, y + 50, 28, GREEN, a, 'center')
        return
    if t < b[2]:
        heading(c, 'Where internet helps', t, 'a downloaded satellite timetable speeds the first fix')
        for k, (lab, secs, col) in enumerate((('listening only', 'up to a minute', DIM), ('with a timetable from the internet', 'a few seconds', GREEN))):
            a = ph(t, b[1] + 0.4 + k * 1.2, 0.4); y = 480 + k * 200
            text(c, lab, 200, y, 44, INK, a, disp=True)
            rgba(c, col, a); c.rectangle(200, y + 30, (1300 if k == 0 else 160) * ease((t - b[1] - 0.4 - k * 1.2) / 1.2), 40); c.fill()
            text(c, secs, 200, y + 120, 34, col, a, bold=False)
        return
    heading(c, 'What needs internet?', t)
    for k, (lab, s, col) in enumerate((('your location', 'from space · free · offline', GREEN), ('the map', 'needs internet, or download it first', AMBER))):
        a = ph(t, b[2] + 0.4 + k * 1.4, 0.4); y = 430 + k * 220
        rrect(c, 200, y - 70, 1520, 170, 30); rgba(c, PANEL, a); c.fill()
        text(c, lab, 260, y + 10, 64, col, a, disp=True); text(c, s, 900, y + 10, 40, INK, a, bold=False)

RECAP = [('Clocks in space', 'broadcast time and position', AMBER), ('Delay → distance', 'how late each signal arrives', BLUE),
         ('Three + one', 'three for the point, one for the clock', GREEN), ('Messy real life', 'echoes, roofs, Wi-Fi to help', RED),
         ('Offline maps', 'download the map, the dot is free', INK)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How your phone finds you', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[min(k + 1, 4)] + (0.8 if k == 4 else 0.1), 0.3); y = 330 + k * 105
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 860, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[5] + 0.2, 0.4)
    if a > 0:
        rgba(c, SKY, 0.95 * a); c.paint(); stars(c, a * 0.6, 9)
        for k in range(4): sat(c, 560 + k * 270, 260 + 40 * math.sin(k * 1.3), 0.5, a)
        rgba(c, (1, 1, 1), a); c.arc(960, 560, 22, 0, 2 * math.pi); c.fill(); rgba(c, BLUE, a); c.arc(960, 560, 15, 0, 2 * math.pi); c.fill()
        text(c, 'Quietly listening', W / 2, 720, 70, INK, ph(t, b[5] + 1.0, 0.4), 'center', disp=True)
        text(c, 'to clocks in space.', W / 2, 810, 60, AMBER, ph(t, b[5] + 2.0, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 5 · THE BLUE DOT', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(bluedot=d_bluedot, lookup=d_lookup, orbits=d_orbits, broadcast=d_broadcast, delay=d_delay, circles=d_circles,
            clockfix=d_clockfix, einstein=d_einstein, weak=d_weak, canyon=d_canyon, indoor=d_indoor, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'bluedot': out += [(t0 + b[1] + 0.1, 'pop', 0.6)]
        if k == 'lookup': out += [(t0 + b[1], 'whoosh', 0.5)]
        if k == 'broadcast': out += [(t0 + 0.4 + i * 1.0, 'tick', 0.3) for i in range(int(s['dur']) - 1)]
        if k == 'delay': out += [(t0 + b[3] + 1.4, 'ding', 0.5), (t0 + b[4], 'buzz', 0.4)]
        if k == 'circles': out += [(t0 + x, 'pop', 0.5) for x in (0.5, b[2], b[3])] + [(t0 + b[3] + 1.2, 'ding', 0.5)]
        if k == 'clockfix': out += [(t0 + b[2], 'buzz', 0.4), (t0 + b[4] + 3.5, 'ding', 0.6)]
        if k == 'canyon': out += [(t0 + 0.6, 'whoosh', 0.3)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(4)] + [(t0 + b[5] + 0.2, 'chime', 0.4)]
        if k in ('series', 'endcard', 'nextup'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
