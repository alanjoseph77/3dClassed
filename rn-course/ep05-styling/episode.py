# React Native, Explained · Episode 5 pictures: style objects, StyleSheet, Flexbox axes, justify/align, flex: 1, a header.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

STY = """import { StyleSheet, Text, View } from 'react-native';

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={[styles.title, styles.red]}>Hello</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 24, backgroundColor: '#fff' },
  title: { fontSize: 32, fontWeight: 'bold' },
  red: { color: 'tomato' },
});"""
FLEX1 = """<View style={{ flex: 1 }}>
  <View style={{ flex: 1, backgroundColor: 'tomato' }} />
  <View style={{ flex: 1, backgroundColor: 'teal' }} />
</View>;"""
HEADER = """const styles = StyleSheet.create({
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    gap: 8,
  },
  title: { fontSize: 22, fontWeight: 'bold' },
});

<View style={styles.header}>
  <Text style={styles.title}>Shop</Text>
  <Button title="Cart" onPress={openCart} />
</View>;"""
TOMATO = (1.0, 0.39, 0.28); TEAL = (0.0, 0.5, 0.5); GOLD = (0.98, 0.78, 0.2)
HELLO = [('spacer', 10), ('text', 'Hello', 40, TOMATO)]

def F(d, jc='flex-start', ai='stretch', fixed=True, hl=None, note=None, axis=False):
    return dict(d=d, jc=jc, ai=ai, fixed=fixed, hl=hl, note=note, axis=axis)

SPEC = [
 (0, 2, 'squash', {}),
 (3, 8, 'code', dict(title='Styles are objects', code=STY, steps=[
     dict(show=0, screen=[]), dict(show=9, hl=(5, 6), note='style is a prop', screen=[('text', 'Hello', 18)]),
     dict(show=15, hl=(12, 14), note='camelCase · no units', screen=HELLO), dict(hl=(11, 15), note='StyleSheet.create', screen=HELLO),
     dict(hl=(6, 6), note='an array: the last one wins', screen=HELLO), dict(hl=(13, 13), note='32 density-independent pixels', screen=HELLO)])),
 (9, 12, 'flex', dict(title='Flexbox: which way?', steps=[
     F('column', note='every View uses Flexbox'), F('column', hl=2, note="default: 'column'"),
     F('row', hl=2, note="'row': left to right"), F('row', hl=2, note='main axis + cross axis', axis=True)])),
 (13, 18, 'flex', dict(title='justifyContent + alignItems', steps=[
     F('row', hl=3, axis=True), F('row', hl=3, note='main axis: start'), F('row', 'center', hl=3, note='main axis: center'),
     F('row', 'space-between', hl=3, note='edges, then spread out'), F('row', 'space-between', 'center', hl=4, note='cross axis: center'),
     F('row', 'space-between', 'stretch', fixed=False, hl=5, note='no fixed height → stretch')])),
 (19, 21, 'code', dict(title='flex: 1', code=FLEX1, steps=[
     dict(show=0, screen=[]), dict(show=4, hl=(2, 3), note='share the space equally', screen=[('fill', [TOMATO, TEAL])]),
     dict(hl=(1, 1), note='flex: 1 = fill the screen', screen=[('fill', [TOMATO, TEAL])])])),
 (22, 23, 'code', dict(title='Spacing, and a real header', code=HEADER, steps=[
     dict(show=10, hl=(6, 7), note='padding inside · margin outside · gap between', screen=[]),
     dict(show=15, hl=(12, 15), note='a row, space between', screen=[('hrow', 'Shop', 'Cart'), ('spacer', 10),
          ('card', 'Notebook', 'price 120'), ('card', 'Pen', 'price 20', TOMATO)])])),
 (24, 27, 'bullets', dict(title='Layout in one minute', at=[1, 2, 3], subx=900, items=[
     ('Styles', 'objects · StyleSheet.create · no units'), ('flexDirection', "main axis · 'column' by default"),
     ('justify · align', 'along · across · flex: 1 fills')])),
 (28, 28, 'series', {}),
 (29, 29, 'nextup', dict(text='Lists with\nFlatList')),
 (30, 30, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('StyleSheet dot create', 'StyleSheet.create'), ('styles dot title', 'styles.title'), ('flex one', 'flex: 1'),
                ('flex start', 'flex-start'), ('space between', 'space-between'), ('background color', 'backgroundColor')]

def d_squash(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    a0 = ph(t, 0.2, 0.5)
    phone(c, 560, 540, [('text', 'My Shop', 20), ('text', 'Notebook  120', 18), ('text', 'Buy', 18)], a0, t, 0.82)
    text(c, 'no styles', 560, 905, 36, DIM, a0, 'center', bold=False)
    a1 = ph(t, b[1] + 0.3, 0.5)
    phone(c, 1360, 540, [('hrow', 'My Shop', 'Cart'), ('spacer', 10), ('card', 'Notebook', 'price 120'),
                         ('card', 'Pen', 'price 20', TOMATO), ('button', 'Buy')], a1, t, 0.82)
    text(c, 'styles + Flexbox', 1360, 905, 36, AMBER, a1, 'center', bold=False)
    arrow(c, 800, 560, 1110, 560, AMBER, 5, 18, a1)

def d_flex(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 12
    steps = p['steps']; k = max(0, min(len(steps) - 1, sum(1 for x in p['beats'] if t >= x) - 1)); s = steps[k]
    heading(c, p['title'], t)
    box = 'box: { width: 80, height: 80 },' if s['fixed'] else ('box: { width: 80 },  // no height' if s['d'] == 'row' else 'box: { height: 80 },  // no width')
    code = "container: {\n  flexDirection: '%s',\n  justifyContent: '%s',\n  alignItems: '%s',\n},\n%s" % (s['d'], s['jc'], s['ai'], box)
    hl = None
    if s['hl']: hl = (s['hl'], s['hl']) if s['hl'] < 5 else (6, 6)
    code_panel(c, 100, 330, 1000, 420, code, t, [0.0] * 6, hl, 'styles.js', ph(t, 0.1, 0.4))
    if s['note']: pill(c, s['note'], 100, 830, 34, (0.1, 0.07, 0), HL, ph(t, b[k] + 0.3, 0.3))
    sc = 0.85; cx, cy = 1500, 592
    phone(c, cx, cy, [('flex', s['d'], s['jc'], s['ai'], [TOMATO, GOLD, TEAL], s['fixed'])], ph(t, 0.2, 0.4), t, sc)
    if s['axis']:
        a = ph(t, b[k] + 0.3, 0.4); x0, y0 = cx - 190 * sc, cy - 390 * sc
        if s['d'] == 'row':
            arrow(c, x0 + 20, y0 - 40, x0 + 380 * sc - 20, y0 - 40, AMBER, 5, 16, a); text(c, 'main axis', cx, y0 - 60, 28, AMBER, a, 'center')
            arrow(c, x0 - 50, y0 + 80, x0 - 50, y0 + 640 * sc, BLUE, 5, 16, a); text(c, 'cross', x0 - 60, y0 + 50, 28, BLUE, a, 'right')
        else:
            arrow(c, x0 - 50, y0 + 80, x0 - 50, y0 + 640 * sc, AMBER, 5, 16, a); text(c, 'main', x0 - 60, y0 + 50, 28, AMBER, a, 'right')

DRAW = dict(RN_DRAW, squash=d_squash, flex=d_flex, series=series_card(5, 'styling + flexbox'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'squash': out += [(s['start'] + s['p']['beats'][1] + 0.3, 'whoosh', 0.4)]
        if s['kind'] == 'flex': out += [(s['start'] + x + 0.1, 'click', 0.35) for x in s['p']['beats'][1:]]
    return out
