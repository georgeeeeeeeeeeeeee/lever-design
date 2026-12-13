"""Part 7, the knob (36, 44, 56 px): three versions, each shown at the three sizes side by side on the agreed plate.
a: a spun cap set into the black body (the first test, satin). b: one piece, the spun face running to a wide bright
chamfer. c: a slightly sunk spun face, the pointer engraved and filled.

    blender -b -P render/kit/knob.py -- render/out/knob [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

STYLE = {'a': 'cap', 'b': 'solid', 'c': 'dished'}
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=200, height=80)
    lib.plate(lib.GRAPHITE, size=200)
    for d, x, a in ((36, -66, -100), (44, -10, 20), (56, 58, 110)):
        lib.knob(d, x=x, y=2, angle=a, style=STYLE[v])
    lib.render(os.path.join(out, f'knob-{v}.png'))
