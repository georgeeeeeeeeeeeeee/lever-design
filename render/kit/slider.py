"""Part 16, slot and thumb (Lilt's Push/Pull and Character): a 160 px slot with a thumb a little right of centre and
engraved scale ticks below (longer at the centre).
a: a narrow 4 px slot, block thumb (the brief). b: the same slot with chamfered lips, the thumb with three grip grooves.
c: a wider sunk channel like the agreed switch (K20), the thumb a raised slider in it.

    blender -b -P render/kit/slider.py -- render/out/slider [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

L = 160
out, which = lib.args()
os.makedirs(out, exist_ok=True)
fill = lambda: lib.paint('fill', (0.62, 0.62, 0.60), 0.6)


def bev(ob, w=0.5):
    b = ob.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = 3; b.limit_method = 'ANGLE'
    return ob


for v in which or ['a', 'b', 'c']:
    lib.scene(size=200, height=60)
    plate = lib.box('plate', 0, 0, 400, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    tx = 22
    if v == 'c':
        lib.cut_with(plate, lib.prism('ch', lib.rrect(L, 14, 7, 0, 6), -1.4, 2.0))
        lib.box('floor', 0, 6, L + 2, 16, -2.5, -1.2, lib.blasted('floor', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
        bev(lib.prism('thumb', lib.rrect(22, 11, 5.5, tx, 6), -1.2, 0.4, lib.blasted('thumb', lib.KEY_MAT)))
    else:
        lib.cut_with(plate, lib.prism('slot', lib.rrect(L, 4, 2, 0, 6), -7, 2.0))   # right through the plate (was -5, found 13 Dec)
        lib.box('under', 0, 6, L + 10, 20, -9, -8, lib.paint('under', (0.004, 0.004, 0.005), 0.9))
        if v == 'b':
            bev(plate, 0.6)
        th = bev(lib.prism('thumb', lib.rrect(12, 20, 2, tx, 6), -0.5, 2.0, lib.blasted('thumb', lib.KEY_MAT)))
        if v == 'b':
            for i in (-4, 0, 4):
                lib.cut_with(th, lib.prism(f'grip{i}', lib.rrect(9, 1.0, 0.5, tx, 6 + i), 1.6, 3))
    for i in range(-8, 9):   # scale ticks, engraved and filled
        h = 5 if i == 0 else (3.5 if i % 4 == 0 else 2.2)
        pts = lib.rrect(0.9, h, 0.3, i * L / 17.0 * 0.95, -8 - h / 2)
        lib.cut_with(plate, lib.prism(f't{i}', pts, -0.5, 1))
        lib.prism(f'tf{i}', pts, -0.5, -0.12, fill())
    lib.render(os.path.join(out, f'slider-{v}.png'))
