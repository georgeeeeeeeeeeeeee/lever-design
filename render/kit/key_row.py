"""Part 10, the key row (one of a set chosen: Lilt's Band, Splinter's Corrupt types), from the agreed pocketed key:
five 44 x 24 px keys, the second pressed. a: one shared pocket, hairline gaps. b: a pocket each, plate between.
c: a raised machined frame holding the keys.

    blender -b -P render/kit/key_row.py -- render/out/key-row [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

W, H, N = 44, 24, 5
out, which = lib.args()
os.makedirs(out, exist_ok=True)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=280, height=50)
    plate = lib.box('plate', 0, 0, 500, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    gap = {'a': 1.0, 'b': 4.0, 'c': 1.0}[v]
    total = N * W + (N - 1) * gap
    if v in ('a', 'c'):
        lib.cut_with(plate, lib.prism('pocket', lib.rrect(total + 2, H + 2, 4), -2.5, 3.0))
    if v == 'c':   # a frame 1.2 px proud round the shared pocket
        fr = lib.prism('frame', lib.rrect(total + 8, H + 8, 6), -1, 1.2, lib.blasted('frame', lib.KEY_MAT))
        lib.cut_with(fr, lib.prism('frame-in', lib.rrect(total + 2, H + 2, 4), -3, 3))
        b = fr.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'; fr.data.shade_smooth()
    for i in range(N):
        x = -total / 2 + W / 2 + i * (W + gap)
        if v == 'b':
            lib.pocket_key(plate, f'k{i}', W, H, x, pressed=(i == 1))
        else:
            k = lib.prism(f'k{i}', lib.rrect(W, H, 2.0, x), -2.5, 1.0 - (lib.PRESS if i == 1 else 0.0), lib.blasted(f'k{i}', lib.KEY_PRESSED if i == 1 else lib.KEY_MAT))
            b = k.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'; k.data.shade_smooth()
    lib.render(os.path.join(out, f'key-row-{v}.png'))
