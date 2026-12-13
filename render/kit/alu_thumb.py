"""Aluminium part 6, the slider thumb (Lilt's sliders) in the agreed slot (K23) on the brushed plate, engraved scale below.
a: bright aluminium thumb, one engraved grip line across the middle (the brief). b: black thumb (the two-tone knob's body).
c: bright aluminium thumb, no grip line, a wide bright chamfer.

    blender -b -P render/kit/alu_thumb.py -- render/out/alu-thumb [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

L = 120
out, which = lib.args()
os.makedirs(out, exist_ok=True)
ink = lambda: lib.paint('ink', (0.03, 0.03, 0.032), 0.6)    # engraving on aluminium is filled dark
for v in which or ['a', 'b', 'c']:
    lib.scene(size=150, height=50, px=10)
    plate = lib.box('plate', 0, 0, 300, 200, -6, 0, lib.brushed('plate', lib.ALU))
    lib.cut_with(plate, lib.prism('slot', lib.rrect(L, 4, 2, 0, 6), -7, 2.0))   # right through, so the slot reads dark
    lib.box('under', 0, 6, L + 10, 20, -9, -8, lib.paint('under', (0.004, 0.004, 0.005), 0.9))
    mat = lib.blasted('thumb', lib.KEY_MAT) if v == 'b' else lib.spun('thumb', (0.62, 0.63, 0.65), 0.28, 0.3)
    th = lib.prism('thumb', lib.rrect(12, 20, 2, 16, 6), -0.5, 2.0, mat)
    b = th.modifiers.new('bevel', 'BEVEL'); b.width = 1.0 if v == 'c' else 0.5; b.segments = 3; b.limit_method = 'ANGLE'
    if v != 'c':
        lib.cut_with(th, lib.prism('grip', lib.rrect(10, 1.0, 0.5, 16, 6), 1.5, 3))
    for i in range(-6, 7):
        h = 5 if i == 0 else (3.5 if i % 3 == 0 else 2.2)
        pts = lib.rrect(0.9, h, 0.3, i * L / 13.0 * 0.95, -8 - h / 2)
        lib.cut_with(plate, lib.prism(f't{i}', pts, -0.5, 1)); lib.prism(f'tf{i}', pts, -0.5, -0.12, ink())
    lib.render(os.path.join(out, f'alu-thumb-{v}.png'))
