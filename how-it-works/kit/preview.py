# Preview every scene of an episode BEFORE narration exists: fake 6 s per line, one contact sheet.
#   python3 kit/preview.py <episode> <out.png> [frac,frac]   (frac = point in each shot, default 0.95)
import sys, os, importlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ep = os.path.abspath(sys.argv[1]); sys.path.insert(0, ep)
import core; core.EP = ep
e = importlib.import_module('episode')
from PIL import Image
fr = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0.95').split(',')]
draw = dict(comment=core.d_comment, choices=core.d_choices, endcard=core.d_endcard, nextup=core.d_nextup); draw.update(e.DRAW)
tmp = os.path.join(tempfile.gettempdir(), '_preview.png'); ims = []
for a, b, kind, p in e.SPEC:
    n = b - a + 1; dur = 6.0 * n; beats = [6.0 * i for i in range(n)]
    for f in fr:
        s, c = core.surface(0.25); draw[kind](c, dur * f, dur, dict(p, beats=beats)); s.write_to_png(tmp); ims.append(Image.open(tmp).convert('RGB'))
cols = 5; rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (480 * cols, 270 * rows))
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 480, (i // cols) * 270))
sh.save(sys.argv[2]); print(len(ims), 'frames ->', sys.argv[2])
