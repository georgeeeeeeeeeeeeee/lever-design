"""Part 15, the chip (Scatter's file chip, ratio chip, legend chips): 80 x 16 px, blank inside; the outline colour is the
layer colour and is drawn by code, shown here in pale green (#84c7a8).
a: a black tab set flush, a painted outline. b: an engraved outline groove, filled with the colour. c: a slightly raised tab, painted outline.

    blender -b -P render/kit/chip.py -- render/out/chip [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

W, H = 80, 16
GREEN = (0.23, 0.57, 0.39)
out, which = lib.args()
os.makedirs(out, exist_ok=True)


def ring(name, w, h, r, t, z0, z1, mat):
    o = lib.prism(name, lib.rrect(w, h, r), z0, z1, mat)
    lib.cut_with(o, lib.prism(name + '-in', lib.rrect(w - 2 * t, h - 2 * t, r - t), z0 - 1, z1 + 1))
    return o


for v in which or ['a', 'b', 'c']:
    lib.scene(size=110, height=40, px=12)
    plate = lib.box('plate', 0, 0, 300, 150, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    ink = lib.paint('green', GREEN, 0.5)
    if v == 'a':
        lib.cut_with(plate, lib.prism('seat', lib.rrect(W, H, 4), -0.8, 2))
        lib.prism('tab', lib.rrect(W, H, 4), -2, -0.02, lib.paint('anod', (0.008, 0.008, 0.009), 0.35))
        ring('line', W - 1, H - 1, 3.5, 0.6, -0.03, 0.0, ink)
    elif v == 'b':
        lib.cut_with(plate, ring('groove', W, H, 4, 0.8, -0.6, 2, None))
        ring('fill', W, H, 4, 0.8, -0.6, -0.15, ink)
    else:
        tab = lib.prism('tab', lib.rrect(W, H, 4), -1, 0.8, lib.paint('anod', (0.008, 0.008, 0.009), 0.35))
        b = tab.modifiers.new('bevel', 'BEVEL'); b.width = 0.35; b.segments = 3; b.limit_method = 'ANGLE'; tab.data.shade_smooth()
        ring('line', W - 1.4, H - 1.4, 3.3, 0.6, 0.8, 0.83, ink)
    lib.render(os.path.join(out, f'chip-{v}.png'))
