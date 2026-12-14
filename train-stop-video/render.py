# Picture for "The Hardest 30 Seconds of a Loco Pilot's Job". pycairo, 1920x1080 logical, 30 fps.
#   python3 render.py --scale 0.5 --frames 0:900 --out seg.mp4    (pipes raw frames to ffmpeg)
#   python3 render.py --scale 0.5 --at 12.3 --png f.png             (one frame)
import argparse, math, os, subprocess, sys
import cairo, numpy as np
from PIL import Image
import plan

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
BG = (0.06, 0.08, 0.12); PANEL = (0.11, 0.14, 0.2); INK = (0.94, 0.95, 0.97); DIM = (0.58, 0.63, 0.71)
AMBER = (0.98, 0.72, 0.2); RED = (0.93, 0.27, 0.24); GREEN = (0.27, 0.83, 0.46); BLUE = (0.36, 0.62, 0.98)
LOCO = (0.72, 0.18, 0.17); COACH = (0.33, 0.44, 0.62); CREAM = (0.95, 0.9, 0.78)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); s = 1.7; x -= 1; return x * x * ((s + 1) * x + s) + 1
def ph(t, t0, d=0.4): return ease((t - t0) / d)
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(lerp(a, b, u) for a, b in zip(c1, c2))

def rgba(c, col, a=1.0): c.set_source_rgba(col[0], col[1], col[2], a)

def font(c, size, bold=True, disp=False):
    c.select_font_face('Inter Display' if disp else 'Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def tw(c, s, size, bold=True, disp=False): font(c, size, bold, disp); return c.text_extents(s).x_advance

def text(c, s, x, y, size, col=INK, a=1.0, align='left', bold=True, disp=False):
    if a <= 0.001: return 0
    font(c, size, bold, disp); w = c.text_extents(s).x_advance
    x0 = x - (w / 2 if align == 'center' else w if align == 'right' else 0)
    c.move_to(x0, y); rgba(c, col, a); c.show_text(s); return w

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def pill(c, s, x, y, size, fg=INK, bgc=PANEL, a=1.0, align='left', pad=None):
    pad = pad or size * 0.55; w = tw(c, s, size) + 2 * pad; h = size * 1.6
    x0 = x - (w / 2 if align == 'center' else w if align == 'right' else 0)
    rrect(c, x0, y - h / 2, w, h, h / 2); rgba(c, bgc, 0.92 * a); c.fill()
    text(c, s, x0 + pad, y + size * 0.36, size, fg, a); return w

def bg(c, col=BG):
    rgba(c, col); c.paint()
    c.set_line_width(1); rgba(c, INK, 0.035)
    for x in range(0, W + 1, 80): c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H + 1, 80): c.move_to(0, y); c.line_to(W, y)
    c.stroke()

def heading(c, s, t, sub=None):
    a = ph(t, 0.0, 0.5)
    text(c, s, 120, 190 - 14 * (1 - a), 64, INK, a, disp=True)
    if sub: text(c, sub, 122, 245, 32, DIM, ph(t, 0.3, 0.5), bold=False)

def arrow(c, x0, y0, x1, y1, col, lw=5, head=18, a=1.0):
    rgba(c, col, a); c.set_line_width(lw); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    c.move_to(x1, y1)
    c.line_to(x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    c.line_to(x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45)); c.close_path(); c.fill()

# ---------- stills ----------
STILLS = {}
def still_surface(name):
    if name not in STILLS:
        im = Image.open(os.path.join(HERE, 'stills', name + '.jpg')).convert('RGBA')
        arr = np.array(im)[:, :, [2, 1, 0, 3]].copy()
        buf = bytearray(arr.tobytes())
        s = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)
        STILLS[name] = (s, buf)
    return STILLS[name][0]

def d_still(c, t, dur, p):
    s = still_surface(p['img']); u = ease(t / max(dur, 0.1))
    z = lerp(p['z'][0], p['z'][1], u); cx = lerp(p['c'][0], p['c'][2], u); cy = lerp(p['c'][1], p['c'][3], u)
    cx = clamp(cx, 0.5 / z, 1 - 0.5 / z); cy = clamp(cy, 0.5 / z, 1 - 0.5 / z)
    c.save(); c.translate(W / 2, H / 2); c.scale(z * W / s.get_width(), z * H / s.get_height())
    c.translate(-cx * s.get_width(), -cy * s.get_height()); c.set_source_surface(s, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
    g = cairo.LinearGradient(0, H * 0.55, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()
    ov = p.get('ov')
    if not ov: return
    k = ov[0]
    if k == 'stat':
        a = ph(t, 0.25, 0.4); sc = back((t - 0.25) / 0.45)
        w = max(tw(c, ov[1], 130, disp=True), tw(c, ov[2], 36, bold=False)) + 90
        c.save(); c.translate(110, 700); c.scale(sc, sc)
        rrect(c, 0, -150, w, 230, 26); rgba(c, (0.04, 0.05, 0.08), 0.78 * a); c.fill()
        text(c, ov[1], 45, -20, 130, AMBER, a, disp=True); text(c, ov[2], 47, 40, 36, INK, a, bold=False); c.restore()
    elif k == 'timer':
        left = max(0, ov[1] - t * ov[1] / max(dur, 1) * 0.35)
        a = ph(t, 0.2, 0.4); x, y, r = W - 230, 250, 110
        rgba(c, (0.04, 0.05, 0.08), 0.75 * a); c.arc(x, y, r + 22, 0, 2 * math.pi); c.fill()
        c.set_line_width(14); rgba(c, INK, 0.15 * a); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
        rgba(c, AMBER, a); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * left / ov[1]); c.stroke()
        text(c, '%d s' % math.ceil(left), x, y + 22, 64, INK, a, 'center', disp=True)
        text(c, 'to the board', x, y + r + 70, 30, INK, a, 'center', bold=False)
    elif k == 'q':
        a = ph(t, 0.3, 0.5)
        rgba(c, (0.02, 0.03, 0.05), 0.55 * a); c.rectangle(0, H / 2 - 120, W, 220); c.fill()
        text(c, ov[1], W / 2, H / 2 + 26 - 10 * (1 - a), 84, INK, a, 'center', disp=True)
    elif k == 'tag':
        a = ph(t, 0.2, 0.4); pill(c, ov[1], 110 - 30 * (1 - a), 760, 44, INK, (0.04, 0.05, 0.08), a)
    elif k == 'stamp':
        a = ph(t, 0.5, 0.15); sc = lerp(1.8, 1.0, eout((t - 0.5) / 0.25))
        c.save(); c.translate(W / 2, H / 2 - 40); c.rotate(-0.1); c.scale(sc, sc)
        w = tw(c, ov[1], 110, disp=True) + 80
        rrect(c, -w / 2, -95, w, 150, 14); c.set_line_width(10); rgba(c, GREEN, a); c.stroke()
        rgba(c, (0.02, 0.05, 0.03), 0.6 * a); rrect(c, -w / 2, -95, w, 150, 14); c.fill()
        text(c, ov[1], 0, 15, 110, GREEN, a, 'center', disp=True); c.restore()

# ---------- side-view train ----------
def side_train(c, x_nose, y, n, cw=190, gap=12, lw=260, brakes=None, shake=None, sc=1.0):
    """Loco nose at x_nose pointing right, coaches trailing left. y = rail top. brakes[i] in 0..1 (i=0 loco)."""
    bh = 120 * sc; wr = 17 * sc
    xs = []
    x = x_nose
    for i in range(n + 1):
        L = lw * sc if i == 0 else cw * sc
        dx = shake[i] if shake else 0
        x0 = x - L + dx; xs.append((x0, L))
        top = y - bh - 2 * wr
        if i == 0:
            c.move_to(x0, top + 10); c.line_to(x0 + L - 60 * sc, top); c.line_to(x0 + L, top + 50 * sc); c.line_to(x0 + L, y - 2 * wr)
            c.line_to(x0, y - 2 * wr); c.close_path(); rgba(c, LOCO); c.fill()
            rgba(c, CREAM); c.rectangle(x0, top + 70 * sc, L, 12 * sc); c.fill()
            rgba(c, (0.12, 0.16, 0.22)); c.move_to(x0 + L - 52 * sc, top + 8 * sc); c.line_to(x0 + L - 8 * sc, top + 44 * sc)
            c.line_to(x0 + L - 52 * sc, top + 44 * sc); c.close_path(); c.fill()
            c.set_line_width(4 * sc); rgba(c, DIM); c.move_to(x0 + 60 * sc, top); c.line_to(x0 + 100 * sc, top - 40 * sc); c.line_to(x0 + 70 * sc, top - 56 * sc); c.stroke()
        else:
            rrect(c, x0, top, L, bh, 10 * sc); rgba(c, COACH); c.fill()
            rgba(c, (0.82, 0.86, 0.92)); c.rectangle(x0, top + 18 * sc, L, 30 * sc); c.fill()
            rgba(c, (0.15, 0.2, 0.3))
            for k in range(5): c.rectangle(x0 + 14 * sc + k * (L - 28 * sc) / 5, top + 22 * sc, (L - 28 * sc) / 5 - 8 * sc, 22 * sc)
            c.fill()
        b = brakes[i] if brakes else 0
        for wx in (x0 + 0.18 * L, x0 + 0.32 * L, x0 + 0.68 * L, x0 + 0.82 * L):
            if b > 0.02:
                g = cairo.RadialGradient(wx, y - wr, 2, wx, y - wr, 40 * sc); g.add_color_stop_rgba(0, 1, 0.35, 0.2, 0.75 * b); g.add_color_stop_rgba(1, 1, 0.3, 0.2, 0)
                c.set_source(g); c.arc(wx, y - wr, 40 * sc, 0, 2 * math.pi); c.fill()
            rgba(c, (0.1, 0.11, 0.13)); c.arc(wx, y - wr, wr, 0, 2 * math.pi); c.fill()
            rgba(c, mix(DIM, RED, b)); c.rectangle(wx + wr - 2, y - wr - 7 * sc, 7 * sc, 14 * sc); c.fill()
        x = x0 - gap * sc - dx
    return xs

def rails(c, y, x0=0, x1=W):
    rgba(c, (0.35, 0.37, 0.4)); c.rectangle(x0, y, x1 - x0, 6); c.fill()
    rgba(c, (0.22, 0.2, 0.18))
    for x in range(int(x0), int(x1), 34): c.rectangle(x, y + 6, 18, 8)
    c.fill()

# ---------- diagrams ----------
def d_title(c, t, dur, p):
    d_still(c, t, dur, dict(img='cab_board', z=(1.1, 1.25), c=(.5, .55, .52, .58)))
    rgba(c, (0.02, 0.03, 0.05), 0.62); c.paint()
    a = ph(t, 0.1, 0.5)
    text(c, 'THE HARDEST', W / 2, H / 2 - 70 + 20 * (1 - a), 120, INK, a, 'center', disp=True)
    text(c, '30 SECONDS', W / 2, H / 2 + 60 + 20 * (1 - a), 150, AMBER, ph(t, 0.3, 0.5), 'center', disp=True)
    text(c, "of a loco pilot's job", W / 2, H / 2 + 140, 44, INK, ph(t, 0.6, 0.5), 'center', bold=False)

def d_car_train(c, t, dur, p):
    bg(c); b = p['beats']; heading(c, 'Braking hard from 110 km/h', t, 'distance needed to stop (rough figures)')
    x0, x1 = 200, 1760; m2x = lambda m: x0 + (x1 - x0) * m / 1100
    c.set_line_width(2); rgba(c, DIM, 0.5)
    for m in range(0, 1101, 100):
        c.move_to(m2x(m), 820); c.line_to(m2x(m), 836); c.stroke()
        if m % 200 == 0: text(c, '%d m' % m if m < 1000 else '1 km', m2x(m), 875, 26, DIM, 1, 'center', bold=False)
    c.move_to(x0, 820); c.line_to(x1, 820); c.stroke()
    rgba(c, RED, 0.8); c.set_dash([10, 8]); c.move_to(x0, 330); c.line_to(x0, 800); c.stroke(); c.set_dash([])
    text(c, 'brakes on', x0, 318, 26, RED, 1, 'center')
    t1 = 0.6
    # car
    rails_y = 470
    rgba(c, (0.25, 0.27, 0.3)); c.rectangle(0, rails_y, W, 8); c.fill()
    u = clamp((t - t1) / 1.4); s = 40 * (1 - (1 - u) ** 2); xc = m2x(s)
    rrect(c, xc - 110, rails_y - 62, 110, 42, 12); rgba(c, AMBER); c.fill()
    rrect(c, xc - 85, rails_y - 88, 60, 34, 10); rgba(c, AMBER); c.fill()
    rgba(c, (0.1, 0.1, 0.1))
    for wx in (xc - 85, xc - 25): c.arc(wx, rails_y - 14, 14, 0, 2 * math.pi); c.fill()
    text(c, 'Car', 120, rails_y - 30, 34, INK, 1, 'right')
    if u >= 1: text(c, '≈ 40 m', xc + 30, rails_y - 30, 40, AMBER, ph(t, t1 + 1.4, 0.3))
    # train
    ty = 720
    rails(c, ty)
    tT = max(3.0, (b[1] if len(b) > 1 else dur * 0.6) + 1.5 - t1)
    u2 = clamp((t - t1) / tT); s2 = 1000 * (1 - (1 - u2) ** 2)
    side_train(c, m2x(s2), ty, 6, sc=0.62, brakes=[ph(t, t1, 0.3)] * 7)
    text(c, 'Train', 120, ty - 40, 34, INK, 1, 'right')
    if len(b) > 1:
        a = ph(t, b[1] + 0.3, 0.4)
        text(c, '≈ 1 km', m2x(s2) - 20, ty - 160, 72, AMBER, a, 'right', disp=True)
    text(c, 'Steel wheel on steel rail: very little grip', W / 2, 905, 34, DIM, ph(t, 2.5, 0.5), 'center', bold=False)

def d_brake_early(c, t, dur, p):
    bg(c); b = p['beats']; heading(c, 'Brake before you can see the station', t)
    ty = 700; off = (t * 120) % 34
    rgba(c, (0.35, 0.37, 0.4)); c.rectangle(0, ty, W, 6); c.fill()
    rgba(c, (0.22, 0.2, 0.18))
    for x in range(-34, W, 34): c.rectangle(x - off, ty + 6, 18, 8)
    c.fill()
    nose = 520
    # sight cone
    g = cairo.LinearGradient(nose, 0, 1150, 0); g.add_color_stop_rgba(0, 1, 1, 0.8, 0.22); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
    c.set_source(g); c.move_to(nose - 10, ty - 120); c.line_to(1150, ty - 260); c.line_to(1150, ty + 30); c.close_path(); c.fill()
    text(c, 'what the driver can see', 830, ty - 250, 28, INK, ph(t, 0.8, 0.5), 'center', bold=False)
    # station in haze
    sx = 1560
    rgba(c, (0.55, 0.57, 0.62), 0.55); c.rectangle(sx - 220, ty - 40, 440, 40); c.fill()
    c.move_to(sx - 240, ty - 130); c.line_to(sx + 240, ty - 130); c.line_to(sx + 200, ty - 170); c.line_to(sx - 200, ty - 170); c.close_path(); c.fill()
    for k in range(5): c.rectangle(sx - 200 + k * 100, ty - 130, 8, 90)
    c.fill()
    g = cairo.LinearGradient(1100, 0, 1350, 0); g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, 0.7)
    c.set_source(g); c.rectangle(1100, 250, W - 1100, ty - 250 + 4); c.fill()
    text(c, 'Station', sx, ty - 200, 36, DIM, 1, 'center')
    side_train(c, nose, ty, 4, sc=0.7)
    if len(b) > 1:
        a = ph(t, b[1] + 0.2, 0.4)
        rgba(c, AMBER, a); c.set_line_width(4); c.move_to(nose, ty + 60); c.line_to(nose, ty + 140); c.stroke()
        c.move_to(nose, ty + 100); c.line_to(sx, ty + 100); c.set_dash([14, 10]); c.stroke(); c.set_dash([])
        c.move_to(sx, ty + 60); c.line_to(sx, ty + 140); c.stroke()
        text(c, '≈ 1 km of braking', (nose + sx) / 2, ty + 160, 40, AMBER, a, 'center', disp=True)
        pill(c, 'Start braking HERE', nose - 120, ty - 200, 36, (0.1, 0.07, 0.0), AMBER, ph(t, b[1] + 0.6, 0.3), 'center')

ROUTE_FEATS = [(0.02, 'stn', 'Thane'), (0.12, 'sig', ''), (0.2, 'txt', 'curve · 60 km/h'), (0.3, 'stn', 'Diva'), (0.42, 'sig', ''),
               (0.5, 'txt', 'downhill 1 in 150'), (0.6, 'stn', 'Kalyan'), (0.7, 'sig', ''), (0.8, 'txt', 'bridge · 50 km/h'), (0.9, 'sig', ''), (0.98, 'stn', 'Titwala')]

def route_pts():
    pts = []
    for i in range(241):
        x = 140 + 1640 * i / 240; pts.append((x, 600 + 140 * math.sin(x / 260) + 50 * math.sin(x / 97 + 1)))
    return pts
RPTS = route_pts()

def d_route(c, t, dur, p):
    bg(c); b = p['beats']; heading(c, 'Learning the road', t, 'every curve, slope, signal and station: from memory')
    tend = (b[2] - 0.5) if len(b) > 2 else dur * 0.8
    r = eout(t / max(tend, 1)); n = int(r * (len(RPTS) - 1))
    c.set_line_width(4); rgba(c, DIM, 0.25); c.set_dash([8, 10]); c.move_to(*RPTS[0])
    for q in RPTS[1:]: c.line_to(*q)
    c.stroke(); c.set_dash([])
    c.set_line_width(10); rgba(c, AMBER); c.move_to(*RPTS[0])
    for q in RPTS[1:n + 1]: c.line_to(*q)
    c.stroke()
    for f, k, s in ROUTE_FEATS:
        i = int(f * 240); x, y = RPTS[i]; a = ph(r, f, 0.04)
        if a <= 0: continue
        if k == 'stn':
            rgba(c, INK, a); c.arc(x, y, 16, 0, 2 * math.pi); c.fill(); rgba(c, BG, a); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()
            text(c, s, x, y + 60, 32, INK, a, 'center')
        elif k == 'sig':
            rgba(c, (0.15, 0.17, 0.2), a); rrect(c, x - 12, y - 70, 24, 50, 8); c.fill()
            rgba(c, GREEN, a); c.arc(x, y - 45, 7, 0, 2 * math.pi); c.fill()
        else:
            pill(c, s, x, y - 60, 24, INK, PANEL, a, 'center')
    x, y = RPTS[n]; rgba(c, INK); c.arc(x, y, 12, 0, 2 * math.pi); c.fill()
    text(c, 'km %d' % round(r * 54), W - 120, 190, 64, AMBER, 1, 'right', disp=True)
    if len(b) > 2:
        a = ph(t, b[2] + 0.2, 0.4); x0, y0 = 1330 + 60 * (1 - a), 290
        rrect(c, x0, y0, 420, 170, 26); rgba(c, (0.04, 0.05, 0.08), 0.95 * a); c.fill()
        c.set_line_width(3); rgba(c, DIM, a); rrect(c, x0, y0, 420, 170, 26); c.stroke()
        text(c, 'SATNAV', x0 + 30, y0 + 50, 24, DIM, a)
        text(c, 'Brake in 500 m', x0 + 30, y0 + 115, 46, INK, a)
        k = ph(t, b[2] + 1.2, 0.4)
        if k > 0: c.set_line_width(10); rgba(c, RED, a); c.move_to(x0 + 20, y0 + 150); c.line_to(x0 + 20 + 380 * k, y0 + 20 + 130 * (1 - k)); c.stroke()
        pill(c, "The map is in the driver's head", W / 2, 890, 40, (0.1, 0.07, 0.0), AMBER, ph(t, b[2] + 2.4, 0.4), 'center')

def slope_panel(c, t, x0, y0, x1, y1, D, T, label, col, a):
    if a <= 0: return
    c.save(); c.push_group()
    rgba(c, (0.2, 0.24, 0.2)); c.move_to(x0, y0); c.line_to(x1, y1); c.line_to(x1, 760); c.line_to(x0, 760); c.close_path(); c.fill()
    rgba(c, (0.4, 0.42, 0.45)); c.set_line_width(6); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    ang = math.atan2(y1 - y0, x1 - x0); Lt = math.hypot(x1 - x0, y1 - y0)
    u = clamp(t / T); s = 60 + D * (1 - (1 - u) ** 2)
    c.save(); c.translate(x0 + math.cos(ang) * s, y0 + math.sin(ang) * s); c.rotate(ang)
    side_train(c, 0, -3, 2, sc=0.45, brakes=[1, 1, 1]); c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
    bx = min(x0, x1); text(c, label, (x0 + x1) / 2, 830, 40, col, a, 'center', disp=True)
    rgba(c, col, a); rrect(c, (x0 + x1) / 2 - D * 0.5 * ease(t / T), 860, D * ease(t / T), 16, 8); c.fill()

def d_slope(c, t, dur, p):
    bg(c); b = p['beats']; heading(c, 'Same brakes. Different stopping point.', t)
    slope_panel(c, t - 0.4, 140, 360, 900, 640, 560, 4.0, 'Downhill: needs MORE room', AMBER, ph(t, 0.2, 0.4))
    tb = b[1] if len(b) > 1 else dur / 2
    slope_panel(c, t - tb - 0.3, 1020, 640, 1780, 360, 240, 2.2, 'Uphill: stops SOONER', GREEN, ph(t, tb, 0.4))

def d_comment(c, t, dur, p):
    bg(c, (0.08, 0.07, 0.12))
    a = ph(t, 0.1, 0.4); sc = back((t - 0.1) / 0.5)
    c.save(); c.translate(W / 2, H / 2 - 60); c.scale(sc, sc)
    rrect(c, -640, -260, 1280, 470, 40); rgba(c, PANEL, a); c.fill()
    c.move_to(-420, 205); c.line_to(-470, 300); c.line_to(-320, 205); c.close_path(); c.fill()
    text(c, 'COMMENTS', -560, -180, 28, AMBER, a)
    text(c, p['q'], -560, -100, 60, INK, a, disp=True)
    for k, (lab, s) in enumerate((('A', p['a']), ('B', p['b']))):
        aa = ph(t, 0.7 + k * 0.5, 0.35); y = 0 + k * 110
        rrect(c, -560, y - 40, 1120, 84, 20); rgba(c, (0.17, 0.21, 0.29), aa); c.fill()
        text(c, lab, -520, y + 16, 40, AMBER, aa, disp=True); text(c, s, -460, y + 16, 40, INK, aa, bold=False)
    c.restore()

def sig_head(c, x, y, lit, sc=1.0, glow=1.0):
    """Vertical 3-lamp head, top->bottom red, yellow, green. lit in ('red','yellow','green',None)."""
    w, h = 90 * sc, 250 * sc
    rgba(c, (0.25, 0.27, 0.3)); c.rectangle(x - 8 * sc, y + h / 2, 16 * sc, 300 * sc); c.fill()
    rgba(c, (0.08, 0.09, 0.1)); rrect(c, x - w / 2, y - h / 2, w, h, 18 * sc); c.fill()
    for k, (nm, col) in enumerate((('red', RED), ('yellow', AMBER), ('green', GREEN))):
        ly = y - h / 2 + 45 * sc + k * 80 * sc; on = lit == nm
        if on and glow > 0:
            g = cairo.RadialGradient(x, ly, 5, x, ly, 120 * sc); g.add_color_stop_rgba(0, *col, 0.55 * glow); g.add_color_stop_rgba(1, *col, 0)
            c.set_source(g); c.arc(x, ly, 120 * sc, 0, 2 * math.pi); c.fill()
        rgba(c, col if on else (0.18, 0.19, 0.21)); c.arc(x, ly, 28 * sc, 0, 2 * math.pi); c.fill()

def d_signal(c, t, dur, p):
    bg(c); b = p['beats']; m = p['mode']
    if m == 'basics':
        heading(c, 'What most people think', t)
        for k, (lit, lab, col) in enumerate((('green', 'GO', GREEN), ('red', 'STOP', RED))):
            a = ph(t, 0.3 + k * 0.6, 0.4); x = 700 + k * 520
            c.save(); c.push_group(); sig_head(c, x, 520, lit); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
            text(c, lab, x + 90, 545, 64, col, a, disp=True)
        text(c, '…and that\'s it?', W / 2, 880, 36, DIM, ph(t, 2.0, 0.5), 'center', bold=False)
    elif m == 'yellow':
        heading(c, 'Yellow: be ready to stop', t, 'the most important colour for the driver')
        ty = 760; rails(c, ty)
        sig_head(c, 820, 470, 'yellow', 0.85); text(c, 'this signal', 820, 300, 30, AMBER, 1, 'center')
        a = ph(t, (b[0] + 1.0), 0.5)
        c.save(); c.push_group(); sig_head(c, 1540, 470, 'red', 0.85); c.pop_group_to_source(); c.paint_with_alpha(0.35 + 0.65 * a); c.restore()
        text(c, 'next one may be RED', 1540, 300, 30, RED, a, 'center')
        arrow(c, 920, 380, 1430, 380, DIM, 4, 18, a)
        tb = b[1] if len(b) > 1 else dur * 0.6
        u = eout((t - tb) / 4.0) if t > tb else 0
        side_train(c, 520 + 520 * u, ty, 3, sc=0.6, brakes=[0.6 * (t > tb)] * 4)
        if t > tb: pill(c, 'start bleeding off speed', 520 + 520 * u - 120, ty - 200, 30, (0.1, 0.07, 0), AMBER, ph(t, tb + 0.4, 0.3), 'center')
    elif m == 'plan':
        heading(c, 'Planning, not panic', t, 'speed as the train approaches')
        gx, gy, gw, gh = 260, 320, 1400, 520
        rgba(c, DIM, 0.6); c.set_line_width(3); c.move_to(gx, gy); c.line_to(gx, gy + gh); c.line_to(gx + gw, gy + gh); c.stroke()
        text(c, 'speed', gx - 20, gy - 20, 28, DIM, 1); text(c, 'distance →', gx + gw, gy + gh + 50, 28, DIM, 1, 'right')
        a1 = clamp((t - 0.4) / 2.5); c.set_line_width(9); rgba(c, GREEN); c.move_to(gx, gy + 40)
        for i in range(int(200 * a1) + 1):
            u = i / 200; c.line_to(gx + gw * u, gy + 40 + (gh - 40) * (1 - (1 - u) ** 1.6) * 1.0)
        c.stroke()
        text(c, 'planned: smooth', gx + gw * 0.62, gy + 210, 36, GREEN, ph(t, 2.4, 0.4))
        a2 = clamp((t - 2.6) / 1.2); c.set_line_width(9); rgba(c, RED); c.move_to(gx, gy + 40)
        if a2 > 0:
            c.line_to(gx + gw * 0.55 * min(1, a2 * 2), gy + 40)
            if a2 > 0.5: c.line_to(gx + gw * 0.55 + gw * 0.12 * (a2 - 0.5) * 2, gy + 40 + (gh - 40) * (a2 - 0.5) * 2)
            c.stroke()
        text(c, 'late slam: jerk!', gx + gw * 0.7, gy + 80, 36, RED, ph(t, 3.8, 0.4))
    elif m == 'spad':
        heading(c, 'Red: never pass it', t)
        fl = 0.75 + 0.25 * math.sin(t * 6)
        sig_head(c, 1150, 500, 'red', 1.2, fl); ty = 830; rails(c, ty)
        tb = b[1] if len(b) > 1 else dur * 0.4
        if t > tb:
            u = clamp((t - tb) / 1.5); side_train(c, 700 + 600 * eout(u), ty, 3, sc=0.6)
            a = ph(t, tb + 1.3, 0.15); sc = lerp(1.7, 1, eout((t - tb - 1.3) / 0.25))
            c.save(); c.translate(W / 2 - 300, 470); c.rotate(-0.12); c.scale(sc, sc)
            rrect(c, -330, -110, 660, 190, 16); rgba(c, (0.1, 0.02, 0.02), 0.85 * a); c.fill()
            c.set_line_width(10); rgba(c, RED, a); rrect(c, -330, -110, 660, 190, 16); c.stroke()
            text(c, 'SPAD', 0, 10, 120, RED, a, 'center', disp=True)
            text(c, 'Signal Passed At Danger', 0, 60, 34, INK, a, 'center'); c.restore()
            pill(c, 'investigated every single time', W / 2, 890, 36, INK, (0.3, 0.06, 0.06), ph(t, tb + 2.6, 0.4), 'center')
        else:
            side_train(c, 700, ty, 3, sc=0.6)

def pipe_scene(c, t, pres, brakes, split=0, shake=None, puff=None, gauge=1.0, pipe_reveal=1.0):
    ty = 760; rails(c, ty)
    n = 6; xn = 1800
    # pipe along the train
    xs = side_train(c, xn, ty, n, cw=210, gap=14, lw=270, brakes=brakes, shake=shake, sc=0.85)
    py = ty - 26
    c.set_line_width(9)
    rx = xs[0][0] + xs[0][1] * 0.5; cut = rx - (rx - xs[-1][0]) * pipe_reveal
    for i, (x0, L) in enumerate(xs):
        col = mix(BLUE, RED, clamp(1 - pres[i]))
        right = x0 + L if i else rx
        left = x0 - (14 * 0.85 if i < len(xs) - 1 else 0)
        a0 = max(left, cut)
        if right > a0:
            rgba(c, col); c.move_to(a0, py); c.line_to(right, py); c.stroke()
    if puff:
        for k in range(14):
            px, py0, s0 = puff
            ang = k * 2.4; r = 20 + (t * 160 + k * 23) % 120
            rgba(c, (0.85, 0.9, 1.0), clamp(0.6 - r / 200) * s0); c.arc(px + math.cos(ang) * r, py0 + math.sin(ang) * r * 0.6, 8 + r * 0.08, 0, 2 * math.pi); c.fill()
    if gauge > 0:
        gx, gy, r = 1580, 330, 105; pr = pres[0]
        rgba(c, PANEL, gauge); c.arc(gx, gy, r + 18, 0, 2 * math.pi); c.fill()
        c.set_line_width(12); rgba(c, RED, 0.6 * gauge); c.arc(gx, gy, r, math.pi * 0.75, math.pi * 1.2); c.stroke()
        rgba(c, BLUE, 0.6 * gauge); c.arc(gx, gy, r, math.pi * 1.8, math.pi * 2.25); c.stroke()
        ang = math.pi * 0.75 + math.pi * 1.5 * pr
        c.set_line_width(7); rgba(c, INK, gauge); c.move_to(gx, gy); c.line_to(gx + math.cos(ang) * (r - 20), gy + math.sin(ang) * (r - 20)); c.stroke()
        text(c, '%.1f kg/cm²' % (5 * pr), gx, gy + r + 64, 34, INK, gauge, 'center')
        text(c, 'brake pipe', gx, gy + 62, 22, DIM, gauge, 'center', bold=False)
    return xs

def d_pipe(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3; m = p['mode']; n = 7
    if m == 'pipe':
        heading(c, 'One air pipe, end to end', t)
        rev = eout((t - 0.4) / 2.5)
        apply = ph(t, b[2] + 0.9, 1.4)
        pres = [1 - 0.35 * apply] * n; brakes = [apply] * n
        pipe_scene(c, t, pres, brakes, gauge=ph(t, b[1], 0.4), pipe_reveal=rev, puff=(1690, 720, apply * (1 - ph(t, b[2] + 3.5, 1))) if apply > 0 else None)
        pill(c, 'pressure HIGH  =  brakes OFF', 120, 885, 40, INK, (0.1, 0.2, 0.36), ph(t, b[1] + 0.8, 0.4))
        pill(c, 'let air out  =  brakes ON', 1800, 885, 40, INK, (0.36, 0.1, 0.08), ph(t, b[2] + 1.0, 0.4), 'right')
    elif m == 'failsafe':
        heading(c, 'Why backwards? It\'s fail-safe.', t)
        sp = ph(t, b[1] + 0.4, 1.4); drop = ph(t, b[1] + 0.5, 0.8)
        pres = [1 - drop] * n; brakes = [drop] * n
        shake = [0, 0, 0, 0, -140 * sp, -140 * sp, -140 * sp]
        xs = pipe_scene(c, t, pres, brakes, shake=shake, gauge=1.0, puff=(xs_split(sp), 735, drop * (1 - ph(t, b[1] + 4, 1))) if t > b[1] else None)
        if t > b[1]: pill(c, 'train splits / pipe bursts  →  air escapes  →  every coach brakes', W / 2, 885, 34, INK, (0.36, 0.1, 0.08), ph(t, b[1] + 1.0, 0.4), 'center')
        if len(p['beats']) > 2:
            a = ph(t, b[2] + 0.2, 0.4)
            rgba(c, (0.02, 0.03, 0.05), 0.6 * a); c.paint()
            text(c, 'A failure makes the train', W / 2, H / 2 - 30, 60, INK, a, 'center', disp=True)
            text(c, 'STOP, not run away', W / 2, H / 2 + 70, 96, GREEN, ph(t, b[2] + 0.6, 0.4), 'center', disp=True)
    elif m == 'wave':
        heading(c, 'Air takes time to travel', t, 'front coaches brake first')
        t0 = 0.8
        pres = [1 - 0.45 * ph(t, t0 + i * 0.55, 0.5) for i in range(n)]
        brakes = [1 - q / 1.0 - 0.0 for q in pres]; brakes = [clamp((1 - q) / 0.45) for q in pres]
        shake = None
        if t > b[1]:
            j = math.sin((t - b[1]) * 25) * math.exp(-(t - b[1] - 0.6) * 2.5) * (t > b[1] + 0.6)
            shake = [0] + [j * 10 * (i % 2 * 2 - 1) for i in range(1, n)]
        pipe_scene(c, t, pres, brakes, shake=shake, gauge=1.0)
        k = clamp((t - t0) / (0.55 * n))
        if 0 < k < 1:
            x = 1800 - 1500 * k; arrow(c, x + 120, 620, x - 60, 620, AMBER, 6, 22)
        if t > b[1]:
            a = ph(t, b[1] + 0.8, 0.15)
            text(c, 'JERK!', W / 2, 470, 110, RED, a * (0.6 + 0.4 * abs(math.sin(t * 8))), 'center', disp=True)
            pill(c, 'too hard, too late  →  the coaches bunch up', W / 2, 885, 36, INK, (0.36, 0.1, 0.08), ph(t, b[1] + 1.2, 0.4), 'center')

def xs_split(sp): return 1800 - 0.85 * (270 + 3 * (210 + 14)) - 7 - 70 * sp

def d_steps(c, t, dur, p):
    bg(c); heading(c, 'So: brake in steps', t, 'brake level over time')
    for k, (x0, title, steps, col) in enumerate(((150, 'One big grab', [(0, 0), (0.2, 0), (0.2, 4), (1, 4)], RED),
                                                  (1010, 'A little · wait · a little more', [(0, 1), (0.25, 1), (0.25, 2), (0.5, 2), (0.5, 3), (1, 3)], GREEN))):
        a = ph(t, 0.4 + k * 1.6, 0.4); gw, gh, gy = 760, 380, 340
        text(c, title, x0, gy - 30, 40, col, a, disp=True)
        rgba(c, DIM, 0.6 * a); c.set_line_width(3); c.move_to(x0, gy); c.line_to(x0, gy + gh); c.line_to(x0 + gw, gy + gh); c.stroke()
        rv = clamp((t - 0.6 - k * 1.6) / 1.6)
        c.set_line_width(9); rgba(c, col, a)
        pts = [(x0 + u * gw, gy + gh - v * gh / 4.4) for u, v in steps]
        c.move_to(*pts[0])
        for q in pts[1:]:
            if (q[0] - x0) / gw <= rv: c.line_to(*q)
            else: c.line_to(x0 + rv * gw, q[1] if q[0] == c.get_current_point()[0] else c.get_current_point()[1]); break
        c.stroke()
        # tea cup
        cx, cy = x0 + gw - 70, gy + gh + 110; aa = ph(t, 1.6 + k * 1.6, 0.3)
        rgba(c, INK, aa); c.move_to(cx - 45, cy - 40); c.line_to(cx + 45, cy - 40); c.line_to(cx + 32, cy + 30); c.line_to(cx - 32, cy + 30); c.close_path(); c.fill()
        c.set_line_width(8); c.arc(cx + 50, cy - 8, 18, -1.4, 1.4); c.stroke()
        if k == 0:
            rgba(c, (0.6, 0.38, 0.18), aa)
            for j in range(5): c.arc(cx - 70 - j * 26, cy - 60 + (j % 2) * 20 + j * 8, 10 - j, 0, 2 * math.pi); c.fill()
            text(c, 'tea everywhere', cx - 110, cy + 80, 30, RED, aa, 'center')
        else:
            text(c, 'tea stays put', cx, cy + 80, 30, GREEN, aa, 'center')

# ---------- platform (top-down) ----------
PX0, PX1, BOARD, STARTER, TY = 260, 1520, 1520, 1630, 640
MPP = 600 / (PX1 - PX0)   # metres per pixel (600 m platform)
TRAIN_LEN = 1256

def platform_bg(c, red_starter=True):
    bg(c)
    rgba(c, (0.16, 0.2, 0.16)); c.rectangle(0, TY - 140, W, 280); c.fill()
    rgba(c, (0.6, 0.62, 0.66)); c.rectangle(PX0, TY - 140, PX1 - PX0, 90); c.fill()
    rgba(c, AMBER); c.rectangle(PX0, TY - 56, PX1 - PX0, 6); c.fill()
    text(c, 'PLATFORM', (PX0 + PX1) / 2, TY - 82, 30, (0.25, 0.27, 0.3), 1, 'center')
    rgba(c, (0.3, 0.27, 0.24))
    for x in range(0, W, 26): c.rectangle(x, TY - 34, 10, 68)
    c.fill()
    rgba(c, (0.62, 0.64, 0.68))
    for y in (TY - 24, TY + 18): c.rectangle(0, y, W, 6)
    c.fill()
    # stop board
    rgba(c, AMBER); c.rectangle(BOARD - 6, TY - 150, 12, 110); c.fill()
    rrect(c, BOARD - 50, TY - 210, 100, 64, 8); c.fill(); text(c, 'STOP', BOARD, TY - 166, 28, (0.1, 0.08, 0), 1, 'center')
    # starter signal
    rgba(c, (0.1, 0.1, 0.12)); rrect(c, STARTER - 22, TY - 140, 44, 44, 10); c.fill()
    col = RED if red_starter else GREEN
    g = cairo.RadialGradient(STARTER, TY - 118, 3, STARTER, TY - 118, 60); g.add_color_stop_rgba(0, *col, 0.5); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(STARTER, TY - 118, 60, 0, 2 * math.pi); c.fill()
    rgba(c, col); c.arc(STARTER, TY - 118, 13, 0, 2 * math.pi); c.fill()

def top_train(c, xn, a=1.0, tint=None, off_platform_red=False):
    x = xn
    for i in range(22):
        L = 80 if i == 0 else 52
        x0 = x - L; col = LOCO if i == 0 else COACH
        if off_platform_red and x0 < PX0: col = mix(col, RED, 0.75)
        if tint: col = tint
        rgba(c, col, a)
        if i == 0:
            c.move_to(x0, TY - 20); c.line_to(x0 + L - 18, TY - 20); c.line_to(x0 + L, TY - 8); c.line_to(x0 + L, TY + 8); c.line_to(x0 + L - 18, TY + 20); c.line_to(x0, TY + 20); c.close_path(); c.fill()
        else:
            rrect(c, x0, TY - 18, L, 36, 5); c.fill()
            rgba(c, (1, 1, 1), 0.18 * a); c.rectangle(x0 + 6, TY - 3, L - 12, 6); c.fill()
        x = x0 - 4
    return x

APPROACH = None
def approach_profile():
    global APPROACH
    if APPROACH: return APPROACH
    steps = [(0.0, 1), (0.15, 2), (0.42, 3), (0.72, 2), (0.86, 1), (0.95, 0.4)]
    def g(u):
        v = 0
        for s, k in steps:
            if u >= s: v = k
        return v
    N = 800; us = np.linspace(0, 1, N + 1); gs = np.array([g(u) for u in us])
    G = np.concatenate([[0], np.cumsum((gs[1:] + gs[:-1]) / 2)]); v = 1 - G / G[-1]
    X = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); X /= X[-1]
    APPROACH = (us, v, X, gs); return APPROACH

def counters(c, speed, dist, notch=None, a=1.0):
    x0, y0 = 1330, 150
    rrect(c, x0, y0, 520, 200, 22); rgba(c, (0.03, 0.04, 0.07), 0.9 * a); c.fill()
    text(c, 'SPEED', x0 + 30, y0 + 50, 22, DIM, a); text(c, '%d km/h' % round(speed), x0 + 30, y0 + 120, 56, INK, a, disp=True)
    text(c, 'TO BOARD', x0 + 290, y0 + 50, 22, DIM, a); text(c, '%d m' % round(dist), x0 + 290, y0 + 120, 56, AMBER, a, disp=True)
    if notch is not None:
        text(c, 'BRAKE', x0 + 30, y0 + 172, 22, DIM, a)
        for k in range(4):
            rgba(c, RED if k < round(notch) else (0.2, 0.22, 0.26), a); rrect(c, x0 + 120 + k * 62, y0 + 152, 52, 26, 6); c.fill()

def d_platform(c, t, dur, p):
    b = p['beats'] + [dur] * 4; m = p['mode']
    platform_bg(c)
    start = BOARD - 300 / MPP
    if m == 'intro':
        heading(c, 'Stop the engine at the board', t)
        u = eout(t / 5.0); xn = lerp(start, BOARD, u); top_train(c, xn)
        counters(c, 30 * (1 - u) ** 0.7, (BOARD - xn) * MPP)
        a = ph(t, 5.0, 0.4); arrow(c, BOARD + 140, TY + 170, BOARD + 8, TY + 40, AMBER, 6, 24, a)
        text(c, 'front of the engine: HERE', BOARD + 150, TY + 215, 36, AMBER, a, 'center')
        text(c, 'often within a few metres', BOARD + 150, TY + 258, 28, INK, a, 'center', bold=False)
        if len(p['beats']) > 1: text(c, 'Why does it matter?', 120, 890, 56, INK, ph(t, b[1], 0.4), disp=True)
    elif m == 'short':
        heading(c, 'Too short', t)
        u = eout(t / 3.5); xn = lerp(start, BOARD - 200, u); rear = top_train(c, xn, off_platform_red=u > 0.98)
        a = ph(t, 3.6, 0.4)
        rgba(c, RED, a); c.set_line_width(4); c.set_dash([10, 8]); c.rectangle(rear, TY - 30, PX0 - rear, 60); c.stroke(); c.set_dash([])
        text(c, 'last coaches off the platform', 150, TY + 150, 40, RED, a)
        text(c, "passengers can't get off", 150, TY + 200, 32, INK, a, bold=False)
    elif m == 'far':
        heading(c, 'Too far', t)
        u = eout(t / 3.5); xn = lerp(start, STARTER + 120, u); top_train(c, xn)
        a = ph(t, 3.0, 0.2)
        if a > 0:
            rgba(c, RED, 0.25 * a * (0.5 + 0.5 * math.sin(t * 9))); c.paint()
            pill(c, 'past the red signal  =  SPAD', W / 2, TY + 220, 44, INK, (0.4, 0.06, 0.06), a, 'center')
    elif m == 'maths':
        heading(c, 'Mental maths, at walking pace', t)
        u = (t / dur); xn = lerp(BOARD - 220 / MPP, BOARD - 60 / MPP, u); top_train(c, xn)
        counters(c, lerp(22, 9, u), (BOARD - xn) * MPP)
        for k, s in enumerate(('How fast am I going?', 'How far is the board?', 'How much brake?')):
            pill(c, s, 150, 770 + k * 70, 34, INK, PANEL, ph(t, b[0] + 1.2 + k * 1.3, 0.35))
    elif m == 'ghost':
        heading(c, 'Too little, or too much', t)
        a1 = ph(t, 0.3, 0.5); top_train(c, lerp(BOARD - 400, STARTER + 60, eout((t - 0.3) / 2)), a=0.45 * a1, tint=RED)
        text(c, 'too little brake: overshoot', 150, TY + 170, 36, RED, ph(t, 1.6, 0.4))
        a2 = ph(t, 2.4, 0.5); creep = ph(t, 4.4, 1.6)
        top_train(c, lerp(BOARD - 400, BOARD - 120, eout((t - 2.4) / 2)) + 120 * creep, a=0.6 * a2, tint=AMBER)
        text(c, 'too much: stop short… then creep up', 150, TY + 225, 36, AMBER, ph(t, 3.0, 0.4))
    elif m == 'approach':
        heading(c, 'Dozens of small corrections', t)
        T = b[3] + 1.6; us, v, X, gs = approach_profile()
        u = clamp(t / T); i = int(u * (len(us) - 1))
        xn = lerp(start, BOARD, X[i]); top_train(c, xn)
        counters(c, 30 * v[i], (BOARD - xn) * MPP, gs[i] if u < 1 else 0)
        labs = [(b[0] + 0.3, 'route knowledge: where to start'), (b[0] + 2.6, 'yellow signal: confirms it'),
                (b[1] + 0.3, 'brake in gentle steps'), (b[2] + 0.8, 'last metres: ease the brake')]
        for k, (t0, s) in enumerate(labs):
            pill(c, s, 150, 750 + k * 56, 30, INK, PANEL, ph(t, t0, 0.35))
        if u >= 1: pill(c, 'settled softly', BOARD, TY + 230, 36, (0, 0.1, 0.03), GREEN, ph(t, T, 0.4), 'center')

def d_pause(c, t, dur, p):
    bg(c, (0.05, 0.05, 0.08))
    a = ph(t, 0.1, 0.3)
    rgba(c, INK, a); c.rectangle(W / 2 - 70, 230, 45, 160); c.rectangle(W / 2 + 25, 230, 45, 160); c.fill()
    text(c, 'PAUSE & GUESS', W / 2, 520, 110, AMBER, a, 'center', disp=True)
    text(c, 'When should he ease off the brake?', W / 2, 620, 50, INK, ph(t, 0.6, 0.4), 'center')
    k = clamp(t / max(dur, 1)); rgba(c, DIM, 0.3); rrect(c, W / 2 - 400, 720, 800, 14, 7); c.fill()
    rgba(c, AMBER); rrect(c, W / 2 - 400, 720, 800 * k, 14, 7); c.fill()
    text(c, 'answer coming up', W / 2, 790, 30, DIM, a, 'center', bold=False)

DEC = ['check speed', 'brake 1', 'wait', 'distance?', 'brake 2', 'gradient', 'signal', 'wait', 'speed?', 'brake 3', 'board in view',
       'hold', 'ease to 2', 'metres left?', 'ease to 1', 'release', 'creep?', 'hold', 'wait', 'check mirror']

def d_decisions(c, t, dur, p):
    bg(c); heading(c, 'Not one decision. Dozens.', t)
    for k, s in enumerate(DEC):
        a = ph(t, 0.4 + k * min(0.22, (dur - 1.2) / len(DEC)), 0.25); col, row = k % 5, k // 5
        x = 170 + col * 330; y = 360 + row * 130
        rrect(c, x, y - 45 + 20 * (1 - a), 300, 90, 20); rgba(c, PANEL, a); c.fill()
        text(c, s, x + 150, y + 12 + 20 * (1 - a), 34, AMBER if 'brake' in s or 'ease' in s else INK, a, 'center')

def d_alarm(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 3
    heading(c, 'The engine watches the driver', t)
    # console
    cx, cy = 560, 600
    rrect(c, cx - 360, cy - 200, 720, 400, 30); rgba(c, PANEL); c.fill()
    rgba(c, (0.05, 0.06, 0.09)); c.arc(cx - 160, cy - 20, 120, 0, 2 * math.pi); c.fill()
    spd = 110 * (1 - ph(t, b[2] + 1.8, 3.0)) if t > b[2] else 110
    ang = math.pi * 0.75 + math.pi * 1.5 * spd / 140
    c.set_line_width(6); rgba(c, INK); c.move_to(cx - 160, cy - 20); c.line_to(cx - 160 + 95 * math.cos(ang), cy - 20 + 95 * math.sin(ang)); c.stroke()
    text(c, '%d km/h' % round(spd), cx - 160, cy + 150, 34, INK, 1, 'center')
    # alert ring
    rx, ry, r = cx + 170, cy - 20, 110
    fill = clamp((t - b[1] - 0.2) / 3.0) if t > b[1] else 0
    alarm = t > b[1] + 3.2
    c.set_line_width(16); rgba(c, INK, 0.12); c.arc(rx, ry, r, 0, 2 * math.pi); c.stroke()
    rgba(c, RED if alarm else AMBER); c.arc(rx, ry, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fill); c.stroke()
    text(c, 'no control moved', rx, ry + 10, 24, DIM, 1 if t > b[1] else 0.4, 'center', bold=False)
    if alarm:
        fl = 0.5 + 0.5 * math.sin((t - b[1]) * 12)
        rgba(c, RED, 0.12 * fl); c.paint()
        for k in range(3):
            rr = r + 30 + ((t * 120 + k * 40) % 120)
            rgba(c, RED, clamp(1 - (rr - r) / 150)); c.set_line_width(5); c.arc(rx, ry, rr, -0.6, 0.6); c.stroke()
        pill(c, 'ALARM: press to show you\'re alert', 1300, 440, 40, INK, (0.4, 0.06, 0.06), ph(t, b[1] + 3.2, 0.2), 'center')
    if t > b[2]:
        pill(c, 'still no answer → brakes itself', 1300, 560, 40, (0.1, 0.07, 0), AMBER, ph(t, b[2] + 1.0, 0.3), 'center')
        text(c, 'in case the driver falls ill or asleep', 1300, 660, 32, INK, ph(t, b[2] + 2.5, 0.4), 'center', bold=False)
    # eye
    a = ph(t, 0.5, 0.4); ex, ey = 1300, 330 if t < b[1] else -999
    if ey > 0:
        rgba(c, INK, a); c.save(); c.translate(ex, ey); c.scale(1, 0.55); c.arc(0, 0, 90, 0, 2 * math.pi); c.restore(); c.fill()
        rgba(c, BG, a); c.arc(ex, ey, 34, 0, 2 * math.pi); c.fill()

def d_choices(c, t, dur, p):
    bg(c); heading(c, 'What job should I break down next?', t)
    for k, (s, col) in enumerate((('Airline pilot', BLUE), ('Ship captain', GREEN), ('Metro driver', AMBER))):
        a = ph(t, 0.6 + k * 0.6, 0.35); sc = back((t - 0.6 - k * 0.6) / 0.45); x = 400 + k * 560
        c.save(); c.translate(x, 600); c.scale(sc, sc)
        rrect(c, -240, -200, 480, 400, 34); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(0, -60, 70, 0, 2 * math.pi); c.fill()
        text(c, 'ABC'[k], 0, -35, 70, BG, a, 'center', disp=True)
        text(c, s, 0, 110, 46, INK, a, 'center', disp=True); c.restore()
    text(c, 'drop it in the comments', W / 2, 900, 38, DIM, ph(t, 2.4, 0.4), 'center', bold=False)

def d_endcard(c, t, dur, p):
    d_still(c, t, dur, dict(img='chase_platform', z=(1.0, 1.1), c=(.5, .5, .55, .5)))
    rgba(c, (0.02, 0.03, 0.05), 0.55); c.paint()
    a = ph(t, 0.2, 0.4)
    # thumbs-up shape
    cx, cy = W / 2, 400; sc = back((t - 0.2) / 0.5)
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    rgba(c, AMBER, a); rrect(c, -110, -20, 60, 150, 12); c.fill(); rrect(c, -40, -30, 150, 160, 30); c.fill()
    c.move_to(-40, -10); c.line_to(0, -120); c.line_to(40, -120); c.line_to(30, -20); c.close_path(); c.fill(); c.restore()
    text(c, 'Thanks for watching', W / 2, 680, 90, INK, ph(t, 0.5, 0.4), 'center', disp=True)
    text(c, 'like · comment · see you on the next one', W / 2, 760, 40, DIM, ph(t, 0.9, 0.4), 'center', bold=False)

DRAW = dict(still=d_still, title=d_title, car_train=d_car_train, brake_early=d_brake_early, route=d_route, slope=d_slope, comment=d_comment,
            signal=d_signal, pipe=d_pipe, steps=d_steps, platform=d_platform, pause=d_pause, decisions=d_decisions, alarm=d_alarm,
            choices=d_choices, endcard=d_endcard)

# ---------- overlays: section chip, progress, captions ----------
from lines import SECTIONS

def chunks(text_, n=42):
    words = text_.split(); out = []; cur = ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: out.append(cur)
    return out

class Film:
    def __init__(self):
        self.tl, self.shots = plan.load()
        self.caps = []
        for L in self.tl['lines']:
            cs = chunks(L['text']); tot = sum(len(x) for x in cs); t = L['start']
            for s in cs:
                d = (L['end'] - L['start']) * len(s) / tot; self.caps.append((t, t + d, s)); t += d
        self.secs = self.tl['sections']

    def shot_at(self, t):
        for i, s in enumerate(self.shots):
            if s['start'] <= t < s['end']: return i
        return len(self.shots) - 1

    def draw_shot(self, c, i, t):
        s = self.shots[i]; c.save(); DRAW[s['kind']](c, t - s['start'], s['dur'], s['p']); c.restore()

    def frame(self, c, t):
        i = self.shot_at(t); s = self.shots[i]
        self.draw_shot(c, i, t)
        xf = 0.3
        if i > 0 and t - s['start'] < xf:
            # crossfade from previous shot
            c.push_group(); self.draw_shot(c, i - 1, t); c.pop_group_to_source(); c.paint_with_alpha(1 - ease((t - s['start']) / xf))
        sec = s['sec']
        if sec not in ('hook', 'title') and s['kind'] not in ('endcard',):
            st = next(x for x in self.secs if x['sec'] == sec)
            a = ph(t, st['start'] - 0.2, 0.5)
            pill(c, SECTIONS[sec].upper(), 60 - 30 * (1 - a), 70, 26, (0.1, 0.07, 0), AMBER, a)
        # top progress bar with section ticks
        D = self.tl['duration']
        rgba(c, (0, 0, 0), 0.35); c.rectangle(0, 0, W, 8); c.fill()
        rgba(c, AMBER); c.rectangle(0, 0, W * t / D, 8); c.fill()
        rgba(c, (1, 1, 1), 0.7)
        for x in self.secs[1:]: c.rectangle(W * x['start'] / D - 1.5, 0, 3, 8)
        c.fill()
        # captions
        for (a0, a1, sx) in self.caps:
            if a0 <= t < a1 + 0.05:
                size = 46; w = tw(c, sx, size) + 56
                rrect(c, W / 2 - w / 2, H - 135, w, 76, 16); rgba(c, (0, 0, 0), 0.72); c.fill()
                text(c, sx, W / 2, H - 82, size, INK, 1, 'center'); break

def surface(scale):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * scale), int(H * scale)); c = cairo.Context(s); c.scale(scale, scale); return s, c

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--frames', default=None); ap.add_argument('--out'); ap.add_argument('--at', type=float); ap.add_argument('--png')
    a = ap.parse_args(); f = Film()
    if a.at is not None:
        s, c = surface(a.scale); f.frame(c, a.at); s.write_to_png(a.png); return
    n = int(round(f.tl['duration'] * FPS))
    f0, f1 = (0, n) if not a.frames else map(int, a.frames.split(':')); f1 = min(f1, n)
    w, h = int(W * a.scale), int(H * a.scale)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                           '-color_primaries', 'bt709', '-color_trc', 'bt709', a.out], stdin=subprocess.PIPE)
    s, c = surface(a.scale)
    for k in range(f0, f1):
        c.save(); c.identity_matrix(); c.set_operator(cairo.OPERATOR_SOURCE); rgba(c, (0, 0, 0)); c.paint(); c.restore()
        f.frame(c, k / FPS); s.flush(); ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); ff.wait()

if __name__ == '__main__':
    main()
