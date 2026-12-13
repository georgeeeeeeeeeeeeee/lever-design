"""Part 3, the inset panel (Damage, Morph): three versions. A panel occupying the right of the frame with a 44 px knob
on it; plain plate to its left and above.

    blender -b -P render/kit/subpanel.py -- render/out/subpanel [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

out, which = lib.args()
os.makedirs(out, exist_ok=True)
DARKER = dict(lib.GRAPHITE, base=(0.024, 0.025, 0.028))
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120)
    m = lib.blasted('plate', lib.GRAPHITE)
    px, py, pw, ph = 22, -18, 100, 100        # panel centre and size; its top-left corner sits in the frame
    if v in ('a', 'b'):   # recessed: a: 0.6 px crisp step; b: 1.4 px with a soft rounded wall
        depth, r, ch = (0.6, 2.0, 0.25) if v == 'a' else (1.4, 3.0, 0.8)
        plate = lib.box('plate', 0, 0, 200, 200, -6, 0, m, bevel=ch, segs=3)
        lib.cut(plate, px, py, pw, ph, -depth - 0.5, 2, radius=r if v == 'b' else 0.0)   # cut below the floor so the two never share a surface
        lib.box('floor', px, py, pw + 4, ph + 4, -6, -depth, lib.blasted('floor', DARKER))
        if v == 'a':      # round the corners of a crisp recess without softening its floor
            plate.modifiers['cut'].object.modifiers.clear()
    else:                 # raised: a separate plate 1 px thick screwed on, chamfered edges
        lib.box('plate', 0, 0, 200, 200, -6, 0, m)
        lib.box('panel', px, py, pw, ph, 0, 1.0, lib.blasted('panel', dict(lib.GRAPHITE, base=(0.034, 0.035, 0.038))), bevel=0.5, segs=3)
    k = lib.knob(44, x=px - 14, y=py + 16, angle=-60)
    if v != 'c':
        k.location.z = -0.6 if v == 'a' else -1.4
    else:
        k.location.z = 1.0
    lib.render(os.path.join(out, f'subpanel-{v}.png'))
