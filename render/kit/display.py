"""Part 14, the display window (menus with a chevron, readouts, the long help strip): 180 x 26 px, smoked glass, a chevron
engraved at the right; the words are drawn by code. Glass here is a dark glossy dielectric, no transmission yet.
a: a 1 px step down to the glass (the brief). b: the glass flush, the plate's edge round it chamfered.
c: the glass in a 1 px raised frame of the key metal.

    blender -b -P render/kit/display.py -- render/out/display [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

W, H = 180, 26
out, which = lib.args()
os.makedirs(out, exist_ok=True)
glass = lambda: lib.paint('glass', (0.004, 0.004, 0.005), 0.06)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=220, height=60)
    plate = lib.box('plate', 0, 0, 400, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    if v == 'a':
        lib.cut_with(plate, lib.prism('win', lib.rrect(W, H, 3), -1.0, 2.0))
        lib.prism('glass', lib.rrect(W + 2, H + 2, 3), -3, -1.0, glass())
        b = plate.modifiers.new('bevel', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
        top = -1.0
    elif v == 'b':   # glass flush in a plain cut, the plate's edge chamfered wide so it catches a bright line
        lib.cut_with(plate, lib.prism('win', lib.rrect(W, H, 3), -3.0, 2.0))
        lib.prism('glass', lib.rrect(W + 2, H + 2, 3), -3, -0.15, glass())
        b = plate.modifiers.new('bevel', 'BEVEL'); b.width = 0.8; b.segments = 3; b.limit_method = 'ANGLE'
        top = -0.15
    else:
        lib.cut_with(plate, lib.prism('win', lib.rrect(W, H, 3), -3.0, 2.0))   # the plate opens under the frame
        fr = lib.prism('frame', lib.rrect(W + 8, H + 8, 6), -1, 1.0, lib.blasted('frame', lib.KEY_MAT))
        lib.cut_with(fr, lib.prism('frame-in', lib.rrect(W, H, 3), -3, 3))
        b = fr.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'; fr.data.shade_smooth()
        lib.prism('glass', lib.rrect(W + 1, H + 1, 3), -2, -0.3, glass())
        top = -0.3
    # the chevron: a shallow engraved V near the right end, pale fill so it reads on black glass
    cx = W / 2 - 12
    for i, pts in enumerate(lib.stroke([(cx - 3.5, 1.8), (cx, -1.8), (cx + 3.5, 1.8)], 1.2)):
        lib.prism(f'chev{i}', pts, top - 0.2, top + 0.08 + i * 0.003, lib.paint('chev', (0.42, 0.42, 0.40), 0.5))
    lib.render(os.path.join(out, f'display-{v}.png'))
