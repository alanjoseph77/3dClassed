# React Native, Explained · Episode 6 pictures: virtualization, ScrollView vs FlatList, the three props, extras, mistakes.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

SCROLL = """<ScrollView>
  {products.map((p) => (
    <ProductRow key={p.id} product={p} />
  ))}
</ScrollView>;
// 1,000 products → 1,000 rows drawn at once"""
FLAT = """import { FlatList, Text } from 'react-native';

const products = [
  { id: 'a1', name: 'Notebook', price: 120 },
  { id: 'a2', name: 'Pen', price: 20 },
  // ...thousands more
];

<FlatList
  data={products}
  renderItem={({ item }) => <Text>{item.name}</Text>}
  keyExtractor={(item) => item.id}
/>;"""
EXTRA = """<FlatList
  data={products}
  renderItem={renderRow}
  keyExtractor={(item) => item.id}
  ItemSeparatorComponent={Divider}
  ListHeaderComponent={<Text>Shop</Text>}
  ListEmptyComponent={<Text>No results found</Text>}
  // horizontal  (scroll sideways; not with numColumns)
  numColumns={2}
  onEndReached={loadNextPage}
  refreshing={isRefreshing}
  onRefresh={reload}
/>;"""
NAMES = ['Notebook', 'Pen', 'Ruler', 'Eraser', 'Stapler', 'Glue', 'Scissors']
ROWS = [('item', n) for n in NAMES[:6]]
SEP = [w for n in NAMES[:5] for w in (('item', n), ('divider',))]

SPEC = [
 (0, 2, 'virt', dict(modes=['virt', 'all', 'virt'])),
 (3, 5, 'code', dict(title='Why not map in a ScrollView?', code=SCROLL, steps=[
     dict(show=0, screen=[]), dict(show=5, hl=(1, 5), note='fine for short lists', screen=ROWS),
     dict(show=6, hl=(6, 6), note='every row, straight away', screen=ROWS)])),
 (6, 7, 'virt', dict(modes=['virt', 'virt'], label=True)),
 (8, 12, 'code', dict(title='FlatList: three props', code=FLAT, steps=[
     dict(show=0, screen=[]), dict(show=10, hl=(3, 7), note='data: your array', screen=[]),
     dict(show=11, hl=(11, 11), note='renderItem: draws one row', screen=ROWS),
     dict(show=13, hl=(12, 12), note='a unique key for each row', screen=ROWS),
     dict(hl=(9, 13), note='10 rows or 10,000: same code', screen=ROWS)])),
 (13, 19, 'code', dict(title='Extras are just props', code=EXTRA, steps=[
     dict(show=4, hl=(1, 4), screen=ROWS),
     dict(show=6, hl=(5, 6), note='separator · header (and footer)', screen=[('text', 'Shop', 34)] + SEP),
     dict(show=7, hl=(7, 7), note='shown when data is empty', screen=[('spacer', 200), ('text', 'No results found', 28, PH_DIM, 'center')]),
     dict(show=8, hl=(8, 8), note='horizontal: scrolls sideways', screen=[('spacer', 120), ('hcards', 4, 0)]),
     dict(show=9, hl=(9, 9), note='numColumns: a grid', screen=[('grid', 6)]),
     dict(show=10, hl=(10, 10), note='near the bottom: load more', screen=ROWS[:5] + [('text', 'Loading more…', 24, PH_DIM, 'center')]),
     dict(show=13, hl=(11, 12), note='pull to refresh', screen=[('text', 'Refreshing…', 24, PH_DIM, 'center')] + ROWS[:5])])),
 (20, 23, 'bullets', dict(title='Common mistakes', at=[1, 2, 3], subx=1020, items=[
     ('FlatList in a ScrollView', 'same direction: warning, no virtualization'), ('Heavy renderItem', 'keep each row light'),
     ('Grouped data?', 'use SectionList')])),
 (24, 27, 'bullets', dict(title='Lists in one minute', at=[1, 2, 3], subx=900, items=[
     ('ScrollView', 'draws everything'), ('FlatList', 'draws what is near the screen'),
     ('Three props', 'data · renderItem · keyExtractor')])),
 (28, 28, 'series', {}),
 (29, 29, 'nextup', dict(text='A to-do app:\nbuttons + TextInput')),
 (30, 30, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]

def d_virt(c, t, dur, p):
    """A long list scrolls through the phone window. 'all' = every row is a real view; 'virt' = only rows near the window."""
    bg(c); b = p['beats'] + [dur] * 4
    k = max(0, min(len(p['modes']) - 1, sum(1 for x in p['beats'] if t >= x) - 1)); mode = p['modes'][k]
    cx, top, bot = 960, 300, 820; rh = 80; off = (t * 160) % (rh * 1000)
    a = ph(t, 0.2, 0.5)
    rgba(c, (0.05, 0.05, 0.07), a); rrect(c, cx - 190, top - 30, 380, bot - top + 60, 40); c.fill()
    rgba(c, PH_BG, a); rrect(c, cx - 176, top - 16, 352, bot - top + 32, 30); c.fill()
    i0 = int(off // rh)
    live = 0
    for i in range(i0 - 12, i0 + 22):
        y = 180 + i * rh - off
        if y < 30 or y > 1000: continue
        inwin = top - 16 <= y + rh and y <= bot + 16
        near = top - 2.5 * rh <= y <= bot + 1.5 * rh
        real = mode == 'all' or near
        if real: live += 1
        on_a = a * (1.0 if inwin else 0.55)
        if real:
            rgba(c, (1, 1, 1) if inwin else (0.75, 0.8, 0.9), on_a); rrect(c, cx - 160, y + 6, 320, rh - 12, 12); c.fill()
            text(c, 'Message %d' % (i + 1), cx - 130, y + rh / 2 + 9, 24, PH_INK if inwin else (0.2, 0.22, 0.3), on_a)
        else:
            c.set_dash([8, 8]); rgba(c, DIM, 0.45 * a); c.set_line_width(2); rrect(c, cx - 160, y + 6, 320, rh - 12, 12); c.stroke(); c.set_dash([])
    # fade top and bottom
    for y0, y1 in ((0, 260), (1080, 860)):
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *BG, 1); g.add_color_stop_rgba(1, *BG, 0)
        c.set_source(g); c.rectangle(0, min(y0, y1), W, abs(y1 - y0)); c.fill()
    n = '10,000' if mode == 'all' else '≈ 15'
    col = RED if mode == 'all' else GREEN
    rrect(c, 1280, 420, 520, 220, 28); rgba(c, PANEL, a); c.fill()
    text(c, 'views in memory', 1320, 490, 34, DIM, a, bold=False)
    text(c, n, 1320, 590, 84, col, ph(t, b[k] + 0.2, 0.3), disp=True)
    l1, l2 = ('draw everything', '→ slow, may freeze') if mode == 'all' else ('draw only the rows', 'near the screen')
    text(c, l1, 140, 520, 44, col, ph(t, b[k] + 0.2, 0.3), disp=True)
    text(c, l2, 140, 580, 36, DIM if mode == 'all' else col, ph(t, b[k] + 0.4, 0.3), bold=False)
    if p.get('label') and k >= 1: pill(c, 'virtualization', 400, 700, 40, (0.1, 0.07, 0), AMBER, ph(t, b[1] + 0.4, 0.4), 'center')

DRAW = dict(RN_DRAW, virt=d_virt, series=series_card(6, 'lists + FlatList'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'virt': out += [(s['start'] + x + 0.2, 'whoosh', 0.3) for x in s['p']['beats']]
    return out
