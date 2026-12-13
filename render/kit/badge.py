"""Part 6, the Aperture badge (the logo, assets/aperture.svg, exact shape): three versions (a engraved and filled pale, b raised and polished, c on an inset metal plate), 32 px wide as in the
header, in a 60 px frame.

    blender -b -P render/kit/badge.py -- render/out/badge [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

out, which = lib.args()
os.makedirs(out, exist_ok=True)
W = 32
for v in which or ['d', 'e', 'f']:
    lib.scene(size=60, px=16)
    plate = lib.box('plate', 0, 0, 120, 120, -4, 0, lib.blasted('plate', lib.GRAPHITE))
    shapes = lib.aperture(W)
    if v == 'a':           # engraved 0.5 px into the plate, filled pale
        for i, pts in enumerate(shapes):
            lib.cut_with(plate, lib.prism(f'cut{i}', pts, -0.5, 1.0))
            lib.prism(f'fill{i}', pts, -0.5, -0.12, lib.paint('fill', (0.62, 0.62, 0.60), 0.6))
    elif v == 'c':         # a small plate of lighter satin metal set into the face, the mark engraved and filled black
        lib.cut(plate, 0, 0, W + 10, W * 176 / 210 + 10, -0.6, 1.0, name='seat')
        badge = lib.box('badge', 0, 0, W + 10, W * 176 / 210 + 10, -4, -0.1, lib.spun('badge', (0.30, 0.31, 0.33), 0.35, 0.3), bevel=0.4, segs=2)
        for i, pts in enumerate(shapes):
            lib.cut_with(badge, lib.prism(f'cut{i}', pts, -0.6, 1.0))
            lib.prism(f'fill{i}', pts, -0.6, -0.22, lib.paint('ink', (0.01, 0.01, 0.012), 0.5))
    elif v == 'b':         # raised 0.6 px, polished tops, on the plate
        for i, pts in enumerate(shapes):
            lib.prism(f'mark{i}', pts, -0.2, 0.6, lib.polished('mark', base=(0.30, 0.31, 0.33), rough=0.22))
    elif v == 'd':         # round 2 (George: b is closest; pressed in more?): pressed 1.5 px into the plate, chamfered
        for i, pts in enumerate(shapes):
            lib.cut_with(plate, lib.prism(f'cut{i}', pts, -1.5, 1.0))
    elif v == 'e':         # cut right out of the metal: a stencil through the plate, dark beneath
        for i, pts in enumerate(shapes):
            lib.cut_with(plate, lib.prism(f'cut{i}', pts, -5.0, 1.0))
        lib.box('under', 0, 0, 120, 120, -9, -8, lib.paint('under', (0.004, 0.004, 0.005), 0.9))
    elif v == 'f':         # cut out, with a polished plate behind it that catches the light through the cut
        for i, pts in enumerate(shapes):
            lib.cut_with(plate, lib.prism(f'cut{i}', pts, -5.0, 1.0))
        lib.box('under', 0, 0, 120, 120, -6, -4.2, lib.polished('under', base=(0.30, 0.31, 0.33), rough=0.25))
    if v in ('d', 'e', 'f'):  # chamfer the cut's edges so they catch a thin bright line
        b = plate.modifiers.new('chamfer', 'BEVEL'); b.width = 0.35; b.segments = 2; b.limit_method = 'ANGLE'
    lib.render(os.path.join(out, f'badge-{v}.png'))
