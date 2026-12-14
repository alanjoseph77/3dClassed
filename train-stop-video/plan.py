# Shot plan: which picture goes under which narration lines. Shared by render.py (picture) and score.py (sound),
# so cuts, diagrams and sound effects all land on the same narration timing from build/timeline.json.
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# (first line, last line, kind, params). Line numbers index lines.py. Kinds are drawn in render.py.
SPEC = [
 (0, 0, 'still', dict(img='chase_line', z=(1.0, 1.14), c=(.5, .5, .56, .5), ov=('stat', '600 t', 'about as heavy as 400 cars'))),
 (1, 1, 'still', dict(img='cab_line', z=(1.04, 1.22), c=(.5, .56, .5, .5), ov=('stat', '110 km/h', 'line speed'))),
 (2, 2, 'still', dict(img='cab_board', z=(1.0, 1.3), c=(.5, .56, .52, .6), ov=('timer', 60))),
 (3, 3, 'still', dict(img='cab_red', z=(1.18, 1.02), c=(.5, .5, .5, .5))),
 (4, 4, 'still', dict(img='side_platform', z=(1.12, 1.12), c=(.42, .5, .58, .5))),
 (5, 6, 'car_train', {}),
 (7, 8, 'brake_early', {}),
 (9, 9, 'still', dict(img='cab_line', z=(1.0, 1.16), c=(.5, .5, .5, .54), ov=('q', 'Where do you start braking?'))),
 (10, 10, 'still', dict(img='chase_line', z=(1.2, 1.04), c=(.56, .5, .5, .5), ov=('tag', 'Weeks before the trip'))),
 (11, 13, 'route', {}),
 (14, 15, 'slope', {}),
 (16, 16, 'comment', dict(q='Which would you rather do?', a='Memorise a 400 km route', b='Sit a 3-hour exam')),
 (17, 17, 'still', dict(img='cab_yellow', z=(1.0, 1.3), c=(.5, .5, .52, .5), ov=('tag', 'Home signal: yellow'))),
 (18, 18, 'signal', dict(mode='basics')),
 (19, 20, 'signal', dict(mode='yellow')),
 (21, 21, 'signal', dict(mode='plan')),
 (22, 23, 'signal', dict(mode='spad')),
 (24, 24, 'still', dict(img='chase_platform', z=(1.0, 1.12), c=(.5, .5, .6, .5))),
 (25, 25, 'still', dict(img='hud_brake', z=(1.0, 1.08), c=(.5, .5, .5, .55), ov=('tag', 'Now: the brakes'))),
 (26, 28, 'pipe', dict(mode='pipe')),
 (29, 31, 'pipe', dict(mode='failsafe')),
 (32, 33, 'pipe', dict(mode='wave')),
 (34, 34, 'steps', {}),
 (35, 35, 'still', dict(img='chase_platform', z=(1.08, 1.2), c=(.5, .5, .62, .5), ov=('stat', '30 km/h', 'about a fast bicycle'))),
 (36, 36, 'still', dict(img='cab_board', z=(1.0, 1.4), c=(.5, .56, .53, .62))),
 (37, 38, 'platform', dict(mode='intro')),
 (39, 39, 'platform', dict(mode='short')),
 (40, 40, 'platform', dict(mode='far')),
 (41, 41, 'platform', dict(mode='maths')),
 (42, 42, 'platform', dict(mode='ghost')),
 (43, 43, 'pause', {}),
 (44, 44, 'still', dict(img='cab_line', z=(1.16, 1.0), c=(.5, .5, .5, .5), ov=('q', 'The answer'))),
 (45, 45, 'decisions', {}),
 (46, 49, 'platform', dict(mode='approach')),
 (50, 50, 'still', dict(img='side_platform', z=(1.0, 1.1), c=(.5, .5, .5, .5), ov=('stamp', 'PERFECT STOP'))),
 (51, 51, 'still', dict(img='cab_line', z=(1.0, 1.1), c=(.5, .5, .5, .5), ov=('tag', 'One more thing'))),
 (52, 54, 'alarm', {}),
 (55, 55, 'still', dict(img='chase_line', z=(1.3, 1.0), c=(.56, .5, .5, .5))),
 (56, 56, 'still', dict(img='hud_brake', z=(1.0, 1.12), c=(.5, .5, .45, .6), ov=('tag', 'My game: Loco Pilot'))),
 (57, 57, 'comment', dict(q='Want to drive it?', a='Comment “TRAIN”', b='and I\'ll share the game')),
 (58, 58, 'choices', {}),
 (59, 59, 'endcard', {}),
]


def load(build=os.path.join(HERE, 'build')):
    tl = json.load(open(os.path.join(build, 'timeline.json')))
    L = tl['lines']
    shots = []
    for a, b, kind, p in SPEC:
        shots.append(dict(a=a, b=b, kind=kind, p=dict(p), start=0.0 if a == 0 else L[a]['start'] - 0.15, sec=L[a]['sec']))
    # title card sits in the pause after the hook
    t0, t1 = L[3]['end'] + 0.1, L[4]['start'] - 0.15
    shots.insert(4, dict(a=None, b=None, kind='title', p={}, start=t0, sec='title'))
    for i, s in enumerate(shots):
        s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else tl['duration']
        s['dur'] = s['end'] - s['start']
        s['p']['beats'] = [L[k]['start'] - s['start'] for k in range(s['a'], s['b'] + 1)] if s['a'] is not None else [0.0]
    return tl, shots
