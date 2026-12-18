# React Native, Explained · Episode 1 pictures: what React Native is, two worlds, first app with Expo.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

APP = """import { Text, View } from 'react-native';

export default function App() {
  return (
    <View style={{ flex: 1, padding: 40 }}>
      <Text>Hello from my first app!</Text>
    </View>
  );
}"""
APP2 = APP.replace('Hello from my first app!', 'Hello, world!')
HELLO = [('spacer', 30), ('text', 'Hello from my\nfirst app!', 34)]

SPEC = [
 (0, 1, 'onetwo', {}),
 (2, 3, 'big', dict(pages=[('React Native', 'zero → real apps'), ('Episode 1', 'what it is · how it works')])),
 (4, 5, 'compare', dict(title='The usual way: build it twice', at=[1, 1], cols=[
     ('Android', ['Kotlin or Java', 'Android Studio', 'its own code', 'its own bugs'], GREEN),
     ('iPhone', ['Swift', 'Xcode', 'its own code', 'its own bugs'], BLUE)])),
 (6, 8, 'diagram', dict(title='React Native: write it once', nodes={
     'js': (480, 520, 'Your app\nJavaScript + React', AMBER, 0),
     'and': (1400, 400, 'Android\nreal native views', GREEN, 1),
     'ios': (1400, 660, 'iPhone\nreal native views', BLUE, 1)},
     edges=[('js', 'and', '', 1), ('js', 'ios', '', 1)], notes={1: 'Not a website in a box', 2: 'It is a real app'})),
 (9, 14, 'diagram', dict(title='Two worlds', nodes={
     'js': (440, 400, 'Your JavaScript\nApp.js', AMBER, 1),
     'nat': (1460, 400, 'Native side\nscreen · camera · sensors', BLUE, 1),
     'desc': (440, 680, 'A description\nView › Text, Button', INK, 2),
     'and': (1200, 690, 'Android\nTextView', GREEN, 3),
     'ios': (1700, 690, 'iPhone\nUILabel', (0.8, 0.82, 0.88), 3)},
     edges=[('js', 'desc', 'describes', 2), ('desc', 'and', 'builds', 3), ('nat', 'and', '', 3), ('nat', 'ios', '', 3), ('js', 'nat', 'JSI', 5)],
     notes={4: 'Only the parts that changed are updated', 5: 'New architecture: the two sides talk directly'})),
 (15, 18, 'term', dict(title='Your first app with Expo', cmds=[
     (1, '$ node --version', ['v22  (any recent Node works)']),
     (2, '$ npx create-expo-app@latest my-app --template blank', ['# makes a new project in ./my-app']),
     (3, '$ cd my-app && npx expo start', ['# prints a QR code: scan it with Expo Go on your phone'])])),
 (19, 20, 'code', dict(title='App.js', code=APP, steps=[
     dict(note='your whole app, for now', screen=HELLO),
     dict(hl=(1, 1), note='import from React Native', screen=HELLO)])),
 (21, 21, 'code', dict(title='Save → Fast Refresh', code=APP2, typed=False, steps=[
     dict(hl=(6, 6), note='saved: phone updates in ~1 s', screen=[('spacer', 30), ('text', 'Hello, world!', 34)])])),
 (22, 26, 'bullets', dict(title='So, what is React Native?', at=[1, 2, 3, 4], items=[
     ('One app', 'JavaScript, for Android + iPhone'), ('Real native views', 'built from your description'),
     ('Expo', 'from nothing to your phone in minutes'), ('A translator', 'between JavaScript and the phone')])),
 (27, 27, 'series', {}),
 (28, 28, 'nextup', dict(text='Components\nand JSX')),
 (29, 29, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('NPX, create expo app', 'npx create-expo-app'), ('NPX expo start', 'npx expo start'), ('App dot JS', 'App.js'), ('template blank', '--template blank')]

def d_onetwo(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    a = ph(t, 0.2, 0.5)
    code_panel(c, 640, 340, 640, 400, "export default function App() {\n  return (\n    <View>\n      <Text>Hi!</Text>\n    </View>\n  );\n}",
               t, [0.3 + i * 0.25 for i in range(7)], None, 'App.js', a)
    for k, (cx, lab) in enumerate(((300, 'Android'), (1620, 'iPhone'))):
        ak = ph(t, 1.6 + k * 0.4, 0.5); sx = 610 if k == 0 else 1310; ex = cx + (130 if k == 0 else -130)
        arrow(c, sx, 540, ex, 540, AMBER, 5, 18, ak)
        phone(c, cx, 520, [('header', 'My App'), ('text', 'Hi!', 34), ('button', 'Tap me')], ak, t, 0.6)
        text(c, lab, cx, 850, 36, INK, ak, 'center')
    a1 = ph(t, b[1] + 0.3, 0.4)
    pill(c, '1 codebase · 2 phones', W / 2, 820, 36, (0.1, 0.07, 0), AMBER, a1, 'center')

DRAW = dict(RN_DRAW, onetwo=d_onetwo, series=series_card(1, 'what it is'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'onetwo': out += [(s['start'] + 1.6, 'whoosh', 0.35), (s['start'] + s['p']['beats'][1] + 0.3, 'pop', 0.5)]
    return out
