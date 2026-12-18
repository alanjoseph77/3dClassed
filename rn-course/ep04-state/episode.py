# React Native, Explained · Episode 4 pictures: why plain variables fail, useState, rules, state + props.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

BAD = """import { Text, View, Button } from 'react-native';

export default function Counter() {
  let count = 0;

  return (
    <View>
      <Text>{count}</Text>
      <Button title="+1" onPress={() => count++} />
    </View>
  );
}"""
GOOD = """import { useState } from 'react';
import { Text, View, Button } from 'react-native';

export default function Counter() {
  const [count, setCount] = useState(0);

  return (
    <View>
      <Text>{count}</Text>
      <Button title="+1" onPress={() => setCount(count + 1)} />
    </View>
  );
}"""
RULES = """// 1. Never change state directly
count = 5;                // no: React never finds out
setCount(5);              // yes: use the setter

// 2. New value depends on the old one? Pass a function
setCount((c) => c + 1);

// 3. Hooks go at the top: never inside if or loops
const [name, setName] = useState('');

// 4. Copy objects and arrays, don't edit them
setUser({ ...user, name: 'Ravi' });
setTodos([...todos, newTodo]);"""
def scr(n, pressed=False): return [('spacer', 140), ('text', str(n), 110, PH_INK, 'center'), ('spacer', 30), ('button', '+1', pressed)]

SPEC = [
 (0, 2, 'like', {}),
 (3, 7, 'code', dict(title='First try: a normal variable', code=BAD, steps=[
     dict(show=0, screen=[]), dict(show=12, hl=(8, 9), note='a number and a button', screen=scr(0)),
     dict(hl=(4, 4), note='a plain variable', screen=scr(0)), dict(hl=(9, 9), note='tap… nothing changes', screen=scr(0, True)),
     dict(hl=(3, 4), note='runs again → count = 0', screen=scr(0))])),
 (8, 14, 'code', dict(title='useState', code=GOOD, steps=[
     dict(show=0, screen=[]), dict(show=1, hl=(1, 1), note='import it from React', screen=[]),
     dict(show=5, hl=(5, 5), note='starting value: 0', screen=[]), dict(hl=(5, 5), note='[value, setter]', screen=[]),
     dict(show=13, hl=(10, 10), note='setCount(count + 1)', screen=scr(0)),
     dict(hl=(10, 10), note='store the value + redraw', screen=scr(1, True)),
     dict(hl=(9, 9), note='remembered: 1, 2, 3…', screen=scr(3))])),
 (15, 19, 'code', dict(title='The rules of state', code=RULES, phone=False, fname='rules.js', steps=[
     dict(show=0), dict(show=3, hl=(1, 3)), dict(show=6, hl=(5, 6), note='always the latest value'),
     dict(show=9, hl=(8, 9), note='same order, every time'), dict(show=13, hl=(11, 13), note='... = spread: a new copy')])),
 (20, 24, 'diagram', dict(title='State + props, together', nodes={
     'par': (960, 370, 'Counter (parent)\nconst [count, setCount]', AMBER, 1),
     'dis': (560, 700, 'Display\nshows {count}', BLUE, 2),
     'btn': (1360, 700, 'AddButton\nonAdd={() => setCount(…)}', GREEN, 2)},
     edges=[('par', 'dis', 'count (prop)', 2), ('btn', 'par', 'onAdd() (event)', 3)],
     notes={3: 'State changes → parent redraws → new props flow down', 4: 'State up top · data flows down · events flow up'})),
 (25, 28, 'bullets', dict(title='State in one minute', at=[1, 2, 3], items=[
     ('State', 'data that changes, owned by a component'), ('useState', 'value + setter · setter redraws'),
     ('The rules', 'use the setter · setX(x => …)')])),
 (29, 29, 'series', {}),
 (30, 30, 'nextup', dict(text='Styling\nand Flexbox')),
 (31, 31, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]

def heart(c, x, y, r, col, a, fill=True):
    c.new_path(); c.move_to(x, y + r * 0.9)
    c.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
    c.curve_to(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9); c.close_path()
    rgba(c, col, a)
    if fill: c.fill()
    else: c.set_line_width(5); c.stroke()

def d_like(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    a = ph(t, 0.2, 0.5); tap = 1.4; on = t > tap
    phone(c, 600, 560, [('header', 'Photos'), ('image', '', (0.45, 0.6, 0.85)), ('spacer', 120)], a, t, 0.85)
    sc = 1 + 0.35 * math.exp(-max(0, t - tap) * 6) * (1 if on else 0)
    heart(c, 490, 700, 34 * sc, RED if on else (0.55, 0.57, 0.62), a, on)
    text(c, '42' if on else '41', 560, 718, 44, (0.1, 0.11, 0.14), a)
    if t < tap + 0.3:
        rgba(c, INK, 0.5 * a * clamp((tap + 0.3 - t) / 0.3)); c.new_path(); c.arc(490, 700, 40, 0, 2 * math.pi); c.fill()
    a1 = ph(t, b[1] + 0.3, 0.4)
    rrect(c, 1060, 420, 700, 260, 28); rgba(c, PANEL, a1); c.fill()
    text(c, 'state', 1110, 490, 40, AMBER, a1, disp=True)
    mono(c, 44); rgba(c, INK, a1); c.move_to(1110, 570); c.show_text('liked: true'); c.move_to(1110, 640); c.show_text('likes: 42')
    text(c, 'data changes → the screen changes', 1110, 760, 34, DIM, a1, bold=False)

DRAW = dict(RN_DRAW, like=d_like, series=series_card(4, 'state'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'like': out += [(s['start'] + 1.4, 'pop', 0.6), (s['start'] + s['p']['beats'][1] + 0.3, 'pop', 0.4)]
        if s['kind'] == 'code' and s['p']['title'].startswith('useState'): out += [(s['start'] + s['p']['beats'][5] + 0.4, 'click', 0.5)]
    return out
