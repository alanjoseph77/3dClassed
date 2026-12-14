# Episode 7 pictures: how a capacitive touchscreen feels your finger.
import math, random
from core import *

SPEC = [
 (0, 1, 'taps', {}),
 (2, 3, 'circuit', {}),
 (4, 5, 'stack', {}),
 (6, 6, 'clear', {}),
 (7, 8, 'grid', {}),
 (9, 10, 'crossing', dict(finger=False)),
 (11, 13, 'crossing', dict(finger=True)),
 (14, 15, 'pencap', {}),
 (16, 18, 'scanrows', {}),
 (19, 21, 'heatmap', {}),
 (22, 22, 'comment', dict(q='Strangest thing you tapped your phone with?', a='Your nose', b='A sausage')),
 (23, 25, 'twofingers', {}),
 (26, 27, 'palm', {}),
 (28, 31, 'resistive', {}),
 (32, 37, 'recap', {}),
 (38, 38, 'series', {}),
 (39, 39, 'nextup', dict(text='How headphones\ncancel noise')),
 (40, 40, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = []

SKIN = (0.88, 0.68, 0.55); NAIL = (0.96, 0.86, 0.82); GLASS = (0.55, 0.75, 0.95); ROWC = (0.98, 0.62, 0.3); COLC = (0.4, 0.72, 1.0)
FIELD = (0.75, 0.55, 1.0)

def finger(c, x, y, sc=1.0, a=1.0, glove=False):
    """fingertip pointing down, tip at (x, y)"""
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, (0.3, 0.32, 0.38) if glove else SKIN, a)
    c.move_to(-55, -420); c.line_to(-55, -60); c.curve_to(-55, 10, 55, 10, 55, -60); c.line_to(55, -420); c.close_path(); c.fill()
    if not glove:
        rgba(c, NAIL, a); rrect(c, -35, -110, 70, 75, 25); c.fill()
    c.restore()

def phone_body(c, x, y, sc=1.0, a=1.0, lit=False):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, (0.08, 0.08, 0.1), a); rrect(c, -170, -330, 340, 660, 44); c.fill()
    rgba(c, (0.18, 0.28, 0.45) if lit else (0.14, 0.16, 0.2), a); rrect(c, -152, -310, 304, 620, 32); c.fill()
    for k in range(4):
        for j in range(4):
            rgba(c, (1, 1, 1), 0.12 * a); rrect(c, -125 + k * 66, -270 + j * 80, 50, 50, 12); c.fill()
    c.restore()

def ripple(c, x, y, t0, t, col=GREEN):
    u = clamp((t - t0) / 0.6)
    if 0 < u < 1:
        rgba(c, col, 1 - u); c.set_line_width(5); c.arc(x, y, 20 + 60 * u, 0, 2 * math.pi); c.stroke()

# ---------- hook ----------
def d_taps(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    if t < b[1]:
        phone_body(c, 960, 600, 1.0, 1, t % 1.6 > 0.5)
        tap = (t % 1.6); y = 520 - 120 * abs(math.sin(min(tap, 0.5) * math.pi))
        finger(c, 980, y, 1.0)
        ripple(c, 980, 520, int(t / 1.6) * 1.6 + 0.5, t)
        text(c, '✓ instant', 1300, 560, 60, GREEN, ph(t, 1.0, 0.4), disp=True)
        return
    items = [('pen cap', None), ('fingernail', None), ('gloves', None)]
    for k, (s, _) in enumerate(items):
        a = ph(t, b[1] + 0.3 + k * 1.0, 0.4); x = 480 + k * 480
        phone_body(c, x, 640, 0.6, a)
        if k == 0:
            rgba(c, (0.2, 0.5, 0.9), a); rrect(c, x - 22, 250, 44, 180, 14); c.fill()
        elif k == 1:
            finger(c, x, 470, 0.7, a); rgba(c, NAIL, a); c.arc(x, 455, 22, 0, math.pi); c.fill()
        else:
            finger(c, x, 450, 0.7, a, True)
        text(c, s, x, 1000 - 70, 40, INK, a, 'center', disp=True)
        rgba(c, RED, a); c.set_line_width(10); c.move_to(x - 60, 580); c.line_to(x + 60, 700); c.move_to(x + 60, 580); c.line_to(x - 60, 700); c.stroke()

def d_circuit(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); b = p['beats'] + [dur] * 4
    if t < b[1]:
        text(c, 'same glass', W / 2, 460, 80, INK, ph(t, 0.3, 0.4), 'center', disp=True)
        text(c, 'same force', W / 2, 560, 80, INK, ph(t, 1.0, 0.4), 'center', disp=True)
        text(c, 'so what does it feel?', W / 2, 680, 60, AMBER, ph(t, 2.4, 0.4), 'center', disp=True)
        return
    a = ph(t, b[1], 0.4)
    text(c, 'Your finger is', W / 2, 470, 96, INK, a, 'center', disp=True)
    text(c, 'part of the circuit.', W / 2, 600, 110, FIELD, ph(t, b[1] + 0.8, 0.4), 'center', disp=True)

def iso_layer(c, y, col, a, lab, sub=None, lines_=None):
    c.save(); c.translate(960, y)
    c.move_to(-420, 0); c.line_to(0, -130); c.line_to(420, 0); c.line_to(0, 130); c.close_path()
    rgba(c, col, 0.55 * a); c.fill_preserve(); rgba(c, INK, 0.5 * a); c.set_line_width(2); c.stroke()
    if lines_:
        for k in range(1, 8):
            u = k / 8
            rgba(c, ROWC, 0.8 * a); c.set_line_width(3); c.move_to(-420 + 420 * u, -130 * u); c.line_to(420 * u, 130 - 130 * u + 0); c.stroke()
            rgba(c, COLC, 0.8 * a); c.move_to(420 * u - 0, -130 + 130 * u); c.line_to(-420 + 420 * u, 130 * u); c.stroke()
    c.restore()
    text(c, lab, 1440, y + 12, 40, col if col != GLASS else INK, a, disp=True)
    if sub: text(c, sub, 1440, y + 56, 28, DIM, a, bold=False)

def d_stack(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Under the glass', t)
    sp = 1 + 0.6 * ph(t, 0.5, 1.0)
    iso_layer(c, 560 + 150 * sp, (0.3, 0.6, 0.4), ph(t, 0.4, 0.4), 'the picture', 'the display')
    iso_layer(c, 560, (0.4, 0.4, 0.5), ph(t, b[1], 0.4), 'touch grid', 'invisible wires', True)
    iso_layer(c, 560 - 150 * sp, GLASS, ph(t, 0.8, 0.4), 'glass')

def d_clear(c, t, dur, p):
    bg(c)
    heading(c, 'Wires you can see through', t, 'a material that conducts electricity but lets light pass')
    for k in range(6):
        x = 300 + k * 260
        rgba(c, (0.75, 0.8, 0.9), 0.18); c.rectangle(x, 300, 40, 600); c.fill()
    for k in range(8):
        s = (t * 0.5 + k / 8) % 1; x = 260 + k * 190
        rgba(c, AMBER, 1 - s * 0.3); c.set_line_width(4); c.move_to(x, 300 + s * 600 - 40); c.line_to(x, 300 + s * 600); c.stroke()
    text(c, 'light passes straight through', 960, 960 - 40, 38, AMBER, ph(t, 1.0, 0.4), 'center')
    pill(c, 'electricity flows along them', 1400, 330, 32, BG, COLC, ph(t, 2.0, 0.4), 'center')

GX0, GY0, GN, GS = 560, 300, 10, 64
def grid_lines(c, a=1.0, hi_row=None):
    for k in range(GN):
        y = GY0 + k * GS; on = hi_row == k
        rgba(c, ROWC, a * (1 if on or hi_row is None else 0.35)); c.set_line_width(8 if on else 5); c.move_to(GX0 - 40, y); c.line_to(GX0 + (GN - 1) * GS + 40, y); c.stroke()
    for k in range(GN):
        x = GX0 + k * GS
        rgba(c, COLC, a * 0.8); c.set_line_width(5); c.move_to(x, GY0 - 40); c.line_to(x, GY0 + (GN - 1) * GS + 40); c.stroke()

def d_grid(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A grid of crossings', t)
    grid_lines(c, ph(t, 0.3, 0.6))
    n = int(ease((t - 1.2) / 2.5) * GN * GN)
    for k in range(n):
        x = GX0 + (k % GN) * GS; y = GY0 + (k // GN) * GS
        rgba(c, INK); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()
    text(c, 'across', GX0 - 60, GY0 + 10, 30, ROWC, ph(t, 0.6, 0.4), 'right')
    text(c, 'up and down', GX0 + (GN - 1) * GS + 60, GY0 - 50, 30, COLC, ph(t, 0.9, 0.4))
    text(c, 'every crossing = a sensor', 1300, 560, 40, INK, ph(t, 2.5, 0.4), disp=True)
    if t > b[1]: text(c, 'hundreds of them, a few mm apart', 1300, 630, 34, DIM, ph(t, b[1] + 0.2, 0.4), bold=False)

def d_crossing(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6; fg = p['finger']
    heading(c, 'The stolen field' if fg else 'One crossing', t, 'capacitance: holding charge across a gap')
    # drive line (horizontal) and sense line (vertical) seen from the side: two plates
    rgba(c, ROWC); rrect(c, 360, 720, 500, 30, 8); c.fill(); text(c, 'pulse in', 360, 800, 32, ROWC, 1)
    rgba(c, COLC); rrect(c, 1000, 720, 500, 30, 8); c.fill(); text(c, 'what arrives', 1500, 800, 32, COLC, 1, 'right')
    rgba(c, GLASS, 0.25); c.rectangle(300, 560, 1260, 40); c.fill(); text(c, 'glass', 1580, 590, 26, DIM, 1, bold=False)
    u = ph(t, b[1], 1.5) if fg else 0
    stolen = 0.0
    if fg:
        fy = lerp(-80, 555, u)
        if u > 0: finger(c, 930, fy, 0.9)
        stolen = 0.45 * u
    # field arcs
    for k in range(6):
        r = 90 + k * 40
        steal = fg and k >= 6 - int(round(stolen * 8))
        c.new_path(); rgba(c, FIELD, 0.9 if not steal else 0.85); c.set_line_width(4)
        if not steal:
            c.arc(930, 720, r, math.pi, 2 * math.pi)
        else:
            c.move_to(930 - r, 720); c.curve_to(930 - r, 620, 930 - 20, 620, 930, 560)
        c.stroke()
        pp = (t * 0.8 + k * 0.17) % 1
        ang = math.pi + pp * math.pi
        if not steal:
            rgba(c, (1, 1, 1), 0.8); c.arc(930 + r * math.cos(ang), 720 + r * math.sin(ang), 5, 0, 2 * math.pi); c.fill()
    # meter
    val = 1.0 - stolen
    rrect(c, 1260, 300, 460, 150, 24); rgba(c, PANEL); c.fill()
    text(c, 'signal received', 1290, 350, 30, DIM, 1, bold=False)
    rgba(c, (0.2, 0.22, 0.28)); c.rectangle(1290, 380, 400, 36); c.fill()
    rgba(c, GREEN if val > 0.9 else AMBER); c.rectangle(1290, 380, 400 * val, 36); c.fill()
    text(c, '%d%%' % round(val * 100), 1690, 350, 32, INK, 1, 'right')
    if fg and t > b[1]:
        text(c, 'salty water · connected to the big grounded mass: you', 360, 990 - 60, 32, SKIN, ph(t, b[1] + 0.5, 0.4), bold=False)

def d_pencap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Plastic does nothing', t, "it doesn't conduct, so the field doesn't notice")
    rgba(c, ROWC); rrect(c, 360, 720, 500, 30, 8); c.fill(); rgba(c, COLC); rrect(c, 1000, 720, 500, 30, 8); c.fill()
    for k in range(6):
        c.new_path(); rgba(c, FIELD, 0.9); c.set_line_width(4); c.arc(930, 720, 90 + k * 40, math.pi, 2 * math.pi); c.stroke()
    u = ph(t, 0.4, 1.2)
    rgba(c, (0.2, 0.5, 0.9)); rrect(c, 900, lerp(150, 400, u), 60, 160, 18); c.fill()
    text(c, '100%  no change', 1300, 400, 44, GREEN, ph(t, 1.6, 0.4), disp=True)
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.4)
        rgba(c, (0.03, 0.04, 0.06), 0.85 * a); c.paint()
        for k, (s, sub) in enumerate((('touch gloves', 'conductive threads in the fingertips'), ('stylus', 'a soft, conductive tip'))):
            aa = ph(t, b[1] + 0.4 + k * 1.2, 0.4); y = 470 + k * 200
            rrect(c, 360, y - 80, 1200, 150, 30); rgba(c, PANEL, aa); c.fill()
            text(c, s, 420, y + 14, 56, AMBER, aa, disp=True); text(c, sub, 900, y + 12, 36, INK, aa, bold=False)

def bump(x, y, fx, fy, s=90):
    return math.exp(-((x - fx) ** 2 + (y - fy) ** 2) / (2 * s * s))

def d_scanrows(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Scanning, row by row', t, 'the touch controller chip')
    row = int(t * 6) % GN
    grid_lines(c, 1, row)
    for k in range(GN):
        x = GX0 + k * GS; y = GY0 + row * GS
        rgba(c, INK); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    rrect(c, 140, 520, 220, 140, 20); rgba(c, (0.2, 0.22, 0.28)); c.fill()
    text(c, 'chip', 250, 605, 40, INK, 1, 'center', disp=True)
    if t > b[1]:
        a = ph(t, b[1], 0.4)
        text(c, '100+', 1360, 520, 110, AMBER, a, disp=True); text(c, 'whole-screen scans a second', 1360, 580, 32, INK, a, bold=False)
        text(c, 'many phones: 200 or more', 1360, 640, 30, DIM, ph(t, b[1] + 1.5, 0.4), bold=False)

def d_heatmap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'The map of drops', t)
    fx, fy = GX0 + 3.6 * GS, GY0 + 4.3 * GS
    grid_lines(c, 0.35)
    for i in range(GN):
        for j in range(GN):
            x = GX0 + i * GS; y = GY0 + j * GS; v = bump(x, y, fx, fy, 70) * ph(t, 0.5, 0.8)
            if v > 0.03:
                rgba(c, mix((0.25, 0.3, 0.45), RED, v)); c.arc(x, y, 8 + 22 * v, 0, 2 * math.pi); c.fill()
            else:
                rgba(c, INK, 0.4); c.arc(x, y, 5, 0, 2 * math.pi); c.fill()
    if t > b[1]:
        a = ph(t, b[1], 0.4)
        rgba(c, INK, a); c.set_line_width(3); c.arc(fx, fy, 110, 0, 2 * math.pi); c.stroke()
        text(c, 'fingertip covers several crossings', 1300, 420, 36, INK, a)
    if t > b[2]:
        a = ph(t, b[2], 0.4)
        rgba(c, GREEN, a); c.set_line_width(4); c.move_to(fx - 30, fy); c.line_to(fx + 30, fy); c.move_to(fx, fy - 30); c.line_to(fx, fy + 30); c.stroke()
        text(c, 'centre of the bump', 1300, 520, 44, GREEN, a, disp=True)
        text(c, 'found between the wires,', 1300, 590, 34, INK, ph(t, b[2] + 1.0, 0.4), bold=False)
        text(c, 'finer than the grid', 1300, 640, 34, INK, ph(t, b[2] + 1.0, 0.4), bold=False)

def d_twofingers(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Many fingers at once', t, 'each crossing is measured on its own')
    sep = 1.6 * GS
    if t > b[2]: sep = lerp(1.6 * GS, 3.4 * GS, 0.5 - 0.5 * math.cos((t - b[2]) * 1.6))
    cx, cy = GX0 + 4.5 * GS, GY0 + 4.5 * GS
    f1 = (cx - sep, cy + sep * 0.5); f2 = (cx + sep, cy - sep * 0.5)
    grid_lines(c, 0.35)
    for i in range(GN):
        for j in range(GN):
            x = GX0 + i * GS; y = GY0 + j * GS
            v = max(bump(x, y, *f1, 60), bump(x, y, *f2, 60) if t > b[1] else 0) * ph(t, 0.4, 0.6)
            if v > 0.03: rgba(c, mix((0.25, 0.3, 0.45), RED, v)); c.arc(x, y, 8 + 22 * v, 0, 2 * math.pi); c.fill()
            else: rgba(c, INK, 0.4); c.arc(x, y, 5, 0, 2 * math.pi); c.fill()
    if t > b[2]:
        a = ph(t, b[2], 0.4)
        rgba(c, AMBER, a); c.set_dash([10, 8]); c.set_line_width(4); c.move_to(*f1); c.line_to(*f2); c.stroke(); c.set_dash([])
        text(c, 'pinch to zoom', 1340, 470, 56, AMBER, a, disp=True)
        text(c, 'distance between the bumps: %d mm' % (sep / GS * 2 * 4), 1340, 540, 32, INK, a, bold=False)

def d_palm(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    water = t > b[1]
    heading(c, 'Raindrops fool it' if water else 'Ignoring your palm', t, 'small false bumps' if water else 'a big wide blob is not a fingertip')
    grid_lines(c, 0.35)
    for i in range(GN):
        for j in range(GN):
            x = GX0 + i * GS; y = GY0 + j * GS
            if not water:
                v = math.exp(-((x - GX0 - 1 * GS) ** 2 / (2 * 140 ** 2) + (y - GY0 - 6 * GS) ** 2 / (2 * 160 ** 2)))
                v2 = bump(x, y, GX0 + 6.5 * GS, GY0 + 2.5 * GS, 60)
                v = max(v, v2)
            else:
                v = max(bump(x, y, GX0 + q[0] * GS, GY0 + q[1] * GS, 30) for q in ((2, 2), (6, 5), (4, 8), (8, 1), (1, 7)))
            if v > 0.05: rgba(c, mix((0.25, 0.3, 0.45), RED if not water else BLUE, v)); c.arc(x, y, 8 + 22 * v, 0, 2 * math.pi); c.fill()
            else: rgba(c, INK, 0.4); c.arc(x, y, 5, 0, 2 * math.pi); c.fill()
    if not water:
        a = ph(t, 1.5, 0.4)
        rgba(c, RED, a); c.set_line_width(6); c.arc(GX0 + 1 * GS, GY0 + 6 * GS, 200, 0, 2 * math.pi); c.stroke()
        text(c, 'palm: thrown away', 1300, 620, 40, RED, a, disp=True)
        rgba(c, GREEN, a); c.set_line_width(5); c.arc(GX0 + 6.5 * GS, GY0 + 2.5 * GS, 80, 0, 2 * math.pi); c.stroke()
        text(c, 'fingertip: kept', 1300, 520, 40, GREEN, a, disp=True)

def d_resistive(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'The old way: resistive screens', t, 'two flexible layers with a tiny gap')
    press = ph(t, b[1] + 0.5, 0.4) * (1 - ph(t, b[1] + 3.5, 0.4)) if t > b[1] else 0
    rgba(c, COLC); c.set_line_width(10); c.move_to(300, 700); c.line_to(1620, 700); c.stroke()
    rgba(c, ROWC); c.move_to(300, 620)
    for k in range(101):
        x = 300 + 1320 * k / 100; dy = 80 * press * math.exp(-((x - 1320) / 120) ** 2)
        c.line_to(x, 620 + dy)
    c.stroke()
    rgba(c, (0.2, 0.5, 0.9)); rrect(c, 1295, lerp(420, 600, press) - 250, 50, 250, 14); c.fill()
    if press > 0.9:
        rgba(c, GREEN); c.arc(1320, 700, 16, 0, 2 * math.pi); c.fill()
        text(c, 'circuit closed here', 1360, 790, 34, GREEN, 1)
    if t > b[3]:
        a = ph(t, b[3], 0.4)
        text(c, '✓ pen, glove, anything', 300, 900 - 20, 40, GREEN, a)
        text(c, '✗ needs a firm press · one finger', 1000, 900 - 20, 40, RED, ph(t, b[3] + 1.2, 0.4))

RECAP = [('Invisible grid', 'transparent wires under the glass', COLC), ('A field at each crossing', 'jumps the gap between the wires', FIELD),
         ('Your finger steals some', 'you conduct, a pen cap doesn’t', SKIN), ('Scan and find the bump', '100+ times a second', GREEN)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How a touchscreen feels you', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 360 + k * 115
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col, a, disp=True); text(c, s, 900, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[5] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        text(c, "It doesn't feel your touch.", W / 2, 500, 76, INK, ph(t, b[5] + 0.6, 0.4), 'center', disp=True)
        text(c, 'It feels you.', W / 2, 630, 110, FIELD, ph(t, b[5] + 2.0, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 7 · THE TOUCHSCREEN', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(taps=d_taps, circuit=d_circuit, stack=d_stack, clear=d_clear, grid=d_grid, crossing=d_crossing, pencap=d_pencap,
            scanrows=d_scanrows, heatmap=d_heatmap, twofingers=d_twofingers, palm=d_palm, resistive=d_resistive, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'taps':
            out += [(t0 + 0.5 + i * 1.6, 'click', 0.6) for i in range(int(b[1] / 1.6))]
            out += [(t0 + b[1] + 0.3 + i, 'buzz', 0.3) for i in range(3)]
        if k == 'circuit': out += [(t0 + b[1] + 0.8, 'thud', 0.6)]
        if k == 'crossing' and s['p']['finger']: out += [(t0 + b[1] + 1.5, 'pop', 0.5)]
        if k == 'scanrows': out += [(t0 + i / 6, 'tick', 0.15) for i in range(int(s['dur'] * 6))]
        if k == 'heatmap': out += [(t0 + b[2], 'ding', 0.5)]
        if k == 'palm': out += [(t0 + 1.5, 'buzz', 0.4)]
        if k == 'resistive': out += [(t0 + b[1] + 0.9, 'click', 0.8)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(4)] + [(t0 + b[5] + 0.2, 'thud', 0.5)]
        if k in ('series', 'endcard', 'nextup'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
