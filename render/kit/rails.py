"""Part 4, the side rails (graphite; D2: dark rails with a bright edge): three versions. The left rail, 18 px wide,
against the agreed plate.

    blender -b -P render/kit/rails.py -- render/out/rails [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

DARK = dict(lib.GRAPHITE, base=(0.018, 0.019, 0.021), rough=0.55)
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120)
    rail_x = -60 + 9 - 2                      # an 18 px rail whose outer edge sits just past the frame
    inner = rail_x + 9                        # the plate starts where the rail ends: no shared surfaces
    lib.box('plate', (inner + 140) / 2, 0, 140 - inner, 200, -4, 0, lib.blasted('plate', lib.GRAPHITE), bevel=lib.SEAM_CHAMFER, segs=2)
    if v == 'a':    # flat rail 2 px proud, a polished 1 px chamfer along its edges
        r = lib.box('rail', rail_x, 0, 18, 300, -4, 2, lib.blasted('rail', DARK))
        r.data.materials.append(lib.polished('edge'))
        b = r.modifiers.new('bevel', 'BEVEL'); b.width = 1.0; b.segments = 1; b.material = 1
    elif v == 'b':  # rail 4 px proud with a rounded top: a soft highlight along the shoulder
        r = lib.box('rail', rail_x, 0, 18, 300, -4, 4, lib.blasted('rail', DARK))
        b = r.modifiers.new('bevel', 'BEVEL'); b.width = 3.5; b.segments = 10
        r.data.shade_smooth()
    else:           # flush rail, a seam between it and the plate, a polished chamfer at the seam
        r = lib.box('rail', rail_x - 0.4, 0, 18, 300, -4, 0, lib.blasted('rail', DARK))
        r.data.materials.append(lib.polished('edge'))
        b = r.modifiers.new('bevel', 'BEVEL'); b.width = 0.9; b.segments = 1; b.material = 1
    lib.knob(36, x=10, y=10, angle=20)
    lib.render(os.path.join(out, f'rails-{v}.png'))
