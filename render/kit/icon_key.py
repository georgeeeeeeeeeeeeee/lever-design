"""Part 11, the icon key (Undo, window shapes, LFO shapes): three 28 px pocketed keys with symbols (undo arrow, hump,
saw); the middle one pressed with its symbol in ochre (state). a: symbols engraved and filled pale. b: printed on
the surface. c: engraved, unfilled (read by shadow).

    blender -b -P render/kit/icon_key.py -- render/out/icon-key [a b c]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

S = 28
def symbols(x):
    u = [(x + 5 * math.cos(a), 1 + 5 * math.sin(a)) for a in [math.radians(d) for d in range(200, -80, -20)]]
    undo = lib.stroke(u, 1.4) + [[(u[0][0] - 2.6, u[0][1] + 0.6), (u[0][0] + 1.6, u[0][1] + 2.4), (u[0][0] + 0.6, u[0][1] - 2.2)]]
    hump = lib.stroke([(x - 7 + i, -4 + 9 * math.sin(math.pi * i / 14)) for i in range(15)], 1.4)
    saw = lib.stroke([(x - 7, -4), (x - 2, 4), (x - 2, -4), (x + 3, 4), (x + 3, -4), (x + 7, 0)], 1.4)
    return undo, hump, saw

out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120, height=40, px=12)
    plate = lib.box('plate', 0, 0, 300, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    pale, ochre = lib.paint('pale', (0.62, 0.62, 0.60), 0.6), lib.paint('ochre', lib.OCHRE, 0.5)
    xs = (-36, 0, 36)
    for i, x in enumerate(xs):
        k, top = lib.pocket_key(plate, f'k{i}', S, S, x, pressed=(i == 1))
        shapes = symbols(x)[i]
        for j, pts in enumerate(shapes):
            if v in ('a', 'c'):
                lib.cut_with(k, lib.prism(f'c{i}{j}', pts, top - 0.4, top + 1))
                if v == 'a':
                    lib.prism(f'f{i}{j}', pts, top - 0.4, top - 0.1, ochre if i == 1 else pale)
            else:
                lib.prism(f'p{i}{j}', pts, top - 0.1, top + 0.04 + j * 0.002, ochre if i == 1 else pale)   # staggered: overlapping joints never share a surface
    lib.render(os.path.join(out, f'icon-key-{v}.png'))
