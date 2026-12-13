"""Part 17, the depth bar (modulation route amounts, bipolar from the centre): a 160 px track with a centre mark,
two bars shown: +60 % (top) and -35 % (bottom). The fill is drawn as a code layer in the plug-in; this sets its look.
a: a thin sunk track, the fill a raised pale bar in it (the brief). b: the fill flush in the track, like an engraved line filled.
c: the fill as a row of short pale segments, like a meter.

    blender -b -P render/kit/depth_bar.py -- render/out/depth-bar [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

L, T = 160, 3.0
out, which = lib.args()
os.makedirs(out, exist_ok=True)
pale = lambda: lib.paint('pale', (0.55, 0.55, 0.53), 0.5)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=200, height=50)
    plate = lib.box('plate', 0, 0, 400, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    for n, (y, amt) in enumerate(((8, 0.6), (-8, -0.35))):
        lib.cut_with(plate, lib.prism(f'tr{n}', lib.rrect(L, T, T / 2, 0, y), -1.2, 2))
        lib.box(f'fl{n}', 0, y, L + 2, T + 2, -2.5, -1.0, lib.blasted(f'fl{n}', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
        cm = lib.rrect(0.8, 3.0, 0.3, 0, y + T / 2 + 2.2)
        lib.cut_with(plate, lib.prism(f'cm{n}', cm, -0.5, 1)); lib.prism(f'cmf{n}', cm, -0.5, -0.12, pale())
        w = abs(amt) * L / 2; x0 = 0 if amt > 0 else -w
        if v == 'a':
            b = lib.prism(f'bar{n}', lib.rrect(w, T - 1, (T - 1) / 2, x0 + w / 2, y), -1.0, 0.3, pale())
            m = b.modifiers.new('bevel', 'BEVEL'); m.width = 0.3; m.segments = 2; m.limit_method = 'ANGLE'
        elif v == 'b':
            lib.prism(f'bar{n}', lib.rrect(w, T, T / 2, x0 + w / 2, y), -1.0, -0.15, pale())
        else:
            k = int(w // 4)
            for i in range(k):
                sx = (i * 4 + 1.5) * (1 if amt > 0 else -1)
                lib.prism(f's{n}{i}', lib.rrect(2.6, T - 0.8, 0.4, sx, y), -1.0, -0.15, pale())
    lib.render(os.path.join(out, f'depth-bar-{v}.png'))
