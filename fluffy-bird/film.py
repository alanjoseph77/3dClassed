"""Fluffy: a round chick tries to fly off its branch, drops into the bush, and a gust that carries the dandelion
seeds puffs up its fluff and carries it too. Picture renderer (pycairo), 1080x1920 design space, any output size.
    python3 film.py still T out.png [width]       one frame
    python3 film.py frames out_dir width fps      every frame of the film as PNG (4 processes)
"""
import math, sys, os, random
import cairo

W0, H0 = 1080, 1920           # design space
DUR = 16.0
BRANCH_Y = 980                # top of the branch where the chick sits
BUSH = (560, 1610)            # bush centre
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def hexc(h, a=1.0): h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

# ---------------------------------------------------------------- the story, as a function of time
def chick_state(t):
    """Where the chick is and what it is doing. Returns dict: x, y (centre), r (fluff radius), puff, sx, sy (squash),
    rot, flap (wing angle), eyes ('open'|'blink'|'wide'|'happy'|'dizzy'|'look'), look (gaze dx, dy), legs"""
    x0, y0 = 600, BRANCH_Y - 86
    s = dict(x=x0, y=y0, r=92, puff=1.0, sx=1.0, sy=1.0, rot=0.0, flap=0.15, eyes='open', look=(0.0, 0.0), legs=1.0, mouth='closed')
    # 0-1.6 the sparrow zips past: eyes follow it right to left
    if t < 1.6:
        s['look'] = (lerp(0.9, -0.9, smooth(seg(t, 0.15, 1.3))), -0.5)
        if 1.35 < t < 1.5: s['eyes'] = 'blink'
    # 1.6-3.2 determined: crouch and wiggle the stubby wings
    elif t < 3.2:
        c = smooth(seg(t, 1.7, 2.3)) * (1 - smooth(seg(t, 3.0, 3.2)))
        s['sx'], s['sy'] = 1 + 0.12 * c, 1 - 0.14 * c; s['y'] = y0 + 10 * c
        s['look'] = (0.0, -0.6); s['mouth'] = 'set'
        if t > 2.2: s['flap'] = 0.35 + 0.35 * math.sin((t - 2.2) * 2 * math.pi * 7)
    # 3.2-4.3 jump, flap furiously, hang in the air
    elif t < 4.3:
        u = seg(t, 3.2, 3.62); s['y'] = y0 - 150 * ease_out(u)
        st = 1 - smooth(seg(t, 3.2, 3.5)) * 0.0; void = st
        s['sx'], s['sy'] = (0.9, 1.12) if t < 3.45 else (1.0, 1.0)
        s['flap'] = 0.55 + 0.6 * math.sin((t - 3.2) * 2 * math.pi * 11)
        s['y'] += math.sin((t - 3.2) * 2 * math.pi * 11) * 3
        s['look'] = (0.0, -0.2) if t < 3.9 else (0.0, 0.9)
        s['eyes'] = 'open' if t < 3.95 else 'wide'; s['mouth'] = 'set' if t < 3.95 else 'o'
    # 4.3-5.0 the drop into the bush
    elif t < 5.0:
        u = seg(t, 4.3, 5.0); s['y'] = lerp(y0 - 150, BUSH[1] - 70, ease_in(u)); s['x'] = lerp(x0, BUSH[0], u)
        s['sx'], s['sy'] = 0.9, 1.15; s['flap'] = 1.1 + 0.25 * math.sin(t * 60); s['eyes'] = 'wide'; s['mouth'] = 'o'; s['look'] = (0, 1)
        s['rot'] = 0.15 * u
    # 5.0-7.0 lands in the bush, bounces, dazed and sad
    elif t < 7.0:
        u = t - 5.0; b = abs(math.sin(u * 7.5)) * math.exp(-u * 4.5) * 90
        s['x'], s['y'] = BUSH[0], BUSH[1] - 70 - b
        k = math.exp(-u * 6) * math.cos(u * 22); s['sx'], s['sy'] = 1 + 0.22 * k, 1 - 0.22 * k
        s['eyes'] = 'dizzy' if u < 1.0 else 'open'; s['flap'] = 0.05; s['rot'] = 0.15 * math.exp(-u * 3)
        s['look'] = (0.0, 0.5) if u > 1.0 else (0, 0); s['mouth'] = 'sad' if u > 1.0 else 'o'; s['legs'] = 0.0
    # 7.0-9.4 the gust: seeds lift, the chick watches them go up, then its fluff puffs out
    elif t < 9.4:
        s['x'], s['y'] = BUSH[0], BUSH[1] - 70; s['legs'] = 0.0; s['flap'] = 0.05
        s['look'] = (lerp(0.6, 0.0, smooth(seg(t, 7.2, 8.6))), lerp(0.2, -1.0, smooth(seg(t, 7.2, 8.6))))
        p = smooth(seg(t, 8.5, 9.3)); s['puff'] = 1 + 0.55 * p + 0.04 * math.sin(t * 30) * p
        s['eyes'] = 'wide' if t > 8.6 else 'open'; s['mouth'] = 'o' if t > 8.6 else 'closed'
    # 9.4-12.2 lifted out of the bush like a dandelion seed, drifting up and turning
    elif t < 12.2:
        u = seg(t, 9.4, 12.2); s['puff'] = 1.55 + 0.03 * math.sin(t * 9)
        s['x'] = BUSH[0] + 60 * math.sin(u * 2.6) + 90 * u; s['y'] = (BUSH[1] - 70) - 1500 * smooth(u) ** 1.1
        s['rot'] = 0.25 * math.sin(u * 7); s['legs'] = 1.0; s['flap'] = 0.2
        s['eyes'] = 'wide' if t < 10.6 else 'happy'; s['mouth'] = 'o' if t < 10.6 else 'smile'; s['look'] = (0.0, 0.6) if t < 10.6 else (0, 0)
    # 12.2-16 flying for real now, fluff settling, flapping in rhythm beside the sparrow, off towards the sun
    else:
        u = seg(t, 12.2, 16.0); s['puff'] = lerp(1.55, 1.15, smooth(seg(t, 12.2, 13.5)))
        s['x'] = lerp(BUSH[0] + 90, 820, smooth(u)); s['y'] = lerp(BUSH[1] - 1570, BUSH[1] - 2300, smooth(u)) + 18 * math.sin(t * 2 * math.pi * 1.6)
        s['flap'] = 0.45 + 0.55 * math.sin((t - 12.2) * 2 * math.pi * 3.2); s['rot'] = -0.12; s['eyes'] = 'happy'; s['mouth'] = 'smile'; s['legs'] = 0.4
        s['r'] = 92 * lerp(1.0, 0.6, smooth(seg(t, 13.8, 16)))
    return s

def camera_y(t):
    """World y at the top of the frame (the camera rises with the chick at the end)."""
    up = smooth(seg(t, 9.8, 13.4)); return -1650 * up

def lens(t):
    """Camera zoom and the point (in pre-zoom screen space) kept at the frame centre: close on the branch, back for the
    fall, close on the bush, then following the chick up."""
    s = chick_state(t); cy = camera_y(t); chick = (s['x'], s['y'] - cy - 40)
    keys = [(0.0, 1.6, (610, 860)), (4.15, 1.6, (610, 880)), (4.75, 1.05, (560, 1260)), (5.3, 1.45, (560, 1430)), (8.4, 1.45, (560, 1430)), (9.3, 1.3, (560, 1350))]
    if t < 9.3:
        for (t0, z0, f0), (t1, z1, f1) in zip(keys, keys[1:]):
            if t <= t1: u = smooth(seg(t, t0, t1)); return lerp(z0, z1, u), (lerp(f0[0], f1[0], u), lerp(f0[1], f1[1], u))
    z = lerp(1.3, 1.05, smooth(seg(t, 9.3, 16))); k = smooth(seg(t, 9.3, 10.6))
    fx, fy = lerp(560, chick[0], k), lerp(1350, chick[1], k)
    hw, hh = 540 / z, 960 / z                                   # keep the frame inside the painted world
    return z, (clamp(fx, hw - 20, 1100 - hw), clamp(fy, hh - 600 if t > 10 else hh, 1900 - hh))

def sparrow_state(t):
    if t < 1.6: u = seg(t, 0.0, 1.5); return dict(x=lerp(930, -180, u), y=lerp(640, 520, u) + 30 * math.sin(u * 9), flap=math.sin(t * 2 * math.pi * 9), s=1.0, dir=-1)
    if t > 12.0: u = seg(t, 12.0, 16.0); return dict(x=lerp(-200, 940, smooth(u)), y=BUSH[1] - 1700 - 760 * smooth(u) + 25 * math.sin(t * 7), flap=math.sin(t * 2 * math.pi * 6), s=0.85, dir=1)
    return None

def wind(t):
    """Gust strength 0..1."""
    return smooth(seg(t, 6.9, 7.8)) * (1 - 0.55 * smooth(seg(t, 12.5, 15.5)))

# ---------------------------------------------------------------- scenery
R = random.Random(7)
CLOUDS = [(R.uniform(-100, 1180), R.uniform(-2400, 300), R.uniform(130, 260), R.uniform(0.2, 0.6)) for _ in range(12)]
LEAF_CLUSTERS = [(R.uniform(-80, 420), R.uniform(150, 1200), R.uniform(90, 170)) for _ in range(16)] + [(R.uniform(250, 760), R.uniform(820, 950), R.uniform(55, 85)) for _ in range(6)]
CROWN = [(R.uniform(-60, 460), R.uniform(-420, 120), R.uniform(110, 190)) for _ in range(14)]
CROWN_DOTS = [[(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0.25, 0.5), R.choice(['#5f8f3a', '#6fa043', '#80b04d', '#4f7d32'])) for _ in range(30)] for _ in range(14)]
LEAF_DOTS = [[(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0.25, 0.5), R.choice(['#5f8f3a', '#6fa043', '#80b04d', '#4f7d32'])) for _ in range(26)] for _ in LEAF_CLUSTERS]
BUSH_DOTS = [(R.uniform(-1, 1), R.uniform(-0.7, 0.55), R.uniform(30, 58), R.choice(['#4f7d32', '#5f8f3a', '#6c9c41', '#3f6b2a'])) for _ in range(90)]
GRASS = [(R.uniform(-40, 1120), R.uniform(10, 50), R.uniform(-0.3, 0.3), R.choice(['#6c9c41', '#7fae4c', '#5c8a36'])) for _ in range(220)]
DANDELIONS = [(150, 1800), (900, 1790), (990, 1825), (290, 1835)]
SEEDS = [(R.choice(DANDELIONS), R.uniform(0, 1), R.uniform(0.0, 1.3), R.uniform(-1, 1)) for _ in range(46)]
STREAKS = [(R.uniform(-300, 1080), R.uniform(-2200, 1900), R.uniform(200, 420), R.uniform(0, 6.28)) for _ in range(40)]
FUR = [(R.uniform(0, 2 * math.pi), R.uniform(0.62, 0.97), R.uniform(0.28, 0.5), R.uniform(-0.35, 0.35), R.randint(0, 2), R.uniform(0, 6.28)) for _ in range(900)]

def bg(ctx, t, cy):
    # sky: deep blue at the top of the world down to a warm dawn near the ground
    g = cairo.LinearGradient(0, -2600 - cy, 0, 1920 - cy)
    for o, c in [(0.0, '#4f86c6'), (0.45, '#8fc0ea'), (0.78, '#f8d9b8'), (1.0, '#fde8c8')]: g.add_color_stop_rgba(o, *hexc(c))
    ctx.set_source(g); ctx.paint()
    # the sun, up and to the right (where the chick goes)
    sx, sy = 840, 250 + (cy + 1650) * 0.95
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 520)
    rg.add_color_stop_rgba(0, 1, 1, 0.9, 1); rg.add_color_stop_rgba(0.11, 1, 0.94, 0.62, 1); rg.add_color_stop_rgba(0.125, 1, 0.88, 0.5, 0.55); rg.add_color_stop_rgba(0.35, 1, 0.85, 0.55, 0.22); rg.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
    ctx.set_source(rg); ctx.arc(sx, sy, 520, 0, 2 * math.pi); ctx.fill()
    # clouds (slow drift, gentle parallax)
    for (x, y, r, sp) in CLOUDS:
        xx = (x + t * 12 * sp + 1400) % 1500 - 200; yy = y - cy * 0.6
        ctx.set_source_rgba(1, 1, 1, 0.75)
        for dx, dy, k in [(-0.6, 0.1, 0.55), (0, 0, 0.75), (0.6, 0.12, 0.55), (0.25, -0.25, 0.5), (-0.3, -0.2, 0.45)]:
            ctx.arc(xx + dx * r, yy + dy * r, r * k, 0, 2 * math.pi); ctx.fill()
    # far hills (parallax)
    for k, (col, base, amp) in enumerate([('#a9c9a0', 1450, 90), ('#8fb986', 1560, 70)]):
        ctx.set_source_rgba(*hexc(col)); ctx.move_to(-10, 2000)
        for x in range(-10, 1100, 20): ctx.line_to(x, base - cy * (0.3 + k * 0.15) - amp * (0.5 + 0.5 * math.sin(x / 210 + k * 2)))
        ctx.line_to(1100, 2000); ctx.close_path(); ctx.fill()

def ground(ctx, t, cy):
    w = wind(t)
    ctx.set_source_rgba(*hexc('#7fae4c')); ctx.rectangle(-10, 1830 - cy, 1100, 400); ctx.fill()
    for (x, h, lean, col) in GRASS:
        sway = lean + 0.5 * w * (0.8 + 0.2 * math.sin(t * 6 + x)) + 0.08 * math.sin(t * 2 + x / 40)
        ctx.set_source_rgba(*hexc(col)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, 1850 - cy); ctx.curve_to(x, 1850 - h * 0.5 - cy, x + sway * h * 0.5, 1850 - h * 0.8 - cy, x + sway * h, 1850 - h - cy); ctx.stroke()
    # dandelion clocks: full heads until the gust blows the seeds off
    for (dx, dy) in DANDELIONS:
        ctx.set_source_rgba(*hexc('#6c9c41')); ctx.set_line_width(4); ctx.move_to(dx, dy + 40 - cy); ctx.line_to(dx + 6 * w, dy - cy); ctx.stroke()
        left = 1 - smooth(seg(t, 7.0, 8.4))
        n = int(28 * left)
        for i in range(n):
            a = i / 28 * 2 * math.pi; ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(1.6)
            ctx.move_to(dx + 6 * w, dy - cy); ctx.line_to(dx + 6 * w + math.cos(a) * 26, dy - cy + math.sin(a) * 26); ctx.stroke()
            ctx.arc(dx + 6 * w + math.cos(a) * 26, dy - cy + math.sin(a) * 26, 3, 0, 6.3); ctx.fill()
        ctx.set_source_rgba(*hexc('#c9b98a')); ctx.arc(dx + 6 * w, dy - cy, 6, 0, 6.3); ctx.fill()

def tree(ctx, t, cy):
    w = wind(t)
    # trunk and branch
    ctx.set_source_rgba(*hexc('#7a5536'))
    ctx.move_to(-40, 2000 - cy); ctx.curve_to(60, 1500 - cy, 40, 800 - cy, 90, -150 - cy); ctx.line_to(240, -150 - cy); ctx.curve_to(220, 800 - cy, 230, 1500 - cy, 300, 2000 - cy); ctx.close_path(); ctx.fill()
    bend = 6 * math.sin(t * 1.3) + 10 * w * math.sin(t * 5)
    ctx.move_to(200, BRANCH_Y + 50 - cy); ctx.curve_to(400, BRANCH_Y + 10 - cy, 600, BRANCH_Y + bend - cy, 820, BRANCH_Y - 20 + bend - cy)
    ctx.line_to(826, BRANCH_Y + 8 + bend - cy); ctx.curve_to(600, BRANCH_Y + 34 + bend - cy, 400, BRANCH_Y + 40 - cy, 200, BRANCH_Y + 110 - cy); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*hexc('#5e402a', 0.6)); ctx.set_line_width(3)
    for k in range(6): ctx.move_to(90 + k * 25, 1900 - cy); ctx.curve_to(100 + k * 25, 1500 - cy, 90 + k * 25, 900 - cy, 120 + k * 22, 300 - cy); ctx.stroke()
    # leaf clusters (the crown first, then the clusters along the trunk)
    for (x, y, r), dots in list(zip(CROWN, CROWN_DOTS)) + list(zip(LEAF_CLUSTERS, LEAF_DOTS)):
        sway = 6 * math.sin(t * 1.5 + x) + 14 * w * math.sin(t * 6 + y)
        for (dx, dy, k, col) in dots:
            ctx.set_source_rgba(*hexc(col)); ctx.save(); ctx.translate(x + dx * r + sway, y + dy * r * 0.8 - cy); ctx.rotate(dx * 2 + 0.1 * math.sin(t * 3 + dy)); ctx.scale(1, 0.62)
            ctx.arc(0, 0, r * k * 0.55, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def bush(ctx, t, cy, front):
    """The bush, drawn in two halves: the back half behind the chick, the front half over its lower body."""
    w = wind(t); hit = math.exp(-max(0, t - 5.0) * 4) * (t > 5.0)
    bx, by = BUSH
    for (dx, dy, r, col) in BUSH_DOTS:
        if (dy > 0.05) != front: continue
        jig = 10 * hit * math.sin(t * 40 + dx * 9) + 6 * w * math.sin(t * 5 + dx * 5)
        ctx.set_source_rgba(*hexc(col)); ctx.arc(bx + dx * 260 + jig, by + dy * 170 - cy, r, 0, 2 * math.pi); ctx.fill()
    if front:   # leaves knocked out by the landing
        for i in range(14):
            u = t - 5.0
            if u < 0 or u > 2.2: continue
            a = -math.pi / 2 + (i - 7) * 0.22; sp = 420 + 30 * (i % 4)
            x = bx + math.cos(a) * sp * u + 40 * math.sin(u * 5 + i); y = by - 60 + math.sin(a) * sp * u + 380 * u * u
            ctx.save(); ctx.translate(x, y - cy); ctx.rotate(u * 6 + i); ctx.scale(1, 0.5); ctx.set_source_rgba(*hexc(['#6fa043', '#80b04d', '#4f7d32'][i % 3], clamp(2.2 - u)))
            ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def seeds(ctx, t, cy):
    w = wind(t)
    for (src, phase, delay, side) in SEEDS:
        u = t - 7.0 - delay
        if u <= 0: continue
        sx, sy = src
        x = sx + 120 * u * (1 + side * 0.4) + 50 * math.sin(u * 2 + phase * 6) + side * 140 * u
        y = sy - 330 * u - 40 * u * u + 30 * math.sin(u * 3 + phase * 4)
        if y - cy < -60 or u > 9: continue
        ctx.save(); ctx.translate(x, y - cy); ctx.rotate(0.4 * math.sin(u * 2 + phase * 5)); ctx.scale(1.5, 1.5); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.set_line_width(1.6)
        ctx.move_to(0, 0); ctx.line_to(0, 22); ctx.stroke()
        for k in range(9): a = -math.pi / 2 + (k - 4) * 0.32; ctx.move_to(0, 0); ctx.line_to(math.cos(a) * 15, math.sin(a) * 15); ctx.stroke()
        ctx.set_source_rgba(*hexc('#8a7a50')); ctx.arc(0, 23, 2.6, 0, 6.3); ctx.fill(); ctx.restore()
    if w > 0.02:   # wind streaks
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for (x, y, L, ph) in STREAKS:
            xx = (x + t * 900 + ph * 100) % 1600 - 300; yy = y - cy * 0.9 + 20 * math.sin(t * 2 + ph)
            a = 0.22 * w * (0.5 + 0.5 * math.sin(t * 3 + ph))
            ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(4)
            ctx.move_to(xx, yy); ctx.curve_to(xx + L * 0.3, yy - 18, xx + L * 0.7, yy + 18, xx + L, yy - 6); ctx.stroke()

def sparrow(ctx, t, cy):
    s = sparrow_state(t)
    if not s: return
    ctx.save(); ctx.translate(s['x'], s['y'] - cy); ctx.scale(s['dir'] * s['s'], s['s'])
    ctx.set_source_rgba(*hexc('#8a5a3a')); ctx.save(); ctx.scale(1.5, 1); ctx.arc(0, 0, 26, 0, 6.3); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*hexc('#e9d3b0')); ctx.save(); ctx.translate(8, 8); ctx.scale(1.3, 0.8); ctx.arc(0, 0, 18, 0, 6.3); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*hexc('#8a5a3a')); ctx.arc(34, -14, 17, 0, 6.3); ctx.fill()
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1); ctx.arc(40, -18, 3.5, 0, 6.3); ctx.fill()
    ctx.set_source_rgba(*hexc('#e0a23a')); ctx.move_to(50, -14); ctx.line_to(64, -10); ctx.line_to(50, -7); ctx.fill()
    ctx.set_source_rgba(*hexc('#6e4529')); ctx.move_to(-34, -4); ctx.line_to(-66, -16); ctx.line_to(-62, 6); ctx.fill()
    f = s['flap']; ctx.set_source_rgba(*hexc('#6e4529')); ctx.move_to(-6, -6); ctx.curve_to(-10, -40 * f - 10, -40, -70 * f - 10, -40, -60 * f); ctx.curve_to(-20, -30 * f, -2, -10, 10, -4); ctx.fill()
    ctx.restore()

def feather(ctx, t, cy):
    """One feather knocked loose on landing drifts down; another drifts past at the end."""
    for (t0, x0, y0) in [(5.05, BUSH[0] + 40, BUSH[1] - 120), (13.6, 760, -560)]:
        u = t - t0
        if u < 0 or u > 4: continue
        x = x0 + 60 * math.sin(u * 2.4) + (0 if t0 < 10 else 60 * u); y = y0 - (160 * u if t0 < 10 and u < 0.5 else 0) + (55 * u if t0 > 10 else (90 * (u - 0.5) if u > 0.5 else 0))
        ctx.save(); ctx.translate(x, y - (cy if t0 < 10 else camera_y(t)) * 1.0); ctx.rotate(0.7 * math.sin(u * 2.4)); ctx.set_source_rgba(*hexc('#fff0bd', clamp(4 - u)))
        ctx.save(); ctx.scale(0.45, 1); ctx.arc(0, 0, 22, 0, 6.3); ctx.restore(); ctx.fill(); ctx.set_source_rgba(*hexc('#e8bf5a', clamp(4 - u))); ctx.set_line_width(1.5); ctx.move_to(0, -20); ctx.line_to(0, 24); ctx.stroke(); ctx.restore()

def chick(ctx, t, cy):
    s = chick_state(t); r = s['r'] * s['puff']; w = wind(t)
    ctx.save(); ctx.translate(s['x'], s['y'] - cy); ctx.rotate(s['rot']); ctx.scale(s['sx'], s['sy'])
    # legs and feet (under the body)
    if s['legs'] > 0.05:
        ctx.set_source_rgba(*hexc('#e5902e')); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for side in (-1, 1):
            lx = side * 26; dangle = 1 - s['legs']
            ctx.move_to(lx, s['r'] * 0.7); ctx.line_to(lx + side * 4 * dangle, s['r'] * 0.7 + 34 * s['legs'] + 10)
            for k in (-1, 0, 1): ctx.move_to(lx, s['r'] * 0.7 + 34 * s['legs'] + 10); ctx.line_to(lx + k * 12, s['r'] * 0.7 + 34 * s['legs'] + 20)
            ctx.stroke()
    # soft shadow side of the fluff, then the body, then fur strokes outward with a breeze lean
    g = cairo.RadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r * 1.05)
    g.add_color_stop_rgba(0, *hexc('#fff8d8')); g.add_color_stop_rgba(0.6, *hexc('#ffe38f')); g.add_color_stop_rgba(1, *hexc('#f3b94f'))
    ctx.set_source(g); ctx.arc(0, 0, r * 0.9, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    cols = [hexc('#fff4c6', 0.9), hexc('#ffe08a', 0.9), hexc('#f5c45c', 0.85)]
    for (a, rr, L, bend, ci, ph) in FUR:
        flut = 0.12 * math.sin(t * (9 + 6 * w) + ph) * (0.3 + w)
        bx, by = math.cos(a) * r * rr * 0.86, math.sin(a) * r * rr * 0.86
        ex = math.cos(a + bend * 0.5 + flut) * r * (rr * 0.86 + L * s['puff'] * 0.55) + w * 18 * s['puff']
        ey = math.sin(a + bend * 0.5 + flut) * r * (rr * 0.86 + L * s['puff'] * 0.55) + 10 * (1 - w)
        shade = 1 if math.sin(a) < -0.2 else (2 if math.cos(a) > 0.6 or math.sin(a) > 0.6 else ci)
        ctx.set_source_rgba(*cols[shade if rr > 0.85 else ci]); ctx.set_line_width(5.5 if rr < 0.85 else 4.2)
        ctx.move_to(bx, by); ctx.curve_to(bx * 1.05, by * 1.05, (bx + ex) / 2 + bend * 8, (by + ey) / 2, ex, ey); ctx.stroke()
    # wings: little fluffy paddles on the sides, flapping about the shoulder
    for side in (-1, 1):
        ctx.save(); ctx.translate(side * r * 0.78, r * 0.05); ctx.rotate(-side * s['flap'] * 1.1)
        ctx.set_source_rgba(*hexc('#f7c95c')); ctx.save(); ctx.translate(side * 26, 0); ctx.scale(1.0, 0.62); ctx.arc(0, 0, 34, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(*hexc('#f0b543')); ctx.set_line_width(3)
        for k in range(3): ctx.move_to(side * (20 + k * 12), -10); ctx.line_to(side * (34 + k * 12), 12); ctx.stroke()
        ctx.restore()
    # face
    lx, ly = s['look']; ex = lx * 10; ey = ly * 8
    ctx.set_source_rgba(*hexc('#ff9fa3', 0.45)); ctx.arc(-46, 14, 14, 0, 6.3); ctx.fill(); ctx.arc(46, 14, 14, 0, 6.3); ctx.fill()
    for side in (-1, 1):
        cx, cyy = side * 30 + ex, -16 + ey
        e = s['eyes']
        ctx.set_source_rgba(0.13, 0.09, 0.07, 1)
        if e == 'blink': ctx.set_line_width(5); ctx.move_to(cx - 12, cyy); ctx.line_to(cx + 12, cyy); ctx.stroke()
        elif e == 'happy': ctx.set_line_width(5); ctx.arc(cx, cyy + 6, 12, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        elif e == 'dizzy':
            ctx.set_line_width(4); ang = t * 12 * side
            for k in range(14): q = k / 14 * 4 * math.pi; rr = 1 + k * 0.9; (ctx.line_to if k else ctx.move_to)(cx + math.cos(q + ang) * rr, cyy + math.sin(q + ang) * rr)
            ctx.stroke()
        else:
            big = 1.35 if e == 'wide' else 1.0
            ctx.save(); ctx.translate(cx, cyy); ctx.scale(1, 1.25); ctx.arc(0, 0, 12 * big, 0, 6.3); ctx.restore(); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(cx - 4, cyy - 6, 4 * big, 0, 6.3); ctx.fill(); ctx.arc(cx + 4, cyy + 4, 2, 0, 6.3); ctx.fill()
    # beak
    ctx.set_source_rgba(*hexc('#f08c2a')); m = s['mouth']
    if m in ('o',):
        ctx.move_to(-12, 6); ctx.line_to(12, 6); ctx.line_to(0, -4); ctx.close_path(); ctx.fill(); ctx.move_to(-10, 12); ctx.line_to(10, 12); ctx.line_to(0, 26); ctx.close_path(); ctx.fill()
    else:
        ctx.move_to(-13, 2); ctx.line_to(13, 2); ctx.line_to(0, 20 if m != 'sad' else 16); ctx.close_path(); ctx.fill()
        if m == 'smile': ctx.set_source_rgba(*hexc('#c46a1c')); ctx.set_line_width(2); ctx.move_to(-11, 4); ctx.line_to(11, 4); ctx.stroke()
    ctx.restore()

def frame(t, width=1080):
    k = width / W0; h = int(round(H0 * k))
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, width, h); ctx = cairo.Context(surf); ctx.scale(k, k)
    cy = camera_y(t); z, (fx, fy) = lens(t)
    ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-fx, -fy)
    bg(ctx, t, cy); tree(ctx, t, cy); ground(ctx, t, cy); bush(ctx, t, cy, False)
    sparrow(ctx, t, cy); chick(ctx, t, cy); bush(ctx, t, cy, True)
    if not (9.4 < t): pass
    seeds(ctx, t, cy); feather(ctx, t, cy)
    ctx.identity_matrix(); ctx.scale(k, k)
    # vignette
    vg = cairo.RadialGradient(540, 960, 600, 540, 960, 1250); vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0.1, 0.06, 0.02, 0.28)
    ctx.set_source(vg); ctx.paint()
    return surf

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        t = float(sys.argv[2]); w = int(sys.argv[4]) if len(sys.argv) > 4 else 1080; frame(t, w).write_to_png(sys.argv[3])
    elif cmd == 'frames':
        out, w, fps = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
        n = int(round(DUR * fps))
        from multiprocessing import Pool
        def one(i): frame(i / fps, w).write_to_png(os.path.join(out, f'{i:05d}.png'))
        with Pool(4) as p: p.map(one, range(n))
