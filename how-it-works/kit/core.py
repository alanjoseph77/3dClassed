# How It Works kit: shared drawing helpers, timeline plan, captions, chips and the frame loop.
# An episode folder holds lines.py (narration), episode.py (SPEC shot list + DRAW diagrams + CUES for sound), stills/ (optional).
import argparse, math, os, subprocess, sys
import cairo, numpy as np
from PIL import Image

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get('EP', '.')   # episode folder, set by load_episode()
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
        im = Image.open(os.path.join(EP, 'stills', name + '.jpg')).convert('RGBA')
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


def d_choices(c, t, dur, p):
    bg(c); heading(c, p.get('title', 'What should I explain next?'), t)
    cols = (BLUE, GREEN, AMBER)
    for k, s in enumerate(p['opts']):
        a = ph(t, 0.6 + k * 0.6, 0.35); sc = back((t - 0.6 - k * 0.6) / 0.45); x = 400 + k * 560
        c.save(); c.translate(x, 580); c.scale(sc, sc)
        rrect(c, -250, -200, 500, 400, 34); rgba(c, PANEL, a); c.fill()
        rgba(c, cols[k], a); c.arc(0, -60, 70, 0, 2 * math.pi); c.fill()
        text(c, 'ABC'[k], 0, -35, 70, BG, a, 'center', disp=True)
        for j, ln in enumerate(s.split('\n')): text(c, ln, 0, 90 + j * 52, 42, INK, a, 'center', disp=True)
        c.restore()
    text(c, 'drop it in the comments', W / 2, 900, 38, DIM, ph(t, 2.4, 0.4), 'center', bold=False)

def d_nextup(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08))
    a = ph(t, 0.2, 0.4); sc = back((t - 0.2) / 0.5)
    pill(c, 'NEXT EPISODE', W / 2, 330, 40, (0.1, 0.07, 0), AMBER, a, 'center')
    c.save(); c.translate(W / 2, 560); c.scale(sc, sc)
    lines_ = p['text'].split('\n'); w = max(tw(c, l, 84, disp=True) for l in lines_) + 140
    rrect(c, -w / 2, -150, w, 120 + 100 * len(lines_), 40); rgba(c, PANEL, a); c.fill()
    for j, l in enumerate(lines_): text(c, l, 0, -40 + j * 100, 84, INK, a, 'center', disp=True)
    c.restore()

def d_title(c, t, dur, p, words=('', '', '')):
    bg(c, (0.04, 0.05, 0.08))
    a = ph(t, 0.1, 0.5)
    text(c, words[0], W / 2, H / 2 - 70 + 20 * (1 - a), 110, INK, a, 'center', disp=True)
    text(c, words[1], W / 2, H / 2 + 60 + 20 * (1 - a), 140, AMBER, ph(t, 0.3, 0.5), 'center', disp=True)
    text(c, words[2], W / 2, H / 2 + 140, 44, INK, ph(t, 0.6, 0.5), 'center', bold=False)

def d_endcard(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08))
    a = ph(t, 0.2, 0.4); sc = back((t - 0.2) / 0.5)
    c.save(); c.translate(W / 2, 400); c.scale(sc, sc)
    rrect(c, -200, -70, 400, 140, 70); rgba(c, RED, a); c.fill()
    text(c, 'SUBSCRIBE', 0, 20, 56, INK, a, 'center', disp=True); c.restore()
    text(c, p.get('line1', 'Thanks for watching'), W / 2, 640, 90, INK, ph(t, 0.5, 0.4), 'center', disp=True)
    text(c, p.get('line2', 'see you in the next one'), W / 2, 720, 40, DIM, ph(t, 0.9, 0.4), 'center', bold=False)

# ---------- plan: shot list -> timed shots ----------
import json, importlib
def load_episode(ep):
    global EP
    EP = os.path.abspath(ep); sys.path.insert(0, EP)
    lines = importlib.import_module('lines'); epi = importlib.import_module('episode')
    tl = json.load(open(os.path.join(EP, 'build', 'timeline.json'))); L = tl['lines']
    shots = []
    for a, b, kind, p in epi.SPEC:
        shots.append(dict(a=a, b=b, kind=kind, p=dict(p), start=0.0 if a == 0 else L[a]['start'] - 0.15, sec=L[a]['sec']))
    nh = sum(1 for l in L if l['sec'] == 'hook'); hi = next(i for i, s in enumerate(shots) if s['a'] >= nh)
    shots.insert(hi, dict(a=None, b=None, kind='title', p={}, start=L[nh - 1]['end'] + 0.1, sec='title'))
    for i, s in enumerate(shots):
        s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else tl['duration']
        s['dur'] = s['end'] - s['start']
        s['p']['beats'] = [L[k]['start'] - s['start'] for k in range(s['a'], s['b'] + 1)] if s['a'] is not None else [0.0]
    draw = dict(still=d_still, comment=d_comment, choices=d_choices, endcard=d_endcard, nextup=d_nextup,
                title=lambda c, t, d, p: d_title(c, t, d, p, lines.TITLE))
    draw.update(epi.DRAW)
    return tl, shots, lines, epi, draw

# ---------- overlays: section chip, progress, captions ----------
def chunks(text_, n=42):
    words = text_.split(); out = []; cur = ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: out.append(cur)
    return out

class Film:
    def __init__(self, ep):
        self.tl, self.shots, self.lines, self.epi, self.draw = load_episode(ep)
        self.caps = []
        for L in self.tl['lines']:
            tx = L['text']
            for a, b in getattr(self.epi, 'CAPTION_SUBS', []): tx = tx.replace(a, b)
            cs = chunks(tx); tot = sum(len(x) for x in cs); t = L['start']
            for s in cs:
                d = (L['end'] - L['start']) * len(s) / tot; self.caps.append((t, t + d, s)); t += d
        self.secs = self.tl['sections']

    def shot_at(self, t):
        for i, s in enumerate(self.shots):
            if s['start'] <= t < s['end']: return i
        return len(self.shots) - 1

    def draw_shot(self, c, i, t):
        s = self.shots[i]; c.save(); self.draw[s['kind']](c, t - s['start'], s['dur'], s['p']); c.restore()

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
            pill(c, self.lines.SECTIONS[sec].upper(), 60 - 30 * (1 - a), 70, 26, (0.1, 0.07, 0), AMBER, a)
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
    ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--frames', default=None); ap.add_argument('--out'); ap.add_argument('--at', type=float); ap.add_argument('--png')
    a = ap.parse_args(); f = Film(a.ep)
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
