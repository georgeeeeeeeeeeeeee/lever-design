"""Aluminium part 3, the knobs (Lilt: Swing 72, Humanise 56, Dynamics and Independence 44) on the brushed plate,
the agreed knob form (K12 cap) in aluminium, the 72's pointer ochre (K13), the others dark.
a: all aluminium, a spun cap in a lightly knurled aluminium body. b: one piece, the spun face to a wide chamfer.
c: two-tone, a black knurled body with the spun aluminium cap (the graphite knob with a bright cap).

    blender -b -P render/kit/alu_knob.py -- render/out/alu-knob [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

out, which = lib.args()
os.makedirs(out, exist_ok=True)
A = dict(lib.KNOB, body=(0.50, 0.51, 0.53), cap=(0.62, 0.63, 0.65), cap_rough=0.25, cap_aniso=0.6, pointer=(0.02, 0.02, 0.022))
for v in which or ['a', 'b', 'c']:
    lib.scene(size=240, height=100)
    lib.box('plate', 0, 0, 400, 200, -4, 0, lib.brushed('alu', lib.ALU))
    r = A if v != 'c' else dict(A, body=lib.KNOB['body'])
    style = 'solid' if v == 'b' else 'cap'
    for d, x, ang in ((44, -82, -100), (56, -22, 20), (72, 60, 110)):
        lib.knob(d, r=dict(r, pointer=lib.OCHRE) if d == 72 else r, x=x, y=0, angle=ang, style=style,
                 height=(72 * 24 / 56) * 13 / 24 * lib.HERO_HEIGHT if d == 72 else None)
    lib.render(os.path.join(out, f'alu-knob-{v}.png'))
