"""Aluminium part 4, the segmented switch (Lilt's 1/8 / 1/16 grid) in the agreed form (K20: sunk channel, raised slider),
two positions, at 24 and 16 px, on the brushed plate.
a: darker grey channel, light satin aluminium slider (the brief). b: black channel, aluminium slider (ties to the two-tone knobs).
c: aluminium channel floor, black slider (the knob's black body as the moving part).

    blender -b -P render/kit/alu_switch.py -- render/out/alu-switch [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

SIZES = ((24, 96, 14), (16, 64, -16))
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=140, height=70, px=10)
    plate = lib.box('plate', 0, 0, 300, 200, -4, 0, lib.brushed('plate', lib.ALU))
    floor_mat = {'a': lib.blasted('floor', dict(lib.GRAPHITE, base=(0.16, 0.165, 0.17), rough=0.45)),
                 'b': lib.blasted('floor', dict(lib.GRAPHITE, base=lib.PANEL['floor'])),
                 'c': lib.brushed('floor', dict(lib.ALU, base=(0.42, 0.43, 0.45)))}[v]
    sl_mat = lib.blasted('slider', lib.KEY_MAT) if v == 'c' else lib.spun('slider', (0.62, 0.63, 0.65), 0.28, 0.4)
    for n, (H, W, y) in enumerate(SIZES):
        seg = W / 2
        lib.cut_with(plate, lib.prism(f'ch{n}', lib.rrect(W, H, H / 2, 0, y), -1.4, 2.0))
        lib.box(f'floor{n}', 0, y, W + 2, H + 2, -2.5, -1.2, floor_mat)
        sl = lib.prism(f'sl{n}', lib.rrect(seg - 2, H - 3, (H - 3) / 2, -W / 2 + seg / 2, y), -1.2, 0.4, sl_mat)
        b = sl.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'
    lib.render(os.path.join(out, f'alu-switch-{v}.png'))
