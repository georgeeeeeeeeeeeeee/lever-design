"""Part 13, the segmented switch (bay tabs, header choices, small inline ones): three positions, the first selected,
at three heights (30, 24, 16 px) stacked. Labels are drawn by code.
a: a sunk channel with rounded ends; the selected segment is a raised slider in it (the brief).
b: a pocket for each segment, as the key row (K17); the selected one is a key standing in its pocket, the others empty.
c: no channel: each segment is a pocketed key (K15/K17), the selected one up and the others pressed down.

    blender -b -P render/kit/switch.py -- render/out/switch [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

SIZES = ((30, 150, 34), (24, 120, 0), (16, 84, -28))   # height, width, y
out, which = lib.args()
os.makedirs(out, exist_ok=True)


def bevelled(ob, w=0.5):   # flat shaded: smooth shading bent the long top's normals into a glossy streak
    b = ob.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = 3; b.limit_method = 'ANGLE'
    return ob


for v in which or ['a', 'b', 'c']:
    lib.scene(size=200, height=100)
    plate = lib.box('plate', 0, 0, 400, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    for n, (H, W, y) in enumerate(SIZES):
        seg = W / 3
        if v == 'a':
            lib.cut_with(plate, lib.prism(f'ch{n}', lib.rrect(W, H, H / 2, 0, y), -1.4, 2.0))
            lib.box(f'floor{n}', 0, y, W + 2, H + 2, -2.5, -1.2, lib.blasted(f'floor{n}', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
            bevelled(lib.prism(f'sl{n}', lib.rrect(seg - 2, H - 3, (H - 3) / 2, -W / 2 + seg / 2, y), -1.2, 0.4, lib.blasted(f'sl{n}', lib.KEY_MAT)))
        else:
            gap = 3.0
            for i in range(3):
                x = -W / 2 + seg / 2 + i * seg
                if v == 'b' and i > 0:   # an empty pocket
                    lib.cut_with(plate, lib.prism(f'p{n}{i}', lib.rrect(seg - gap + 2, H + 2, 4, x, y), -1.6, 2.0))
                    lib.box(f'pf{n}{i}', x, y, seg, H + 4, -2.5, -1.4, lib.blasted(f'pf{n}{i}', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
                else:
                    lib.pocket_key(plate, f'k{n}{i}', seg - gap, H, x, y, pressed=(v == 'c' and i > 0))
    lib.render(os.path.join(out, f'switch-{v}.png'))
