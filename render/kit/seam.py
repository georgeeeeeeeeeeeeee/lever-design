"""Part 2, the seam where two plates meet (graphite): three versions. A horizontal seam across the middle; a 36 px knob
above it for scale.

    blender -b -P render/kit/seam.py -- render/out/seam [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120)
    m = lib.blasted('plate', lib.GRAPHITE)
    floor = lib.paint('floor', (0.006, 0.006, 0.007), 0.8)
    if v == 'a':      # hairline V-groove: two plates edge to edge, each edge chamfered
        lib.box('top', 0, 40, 200, 80, -4, 0, m, bevel=0.6, segs=2)
        lib.box('bottom', 0, -40, 200, 80, -4, 0, m, bevel=0.6, segs=2)
    elif v == 'b':    # open joint: a 1.5 px gap with a dark floor
        lib.box('top', 0, 40.75, 200, 80, -4, 0, m, bevel=0.4, segs=2)
        lib.box('bottom', 0, -40.75, 200, 80, -4, 0, m, bevel=0.4, segs=2)
        lib.box('floor', 0, 0, 200, 4, -6, -5, floor)
    else:             # lap: the upper plate sits 0.8 px proud of the lower one
        lib.box('top', 0, 40, 200, 80, -3.2, 0.8, m, bevel=0.5, segs=3)
        lib.box('bottom', 0, -40, 200, 80, -4, 0, m)
    lib.knob(36, x=0, y=26, angle=30)
    lib.render(os.path.join(out, f'seam-{v}.png'))
