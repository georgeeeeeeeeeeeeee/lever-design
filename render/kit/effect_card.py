"""Part 19, the effect card (Scatter's Effects bay): a 120 x 70 px module with 3 px corners, a pinhole lamp (K19) top right,
a short bar linking it to the next card off the right edge. Name and knobs come from other parts.
a: a plate screwed on, 1.5 px proud, four small countersunk screws (the brief). b: the card set in a pocket like the agreed keys (K15), top 1 px proud.
c: the card as an inset panel (K7) cut into the face, no separate plate.

    blender -b -P render/kit/effect_card.py -- render/out/effect-card [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

W, H, X = 120, 70, -20
out, which = lib.args()
os.makedirs(out, exist_ok=True)
CARD = dict(lib.KEY_MAT, base=(0.036, 0.037, 0.041))


def bev(ob, w=0.6):
    b = ob.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = 3; b.limit_method = 'ANGLE'
    return ob


def pinhole(target, x, y, top):
    lib.cut_with(target, lib.prism(f'hole{x}', lib.rrect(2.4, 2.4, 1.2, x, y), top - 8, top + 1))
    lib.box(f'diff{x}', x, y, 4, 4, top - 2.0, top - 1.2, lib.paint('frost', (0.05, 0.045, 0.04), 0.8))


for v in which or ['a', 'b', 'c']:
    lib.scene(size=200, height=110)
    plate = lib.box('plate', 0, 0, 400, 250, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    if v == 'a':
        card = lib.prism('card', lib.rrect(W, H, 3, X), 0, 1.5, lib.blasted('card', CARD)); top = 1.5
    elif v == 'b':
        lib.cut_with(plate, lib.prism('pocket', lib.rrect(W + 2, H + 2, 4, X), -2.5, 1))
        card = lib.prism('card', lib.rrect(W, H, 3, X), -2.5, 1.0, lib.blasted('card', CARD)); top = 1.0
    else:
        lib.cut_with(plate, lib.prism('inset', lib.rrect(W, H, 3, X), -1.1, 1))
        card = lib.prism('card', lib.rrect(W + 2, H + 2, 3, X), -3, -0.6, lib.blasted('card', dict(lib.GRAPHITE, base=lib.PANEL['floor']))); top = -0.6
        bev(plate, 0.25)
    pinhole(card, X + W / 2 - 16, H / 2 - 10, top)   # clear of the corner screw
    if v == 'a':
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = X + sx * (W / 2 - 6), sy * (H / 2 - 6)
                bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.0, radius2=2.0, depth=1.0, location=(x, y, top - 0.5))
                lib.cut_with(card, bpy.context.object)
                bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.0, radius2=1.8, depth=0.95, location=(x, y, top - 0.5))
                h = bpy.context.object; h.data.materials.append(lib.paint('oxide', (0.012, 0.012, 0.013), 0.35))
                bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.7, depth=1.0, location=(x, y, top))
                lib.cut_with(h, bpy.context.object)
    if v != 'c':
        bev(card, 0.6)
    # the link bar to the next card, off the right edge
    lz = top if v != 'c' else 0.0
    bev(lib.prism('link', lib.rrect(60, 8, 2, X + W / 2 + 28, 0), lz - 1.0, lz + 0.6, lib.blasted('link', CARD)), 0.4)
    lib.render(os.path.join(out, f'effect-card-{v}.png'))
