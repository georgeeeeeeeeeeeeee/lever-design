"""Part 8, the large knob (72 px, ochre pointer: Scatter's Morph, any plug-in's main control): three versions of the
agreed knob a at 72 px. a: the same knob, larger. b: with a flange, a thin wider disc at its base. c: taller, with
more of the knurled skirt showing.

    blender -b -P render/kit/hero_knob.py -- render/out/hero-knob [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

R = 72 * 24.0 / 56.0
HERO = dict(lib.KNOB, pointer=lib.OCHRE)
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=120)
    lib.plate(lib.GRAPHITE)
    if v == 'b':
        bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=R * 1.13, depth=1.4, location=(0, 0, 0.7))
        f = bpy.context.object; lib._bevel(f, 0.5, 3); f.data.materials.append(lib.knurled('flange', lib.KNOB['body'], 0.35, 0.0001))
        k = lib.knob(72, r=HERO, angle=40, style=lib.KNOB_STYLE); k.location.z = 1.4
    else:
        lib.knob(72, r=HERO, angle=40, style=lib.KNOB_STYLE, height=(R * 13 / 24) * (1.45 if v == 'c' else 1.0))
    lib.render(os.path.join(out, f'hero-knob-{v}.png'))
