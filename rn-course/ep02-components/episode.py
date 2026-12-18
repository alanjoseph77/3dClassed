# React Native, Explained · Episode 2 pictures: components, JSX, core components, the component tree.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

HELLO = """import { Text, View } from 'react-native';

function Hello() {
  return <Text>Hello!</Text>;
}

export default function App() {
  return (
    <View>
      <Hello />
      <Hello />
      <Hello />
    </View>
  );
}"""
JSX = """// What you write (JSX):
const a = <Text style={s.big}>Hi</Text>;

// What Babel turns it into, roughly:
const b = jsx(Text, { style: s.big, children: 'Hi' });

// Which makes a plain object describing the screen:
// { type: Text, props: { style: s.big, children: 'Hi' } }"""
RULES = """function Greeting() {
  const name = 'Asha';
  const age = 24;
  // wrong: two tags side by side, no parent
  // return <Text>Hi</Text><Text>Bye</Text>;
  return (
    <View>
      <Text>Hi {name}!</Text>
      <Text>Next year you will be {age + 1}</Text>
    </View>
  );
  // wrong: <View>Hello</View>  (words must be in <Text>)
}"""
TREE = """const Avatar = () => <Image source={pic} style={s.avatar} />;
const Name = () => <Text style={s.name}>Asha Rao</Text>;

function ProfileCard() {
  return (
    <View style={s.row}>
      <Avatar />
      <Name />
    </View>
  );
}

export default function App() {
  return <ProfileCard />;
}"""
H3 = [('spacer', 20)] + [('text', 'Hello!', 30)] * 3
CARD = [('spacer', 20), ('card', 'Asha Rao', 'ProfileCard', (0.95, 0.55, 0.35))]

SPEC = [
 (0, 1, 'pieces', {}),
 (2, 3, 'big', dict(pages=[('Components', '+ JSX'), ('Episode 2', 'the building blocks')])),
 (4, 8, 'code', dict(title='A component is a function', code=HELLO, steps=[
     dict(show=0, screen=[]), dict(show=5, hl=(3, 5), note='just a function', screen=[]),
     dict(hl=(4, 4), note='returns what to show', screen=[]), dict(hl=(3, 3), note='capital H = component', screen=[]),
     dict(show=15, hl=(10, 12), note='use it like a tag', screen=H3)])),
 (9, 11, 'code', dict(title='JSX is not HTML', code=JSX, phone=False, steps=[
     dict(show=2, hl=(1, 2), note='JSX'), dict(show=5, hl=(4, 5), note='a function call'),
     dict(show=8, hl=(7, 8), note='an object describing the screen')])),
 (12, 14, 'code', dict(title='Three JSX rules', code=RULES, steps=[
     dict(hl=(6, 11), note='one parent: wrap in a View', screen=[('spacer', 20), ('text', 'Hi Asha!', 30), ('text', 'Next year you will be 25', 24)]),
     dict(hl=(8, 9), note='{ } = JavaScript inside'),
     dict(hl=(12, 12), note='words go inside <Text>')])),
 (15, 19, 'bullets', dict(title='Core components', at=[1, 2, 2, 3, 3, 4], subx=900, items=[
     ('View', 'a box for layout (like a div)'), ('Text', 'shows words'), ('Image', 'a picture: file or web address'),
     ('ScrollView', 'scrolls content taller than the screen'), ('Pressable · Button', 'respond to taps'),
     ("import { … } from 'react-native'", '')])),
 (20, 22, 'code', dict(title='Components inside components', code=TREE, steps=[
     dict(show=0, screen=[]), dict(show=11, hl=(1, 2), note='two small components', screen=CARD),
     dict(show=15, hl=(13, 15), note='App shows a ProfileCard', screen=CARD)])),
 (23, 24, 'diagram', dict(title='The component tree', nodes={
     'app': (960, 340, 'App', AMBER, 0), 'card': (960, 480, 'ProfileCard', BLUE, 0), 'view': (960, 620, 'View', INK, 0),
     'av': (640, 770, 'Avatar\n<Image>', GREEN, 0), 'nm': (1280, 770, 'Name\n<Text>', GREEN, 0)},
     edges=[('app', 'card', '', 0), ('card', 'view', '', 0), ('view', 'av', '', 0), ('view', 'nm', '', 0)],
     notes={1: 'Small pieces: easy to read, fix and reuse'})),
 (25, 28, 'bullets', dict(title='The building blocks', at=[1, 2, 3], items=[
     ('Component', 'a function, Capital name, returns UI'), ('JSX', '{ } for JavaScript · words in <Text>'),
     ('A tree', 'View, Text, Image… nested')])),
 (29, 29, 'series', {}),
 (30, 30, 'nextup', dict(text='Props:\npassing data down')),
 (31, 31, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]

def d_pieces(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    a = ph(t, 0.2, 0.5); cx, cy, sc = 640, 560, 0.85
    phone(c, cx, cy, [('header', 'Profile'), ('card', 'Asha Rao', 'Designer', (0.95, 0.55, 0.35)),
                      ('card', 'Ravi K', 'Developer'), ('button', 'Follow')], a, t, sc)
    y0 = cy - 390 * sc
    marks = [('Header', y0 + 64 * sc + 25 * sc), ('Card', y0 + 144 * sc + 65 * sc), ('Card', y0 + 290 * sc + 65 * sc), ('Button', y0 + 436 * sc + 35 * sc)]
    for k, (lab, y) in enumerate(marks):
        ak = ph(t, 0.8 + k * 0.4, 0.4)
        arrow(c, 830, y, 1010, y, AMBER, 4, 14, ak)
        pill(c, lab, 1030, y, 32, (0.1, 0.07, 0), AMBER, ak)
    a1 = ph(t, b[1] + 0.3, 0.4)
    text(c, 'Every piece is a component.', 1030, 860, 48, INK, a1, disp=True)

DRAW = dict(RN_DRAW, pieces=d_pieces, series=series_card(2, 'components + JSX'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'pieces': out += [(s['start'] + 0.8 + k * 0.4, 'pop', 0.4) for k in range(4)]
    return out
