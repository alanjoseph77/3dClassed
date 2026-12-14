# Episode 9 pictures: what is inside a phone battery (lithium-ion), how it charges, why it wears out.
import math, random
from core import *

SPEC = [
 (0, 1, 'phones', {}),
 (2, 3, 'same', {}),
 (4, 5, 'roll', {}),
 (6, 9, 'layers', {}),
 (10, 12, 'cell', dict(mode='charge')),
 (13, 13, 'shelf', {}),
 (14, 14, 'hill', {}),
 (15, 19, 'cell', dict(mode='use')),
 (20, 20, 'comment', dict(q='When do you plug your phone in?', a='Around 20%', b='When it dies')),
 (21, 24, 'curve', {}),
 (25, 26, 'crust', {}),
 (27, 27, 'fade', {}),
 (28, 30, 'habits', {}),
 (31, 33, 'puncture', {}),
 (34, 39, 'recap', {}),
 (40, 40, 'series', {}),
 (41, 41, 'choices', dict(title='What should I explain next?', opts=('How the internet\ncrosses the ocean', 'How a QR code\nstores data', 'How a plane\nstays in the air'))),
 (42, 42, 'endcard', dict(line1='How It Works', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('eighty percent', '80%'), ('a hundred percent', '100%'), ('zero to fifty', '0 to 50%'), ('eighty to a hundred', '80 to 100%')]

GRAPH = (0.28, 0.29, 0.33); OXIDE = (0.25, 0.42, 0.7); SEP = (0.9, 0.9, 0.86); ELYTE = (0.55, 0.7, 0.45); LI = (0.98, 0.78, 0.25); ELEC = (0.5, 0.95, 1.0)
CRUST = (0.6, 0.45, 0.3)

def phone_bat(c, x, y, pct, a=1.0, sc=1.0, label=None):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rgba(c, (0.08, 0.08, 0.1), a); rrect(c, -150, -300, 300, 600, 40); c.fill()
    rgba(c, (0.14, 0.16, 0.2), a); rrect(c, -135, -282, 270, 564, 28); c.fill()
    col = GREEN if pct > 50 else AMBER if pct > 20 else RED
    rgba(c, INK, a); c.set_line_width(5); rrect(c, -70, -110, 140, 220, 16); c.stroke(); c.rectangle(-25, -126, 50, 16); c.fill()
    h = 200 * pct / 100; rgba(c, col, a); rrect(c, -60, 100 - h, 120, h, 10); c.fill()
    text(c, '%d%%' % pct, 0, 190, 54, col, a, 'center', disp=True)
    c.restore()
    if label: text(c, label, x, y + 360 * sc, 36, DIM, a, 'center', bold=False)

def d_phones(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    p1 = int(lerp(100, 45, ease(t / max(2, b[1]))))
    phone_bat(c, 620, 520, p1, ph(t, 0.3, 0.4), 1.0, 'new · 6 pm')
    if t > b[1]:
        p2 = int(lerp(100, 12, ease((t - b[1]) / 2)))
        phone_bat(c, 1300, 520, p2, ph(t, b[1], 0.4), 1.0, 'two years later · 5 pm')

def d_same(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); b = p['beats'] + [dur] * 4
    if t < b[1]:
        for k, s in enumerate(('nothing leaked', 'nothing broken', 'same size, same weight')):
            text(c, s, W / 2, 420 + k * 110, 70, INK, ph(t, 0.3 + k * 1.0, 0.4), 'center', disp=True)
    else:
        text(c, 'So what is it', W / 2, 480, 96, INK, ph(t, b[1], 0.4), 'center', disp=True)
        text(c, 'actually storing?', W / 2, 610, 110, LI, ph(t, b[1] + 0.6, 0.4), 'center', disp=True)

def d_roll(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A rolled-up sandwich', t, 'lithium-ion: long thin layers, folded tight')
    u = ph(t, 1.0, 2.5)
    # pouch
    rgba(c, (0.75, 0.76, 0.8), 1 - u * 0.7); rrect(c, 260, 360, 420, 560, 30); c.fill()
    # unrolling strip
    L = lerp(0, 1000, u)
    for k, (col, dy) in enumerate(((GRAPH, -36), (SEP, 0), (OXIDE, 36))):
        rgba(c, col); c.rectangle(560, 620 + dy - 14, L, 28 if k != 1 else 10); c.fill()
    if u > 0.9:
        a = ph(t, 3.6, 0.4)
        text(c, 'graphite', 1780, 560, 32, INK, a, 'right'); text(c, 'separator', 1780, 625, 32, SEP, a, 'right'); text(c, 'metal oxide', 1780, 705, 32, OXIDE, a, 'right')

LAYX = dict(gr=(260, 760), sep=(900, 960), ox=(1100, 1600))
def cell_base(c, a=1.0, hi=None, crust=0.0):
    # electrolyte bath
    rgba(c, ELYTE, 0.18 * a); rrect(c, 230, 330, 1400, 520, 30); c.fill()
    for key, col in (('gr', GRAPH), ('ox', OXIDE)):
        x0, x1 = LAYX[key]; on = hi in (None, key)
        rgba(c, col, a * (1 if on else 0.35)); c.rectangle(x0, 360, x1 - x0, 460); c.fill()
        if key == 'gr':
            rgba(c, (0.45, 0.46, 0.5), a * (1 if on else 0.35)); c.set_line_width(3)
            for k in range(1, 12): c.move_to(x0, 360 + k * 38); c.line_to(x1, 360 + k * 38)
            c.stroke()
        else:
            rgba(c, (0.4, 0.58, 0.85), a * (1 if on else 0.35))
            for i in range(10):
                for j in range(9): c.arc(x0 + 25 + i * 50, 385 + j * 50, 10, 0, 2 * math.pi); c.fill()
    if crust > 0:
        rgba(c, CRUST, a); c.rectangle(LAYX['gr'][1], 360, 30 * crust, 460); c.fill()
    on = hi in (None, 'sep')
    rgba(c, SEP, a * (1 if on else 0.35)); c.rectangle(LAYX['sep'][0], 340, 60, 500); c.fill()
    rgba(c, BG, a * (1 if on else 0.35))
    for j in range(24): c.arc(930, 360 + j * 20, 5, 0, 2 * math.pi); c.fill()

def d_layers(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    k = sum(1 for x in b[:4] if t >= x) - 1
    hi = ['gr', 'ox', 'sep', None][max(0, min(3, k))]
    heading(c, ['Graphite: pencil lead', 'Metal oxide, full of lithium', 'The separator', 'The electrolyte'][max(0, min(3, k))], t if k == 0 else t - b[k])
    cell_base(c, 1, hi)
    if hi == 'ox' or hi is None:
        r = random.Random(2)
        for j in range(40):
            x = r.uniform(1110, 1590); y = r.uniform(370, 810)
            if hi is None:
                x = lerp(x, r.uniform(780, 1080), 0.5 + 0.5 * math.sin(t * 0.7 + j))
            rgba(c, LI); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    labels = {'gr': ('graphite', 510), 'ox': ('metal oxide + lithium', 1350), 'sep': ('separator', 930)}
    for key, (s, x) in labels.items():
        text(c, s, x, 900, 36, INK, 1 if hi in (None, key) else 0.3, 'center')
    if hi is None:
        text(c, 'lithium ions swim · electrons can’t', W / 2, 300, 40, ELYTE, ph(t, b[3] + 0.5, 0.4), 'center', disp=True)

def d_cell(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8; mode = p['mode']
    charge = mode == 'charge'
    heading(c, 'Charging: lithium pushed into graphite' if charge else 'Using it: lithium rolls back', t)
    cell_base(c, 1)
    # outer wire loop above
    rgba(c, (0.7, 0.72, 0.78)); c.set_line_width(10)
    c.move_to(510, 360); c.line_to(510, 270); c.line_to(1350, 270); c.line_to(1350, 360); c.stroke()
    rrect(c, 830, 230, 200, 80, 16); rgba(c, AMBER if charge else (0.15, 0.3, 0.5)); c.fill()
    text(c, 'charger' if charge else 'your phone', 930, 283, 32, BG if charge else INK, 1, 'center', disp=True)
    # progress of lithium share in graphite
    if charge: f = clamp((t - 0.3) / max(3, (b[3] if len(p['beats']) > 3 else dur) - 1)); f = 0.1 + 0.85 * ease(f)
    else:
        end = b[3] if len(p['beats']) > 3 else dur
        f = 0.95 - 0.85 * ease(clamp((t - b[1]) / max(3, end - b[1])))
        if len(p['beats']) > 4 and t > b[4]: f = 0.1 + 0.85 * ease((t - b[4] - 1.5) / 3)
    r = random.Random(7)
    N = 48
    for j in range(N):
        gx, gy = r.uniform(280, 740), 360 + 38 * (1 + int(r.random() * 11)) - 19
        ox, oy = r.uniform(1120, 1580), r.uniform(380, 800)
        th = j / N
        # each ion moves when the share crosses its threshold
        u = clamp((f - th * 0.9) * 8)
        uu = ease(u)
        x = lerp(ox, gx, uu); y = lerp(oy, gy, uu) + 40 * math.sin(uu * math.pi) * (1 if j % 2 else -1)
        rgba(c, LI); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    # electrons on the wire
    dirn = 1 if charge else -1
    path = [(1350, 360), (1350, 270), (510, 270), (510, 360)] if charge else [(510, 360), (510, 270), (1350, 270), (1350, 360)]
    segs = [math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(3)]; Ltot = sum(segs)
    moving = (0.12 < f < 0.93) or (not charge and len(p['beats']) > 4 and t > b[4] + 1.5)
    if moving:
        for k in range(12):
            s = (t * 260 + k * Ltot / 12) % Ltot; i = 0
            while s > segs[i]: s -= segs[i]; i += 1
            u = s / segs[i]; x = lerp(path[i][0], path[i + 1][0], u); y = lerp(path[i][1], path[i + 1][1], u)
            if 830 < x < 1030 and 230 < y < 310: continue
            rgba(c, ELEC); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()
    text(c, 'electrons: round the outside', 1840, 225, 30, ELEC, ph(t, 0.8, 0.4), 'right')
    text(c, 'lithium ions: straight through', 1700, 900, 30, LI, ph(t, 1.4, 0.4), 'right')
    pct = int(round((f - 0.1) / 0.85 * 100))
    text(c, '%d%%' % clamp(pct, 0, 100), 260, 920, 56, GREEN if pct > 50 else AMBER if pct > 20 else RED, 1, disp=True)
    if not charge and t > b[2] and t < (b[4] if len(p['beats']) > 4 else dur):
        pill(c, 'that flow is the current that runs your phone', W / 2, 980 - 60, 32, INK, PANEL, ph(t, b[2] + 0.3, 0.4), 'center')

def d_shelf(c, t, dur, p):
    bg(c)
    heading(c, 'Like books onto a shelf', t, 'lithium slides between the graphite sheets')
    for k in range(6):
        y = 380 + k * 90
        rgba(c, GRAPH); c.rectangle(360, y, 1200, 22); c.fill()
        for j in range(8):
            u = clamp((t - 0.5 - (k * 8 + j) * 0.06) / 0.6)
            x = lerp(1800, 460 + j * 140, ease(u)); yy = y + 45
            if u > 0: rgba(c, LI); c.arc(x, yy, 16, 0, 2 * math.pi); c.fill()

def d_hill(c, t, dur, p):
    bg(c)
    heading(c, 'Stored like a ball rolled uphill', t, "the lithium doesn't really want to be there")
    def hy(x): s = clamp((x - 260) / 1400); return 860 - 380 * (3 * s * s - 2 * s * s * s)
    rgba(c, PANEL); c.move_to(260, 940); c.line_to(260, 860)
    for k in range(101): x = 260 + 14 * k; c.line_to(x, hy(x))
    c.line_to(1660, 940); c.close_path(); c.fill()
    u = ease(clamp((t - 0.5) / 3)); x = lerp(360, 1560, u)
    rgba(c, LI); c.arc(x, hy(x) - 40, 38, 0, 2 * math.pi); c.fill()
    text(c, 'metal oxide side', 300, 820, 32, OXIDE, 1); text(c, 'graphite side', 1500, 370, 32, INK, 1, 'right')
    text(c, 'charging', 900, 980 - 60, 40, AMBER, ph(t, 1.0, 0.4), 'center', disp=True)

def d_curve(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    heading(c, 'Fast at first, slow at the top', t, 'typical fast-charge curve')
    gx, gy, gw, gh = 260, 330, 1100, 520
    rgba(c, DIM, 0.5); c.set_line_width(2); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    for v in (50, 80, 100):
        y = gy + gh - gh * v / 100; rgba(c, INK, 0.15); c.move_to(gx, y); c.line_to(gx + gw, y); c.stroke()
        text(c, '%d%%' % v, gx - 16, y + 10, 28, DIM, 1, 'right', bold=False)
    text(c, 'minutes →', gx + gw, gy + gh + 50, 28, DIM, 1, 'right', bold=False)
    def pct(m): return 100 * (1 - math.exp(-m / 38)) if m < 70 else 100 * (1 - math.exp(-70 / 38)) + (100 - 100 * (1 - math.exp(-70 / 38))) * (1 - math.exp(-(m - 70) / 25))
    u = ease((t - 0.4) / 2.5)
    rgba(c, GREEN); c.set_line_width(7)
    for k in range(121):
        m = k;
        if m / 120 > u: break
        (c.move_to if k == 0 else c.line_to)(gx + gw * m / 120, gy + gh - gh * min(100, pct(m)) / 100)
    c.stroke()
    if t > b[2]:
        a = ph(t, b[2], 0.4)
        rrect(c, 1420, 360, 400, 300, 24); rgba(c, PANEL, a); c.fill()
        rgba(c, GRAPH, a); c.rectangle(1460, 420, 320, 20); c.rectangle(1460, 520, 320, 20); c.fill()
        r = random.Random(3)
        for j in range(14): rgba(c, LI, a); c.arc(1470 + r.random() * 300, 460 + r.random() * 40, 9, 0, 2 * math.pi); c.fill()
        rgba(c, (0.75, 0.75, 0.78), a)
        for j in range(8): c.arc(1480 + j * 40, 410, 10, 0, 2 * math.pi); c.fill()
        text(c, 'too hard: lithium piles up', 1620, 600, 28, RED, a, 'center'); text(c, 'on the surface = damage', 1620, 640, 28, RED, a, 'center')
    if t > b[3]:
        a = ph(t, b[3], 0.4)
        pill(c, '0 → 50%: about half an hour', gx + 420, gy + 300, 32, BG, GREEN, a)
        pill(c, '80 → 100%: slowed on purpose', gx + 420, gy + 390, 32, BG, AMBER, ph(t, b[3] + 2.0, 0.4))

def d_crust(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'A crust that traps lithium', t, 'a little gets stuck every trip')
    cr = clamp(t / max(4, dur - 1))
    cell_base(c, 1, None, cr * 2.5)
    r = random.Random(11); trapped = int(cr * 20)
    for j in range(trapped):
        rgba(c, (0.6, 0.5, 0.3)); c.arc(LAYX['gr'][1] + 8 + r.random() * 60 * cr, 380 + r.random() * 420, 8, 0, 2 * math.pi); c.fill()
    free = 30 - trapped
    for j in range(free):
        x = 800 + 230 * (0.5 + 0.5 * math.sin(t * 0.8 + j)); y = 380 + (j * 37) % 420
        rgba(c, LI); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    text(c, 'moving lithium: %d' % free, 1700, 300, 36, LI, 1, 'right'); text(c, 'trapped: %d' % trapped, 1700, 900, 36, CRUST, 1, 'right')

def d_fade(c, t, dur, p):
    bg(c)
    heading(c, 'Capacity over time', t, 'typical: about 80% after a few hundred full cycles')
    gx, gy, gw, gh = 260, 330, 1400, 520
    rgba(c, DIM, 0.5); c.set_line_width(2); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
    Y = lambda v: gy + gh - (v - 50) / 50 * gh
    for v in (100, 80): rgba(c, INK, 0.15); c.move_to(gx, Y(v)); c.line_to(gx + gw, Y(v)); c.stroke(); text(c, '%d%%' % v, gx - 16, Y(v) + 10, 28, DIM, 1, 'right', bold=False)
    text(c, 'full charge cycles →', gx + gw, gy + gh + 50, 28, DIM, 1, 'right', bold=False)
    u = ease((t - 0.4) / 3)
    rgba(c, AMBER); c.set_line_width(7)
    for k in range(101):
        if k / 100 > u: break
        v = 100 - 20 * (k / 60) ** 0.8 if k <= 60 else 80 - 12 * ((k - 60) / 40)
        (c.move_to if k == 0 else c.line_to)(gx + gw * k / 100, Y(v))
    c.stroke()
    text(c, '~500', gx + gw * 0.6, gy + gh + 50, 28, AMBER, ph(t, 2.5, 0.4), 'center')

def d_habits(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 6
    if t < b[1]:
        heading(c, 'What speeds it up', t)
        for k, (s, col) in enumerate((('heat', RED), ('sitting at 100% for hours', AMBER), ('running flat, often', AMBER))):
            a = ph(t, 0.5 + k * 1.2, 0.4); y = 420 + k * 160
            rrect(c, 260, y - 70, 1400, 120, 30); rgba(c, PANEL, a); c.fill(); text(c, s, 320, y + 14, 52, col, a, disp=True)
        return
    if t < b[2]:
        heading(c, 'Stop at 80%', t - b[1], 'many phones offer it, or wait until just before you wake')
        phone_bat(c, 960, 560, 80, ph(t, b[1] + 0.3, 0.4), 0.9)
        return
    heading(c, 'Its happy place', t - b[2], 'keep it cool · the middle of the range')
    gx, gw = 260, 1400
    rgba(c, PANEL); rrect(c, gx, 520, gw, 80, 40); c.fill()
    a = ph(t, b[2] + 0.5, 0.5)
    rgba(c, GREEN, a); rrect(c, gx + gw * 0.2, 520, gw * 0.6, 80, 40); c.fill()
    for v in (0, 20, 80, 100): text(c, '%d%%' % v, gx + gw * v / 100, 680, 34, DIM, 1, 'center', bold=False)

def d_puncture(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    heading(c, 'Handle with care', t, 'the separator is thinner than a hair')
    if t < b[2]:
        cell_base(c, 1)
        if t > b[1]:
            u = ph(t, b[1], 0.8)
            rgba(c, (0.7, 0.72, 0.78)); c.move_to(930, lerp(120, 600, u)); c.line_to(905, lerp(120, 600, u) - 260); c.line_to(955, lerp(120, 600, u) - 260); c.close_path(); c.fill()
            if u > 0.95:
                g = cairo.RadialGradient(930, 600, 10, 930, 600, 360)
                fl = 0.6 + 0.4 * math.sin(t * 14)
                g.add_color_stop_rgba(0, 1, 0.5, 0.2, 0.9 * fl); g.add_color_stop_rgba(1, 1, 0.3, 0.1, 0); c.set_source(g); c.arc(930, 600, 360, 0, 2 * math.pi); c.fill()
                text(c, 'sides touch → energy rushes out as heat', W / 2, 960 - 60, 38, RED, 1, 'center', disp=True)
        return
    a = ph(t, b[2], 0.4)
    c.save(); c.translate(760, 600); s = 1 + 0.15 * math.sin(t * 2) * 0
    rgba(c, (0.75, 0.76, 0.8), a); c.move_to(-200, -280); c.curve_to(-280, 0, -280, 0, -200, 280); c.line_to(200, 280); c.curve_to(280, 0, 280, 0, 200, -280); c.close_path(); c.fill()
    c.restore()
    text(c, 'swollen?', 1200, 520, 70, AMBER, a, disp=True)
    text(c, 'swap it, don’t squeeze it back in', 1200, 600, 40, INK, ph(t, b[2] + 1.0, 0.4), bold=False)

RECAP = [('Two layers', 'graphite and metal oxide, a separator between', GRAPH), ('Charging', 'pushes lithium into graphite, uphill', AMBER),
         ('Using it', 'ions roll back, electrons go through your phone', ELEC), ('Wearing out', 'each trip traps a little lithium', CRUST)]
def d_recap(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, 'How your battery stores power', t)
    for k, (h, s, col) in enumerate(RECAP):
        a = ph(t, b[k + 1] + 0.1, 0.3); y = 360 + k * 115
        rrect(c, 160, y - 45, 1600, 86, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col if col != GRAPH else INK, a); c.arc(210, y - 2, 16, 0, 2 * math.pi); c.fill()
        text(c, h, 250, y + 12, 40, col if col != GRAPH else INK, a, disp=True); text(c, s, 700, y + 12, 38, INK, a, bold=False)
    a = ph(t, b[5] + 0.2, 0.4)
    if a > 0:
        rgba(c, (0.03, 0.04, 0.06), 0.93 * a); c.paint()
        for k in range(5):
            rgba(c, GRAPH, a); c.rectangle(660, 250 + k * 40, 600, 12); c.fill()
            for j in range(5): rgba(c, LI, a); c.arc(700 + j * 120 + 30 * math.sin(t + j + k), 270 + k * 40, 9, 0, 2 * math.pi); c.fill()
        text(c, 'Not a tank of electricity.', W / 2, 600, 70, INK, ph(t, b[5] + 0.8, 0.4), 'center', disp=True)
        text(c, 'A shelf of lithium, waiting to go home.', W / 2, 710, 62, LI, ph(t, b[5] + 2.4, 0.4), 'center', disp=True)

def d_series(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
    text(c, 'HOW IT WORKS', W / 2, 460, 120, INK, a, 'center', disp=True)
    pill(c, 'EPISODE 9 · THE BATTERY', W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')

DRAW = dict(phones=d_phones, same=d_same, roll=d_roll, layers=d_layers, cell=d_cell, shelf=d_shelf, hill=d_hill, curve=d_curve,
            crust=d_crust, fade=d_fade, habits=d_habits, puncture=d_puncture, recap=d_recap, series=d_series)

def CUES(shots):
    out = []
    for s in shots:
        t0, b, k = s['start'], s['p']['beats'] + [s['dur']] * 8, s['kind']
        if k == 'phones': out += [(t0 + b[1] + 1.8, 'buzz', 0.4)]
        if k == 'same': out += [(t0 + b[1] + 0.6, 'thud', 0.6)]
        if k == 'roll': out += [(t0 + 1.0, 'whoosh', 0.4)]
        if k == 'layers': out += [(t0 + b[i], 'pop', 0.4) for i in range(1, 4)]
        if k == 'cell' and s['p']['mode'] == 'charge': out += [(t0 + 0.3, 'click', 0.7)]
        if k == 'shelf': out += [(t0 + 0.5 + i * 0.36, 'tick', 0.2) for i in range(12)]
        if k == 'puncture': out += [(t0 + b[1] + 0.8, 'snap', 0.35)]
        if k == 'recap': out += [(t0 + b[i + 1] + 0.1, 'pop', 0.5) for i in range(4)] + [(t0 + b[5] + 0.2, 'chime', 0.4)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
        if k in ('series', 'endcard'): out += [(t0 + 0.2, 'chime', 0.6)]
    return out
