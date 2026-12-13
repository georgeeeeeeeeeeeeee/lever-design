"""Part 9, the key: three versions, each shown up, pressed, and up with a lamp socket (64 x 26 px, 3 px corners).
a: flat top, 2 px proud, a fine chamfer. b: a cushioned top, softly rounded all over. c: set in a pocket cut into the
plate, top just above the surface.

    blender -b -P render/kit/key.py -- render/out/key [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

W, H, RC = 64, 26, 3.0
KEY = dict(lib.GRAPHITE, base=(0.026, 0.027, 0.030), rough=0.40, grain_depth=0.15)
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=240, height=60)
    plate = lib.box('plate', 0, 0, 400, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    for i, (x, state) in enumerate(((-78, 'up'), (0, 'pressed'), (78, 'lamp'))):
        top = {'a': 2.0, 'b': 2.6, 'c': 1.0}[v] - (1.6 if state == 'pressed' else 0.0)
        if v == 'c':   # the pocket, 1 px round the key
            lib.cut_with(plate, lib.prism(f'pocket{i}', lib.rrect(W + 2, H + 2, RC + 1, x), -2.5, 1.0))
        k = lib.prism(f'key{i}', lib.rrect(W, H, RC, x), -2.5, top, lib.blasted(f'key{i}', KEY))
        b = k.modifiers.new('bevel', 'BEVEL'); b.limit_method = 'ANGLE'
        b.width, b.segments = {'a': (0.5, 3), 'b': (1.6, 8), 'c': (0.5, 3)}[v]
        k.modifiers.new('wn', 'WEIGHTED_NORMAL'); k.data.shade_smooth()
        if state == 'lamp':
            lib.lamp_socket(x - W / 2 + 10, 0, top, target=k)   # the pinhole lamp (K19)
    lib.render(os.path.join(out, f'key-{v}.png'))
