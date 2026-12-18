# React Native, Explained · Episode 3 pictures: props in, destructuring, any value, rules, map over an array.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rnkit import *

P1 = """function ProfileCard(props) {
  return (
    <View style={s.card}>
      <Text style={s.name}>{props.name}</Text>
      <Text>{props.role}</Text>
    </View>
  );
}

// Using it:
<ProfileCard name="Asha" role="designer" />;"""
P2 = """function ProfileCard({ name, role }) {
  return (
    <View style={s.card}>
      <Text style={s.name}>{name}</Text>
      <Text>{role}</Text>
    </View>
  );
}

<ProfileCard name="Asha" role="designer" />;
<ProfileCard name="Ravi" role="developer" />;
<ProfileCard name="Meera" role="manager" />;"""
ANY = """<ProfileCard
  name="Asha"                    // a string: quotes
  age={24}                       // a number: curly braces
  isOnline={true}                // true or false
  skills={['UI', 'icons']}       // an array
  address={{ city: 'Pune' }}     // an object
  onPress={() => alert('Hi!')}   // a function
>
  <Text>I arrive as props.children</Text>
</ProfileCard>;"""
LIST = """const people = [
  { id: '1', name: 'Asha', role: 'designer' },
  { id: '2', name: 'Ravi', role: 'developer' },
  { id: '3', name: 'Meera', role: 'manager' },
];

export default function App() {
  return (
    <View>
      {people.map((p) => (
        <ProfileCard key={p.id} name={p.name} role={p.role} />
      ))}
    </View>
  );
}"""
ORANGE = (0.95, 0.55, 0.35); TEAL = (0.3, 0.7, 0.6)
ASHA = ('card', 'Asha', 'designer', ORANGE); RAVI = ('card', 'Ravi', 'developer', PH_BLUE); MEERA = ('card', 'Meera', 'manager', TEAL)

SPEC = [
 (0, 2, 'samecards', {}),
 (3, 6, 'code', dict(title='Props are inputs', code=P1, steps=[
     dict(show=0, screen=[]), dict(show=8, hl=(1, 1), note='props = the inputs', screen=[]),
     dict(show=11, hl=(11, 11), note='passed like attributes', screen=[('spacer', 20), ASHA]),
     dict(hl=(4, 5), note="props.name is 'Asha'", screen=[('spacer', 20), ASHA])])),
 (7, 8, 'code', dict(title='Unpack them with { }', code=P2, steps=[
     dict(hl=(1, 1), note='{ name, role }', screen=[('spacer', 20), ASHA]),
     dict(hl=(10, 12), note='one design, three people', screen=[('spacer', 20), ASHA, RAVI, MEERA])])),
 (9, 13, 'code', dict(title='Any value can be a prop', code=ANY, phone=False, steps=[
     dict(show=1), dict(show=3, hl=(2, 3), note='strings in quotes, the rest in { }'),
     dict(show=6, hl=(4, 6), note='booleans, arrays, objects'), dict(show=7, hl=(7, 7), note='a function: child → parent'),
     dict(show=10, hl=(8, 10), note='children: between the tags')])),
 (14, 18, 'bullets', dict(title='The rules of props', at=[1, 2, 3, 4], subx=880, items=[
     ('Flow down', 'parent → child, never back up'), ('Read only', 'never change your own props'),
     ('Defaults', "function Card({ role = 'member' })"), ('Built-ins too', 'style · source · onPress')])),
 (19, 23, 'code', dict(title='One component, many cards', code=LIST, steps=[
     dict(show=0, screen=[]), dict(show=5, hl=(1, 5), note='an array of objects', screen=[]),
     dict(show=15, hl=(10, 12), note='map: one card per person', screen=[('spacer', 20), ASHA, RAVI, MEERA]),
     dict(hl=(11, 11), note='key = a unique id'),
     dict(hl=(1, 5), note='3 people → 3 cards')])),
 (24, 27, 'bullets', dict(title='Props in one minute', at=[1, 2, 3], items=[
     ('Inputs', 'passed like attributes, one object'), ('Any value', 'even functions and children'),
     ('One way', 'flow down · read only')])),
 (28, 28, 'series', {}),
 (29, 29, 'nextup', dict(text='State:\nuseState')),
 (30, 30, 'endcard', dict(line1='React Native, Explained', line2='subscribe for the next episode')),
]
CAPTION_SUBS = [('props dot name', 'props.name'), ('props dot children', 'props.children'), ('twenty four', '24')]

def d_samecards(c, t, dur, p):
    bg(c); b = p['beats'] + [dur] * 4
    a0 = ph(t, 0.2, 0.5)
    same = ('card', 'Asha', 'designer', ORANGE)
    phone(c, 560, 560, [('header', 'Team'), same, same, same], a0, t, 0.82)
    text(c, 'always the same', 560, 940 - 40, 36, DIM, a0, 'center', bold=False)
    a1 = ph(t, b[1] + 0.3, 0.5)
    phone(c, 1360, 560, [('header', 'Team'), ASHA, RAVI, MEERA], a1, t, 0.82)
    text(c, 'one design, any data', 1360, 940 - 40, 36, AMBER, a1, 'center', bold=False)
    a2 = ph(t, b[2] + 0.3, 0.4)
    pill(c, 'props', W / 2, 560, 56, (0.1, 0.07, 0), AMBER, a2, 'center')

DRAW = dict(RN_DRAW, samecards=d_samecards, series=series_card(3, 'props'))

def CUES(shots):
    out = rn_cues(shots)
    for s in shots:
        if s['kind'] == 'samecards': out += [(s['start'] + s['p']['beats'][1] + 0.3, 'whoosh', 0.35), (s['start'] + s['p']['beats'][2] + 0.3, 'pop', 0.5)]
    return out
