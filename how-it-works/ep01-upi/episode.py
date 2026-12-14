# Episode 1 pictures: shot list (SPEC), diagrams (DRAW) and sound cues (CUES). Drawn with kit/core.py helpers.
import json, math, os, random
from core import *

LAND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'train', 'src', 'land.json')))

SPEC = [
 (0, 0, 'scan', {}),
 (1, 1, 'map', {}),
 (2, 2, 'nocash', {}),
 (3, 3, 'slow', {}),
 (4, 6, 'ledger', {}),
 (7, 8, 'twobanks', {}),
 (9, 9, 'old', {}),
 (10, 10, 'tea', {}),
 (11, 14, 'qr', {}),
 (15, 16, 'qrscam', {}),
 (17, 20, 'address', {}),
 (21, 22, 'message', {}),
 (23, 27, 'pin', {}),
 (28, 30, 'rule', {}),
 (31, 31, 'comment', dict(q='Has someone tried this on you?', a='"Enter your PIN to receive money"', b='Tell me what they said')),
 (32, 35, 'hub', {}),
 (36, 37, 'lookup', {}),
 (38, 44, 'flow', {}),
 (45, 46, 'reverse', {}),
 (47, 49, 'twist', {}),
 (50, 52, 'tab', {}),
 (53, 54, 'settle', {}),
 (55, 61, 'recap', {}),
 (62, 62, 'series', {}),
 (63, 63, 'choices', dict(title='What should I explain next?', opts=('How a lift stops\nat your floor', 'How traffic lights\nturn green', 'How your phone\nfinds you offline'))),
 (64, 64, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]

CAPTION_SUBS = [('Fifty rupees', '₹50'), ('fifty rupees', '₹50'), ('by fifty', 'by 50'), ('the fifty back', 'the ₹50 back'),
                ('U P I, colon, pay', '"upi://pay"'), ('tea stall, at, bank', 'teastall@bank')]

YOU, SHOP, SWITCH = BLUE, GREEN, AMBER
MONO = (0.75, 0.78, 0.84)

# ---------- small pieces ----------
def phone(c, x, y, w=300, h=600, a=1.0, screen=None):
    """Phone centred at x,y. screen(c, x0, y0, w, h) draws inside the screen area."""
    rrect(c, x - w / 2, y - h / 2, w, h, 40); rgba(c, (0.02, 0.02, 0.03), a); c.fill()
    c.set_line_width(4); rgba(c, (0.35, 0.38, 0.44), a); rrect(c, x - w / 2, y - h / 2, w, h, 40); c.stroke()
    sx, sy, sw, sh = x - w / 2 + 16, y - h / 2 + 20, w - 32, h - 40
    rrect(c, sx, sy, sw, sh, 28); rgba(c, (0.95, 0.96, 0.98), a); c.fill()
    if screen:
        c.save(); rrect(c, sx, sy, sw, sh, 28); c.clip(); screen(c, sx, sy, sw, sh); c.restore()

def bank(c, x, y, label, col, sc=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, col, a); c.move_to(-130, -90); c.line_to(0, -160); c.line_to(130, -90); c.close_path(); c.fill()
    c.rectangle(-130, -86, 260, 16); c.fill()
    for k in range(5): c.rectangle(-110 + k * 50, -64, 22, 120)
    c.fill(); c.rectangle(-140, 60, 280, 20); c.fill()
    text(c, label, 0, 130, 34, INK, a, 'center')
    c.restore()

def switch_node(c, x, y, r=110, a=1.0, t=0):
    g = cairo.RadialGradient(x, y, 5, x, y, r * 2.2); g.add_color_stop_rgba(0, *SWITCH, 0.35 * a); g.add_color_stop_rgba(1, *SWITCH, 0)
    c.set_source(g); c.arc(x, y, r * 2.2, 0, 2 * math.pi); c.fill()
    rgba(c, (0.12, 0.1, 0.05), a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_line_width(8); rgba(c, SWITCH, a); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_line_width(6)
    for k in range(4):
        ang = t * 0.8 + k * math.pi / 2; c.arc(x, y, r * 0.62, ang, ang + 0.9); c.stroke()
    text(c, 'SWITCH', x, y + r * 0.1, r * 0.26, SWITCH, a, 'center', disp=True)

def qr_pattern(c, x, y, size, a=1.0, seed=3, col=(0.05, 0.05, 0.07)):
    n = 29; m = size / n; rnd = random.Random(seed)
    rgba(c, (1, 1, 1), a); c.rectangle(x - m * 2, y - m * 2, size + m * 4, size + m * 4); c.fill()
    rgba(c, col, a)
    def finder(i, j):
        c.rectangle(x + i * m, y + j * m, 7 * m, 7 * m); c.fill()
        rgba(c, (1, 1, 1), a); c.rectangle(x + (i + 1) * m, y + (j + 1) * m, 5 * m, 5 * m); c.fill()
        rgba(c, col, a); c.rectangle(x + (i + 2) * m, y + (j + 2) * m, 3 * m, 3 * m); c.fill()
    for i in range(n):
        for j in range(n):
            if (i < 8 and j < 8) or (i > n - 9 and j < 8) or (i < 8 and j > n - 9): continue
            if rnd.random() < 0.48: c.rectangle(x + i * m, y + j * m, m + 0.3, m + 0.3)
    c.fill()
    finder(0, 0); finder(n - 7, 0); finder(0, n - 7)

def packet(c, x, y, s, col, a=1.0, size=28):
    w = tw(c, s, size) + 40
    rrect(c, x - w / 2, y - 26, w, 52, 14); rgba(c, (0.03, 0.04, 0.07), 0.95 * a); c.fill()
    c.set_line_width(3); rgba(c, col, a); rrect(c, x - w / 2, y - 26, w, 52, 14); c.stroke()
    text(c, s, x, y + 10, size, INK, a, 'center')

def along(p0, p1, u): return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))

def lock(c, x, y, s=1.0, col=AMBER, a=1.0, open_=0.0):
    c.new_path(); c.save(); c.translate(x, y); c.scale(s, s)
    c.set_line_width(12); rgba(c, col, a); c.arc(0, -30 - 25 * open_, 32, math.pi, 2 * math.pi); c.line_to(32, -30 - 25 * open_ + 10); c.stroke()
    c.move_to(-32, -30 - 25 * open_); c.line_to(-32, -20); c.stroke()
    rrect(c, -50, -24, 100, 80, 12); c.fill()
    rgba(c, (0.05, 0.05, 0.07), a); c.arc(0, 10, 10, 0, 2 * math.pi); c.fill(); c.restore()

def cross(c, x, y, r, a=1.0, col=RED):
    c.set_line_width(10); rgba(c, col, a); c.move_to(x - r, y - r); c.line_to(x + r, y + r); c.move_to(x + r, y - r); c.line_to(x - r, y + r); c.stroke()

def tick_mark(c, x, y, r, a=1.0, col=GREEN):
    c.set_line_width(10); rgba(c, col, a); c.move_to(x - r, y); c.line_to(x - r * 0.3, y + r * 0.7); c.line_to(x + r, y - r * 0.7); c.stroke()

def stamp(c, s, x, y, t0, t, col=RED, size=110, rot=-0.12):
    a = ph(t, t0, 0.15); sc = lerp(1.8, 1, eout((t - t0) / 0.25))
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w = tw(c, s, size, disp=True) + 80
    rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); rgba(c, (0.04, 0.02, 0.02), 0.8 * a); c.fill()
    c.set_line_width(10); rgba(c, col, a); rrect(c, -w / 2, -size * 0.85, w, size * 1.3, 14); c.stroke()
    text(c, s, 0, size * 0.18, size, col, a, 'center', disp=True); c.restore()

# ---------- hook ----------
def d_scan(c, t, dur, p):
    bg(c, (0.05, 0.06, 0.09))
    # stall stand with QR
    rrect(c, 1050, 230, 520, 640, 24); rgba(c, (0.85, 0.55, 0.2)); c.fill()
    text(c, 'TEA STALL', 1310, 300, 52, (0.2, 0.08, 0.02), 1, 'center', disp=True)
    qr_pattern(c, 1145, 350, 330)
    text(c, 'scan & pay', 1310, 780, 34, (0.2, 0.08, 0.02), 1, 'center')
    def screen(c, x, y, w, h):
        rgba(c, (0.08, 0.09, 0.12)); c.rectangle(x, y, w, h); c.fill()
        u = ph(t, 0.3, 0.6)
        qr_pattern(c, x + 50, y + 140, 170, u, col=(0.1, 0.1, 0.12))
        c.set_line_width(5); rgba(c, GREEN, u)
        for (cx, cy, dx, dy) in ((x + 30, y + 120, 1, 1), (x + w - 30, y + 120, -1, 1), (x + 30, y + 340, 1, -1), (x + w - 30, y + 340, -1, -1)):
            c.move_to(cx, cy + dy * 40); c.line_to(cx, cy); c.line_to(cx + dx * 40, cy); c.stroke()
        ly = y + 130 + (math.sin(t * 3) * 0.5 + 0.5) * 200
        rgba(c, GREEN, 0.8 * u); c.rectangle(x + 40, ly, w - 80, 4); c.fill()
        k = min(4, int(max(0, t - 1.4) / 0.25))
        for i in range(4):
            rgba(c, INK if i < k else (0.3, 0.32, 0.36)); c.arc(x + w / 2 - 75 + i * 50, y + 440, 13, 0, 2 * math.pi); c.fill()
        text(c, 'PIN', x + w / 2, y + 500, 26, DIM, 1, 'center')
    phone(c, 560, 560, 330, 640, screen=screen)
    if t > 2.6: packet(c, 560, 180, 'Paid ₹50', GREEN, ph(t, 2.6, 0.3), 40)

def proj(lon, lat):
    return 600 + (lon - 82) * 30, 560 - (lat - 21) * 31

def d_map(c, t, dur, p):
    bg(c, (0.05, 0.06, 0.09))
    c.save(); c.rectangle(0, 0, 1120, H); c.clip()
    rgba(c, (0.18, 0.24, 0.3))
    for ring in LAND:
        x, y = proj(*ring[0]); c.move_to(x, y)
        for q in ring[1:]: c.line_to(*proj(*q))
        c.close_path()
    c.fill()
    g = cairo.LinearGradient(900, 0, 1120, 0); g.add_color_stop_rgba(0, 0.05, 0.06, 0.09, 0); g.add_color_stop_rgba(1, 0.05, 0.06, 0.09, 1)
    c.set_source(g); c.rectangle(900, 0, 220, H); c.fill(); c.restore()
    A = proj(77.6, 12.97); B = proj(91.7, 26.14)   # Bengaluru-ish -> Guwahati-ish
    for (x, y), lab, col in ((A, 'you', YOU), (B, 'tea stall', SHOP)):
        rgba(c, col); c.arc(x, y, 14, 0, 2 * math.pi); c.fill(); text(c, lab, x + 26, y + 10, 30, col, 1)
    u = eout((t - 0.6) / 1.6)
    mx, my = (A[0] + B[0]) / 2 - 120, (A[1] + B[1]) / 2 - 120
    c.set_line_width(5); rgba(c, AMBER); c.set_dash([14, 10]); c.move_to(*A)
    for i in range(1, int(60 * u) + 1):
        s = i / 60; x = (1 - s) ** 2 * A[0] + 2 * (1 - s) * s * mx + s * s * B[0]; y = (1 - s) ** 2 * A[1] + 2 * (1 - s) * s * my + s * s * B[1]; c.line_to(x, y)
    c.stroke(); c.set_dash([])
    if u > 0:
        s = u; x = (1 - s) ** 2 * A[0] + 2 * (1 - s) * s * mx + s * s * B[0]; y = (1 - s) ** 2 * A[1] + 2 * (1 - s) * s * my + s * s * B[1]
        packet(c, x, y - 40, '₹50', AMBER, 1, 32)
    text(c, '%.1f s' % min(2.0, max(0, (t - 0.6)) * 2.0 / 1.6), 1500, 520, 150, INK, 1, 'center', disp=True)
    text(c, 'about 2,000 km apart', 1500, 600, 34, DIM, ph(t, 1.2, 0.4), 'center', bold=False)

def d_nocash(c, t, dur, p):
    bg(c)
    for k, s in enumerate(('cash', 'truck', 'paper')):
        a = ph(t, 0.2 + k * 0.45, 0.3); x = 560 + k * 400
        pill(c, s, x, 380, 64, INK, PANEL, a, 'center'); cross(c, x, 380, 70, ph(t, 0.4 + k * 0.45, 0.2))
    text(c, 'Billions', W / 2, 700, 150, AMBER, ph(t, 1.6, 0.4), 'center', disp=True)
    text(c, 'of payments every month', W / 2, 780, 44, INK, ph(t, 1.9, 0.4), 'center', bold=False)

def d_slow(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08))
    x, y, r = W / 2, 470, 220
    rgba(c, PANEL); c.arc(x, y, r + 30, 0, 2 * math.pi); c.fill()
    c.set_line_width(16); rgba(c, INK, 0.12); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    v = 2.0 * eout(t / max(dur, 1)) ; rgba(c, AMBER); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + math.pi * v); c.stroke()
    text(c, '%.2f s' % v, x, y + 40, 120, INK, 1, 'center', disp=True)
    text(c, "let's slow it down", x, y + r + 120, 50, AMBER, ph(t, 0.8, 0.4), 'center', disp=True)

# ---------- problem ----------
def ledger_table(c, x, y, rows, a=1.0, title='YOUR BANK · LEDGER', col=YOU, hl=None):
    rrect(c, x, y, 640, 90 + 70 * len(rows), 22); rgba(c, (0.95, 0.93, 0.86), a); c.fill()
    rgba(c, col, a); rrect(c, x, y, 640, 70, 22); c.fill(); c.rectangle(x, y + 40, 640, 30); c.fill()
    text(c, title, x + 30, y + 48, 30, INK, a)
    for k, (name, val) in enumerate(rows):
        yy = y + 120 + k * 70
        if hl and hl[0] == k:
            rgba(c, hl[1], 0.25 * a * hl[2]); c.rectangle(x + 10, yy - 45, 620, 64); c.fill()
        text(c, name, x + 30, yy, 34, (0.15, 0.15, 0.18), a, bold=False)
        text(c, '₹ {:,}'.format(int(round(val))), x + 610, yy, 36, (0.1, 0.1, 0.12), a, 'right')
        rgba(c, (0.6, 0.6, 0.6), 0.4 * a); c.rectangle(x + 20, yy + 22, 600, 2); c.fill()

def d_ledger(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'Your money is a number', t, 'in your bank’s ledger')
    u = ph(t, b[2] + 1.0, 1.2)
    rows = [('Anita', 8420), ('You', 1250 - 50 * u), ('Ravi', 15200), ('Tea stall', 3400 + 50 * u)]
    ledger_table(c, 640, 330, rows, ph(t, 0.3, 0.4), hl=(1, RED, u) if u < 0.999 else (3, GREEN, 1))
    if t > b[2] + 1.0:
        text(c, '− 50', 1320, 520, 56, RED, ph(t, b[2] + 1.0, 0.3), disp=True)
        text(c, '+ 50', 1320, 660, 56, GREEN, ph(t, b[2] + 1.6, 0.3), disp=True)
    text(c, '(same bank: easy)', W / 2, 860, 34, DIM, ph(t, b[2] + 2.4, 0.4), 'center', bold=False)

def d_twobanks(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'But you use different banks', t)
    bank(c, 520, 520, 'Your bank', YOU, 1.3, ph(t, 0.2, 0.4)); bank(c, 1400, 520, 'Shop’s bank', SHOP, 1.3, ph(t, 0.6, 0.4))
    text(c, '?', W / 2, 560, 200, AMBER, ph(t, 1.2, 0.4) * (0.7 + 0.3 * math.sin(t * 4)), 'center', disp=True)
    if t > b[1]:
        for k, s in enumerate(('different company', 'different computers', 'never met your customers')):
            pill(c, s, W / 2, 760 + k * 0 if False else 740 + k * 62, 30, INK, PANEL, ph(t, b[1] + 0.5 + k * 1.0, 0.3), 'center')

def d_old(c, t, dur, p):
    bg(c); heading(c, 'Not long ago', t)
    rrect(c, 260, 300, 820, 520, 24); rgba(c, (0.95, 0.93, 0.86)); c.fill()
    for k, (lab, val) in enumerate((('Account number', '3 0 1 7 2 9 4 8 1 0 5 6'), ('Branch code', 'XXXX 0 0 1 2 3 4'), ('Name', 'Tea Stall'), ('Amount', '50'))):
        a = ph(t, 0.4 + k * 0.5, 0.3); y = 380 + k * 110
        text(c, lab, 300, y, 26, (0.4, 0.4, 0.45), a, bold=False)
        rgba(c, (1, 1, 1), a); c.rectangle(300, y + 14, 740, 52); c.fill(); text(c, val, 316, y + 52, 32, (0.1, 0.1, 0.12), a)
    x, y, r = 1450, 520, 170; a = ph(t, 1.0, 0.4)
    rgba(c, PANEL, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_line_width(10); rgba(c, INK, a)
    ang = t * 4; c.move_to(x, y); c.line_to(x + math.cos(ang) * 120, y + math.sin(ang) * 120); c.stroke()
    ang2 = t * 0.33; c.move_to(x, y); c.line_to(x + math.cos(ang2) * 80, y + math.sin(ang2) * 80); c.stroke()
    text(c, 'could take hours', x, y + r + 70, 44, AMBER, a, 'center', disp=True)

def d_tea(c, t, dur, p):
    bg(c, (0.05, 0.06, 0.09))
    cx, cy = W / 2 - 300, 540; a = ph(t, 0.1, 0.4)
    rgba(c, (0.95, 0.93, 0.86), a); c.move_to(cx - 130, cy - 120); c.line_to(cx + 130, cy - 120); c.line_to(cx + 100, cy + 120); c.line_to(cx - 100, cy + 120); c.close_path(); c.fill()
    rgba(c, (0.65, 0.42, 0.2), a); c.rectangle(cx - 120, cy - 110, 240, 30); c.fill()
    for k in range(3):
        c.set_line_width(6); rgba(c, INK, 0.5 * a); x = cx - 50 + k * 50; ph_ = t * 2 + k
        c.move_to(x, cy - 150); c.curve_to(x + 25 * math.sin(ph_), cy - 190, x - 25 * math.sin(ph_), cy - 230, x, cy - 270); c.stroke()
    text(c, '₹50', W / 2 + 200, 560, 200, AMBER, ph(t, 0.6, 0.4), 'left', disp=True)
    text(c, "let's follow one payment", W / 2 + 210, 650, 40, INK, ph(t, 1.0, 0.4), bold=False)

# ---------- QR ----------
QR_PARTS = [('upi://pay', DIM), ('?pa=', DIM), ('teastall@bank', AMBER), ('&pn=', DIM), ('Tea%20Stall', GREEN), ('&am=', DIM), ('50', BLUE)]

def d_qr(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Inside the QR code', t)
    qr_pattern(c, 160, 330, 420, ph(t, 0.2, 0.4))
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.4)
        arrow(c, 640, 540, 760, 540, DIM, 5, 18, a)
        rrect(c, 800, 440, 980, 200, 22); rgba(c, (0.03, 0.04, 0.07), a); c.fill()
        x = 830; font(c, 40); shown = 2 if t < b[2] else len(QR_PARTS)
        for k, (s, col) in enumerate(QR_PARTS[:shown]):
            aa = a if k < 2 else ph(t, b[2] + 0.8 + (k - 2) * 0.6, 0.3)
            if x + tw(c, s, 40) > 1760: x = 830; yoff = 70
            yoff = 0 if k < 4 else 80
            if k == 4: x = 830
            text(c, s, x, 525 + yoff, 40, col, aa); x += tw(c, s, 40)
        if t > b[2]:
            for k, (lab, col) in enumerate((('shop’s UPI address', AMBER), ('shop’s name', GREEN), ('amount (optional)', BLUE))):
                pill(c, lab, 830 + k * 330, 720, 26, INK, PANEL, ph(t, b[2] + 1.6 + k * 0.6, 0.3))
                rgba(c, col, ph(t, b[2] + 1.6 + k * 0.6, 0.3)); c.arc(830 + k * 330 - 10, 720, 9, 0, 2 * math.pi); c.fill()
    if t > b[3]:
        a = ph(t, b[3] + 0.2, 0.4)
        rgba(c, (0.03, 0.04, 0.06), 0.94 * a); c.paint()
        text(c, 'No money inside.', W / 2, 470, 90, INK, a, 'center', disp=True)
        text(c, 'just a visiting card your phone can read', W / 2, 560, 44, AMBER, ph(t, b[3] + 0.9, 0.4), 'center', bold=False)

def d_qrscam(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'Check the name before you pay', t)
    fake = ph(t, b[1] + 0.3, 0.6)
    def screen(c, x, y, w, h):
        rgba(c, (0.97, 0.97, 0.99)); c.rectangle(x, y, w, h); c.fill()
        text(c, 'Paying', x + w / 2, y + 120, 28, (0.4, 0.4, 0.45), 1, 'center', bold=False)
        nm = 'Tea Stall' if fake < 0.5 else 'R. K. Traders'
        text(c, nm, x + w / 2, y + 180, 40, (0.1, 0.1, 0.12) if fake < 0.5 else RED, 1, 'center')
        text(c, 'teastall@bank' if fake < 0.5 else 'rk.trd77@bank', x + w / 2, y + 225, 24, (0.4, 0.4, 0.45), 1, 'center', bold=False)
        text(c, '₹50', x + w / 2, y + 350, 80, (0.1, 0.1, 0.12), 1, 'center', disp=True)
    phone(c, 520, 560, 330, 640, screen=screen)
    rrect(c, 1080, 300, 460, 520, 24); rgba(c, (0.85, 0.55, 0.2)); c.fill()
    text(c, 'TEA STALL', 1310, 360, 44, (0.2, 0.08, 0.02), 1, 'center', disp=True)
    qr_pattern(c, 1160, 420, 300)
    if fake > 0:
        c.save(); c.translate(0, -300 * (1 - fake)); c.rotate(0.04 * (1 - fake))
        qr_pattern(c, 1170, 430, 280, fake, seed=9); c.restore()
        text(c, 'fake sticker', 1310, 880, 36, RED, fake, 'center')
    if t < b[1]:
        tick_mark(c, 760, 330, 34, ph(t, 1.0, 0.3))
        text(c, 'name matches', 810, 345, 34, GREEN, ph(t, 1.0, 0.3))
    else:
        cross(c, 760, 330, 30, ph(t, b[1] + 1.2, 0.3)); text(c, "doesn't match:", 810, 345, 34, RED, ph(t, b[1] + 1.2, 0.3))
        text(c, 'STOP', 810, 400, 50, RED, ph(t, b[1] + 1.4, 0.3), disp=True)

# ---------- address ----------
def d_address(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'An address, not an account number', t)
    a = ph(t, 0.3, 0.4)
    rrect(c, 160, 360, 700, 160, 26); rgba(c, PANEL, a); c.fill()
    text(c, 'UPI ADDRESS', 200, 410, 24, DIM, a); text(c, 'teastall@bank', 200, 480, 60, AMBER, a, disp=True)
    a2 = ph(t, b[2] + 0.2, 0.4)
    arrow(c, 880, 440, 1040, 440, DIM, 5, 18, a2)
    rrect(c, 1060, 360, 700, 160, 26); rgba(c, (0.03, 0.04, 0.07), a2); c.fill()
    text(c, 'ACCOUNT', 1100, 410, 24, DIM, a2)
    blur = 'XXXX XXXX 4821' if t < b[2] + 1.5 else '•••• •••• ••••'
    text(c, blur, 1100, 480, 54, INK, a2, disp=True)
    lock(c, 1700, 420, 0.6, AMBER, ph(t, b[2] + 1.5, 0.3))
    if t > b[3]:
        for k, (s, col) in enumerate((("you never see the shop's account", YOU), ("the shop never sees yours", SHOP), ('only the system knows what it points to', AMBER))):
            pill(c, s, W / 2, 640 + k * 75, 34, INK, PANEL, ph(t, b[3] + 0.3 + k * 1.4, 0.3), 'center')
            rgba(c, col, ph(t, b[3] + 0.3 + k * 1.4, 0.3)); c.arc(W / 2 - tw(c, s, 34) / 2 - 40, 640 + k * 75, 10, 0, 2 * math.pi); c.fill()

def d_message(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'Pressing PAY sends a message', t, 'not money: not yet')
    u = eout((t - 0.6) / 2.4); x = lerp(500, 1300, u)
    def screen(c, x0, y0, w, h):
        rgba(c, (0.97, 0.97, 0.99)); c.rectangle(x0, y0, w, h); c.fill()
        rrect(c, x0 + 40, y0 + h - 140, w - 80, 80, 40); rgba(c, YOU); c.fill(); text(c, 'PAY ₹50', x0 + w / 2, y0 + h - 88, 34, INK, 1, 'center')
    phone(c, 300, 600, 260, 520, screen=screen)
    a = ph(t, b[1], 0.4)
    c.save(); c.translate(x, 560)
    rrect(c, -330, -130, 660, 260, 20); rgba(c, (0.95, 0.93, 0.86)); c.fill()
    c.set_line_width(4); rgba(c, (0.6, 0.55, 0.45)); c.move_to(-330, -130); c.line_to(0, 0); c.line_to(330, -130); c.stroke()
    text(c, 'PAY ₹50', 0, 40, 46, (0.12, 0.12, 0.15), a, 'center', disp=True)
    text(c, 'from  you@bank', 0, 85, 30, (0.25, 0.3, 0.5), a, 'center')
    text(c, 'to  teastall@bank', 0, 120, 30, (0.2, 0.45, 0.25), a, 'center')
    c.restore()
    switch_node(c, 1700, 560, 90, ph(t, 2.4, 0.4), t)

# ---------- PIN ----------
def keypad(c, x, y, k_typed, a=1.0):
    for i in range(12):
        col, row = i % 3, i // 3; kx, ky = x + (col - 1) * 110, y + row * 95
        lab = '123456789 0 '[i]
        if lab.strip():
            rgba(c, (0.88, 0.9, 0.94), a); c.arc(kx, ky, 40, 0, 2 * math.pi); c.fill(); text(c, lab, kx, ky + 14, 38, (0.1, 0.1, 0.12), a, 'center')

def d_pin(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 5
    heading(c, 'Your PIN travels locked', t)
    k = min(4, int(max(0, t - b[1] - 0.6) / 0.35))
    def screen(c, x0, y0, w, h):
        rgba(c, (0.97, 0.97, 0.99)); c.rectangle(x0, y0, w, h); c.fill()
        text(c, 'ENTER UPI PIN', x0 + w / 2, y0 + 80, 24, (0.4, 0.4, 0.45), 1, 'center')
        for i in range(4):
            rgba(c, (0.1, 0.1, 0.12) if i < k else (0.8, 0.8, 0.84)); c.arc(x0 + w / 2 - 90 + i * 60, y0 + 150, 15, 0, 2 * math.pi); c.fill()
        keypad(c, x0 + w / 2, y0 + 250, k)
    phone(c, 420, 580, 360, 700, screen=screen)
    # app can't read it
    if t > b[2]:
        a = ph(t, b[2] + 0.2, 0.3)
        rrect(c, 700, 300, 380, 140, 24); rgba(c, PANEL, a); c.fill(); text(c, 'the app sees:', 730, 350, 28, DIM, a, bold=False)
        text(c, '• • • •  ?', 730, 410, 46, INK, a, disp=True)
    if t > b[3]:
        a = ph(t, b[3] + 0.2, 0.4); rnd = random.Random(int(t * 8))
        gib = ''.join(rnd.choice('0123456789abcdef') for _ in range(24))
        rrect(c, 700, 500, 600, 120, 20); rgba(c, (0.03, 0.04, 0.07), a); c.fill()
        text(c, gib, 730, 575, 38, AMBER, a)
        lock(c, 1380, 570, 0.8, AMBER, a)
        text(c, 'encrypted on your phone', 730, 680, 32, AMBER, a, bold=False)
    if t > b[4]:
        a = ph(t, b[4] + 0.3, 0.4)
        bank(c, 1620, 520, 'Your bank', YOU, 1.0, a)
        text(c, 'only your bank holds the key', 1620, 800, 32, YOU, a, 'center')
        for k2, s in enumerate(('app', 'shop', 'anyone in between')):
            aa = ph(t, b[4] + 1.6 + k2 * 0.5, 0.3)
            pill(c, s, 760 + k2 * 220, 880, 28, INK, PANEL, aa, 'left'); cross(c, 790 + k2 * 220 + tw(c, s, 28) / 2, 880, 22, aa)

def d_rule(c, t, dur, p):
    bg(c, (0.06, 0.05, 0.08)); b = p['beats'] + [dur] * 3
    a = ph(t, 0.2, 0.4)
    text(c, 'THE RULE', W / 2, 220, 40, AMBER, a, 'center')
    text(c, 'PIN  =  you SEND money', W / 2, 400, 90, INK, ph(t, b[1], 0.4), 'center', disp=True)
    text(c, 'never to RECEIVE it', W / 2, 510, 90, RED, ph(t, b[1] + 1.2, 0.4), 'center', disp=True)
    if t > b[2]:
        aa = ph(t, b[2] + 0.2, 0.4)
        rrect(c, 520, 620, 880, 150, 30); rgba(c, (0.9, 0.92, 0.95), aa); c.fill()
        c.move_to(560, 770); c.line_to(540, 820); c.line_to(620, 770); c.close_path(); c.fill()
        text(c, '"Enter your PIN to get your refund 🙂"'.replace(' 🙂', ''), 560, 712, 40, (0.1, 0.1, 0.12), aa)
        stamp(c, 'SCAM', 1540, 610, b[2] + 1.6, t)

# ---------- switch ----------
BANKS = [(math.cos(k * 2 * math.pi / 10 + 0.3), math.sin(k * 2 * math.pi / 10 + 0.3)) for k in range(10)]

def d_hub(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 5
    heading(c, 'One switch in the middle', t, 'run by the National Payments Corporation of India (NPCI)')
    cx, cy = W / 2 + 150, 600
    pts = [(cx + 560 * x, cy + 300 * y) for x, y in BANKS]
    mesh = ph(t, b[1] + 0.3, 0.6) * (1 - ph(t, b[2] + 0.3, 0.6))
    if mesh > 0:
        c.set_line_width(2); rgba(c, RED, 0.6 * mesh)
        for i in range(10):
            for j in range(i + 1, 10): c.move_to(*pts[i]); c.line_to(*pts[j])
        c.stroke()
        text(c, '45 links for just 10 banks', 160, 980 - 90, 34, RED, mesh)
    hub = ph(t, b[2] + 0.4, 0.6) if len(p['beats']) > 2 else ph(t, 0.4, 0.6)
    if t < b[1]: hub = ph(t, 0.4, 0.6)
    c.set_line_width(5); rgba(c, SWITCH, 0.8 * hub)
    for q in pts: c.move_to(cx, cy); c.line_to(*q)
    c.stroke()
    for k, q in enumerate(pts):
        ff = (t * 0.6 + k * 0.13) % 1
        if hub > 0.5: rgba(c, INK, hub * 0.9); c.arc(lerp(q[0], cx, ff), lerp(q[1], cy, ff), 6, 0, 2 * math.pi); c.fill()
    for k, (x, y) in enumerate(pts):
        a = ph(t, 0.2 + k * 0.08, 0.3)
        rgba(c, (0.16, 0.2, 0.28), a); c.arc(x, y, 46, 0, 2 * math.pi); c.fill()
        c.set_line_width(4); rgba(c, YOU if k == 0 else SHOP if k == 5 else DIM, a); c.arc(x, y, 46, 0, 2 * math.pi); c.stroke()
        text(c, 'bank', x, y + 9, 22, INK, a, 'center')
    if hub > 0: switch_node(c, cx, cy, 100, hub, t)
    if len(p['beats']) > 3 and t > b[3]:
        pill(c, 'every bank talks to the middle', 160, 890, 34, INK, PANEL, ph(t, b[3] + 0.3, 0.3))

def d_lookup(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'Who owns this address?', t)
    switch_node(c, 460, 560, 120, 1, t)
    rrect(c, 760, 330, 1000, 420, 26); rgba(c, PANEL); c.fill()
    text(c, 'teastall@bank', 800, 410, 52, AMBER, ph(t, 0.4, 0.3), disp=True)
    arrow(c, 800, 460, 800, 520, DIM, 4, 14, ph(t, 1.2, 0.3))
    text(c, '→ Shop’s bank', 840, 520, 44, SHOP, ph(t, 1.6, 0.3))
    tick_mark(c, 1640, 505, 30, ph(t, 2.2, 0.3)); text(c, 'real, active', 1400, 600, 32, GREEN, ph(t, 2.2, 0.3))
    if t > b[1]:
        a = ph(t, b[1] + 0.2, 0.4)
        pill(c, 'payer: Your bank', 800, 690, 32, INK, (0.1, 0.18, 0.34), a)
        pill(c, 'payee: Shop’s bank', 1260, 690, 32, INK, (0.08, 0.28, 0.16), ph(t, b[1] + 0.6, 0.4))

# ---------- the full flow ----------
NODES = {'you': (180, 560), 'ybank': (560, 560), 'switch': (W / 2, 560), 'sbank': (1360, 560), 'shop': (1740, 560)}

def flow_scene(c, t, msgs, bal_you, bal_shop, ding=0.0):
    c.set_line_width(4); rgba(c, DIM, 0.35)
    xs = [NODES[k] for k in ('you', 'ybank', 'switch', 'sbank', 'shop')]
    for i in range(4): c.move_to(xs[i][0], 560); c.line_to(xs[i + 1][0], 560)
    c.stroke()
    for key, col in (('you', YOU), ('shop', SHOP)):
        x, y = NODES[key]
        def screen(cc, x0, y0, w, h, key=key):
            rgba(cc, (0.97, 0.97, 0.99)); cc.rectangle(x0, y0, w, h); cc.fill()
            if ding > 0:
                rrect(cc, x0 + 8, y0 + 30, w - 16, 70, 14); rgba(cc, GREEN, ding); cc.fill()
                text(cc, '✓ paid' if key == 'you' else '+ ₹50', x0 + w / 2, y0 + 75, 22, INK, ding, 'center')
        phone(c, x, y, 140, 270, screen=screen)
        text(c, 'You' if key == 'you' else 'Tea stall', x, y + 190, 32, col, 1, 'center')
    bank(c, NODES['ybank'][0], 560, 'Your bank', YOU, 0.8); bank(c, NODES['sbank'][0], 560, 'Shop’s bank', SHOP, 0.8)
    switch_node(c, W / 2, 560, 90, 1, t)
    for (x, y, l, v) in ((NODES['ybank'][0], 800, 'your balance', bal_you), (NODES['sbank'][0], 800, 'shop balance', bal_shop)):
        rrect(c, x - 170, y - 50, 340, 110, 18); rgba(c, (0.95, 0.93, 0.86)); c.fill()
        text(c, l, x, y - 12, 22, (0.4, 0.4, 0.45), 1, 'center', bold=False)
        text(c, '₹ {:,}'.format(int(round(v))), x, y + 40, 44, (0.1, 0.1, 0.12), 1, 'center', disp=True)
    for (a, b_, u, s, col) in msgs:
        if 0 < u < 1:
            x, y = along(NODES[a], NODES[b_], eout(u)); packet(c, x, 330, s, col, 1, 26)
            rgba(c, col); c.arc(x, 560, 10, 0, 2 * math.pi); c.fill()

def d_flow(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'Follow the ₹50', t)
    m = lambda a, b_, t0, s, col, d=1.0: (a, b_, (t - t0) / d, s, col)
    msgs = [m('switch', 'ybank', b[1] + 0.2, 'debit ₹50?', SWITCH), m('ybank', 'switch', b[3] + 0.1, 'done ✓', YOU),
            m('switch', 'sbank', b[3] + 1.4, 'credit ₹50', SWITCH), m('sbank', 'switch', b[4] + 0.5, 'done ✓', SHOP),
            m('switch', 'you', b[5] + 0.2, 'success', GREEN, 1.4), m('switch', 'shop', b[5] + 0.2, 'success', GREEN, 1.4)]
    yb = 1250 - 50 * ph(t, b[2] + 1.6, 0.6); sb = 3400 + 50 * ph(t, b[4] + 0.1, 0.6)
    flow_scene(c, t, msgs, yb, sb, ding=ph(t, b[5] + 1.6, 0.3))
    if t > b[2] and t < b[3] + 0.5:
        for k, s in enumerate(('PIN ✓', 'balance ✓')): pill(c, s, 470 + k * 190, 420 + 0 * k, 26, INK, (0.1, 0.18, 0.34), ph(t, b[2] + 0.2 + k * 0.6, 0.3))
    if t > b[6]:
        a = ph(t, b[6] + 0.2, 0.4)
        text(c, 'usually a couple of seconds', W - 120, 190, 44, AMBER, a, 'right', disp=True)

def d_reverse(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'If something breaks halfway', t)
    fail = t > 1.4
    m = [('switch', 'sbank', (t - 0.3) / 1.0, 'credit ₹50', SWITCH)]
    yb = 1200 + 50 * ph(t, b[1] + 1.4, 0.6)
    flow_scene(c, t, m, yb, 3400)
    if fail:
        cross(c, NODES['sbank'][0], 330, 40, ph(t, 1.4, 0.2)); text(c, 'no answer', NODES['sbank'][0], 420, 30, RED, ph(t, 1.4, 0.2), 'center')
    if t > b[1]:
        u = (t - b[1] - 0.2) / 1.2
        if 0 < u < 1: x, y = along(NODES['switch'], NODES['ybank'], eout(u)); packet(c, x, 330, 'reverse ₹50', RED, 1, 26)
        pill(c, 'PENDING → reversed', W / 2, 900, 36, INK, (0.4, 0.28, 0.04), ph(t, b[1] + 2.4, 0.3), 'center')

# ---------- settlement ----------
def d_twist(c, t, dur, p):
    bg(c, (0.05, 0.05, 0.08)); b = p['beats'] + [dur] * 3
    text(c, 'Did ₹50 actually move', W / 2, 420, 80, INK, ph(t, b[1] - 0.2 if len(p['beats']) > 1 else 0.3, 0.4), 'center', disp=True)
    text(c, 'between the banks?', W / 2, 520, 80, INK, ph(t, (b[1] if len(p['beats']) > 1 else 0.3) + 0.2, 0.4), 'center', disp=True)
    if len(p['beats']) > 2: stamp(c, 'NOT YET', W / 2, 760, b[2] + 0.1, t, AMBER, 120, -0.06)
    if t < (b[1] if len(p['beats']) > 1 else 0):
        text(c, 'the part almost nobody knows', W / 2, 560, 60, AMBER, ph(t, 0.3, 0.4), 'center', disp=True)

def d_tab(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Banks keep a running tab', t)
    A, B = (380, 600), (1540, 600)
    bank(c, A[0], A[1] - 40, 'Your bank', YOU, 1.0); bank(c, B[0], B[1] - 40, 'Shop’s bank', SHOP, 1.0)
    rnd = random.Random(5)
    for k in range(40):
        t0 = rnd.random() * dur; d = 1.3; u = (t - t0) / d
        if 0 < u < 1:
            fwd = k % 2 == 0; y = 430 + rnd.random() * 220
            x = lerp(A[0] + 170, B[0] - 170, u if fwd else 1 - u)
            pill(c, '₹%d' % rnd.choice((20, 50, 120, 300, 80)), x, y, 22, INK, (0.1, 0.18, 0.34) if fwd else (0.08, 0.28, 0.16), 1, 'center')
    if t > b[2]:
        a = ph(t, b[2] + 0.2, 0.4); grow = clamp((t - b[2]) / max(1, dur - b[2]))
        for k, (s, v, col) in enumerate((('your bank owes them', 420000, YOU), ('they owe your bank', 390000, SHOP))):
            rrect(c, 520 + k * 460, 780, 420, 120, 20); rgba(c, PANEL, a); c.fill()
            text(c, s, 730 + k * 460, 825, 26, col, a, 'center')
            text(c, '₹ {:,}'.format(int(v * (0.6 + 0.4 * grow))), 730 + k * 460, 880, 44, INK, a, 'center', disp=True)

def d_settle(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'Settlement: only the difference moves', t, 'several times a day')
    A, B, R = (380, 620), (1540, 620), (W / 2, 380)
    bank(c, A[0], A[1], 'Your bank', YOU, 0.9); bank(c, B[0], B[1], 'Shop’s bank', SHOP, 0.9)
    rrect(c, R[0] - 260, R[1] - 90, 520, 170, 24); rgba(c, PANEL); c.fill()
    c.set_line_width(4); rgba(c, AMBER); rrect(c, R[0] - 260, R[1] - 90, 520, 170, 24); c.stroke()
    text(c, 'Reserve Bank of India', R[0], R[1] - 20, 36, INK, 1, 'center', disp=True); text(c, 'the banks’ own accounts', R[0], R[1] + 30, 26, DIM, 1, 'center', bold=False)
    text(c, '₹4,20,000 − ₹3,90,000', W / 2, 760, 48, INK, ph(t, 0.6, 0.4), 'center', disp=True)
    text(c, '= ₹30,000', W / 2, 840, 70, AMBER, ph(t, 1.6, 0.4), 'center', disp=True)
    u = eout((t - 2.4) / 1.6)
    if u > 0:
        x, y = along((A[0] + 120, A[1] - 120), (R[0] - 260, R[1]), min(1, u * 2))
        if u > 0.5: x, y = along((R[0] + 260, R[1]), (B[0] - 120, B[1] - 120), (u - 0.5) * 2)
        packet(c, x, y, '₹30,000', AMBER, 1, 28)
    if len(p['beats']) > 1 and t > b[1]:
        pill(c, 'thousands of payments → one transfer', W / 2, 920, 34, INK, PANEL, ph(t, b[1] + 0.3, 0.3), 'center')

# ---------- payoff + CTA ----------
RECAP = [('QR code', 'tells your phone who to pay', AMBER), ('Address', 'hides the account numbers', BLUE), ('PIN', 'locked, only your bank opens it', RED),
         ('Switch', 'finds the bank, ledgers change', GREEN), ('Settlement', 'real money catches up later', AMBER)]

def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'The two seconds, in one screen', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 330 + k * 105
        rrect(c, 260, y - 45, 1400, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(310, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 350, y + 12, 40, col, a, disp=True); text(c, s, 700, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[6] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        text(c, '2 seconds for the messages.', W / 2, 470, 76, INK, a, 'center', disp=True)
        text(c, 'Hours for the money.', W / 2, 580, 76, AMBER, ph(t, b[6] + 1.4, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 1 · UPI', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(scan=d_scan, map=d_map, nocash=d_nocash, slow=d_slow, ledger=d_ledger, twobanks=d_twobanks, old=d_old, tea=d_tea,
            qr=d_qr, qrscam=d_qrscam, address=d_address, message=d_message, pin=d_pin, rule=d_rule, hub=d_hub, lookup=d_lookup,
            flow=d_flow, reverse=d_reverse, twist=d_twist, tab=d_tab, settle=d_settle, recap=d_recap, series=d_series)

def CUES(shots):
    """Sound effects for kit/score.py: list of (time, effect, gain)."""
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'scan': out += [(t0 + 1.4 + i * 0.25, 'type', 0.6) for i in range(4)] + [(t0 + 2.6, 'ding', 0.8)]
        if k == 'map': out += [(t0 + 0.6, 'whoosh', 0.8), (t0 + 2.2, 'pop', 0.6)]
        if k == 'nocash': out += [(t0 + 0.4 + i * 0.45, 'thud', 0.4) for i in range(3)]
        if k == 'slow': out += [(t0, 'slow', 0.6)]
        if k == 'ledger': out += [(t0 + b[2] + 1.0, 'pop', 0.6), (t0 + b[2] + 1.6, 'pop', 0.6)]
        if k == 'qr': out += [(t0 + b[1] + 0.2, 'whoosh', 0.5), (t0 + b[3] + 0.2, 'thud', 0.5)]
        if k == 'qrscam': out += [(t0 + 1.0, 'pop', 0.5), (t0 + b[1] + 0.3, 'whoosh', 0.6), (t0 + b[1] + 1.2, 'buzz', 0.6)]
        if k == 'address': out += [(t0 + b[2] + 1.5, 'click', 0.8)]
        if k == 'message': out += [(t0 + 0.6, 'whoosh', 0.6)]
        if k == 'pin': out += [(t0 + b[1] + 0.6 + i * 0.35, 'type', 0.6) for i in range(4)] + [(t0 + b[3] + 0.2, 'click', 0.8)]
        if k == 'rule': out += [(t0 + b[2] + 1.6, 'thud', 1.0)]
        if k == 'hub': out += [(t0 + b[2] + 0.4, 'whoosh', 0.6)]
        if k == 'lookup': out += [(t0 + 2.2, 'pop', 0.6)]
        if k == 'flow':
            for tt in (b[1] + 0.2, b[3] + 0.1, b[3] + 1.4, b[4] + 0.5, b[5] + 0.2): out.append((t0 + tt, 'whoosh', 0.35))
            out += [(t0 + b[5] + 1.6, 'ding', 0.9)]
        if k == 'reverse': out += [(t0 + 1.4, 'buzz', 0.6), (t0 + b[1] + 0.2, 'whoosh', 0.4)]
        if k == 'twist' and len(s['p']['beats']) > 2: out += [(t0 + b[2] + 0.1, 'thud', 1.0)]
        if k == 'settle': out += [(t0 + 2.4, 'whoosh', 0.6), (t0 + 4.0, 'chime', 0.6)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(5)] + [(t0 + b[6] + 0.2, 'thud', 0.6)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
        if k in ('series', 'endcard'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
