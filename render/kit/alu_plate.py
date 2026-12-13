"""Aluminium part 1, the plate (Lilt's face): a patch with its left edge chamfered 1 px (catching the bright line).
a: fine brushed, straight horizontal grain (the brief). b: coarser brushing, more visible lines. c: bead-blasted satin aluminium, no grain direction.

    blender -b -P render/kit/alu_plate.py -- render/out/alu-plate [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

RECIPE = {
    'a': lib.ALU,
    'b': dict(lib.ALU, grain=1.2, streak=0.01, depth=0.5, rough=0.34),
    'c': None,
}
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120)
    mat = lib.brushed('alu', RECIPE[v]) if RECIPE[v] else lib.blasted('alu', dict(lib.GRAPHITE, base=lib.ALU['base'], rough=0.38, grain=3.0, grain_depth=0.2))
    end = 120 * 0.5 - 120 * 0.18; w = 160
    lib.box('plate', -(end - w / 2), 0, w, 160, -4, 0, mat, bevel=1.0, segs=3)
    lib.box('beyond', 0, 0, 360, 360, -12, -10, lib.paint('beyond', (0.004, 0.004, 0.0045), 0.9))
    lib.render(os.path.join(out, f'alu-plate-{v}.png'))
