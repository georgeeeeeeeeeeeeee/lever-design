"""Part 1, the faceplate (graphite): three versions for George to pick from, each with the plate's machined edge on the
left (facing the light) and a 44 px knob on it for scale. All three keep D2: black anodised, bead-blasted, never brushed.

    blender -b -P render/kit/plate.py -- render/out/plate [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

VERSIONS = {
    'a': ('Fine, satin', dict(lib.GRAPHITE, rough=0.46, rough_var=0.06, grain=2.5, grain_depth=0.30)),
    'b': ('Coarse, matt', dict(lib.GRAPHITE, rough=0.62, rough_var=0.10, grain=1.2, grain_depth=0.60, sparkle=0.35)),
    'c': ('Fine, handled', dict(lib.GRAPHITE, base=(0.034, 0.032, 0.031), rough=0.54, rough_var=0.24, grain=2.0, grain_depth=0.35)),
}
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or list(VERSIONS):
    name, recipe = VERSIONS[v]
    lib.scene(size=120)
    lib.plate(recipe, edge='left')
    lib.knob(44, x=14, y=4, angle=-40)
    lib.render(os.path.join(out, f'plate-{v}.png'))
