"""Phase 4: the locked kit as the images the plug-ins draw (drop-in for assets/ui, same names and sizes).
Rendered at 4x (4 render px per UI px), scaled down to @2x in linear light with alpha (K35).
  gknob-36/44/56/72@2x.png  knob body only (the pointer is code), transparent, its real shadow kept (shadow catcher);
                            frame = LeverLook::bodySize (50/61/78/100 px), the 72 taller (K14)
  plate-graphite@2x.png     the plate, 1224 x 800, even (the falloff is the code layer, K36)
  rail-left/right@2x.png    the flush rail with its polished chamfer (K10), 18 x 800

    blender -b -P render/kit/export_assets.py -- render/out/assets [knobs plate rails]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
import numpy as np
bpy = lib.bpy

out, which = lib.args()
which = which or ['knobs', 'plate', 'rails']
os.makedirs(out, exist_ok=True)
SS = 4                                            # render px per UI px; saved at 2


def save2x(tmp, name, alpha):
    im = bpy.data.images.load(os.path.abspath(tmp)); W, H = im.size
    p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    lin = np.power(np.clip(p[..., :3], 0, 1), 2.2); a = p[..., 3:4] if alpha else np.ones_like(p[..., 3:4])
    pre = np.concatenate([lin * a, a], axis=2)
    f = SS // 2; h, w = H // f, W // f
    d = pre[:h * f, :w * f].reshape(h, f, w, f, 4).mean(axis=(1, 3))
    al = d[..., 3:4]; col = np.power(np.clip(d[..., :3] / np.maximum(al, 1e-6), 0, 1), 1 / 2.2)
    o = np.concatenate([col, al if alpha else np.ones_like(al)], axis=2)
    img = bpy.data.images.new(name, w, h, alpha=alpha); img.pixels[:] = o.ravel()
    img.filepath_raw = os.path.abspath(os.path.join(out, name)); img.file_format = 'PNG'
    img.save(); os.remove(tmp); print('ASSET', name, w, h)


if 'knobs' in which:
    for knob, body in ((36, 50), (44, 61), (56, 78), (72, 100)):
        sc = lib.scene(size=body, px=SS, samples=128); sc.render.film_transparent = True
        catcher = lib.box('catcher', 0, 0, 400, 400, -4, 0, lib.blasted('plate', lib.GRAPHITE)); catcher.is_shadow_catcher = True
        R = knob * 24.0 / 56.0
        hold = lib.knob(knob, x=0, y=0, style=lib.KNOB_STYLE, height=(R * 13 / 24 * lib.HERO_HEIGHT) if knob == 72 else None)
        for ch in hold.children:
            if ch.data and ch.data.materials and ch.data.materials[0].name.startswith('pointer'):
                ch.hide_render = True                      # the pointer is drawn by code
        tmp = os.path.join(out, f'_k{knob}.png'); lib.render(tmp); save2x(tmp, f'gknob-{knob}@2x.png', True)

if 'plate' in which:
    lib.scene(size=1224, height=800, px=SS, samples=64)
    lib.box('plate', 0, 0, 1300, 900, -4, 0, lib.blasted('plate', lib.GRAPHITE))
    tmp = os.path.join(out, '_plate.png'); lib.render(tmp); save2x(tmp, 'plate-graphite@2x.png', False)

if 'rails' in which:
    # K10 (rails.py version c): a dark flush rail, polished chamfers along its long edges. Rendered a little wider than
    # 18 px with the rail centred, then cropped to 18, so the chamfers sit inside the image and catch the light.
    DARK = dict(lib.GRAPHITE, base=(0.016, 0.017, 0.019), rough=0.46)
    lib.scene(size=18, height=800, px=SS, samples=64)
    r = lib.box('rail', 0, 0, 18, 900, -4, 0, lib.blasted('rail', DARK))
    r.data.materials.append(lib.polished('edge', base=(0.30, 0.31, 0.33), rough=0.2))
    b = r.modifiers.new('bevel', 'BEVEL'); b.width = 0.9; b.segments = 2; b.material = 1; b.limit_method = 'ANGLE'
    tmp = os.path.join(out, '_rail.png'); lib.render(tmp); save2x(tmp, 'rail-left@2x.png', False)
    import shutil; shutil.copy(os.path.join(out, 'rail-left@2x.png'), os.path.join(out, 'rail-right@2x.png'))   # same light on both sides
