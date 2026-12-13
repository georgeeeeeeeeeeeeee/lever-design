"""Part 18, engraving (wordmark, captions, labels, tick rings, scales): the word BUFFER, spaced capitals in the house
condensed face (Barlow Condensed 600, assets/fonts), 3 mm tall (about 12 px), with a short scale beneath. In the plug-ins text
stays drawn by code; this sets the recipe (fill, shadow above, light below).
a: engraved and filled pale warm grey (the brief). b: engraved, left bare, read by shadow and light only. c: printed pale on the surface.

    blender -b -P render/kit/engraving.py -- render/out/engraving [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'barlow-condensed-latin-600-normal.ttf')
out, which = lib.args()
os.makedirs(out, exist_ok=True)


def word(text, size, x, y, z0, z1, spacing=1.35):
    bpy.ops.object.text_add(location=(x, y, z0))
    t = bpy.context.object; t.data.body = text; t.data.font = bpy.data.fonts.load(FONT)
    t.data.size = size; t.data.space_character = spacing; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.data.extrude = (z1 - z0) / 2; t.location.z = (z0 + z1) / 2
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object


fillc = (0.62, 0.60, 0.56)
for v in which or ['a', 'b', 'c']:
    lib.scene(size=110, height=50, px=16)
    plate = lib.box('plate', 0, 0, 300, 150, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    marks = [lib.rrect(0.8, 4 if i in (0, 5, 10) else 2.4, 0.3, -30 + i * 6, -10 - (2 if i in (0, 5, 10) else 1.2)) for i in range(11)]
    if v == 'c':
        w = word('BUFFER', 16, 0, 6, 0.0, 0.06); w.data.materials.append(lib.paint('ink', fillc, 0.55))
        for i, m in enumerate(marks): lib.prism(f'm{i}', m, 0.0, 0.06, lib.paint('ink', fillc, 0.55))
    else:
        lib.cut_with(plate, word('BUFFER', 16, 0, 6, -0.6, 1.0))
        for i, m in enumerate(marks): lib.cut_with(plate, lib.prism(f'mc{i}', m, -0.6, 1))
        if v == 'a':
            w = word('BUFFER', 16, 0, 6, -0.6, -0.15); w.data.materials.append(lib.paint('fill', fillc, 0.6))
            for i, m in enumerate(marks): lib.prism(f'm{i}', m, -0.6, -0.15, lib.paint('fill', fillc, 0.6))
    lib.render(os.path.join(out, f'engraving-{v}.png'))
