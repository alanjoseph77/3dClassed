# React Native, Explained: shared scenes on top of how-it-works/kit/core.py
#   code   : an editor panel that types code in, highlights lines per narration beat, and (optionally) a phone showing the result
#   bullets: a list revealed line by line      diagram: boxes + arrows revealed per beat
#   term   : a terminal with commands          big    : a full-screen statement
# Every scene takes p['steps'] (one entry per narration line in the shot) or reveals one item per line.
import math, re
from core import *

MONO = 'JetBrains Mono'
EDITOR = (0.075, 0.09, 0.13); GUTTER = (0.4, 0.45, 0.55); HL = (0.98, 0.72, 0.2)
SYN = dict(kw=(0.78, 0.55, 1.0), str=(0.6, 0.86, 0.5), com=(0.45, 0.5, 0.6), tag=(0.38, 0.72, 1.0), num=(0.98, 0.62, 0.35),
           comp=(0.98, 0.8, 0.35), prop=(0.55, 0.85, 0.95), punc=(0.7, 0.74, 0.82), txt=(0.92, 0.93, 0.96))
KW = set('import from export default function return const let var if else true false null undefined async await new of in for while try catch'.split())
TOK = re.compile(r"(//.*$)|('[^']*'|\"[^\"]*\"|`[^`]*`)|(</?[A-Za-z][\w.]*|/?>)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_$][\w$]*)(?=\s*=)|([A-Za-z_$][\w$]*)|(\s+)|(.)")

def tokens(line):
    out = []
    for m in TOK.finditer(line):
        com, st, tag, num, prop, word, ws, other = m.groups()
        if com: out.append((com, 'com'))
        elif st: out.append((st, 'str'))
        elif tag: out.append((tag, 'tag'))
        elif num: out.append((num, 'num'))
        elif prop: out.append((prop, 'kw' if prop in KW else 'prop'))
        elif word: out.append((word, 'kw' if word in KW else 'comp' if word[0].isupper() else 'txt'))
        elif ws: out.append((ws, 'txt'))
        else: out.append((other, 'punc'))
    return out

def mono(c, size, bold=False):
    c.select_font_face(MONO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)

def code_panel(c, x, y, w, h, code, t, show_at, hl=None, fname='App.js', a=1.0, dim_other=True):
    """show_at: list (one per line) of the time each line starts typing (None = hidden). hl = (first, last) 1-based."""
    lines = code.split('\n'); n = len(lines)
    mono(c, 30); cw = c.text_extents('M').x_advance
    longest = max(len(l) for l in lines) or 1
    size = min(30, (h - 90) / (n * 1.42), (w - 70) / (longest * cw / 30 + 3.2))
    lh = size * 1.42
    rgba(c, EDITOR, a); rrect(c, x, y, w, h, 22); c.fill()
    for k, col in enumerate(((0.93, 0.35, 0.3), (0.95, 0.75, 0.25), (0.35, 0.8, 0.45))):
        rgba(c, col, a); c.arc(x + 32 + k * 26, y + 30, 8, 0, 2 * math.pi); c.fill()
    mono(c, 22); rgba(c, DIM, a); c.move_to(x + 130, y + 38); c.show_text(fname)
    y0 = y + 70 + size
    if hl:
        hy = y0 + (hl[0] - 1) * lh - size * 1.05
        rgba(c, HL, 0.12 * a); rrect(c, x + 12, hy, w - 24, (hl[1] - hl[0] + 1) * lh + size * 0.15, 10); c.fill()
        rgba(c, HL, a); c.rectangle(x + 12, hy, 6, (hl[1] - hl[0] + 1) * lh + size * 0.15); c.fill()
    for i, line in enumerate(lines):
        st = show_at[i]
        if st is None or t < st: continue
        chars = int((t - st) * 60) if t - st < len(line) / 60 else len(line)
        on = not hl or not dim_other or hl[0] <= i + 1 <= hl[1]
        la = a * (1.0 if on else 0.4)
        yy = y0 + i * lh
        mono(c, size * 0.8); rgba(c, GUTTER, la); c.move_to(x + 28, yy); c.show_text('%2d' % (i + 1))
        mono(c, size); xx = x + 28 + 3.2 * size; left = chars
        for s, kind in tokens(line):
            if left <= 0: break
            s = s[:left]; left -= len(s)
            rgba(c, SYN[kind], la); c.move_to(xx, yy); c.show_text(s); xx += c.text_extents(s).x_advance
        if chars < len(line) and int(t * 3) % 2 == 0:
            rgba(c, INK, la); c.rectangle(xx + 2, yy - size * 0.85, 3, size); c.fill()

# ---------- phone mock ----------
PH_BG = (0.97, 0.97, 0.98); PH_INK = (0.1, 0.11, 0.14); PH_BLUE = (0.16, 0.45, 0.95); PH_DIM = (0.55, 0.57, 0.62)
def phone(c, cx, cy, widgets, a=1.0, t=0.0, sc=1.0):
    W_, H_ = 380 * sc, 780 * sc
    x0, y0 = cx - W_ / 2, cy - H_ / 2
    rgba(c, (0.05, 0.05, 0.07), a); rrect(c, x0 - 14 * sc, y0 - 14 * sc, W_ + 28 * sc, H_ + 28 * sc, 54 * sc); c.fill()
    rgba(c, PH_BG, a); rrect(c, x0, y0, W_, H_, 42 * sc); c.fill()
    rgba(c, (0.05, 0.05, 0.07), a); rrect(c, cx - 60 * sc, y0 + 12 * sc, 120 * sc, 30 * sc, 15 * sc); c.fill()
    c.save(); rrect(c, x0, y0, W_, H_, 42 * sc); c.clip()
    y = y0 + 64 * sc; pad = 24 * sc; inner = W_ - 2 * pad
    for wdg in widgets:
        k = wdg[0]
        if k == 'header':
            rgba(c, (0.92, 0.93, 0.95), a); c.rectangle(x0, y - 10 * sc, W_, 70 * sc); c.fill()
            text(c, wdg[1], cx, y + 36 * sc, 30 * sc, PH_INK, a, 'center'); y += 80 * sc
        elif k == 'text':
            size = (wdg[2] if len(wdg) > 2 else 28) * sc; col = wdg[3] if len(wdg) > 3 else PH_INK
            al = wdg[4] if len(wdg) > 4 else 'left'
            tx = x0 + pad if al == 'left' else cx
            for ln in wdg[1].split('\n'):
                text(c, ln, tx, y + size, size, col, a, al, bold=size > 26 * sc); y += size * 1.35
            y += 10 * sc
        elif k == 'button':
            pressed = len(wdg) > 2 and wdg[2]
            rgba(c, mix(PH_BLUE, (0.05, 0.2, 0.6), 0.4 if pressed else 0), a); rrect(c, x0 + pad, y, inner, 70 * sc, 18 * sc); c.fill()
            text(c, wdg[1], cx, y + 46 * sc, 28 * sc, (1, 1, 1), a, 'center'); y += 90 * sc
        elif k == 'input':
            rgba(c, (1, 1, 1), a); rrect(c, x0 + pad, y, inner, 70 * sc, 14 * sc); c.fill()
            rgba(c, (0.75, 0.77, 0.8), a); c.set_line_width(2 * sc); rrect(c, x0 + pad, y, inner, 70 * sc, 14 * sc); c.stroke()
            val = wdg[1]; ph_ = wdg[2] if len(wdg) > 2 else ''
            text(c, val or ph_, x0 + pad + 18 * sc, y + 46 * sc, 26 * sc, PH_INK if val else PH_DIM, a, bold=False); y += 90 * sc
        elif k == 'item':
            done = len(wdg) > 2 and wdg[2]
            rgba(c, (1, 1, 1), a); rrect(c, x0 + pad, y, inner, 72 * sc, 14 * sc); c.fill()
            rgba(c, GREEN if done else (0.8, 0.82, 0.85), a); c.arc(x0 + pad + 34 * sc, y + 36 * sc, 13 * sc, 0, 2 * math.pi); c.fill()
            text(c, wdg[1], x0 + pad + 64 * sc, y + 46 * sc, 26 * sc, PH_DIM if done else PH_INK, a, bold=False); y += 84 * sc
        elif k == 'card':
            rgba(c, (1, 1, 1), a); rrect(c, x0 + pad, y, inner, 130 * sc, 18 * sc); c.fill()
            rgba(c, wdg[3] if len(wdg) > 3 else PH_BLUE, a); rrect(c, x0 + pad + 18 * sc, y + 18 * sc, 94 * sc, 94 * sc, 14 * sc); c.fill()
            text(c, wdg[1], x0 + pad + 130 * sc, y + 58 * sc, 28 * sc, PH_INK, a)
            text(c, wdg[2], x0 + pad + 130 * sc, y + 96 * sc, 22 * sc, PH_DIM, a, bold=False); y += 146 * sc
        elif k == 'image':
            rgba(c, wdg[2] if len(wdg) > 2 else (0.55, 0.7, 0.9), a); rrect(c, x0 + pad, y, inner, 200 * sc, 18 * sc); c.fill()
            text(c, wdg[1], cx, y + 112 * sc, 26 * sc, (1, 1, 1), a, 'center'); y += 220 * sc
        elif k == 'spacer': y += wdg[1] * sc
        elif k == 'fill':
            cols = wdg[1]; hh = (y0 + H_ - y) / len(cols)
            for i, col in enumerate(cols): rgba(c, col, a); c.rectangle(x0, y + i * hh, W_, hh + 1); c.fill()
            y = y0 + H_
        elif k == 'hrow':
            rgba(c, (1, 1, 1), a); c.rectangle(x0, y - 10 * sc, W_, 84 * sc); c.fill()
            text(c, wdg[1], x0 + pad, y + 46 * sc, 32 * sc, PH_INK, a)
            bw = tw(c, wdg[2], 24 * sc) + 40 * sc
            rgba(c, PH_BLUE, a); rrect(c, x0 + W_ - pad - bw, y + 6 * sc, bw, 52 * sc, 14 * sc); c.fill()
            text(c, wdg[2], x0 + W_ - pad - bw / 2, y + 41 * sc, 24 * sc, (1, 1, 1), a, 'center'); y += 94 * sc
        elif k == 'grid':
            n = wdg[1]; cols = [PH_BLUE, (0.95, 0.45, 0.35), (0.3, 0.7, 0.55), (0.95, 0.7, 0.25)]
            cw_ = (inner - 16 * sc) / 2
            for i in range(n):
                gx = x0 + pad + (i % 2) * (cw_ + 16 * sc); gy = y + (i // 2) * (cw_ + 70 * sc)
                rgba(c, (1, 1, 1), a); rrect(c, gx, gy, cw_, cw_ + 54 * sc, 14 * sc); c.fill()
                rgba(c, cols[i % 4], a); rrect(c, gx + 10 * sc, gy + 10 * sc, cw_ - 20 * sc, cw_ - 20 * sc, 10 * sc); c.fill()
                text(c, 'Item %d' % (i + 1), gx + 14 * sc, gy + cw_ + 30 * sc, 22 * sc, PH_INK, a)
            y += ((n + 1) // 2) * (cw_ + 70 * sc)
        elif k == 'hcards':
            n = wdg[1]; cols = [PH_BLUE, (0.95, 0.45, 0.35), (0.3, 0.7, 0.55), (0.95, 0.7, 0.25)]
            off = wdg[2] if len(wdg) > 2 else 0
            for i in range(n):
                gx = x0 + pad + i * 230 * sc - off * sc
                rgba(c, cols[i % 4], a); rrect(c, gx, y, 210 * sc, 260 * sc, 18 * sc); c.fill()
                text(c, 'Card %d' % (i + 1), gx + 20 * sc, y + 230 * sc, 26 * sc, (1, 1, 1), a)
            y += 280 * sc
        elif k == 'divider':
            rgba(c, (0.82, 0.84, 0.88), a); c.rectangle(x0 + pad, y - 8 * sc, inner, 3 * sc); c.fill(); y += 4 * sc
        elif k == 'flex':
            # ('flex', direction, justify, align, colors)  -- fills the rest of the screen
            _, d, jc, ai, cols = wdg[:5]
            if len(wdg) > 5 and wdg[5] and ai == 'stretch': ai = 'flex-start'
            bx, by, bw, bh = x0 + pad, y, inner, y0 + H_ - 40 * sc - y
            rgba(c, (0.9, 0.91, 0.94), a); rrect(c, bx, by, bw, bh, 14 * sc); c.fill()
            s = 80 * sc; n = len(cols); row = d == 'row'
            main, cross = (bw, bh) if row else (bh, bw)
            free = main - n * s
            if jc == 'flex-start': gaps = [0] + [0] * (n - 1) + [free]
            elif jc == 'flex-end': gaps = [free] + [0] * n
            elif jc == 'center': gaps = [free / 2] + [0] * (n - 1) + [free / 2]
            elif jc == 'space-between': gaps = [0] + [free / max(1, n - 1)] * (n - 1) + [0]
            else: gaps = [free / (n * 2)] + [free / n] * (n - 1) + [free / (n * 2)]   # space-around
            m = gaps[0]
            for i, col in enumerate(cols):
                ext = cross if ai == 'stretch' else s
                cpos = {'flex-start': 0, 'center': (cross - s) / 2, 'flex-end': cross - s, 'stretch': 0}[ai]
                if row: rx, ry, rw, rh = bx + m, by + cpos, s, ext
                else: rx, ry, rw, rh = bx + cpos, by + m, ext, s
                rgba(c, col, a); rrect(c, rx, ry, rw, rh, 10 * sc); c.fill()
                text(c, str(i + 1), rx + rw / 2, ry + rh / 2 + 10 * sc, 28 * sc, (1, 1, 1), a, 'center')
                m += s + (gaps[i + 1] if i + 1 < len(gaps) else 0)
            y = by + bh
    c.restore()

# ---------- scenes ----------
def steps_of(p, n):
    st = p.get('steps', [{}]); st = list(st) + [st[-1]] * max(0, n - len(st)); return st

def d_code(c, t, dur, p):
    """p: title, code, fname, steps=[{show:n lines, hl:(a,b), note:'...', screen:[widgets]}], phone=True"""
    bg(c); b = p['beats'] + [dur] * 12
    steps = steps_of(p, len(p['beats']))
    k = max(0, sum(1 for x in p['beats'] if t >= x) - 1); stp = steps[k]
    heading(c, p['title'], t, p.get('sub'))
    lines = p['code'].split('\n'); n = len(lines)
    show_at = [None] * n; prev = 0
    for j, s in enumerate(steps[:len(p['beats'])]):
        upto = s.get('show', n if j == 0 and 'show' not in s else prev); upto = max(upto, prev)
        t0 = b[j] + (0.3 if j else 0.6); typed = 0
        for i in range(prev, upto):
            show_at[i] = (t0 + typed / 60) if p.get('typed', True) else 0.0; typed += len(lines[i]) + 4
        prev = upto
    has_phone = p.get('phone', True)
    w = 1120 if has_phone else 1700
    code_panel(c, 100, 270, w, 650, p['code'], t, show_at, stp.get('hl'), p.get('fname', 'App.js'))
    if has_phone:
        scr = p.get('screen')
        for s_ in steps[:k + 1]:
            if 'screen' in s_: scr = s_['screen']
        if scr is not None: phone(c, 1520, 592, scr, ph(t, 0.3, 0.4), t, 0.85)
    note = stp.get('note')
    if note:
        a = ph(t, b[k] + 0.4, 0.3)
        pill(c, note, 100 + w - 24, 300, 26, (0.1, 0.07, 0), HL, a, 'right')

def d_bullets(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 12
    heading(c, p['title'], t, p.get('sub'))
    items = p['items']; at = p.get('at', list(range(len(items))))
    hgt = min(120, 620 / max(1, len(items)))
    for k, it in enumerate(items):
        h, s = (it, '') if isinstance(it, str) else it
        a = ph(t, b[min(at[k], len(b) - 1)] + 0.2 + (0.5 * k if p.get('stagger') else 0), 0.35); y = 340 + k * hgt
        col = p.get('cols', [HL, BLUE, GREEN, (0.78, 0.55, 1.0), RED, INK, HL, BLUE])[k % 8]
        rrect(c, 140, y - hgt * 0.42, 1640, hgt * 0.8, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.arc(190, y, 13, 0, 2 * math.pi); c.fill()
        text(c, h, 230, y + 14, min(44, hgt * 0.38), col, a, disp=True)
        if s: text(c, s, p.get('subx', 860), y + 13, min(36, hgt * 0.32), INK, a, bold=False)
    if p.get('foot'): pill(c, p['foot'], W / 2, 900, 30, (0.1, 0.07, 0), HL, ph(t, b[p.get('foot_at', 0)] + 0.4, 0.4), 'center')

def d_diagram(c, t, dur, p):
    """nodes: {id: (x, y, label, color, at)}  edges: [(a, b, label, at)]   at = beat index"""
    bg(c); b = p['beats'] + [dur] * 12
    heading(c, p['title'], t, p.get('sub'))
    for (u, v, lab, at) in p.get('edges', []):
        a = ph(t, b[at] + 0.4, 0.4)
        if a <= 0: continue
        x0, y0 = p['nodes'][u][:2]; x1, y1 = p['nodes'][v][:2]
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        sx, sy, ex, ey = x0 + ux * 120, y0 + uy * 60, x1 - ux * 120, y1 - uy * 60
        arrow(c, sx, sy, ex, ey, DIM, 4, 16, a)
        if lab:
            mx, my = (sx + ex) / 2, (sy + ey) / 2
            pill(c, lab, mx, my - 30 if abs(uy) < 0.5 else my, 24, INK, (0.2, 0.22, 0.3), a, 'center')
    for nid, (x, y, lab, col, at) in p['nodes'].items():
        a = ph(t, b[at] + 0.2, 0.4)
        if a <= 0: continue
        ls = lab.split('\n'); nl = len(ls)
        w = max(220, tw(c, ls[0], 36) + 60, *[tw(c, l, 28, bold=False) + 60 for l in ls[1:]]); h = 74 + 42 * (nl - 1)
        rrect(c, x - w / 2, y - h / 2, w, h, 20); rgba(c, PANEL, a); c.fill()
        rgba(c, col, a); c.set_line_width(4); rrect(c, x - w / 2, y - h / 2, w, h, 20); c.stroke()
        for j, ln in enumerate(lab.split('\n')):
            text(c, ln, x, y + 13 - 21 * (nl - 1) + 42 * j, 36 if j == 0 else 28, col if j == 0 else DIM, a, 'center', bold=j == 0)
    nt = p.get('notes', {})
    cur = [at for at in nt if t > b[at]]
    if cur:
        at = max(cur); pill(c, nt[at], W / 2, 900, 32, (0.1, 0.07, 0), HL, ph(t, b[at] + 0.4, 0.4), 'center')

def d_term(c, t, dur, p):
    """cmds: [(beat, '$ command', ['output', ...])]"""
    bg(c); b = p['beats'] + [dur] * 12
    heading(c, p['title'], t, p.get('sub'))
    x, y, w, h = 160, 290, 1600, 620
    rgba(c, (0.03, 0.035, 0.05)); rrect(c, x, y, w, h, 22); c.fill()
    mono(c, 22); rgba(c, DIM); c.move_to(x + 30, y + 40); c.show_text('terminal')
    yy = y + 110
    for (at, cmd, outs) in p['cmds']:
        t0 = b[at] + 0.4
        if t < t0: break
        n = int((t - t0) * 30)
        mono(c, 34, True); rgba(c, GREEN); c.move_to(x + 40, yy); c.show_text(cmd[:n]); yy += 56
        if n >= len(cmd):
            for j, o in enumerate(outs):
                if t > t0 + len(cmd) / 30 + 0.4 + j * 0.3:
                    mono(c, 28); rgba(c, DIM); c.move_to(x + 40, yy); c.show_text(o); yy += 46
        yy += 16

def d_big(c, t, dur, p):
    bg(c, (0.04, 0.05, 0.08)); b = p['beats'] + [dur] * 4
    pairs = p['pages']   # one (line1, line2) per beat
    k = max(0, min(len(pairs) - 1, sum(1 for x in p['beats'] if t >= x) - 1))
    l1, l2 = pairs[k]; t0 = b[k]
    text(c, l1, W / 2, 480, 90, INK, ph(t, t0 + 0.2, 0.4), 'center', disp=True)
    text(c, l2, W / 2, 610, 104, p.get('col', HL), ph(t, t0 + 0.8, 0.4), 'center', disp=True)

def d_compare(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 8
    heading(c, p['title'], t, p.get('sub'))
    at = p.get('at', list(range(len(p['cols']))))
    for k, (h, items, col) in enumerate(p['cols']):
        a = ph(t, b[min(at[k], len(b) - 1)] + 0.3, 0.4); x = 160 + k * 820
        rrect(c, x, 300, 780, 560, 30); rgba(c, PANEL, a); c.fill()
        text(c, h, x + 40, 380, 50, col, a, disp=True)
        for j, s in enumerate(items): text(c, s, x + 40, 470 + j * 70, 36, INK, a, bold=False)

def series_card(num, topic):
    def d(c, t, dur, p):
        bg(c, (0.04, 0.05, 0.08)); a = ph(t, 0.2, 0.4)
        text(c, 'REACT NATIVE, EXPLAINED', W / 2, 460, 96, INK, a, 'center', disp=True)
        pill(c, 'EPISODE %d · %s' % (num, topic.upper()), W / 2, 580, 44, (0.1, 0.07, 0), AMBER, ph(t, 0.6, 0.4), 'center')
    return d

RN_DRAW = dict(code=d_code, bullets=d_bullets, diagram=d_diagram, term=d_term, big=d_big, compare=d_compare)

def rn_cues(shots):
    out = []
    for s in shots:
        t0, b, k, p = s['start'], s['p']['beats'] + [s['dur']] * 12, s['kind'], s['p']
        if k == 'code':
            out += [(t0 + 0.6 + i * 0.12, 'type', 0.12) for i in range(min(40, int(len(p['code']) / 5.4)))][:40]
        if k == 'compare': out += [(t0 + b[min(a, len(b) - 1)] + 0.3, 'pop', 0.45) for a in p.get('at', range(len(p['cols'])))]
        if k in ('bullets',): out += [(t0 + b[min(a, len(b) - 1)] + 0.2, 'pop', 0.45) for a in p.get('at', range(len(p['items'])))]
        if k == 'diagram': out += [(t0 + b[a] + 0.2, 'pop', 0.4) for a in sorted(set(v[4] for v in p['nodes'].values()))]
        if k == 'term': out += [(t0 + b[a] + 0.4 + i * 0.1, 'type', 0.1) for (a, cmd, _) in p['cmds'] for i in range(0, len(cmd), 3)]
        if k == 'big': out += [(t0 + b[i] + 0.8, 'thud', 0.5) for i in range(len(p['pages']))]
        if k in ('series', 'endcard', 'nextup'): out += [(t0 + 0.2, 'chime', 0.6)]
        if k == 'choices': out += [(t0 + 0.6 + i * 0.6, 'pop', 0.6) for i in range(3)]
    return out
