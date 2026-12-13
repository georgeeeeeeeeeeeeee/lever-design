"""Part: the screen (wiki/screens.md). Splinter's degraded LCD first, end to end; the open choice is the reflection,
which is one choice for the whole suite (S3). Each version renders:
  screen-<v>-base.png   housing + backing + stand-in content, no glass (the baked layers 1-3)
  screen-<v>-glass.png  the glass-only overlay (everything else holdout, transparent film and glass), layer 4
  screen-<v>.png        the preview: glass laid over the base with a screen blend, as the plug-in will do it
(Rendering the glass in the same pass as the screen washed the whole pane grey, so the layers are kept apart as
screens.md says.)
The content here is a stand-in buffer waveform with a faint ghost (the degraded LCD); in the plug-in it is live code.
a: soft studio, a big soft light over the top-left corner. b: a window shape (four panes) over the top-left.
c: one soft streak along the top edge only.

    blender -b -P render/kit/screen.py -- render/out/screen [a b c]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

W, H, D = 240, 110, 2.0
LCD = (0.0045, 0.0068, 0.0048)          # dark grey-green backing (screens.md); paint is non-metal, so far darker than the plate value to read the same
OPACITY = 1.0                          # the overlay's strength in the plug-in (a code value, tunable)
INK = (0.23, 0.57, 0.39)               # palette pale green (#84c7a8), the content stand-in
out, which = lib.args()
os.makedirs(out, exist_ok=True)


def glass_mat(rough=0.02):
    m, nt, p = lib._new('glass')
    p.inputs['Base Color'].default_value = (1, 1, 1, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = 1.5
    return m


def emitter(name, pts, strength):
    """A light shape above the screen, seen only in reflections (ortho top-down: the glass mirrors straight up)."""
    ob = lib.prism(name, pts, 200, 200.1, lib.emissive(name, (1, 1, 1.02), strength, base=(0, 0, 0)))
    ob.visible_camera = False; ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_transmission = False
    return ob


def wave(n=240):
    import random
    random.seed(4)
    pts, env = [], 0
    for i in range(n):
        x = -W / 2 + 10 + i * (W - 20) / n
        env = 0.85 * env + 0.15 * (1.0 if (i // 30) % 2 == 0 else 0.35)
        pts.append((x, math.sin(i * 0.9) * 30 * env * (0.6 + 0.4 * random.random())))
    return pts


for v in which or ['a', 'b', 'c']:
    lib.scene(size=300, height=150, px=6)
    plate = lib.box('plate', 0, 0, 500, 300, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    lib.cut_with(plate, lib.prism('win', lib.rrect(W, H, 4), -D - 0.5, 2.0))
    b = plate.modifiers.new('bevel', 'BEVEL'); b.width = 0.4; b.segments = 2; b.limit_method = 'ANGLE'
    others = [plate]
    bm = lib.paint('lcd', LCD, 0.9); bm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1   # matte: the studio light's sheen greyed it (K33)
    others.append(lib.box('backing', 0, 0, W + 2, H + 2, -D - 2, -D, bm))
    for k, (dx, s) in enumerate(((0, 0.9), (1.6, 0.18))):       # the trace and its faint ghost
        for i, q in enumerate(lib.stroke([(x + dx, y) for x, y in wave()], 0.9)):
            others.append(lib.prism(f'w{k}{i}', q, -D + 0.01 + k * 0.01, -D + 0.05 + k * 0.01, lib.emissive(f'ink{k}', INK, s, base=(0, 0, 0))))
    g = lib.prism('glass', lib.rrect(W, H, 4), -0.9, -0.3, glass_mat())
    m = g.modifiers.new('bevel', 'BEVEL'); m.width = 0.3; m.segments = 3; m.limit_method = 'ANGLE'
    g.visible_shadow = False
    # light linking: the room's big overhead fill would mirror as a grey haze over the whole glass, so the glass
    # does not receive it; the plate still does (its look depends on it). The glass reflects only the shape we choose.
    rc = bpy.data.collections.new('fill-receivers'); rc.objects.link(g)
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA':
            o.light_linking.receiver_collection = rc
    rc.collection_objects[0].light_linking.link_state = 'EXCLUDE'
    if v == 'a':
        emitter('soft', lib.rrect(170, 90, 40, -W / 2 + 20, H / 2 - 5), 2.0)
    elif v == 'b':
        for ix in range(2):
            for iy in range(2):
                emitter(f'pane{ix}{iy}', lib.rrect(34, 26, 1, -W / 2 + 34 + ix * 38, H / 2 - 20 - iy * 30), 2.5)
    else:
        emitter('streak', lib.rrect(W - 30, 12, 6, 0, H / 2 - 9), 2.0)
    g.hide_render = True
    lib.render(os.path.join(out, f'screen-{v}-base.png'))
    g.hide_render = False
    # the glass-only pass
    s = bpy.context.scene; s.render.film_transparent = True; s.cycles.film_transparent_glass = True
    for o in s.objects:
        if o.type == 'MESH' and o.name != 'glass' and not o.name.startswith(('soft', 'pane', 'streak')):
            o.is_holdout = True
    lib.render(os.path.join(out, f'screen-{v}-glass.png'))
    # the preview composite: screen blend, out = 1 - (1 - base)(1 - glass * alpha * OPACITY)
    import numpy as np
    def load(p):
        im = bpy.data.images.load(os.path.abspath(p)); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        return im, a
    bi, base = load(os.path.join(out, f'screen-{v}-base.png')); _, gl = load(os.path.join(out, f'screen-{v}-glass.png'))
    k = gl[..., 3:4] * OPACITY
    res = base.copy(); res[..., :3] = 1 - (1 - base[..., :3]) * (1 - gl[..., :3] * k)
    bi.pixels[:] = res.ravel(); bi.filepath_raw = os.path.abspath(os.path.join(out, f'screen-{v}.png')); bi.file_format = 'PNG'; bi.save()
