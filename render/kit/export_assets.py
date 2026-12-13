"""Phase 4: the locked kit as the images the plug-ins draw (drop-in for assets/ui, same names and sizes).
Rendered at 4x (4 render px per UI px), scaled down to @2x in linear light with alpha (K35).
  gknob-36/44/56/72@2x.png  knob body only (the pointer is code), transparent, its real shadow kept (shadow catcher);
                            frame = LeverLook::bodySize (50/61/78/100 px), the 72 taller (K14)
  plate-graphite@2x.png     the plate, 1224 x 800, even (the falloff is the code layer, K36)
  rail-left/right@2x.png    the flush rail with its polished chamfer (K10), 18 x 800
  gkey-up/down@2x.png       the pocket key (K15) 60 x 30 in its 1 px pocket, 3 px transparent margin (shadow), for 9-slice
                            (corner 7 px at 1x); down = pressed, lower and darker (the selected one)
  gtrack-H / gslider-H@2x   the switch (K20) at H = 24, 26, 28, 30: the sunk round-ended channel 120 wide, and the raised
                            slider (H - 4 high) on its own, 3 px margin; 3-slice (caps H/2 + 3 and (H-4)/2 + 3 at 1x)
  gdisplay@2x.png           the display window (K21: a 1 px step down to smoked glass) 120 x 28, 3 px margin, 9-slice
                            (corner 6 px at 1x); the chevron and the words stay code
  gscreen-W-H@2x.png        a screen well at its real size (Splinter: 796 x 316 buffer, 220 x 110 scope), 6 px margin:
                            housing and the LCD backing (screens.md layers 1-2, matte grey-green as screen.py)
  gscreen-W-H-glass@2x.png  its glass-only overlay (layer 4, S5): a rim round the glass and a soft sheen along the top
                            edge, everything else holdout
  glamp-off/on@2x.png       the pinhole lamp (K19) in a key top, 5.5 px hole, 10 px frame (the glow stays code)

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
ALU_PLATE_EV = 2.6                                # K38: the aluminium plate's exposure lift (plate only)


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


def fade_edge(path, knob):
    """The knob's soft shadow (the room it blocks) reaches the frame's edge and stops there: a square on a bright
    plate. Fade the shadow's alpha to nothing between the knob's rim and the frame's edge; the knob is untouched."""
    im = bpy.data.images.load(os.path.abspath(path)); W, H = im.size
    p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - (W - 1) / 2, yy - (H - 1) / 2)
    rk, re = knob * 24.0 / 56.0 * 2 + 2, W / 2 - 1          # knob rim (2x px, plus the bevel), frame edge
    t = np.clip((re - r) / (re - rk), 0, 1); w = t * t * (3 - 2 * t)
    p[..., 3] *= np.where(r > rk, w, 1.0)
    im.pixels[:] = p.ravel(); im.filepath_raw = os.path.abspath(path); im.file_format = 'PNG'; im.save()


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


def transparent(size, height):
    sc = lib.scene(size=size, height=height, px=SS, samples=128); sc.render.film_transparent = True
    return sc


FLOOR = lambda: lib.paint('floor', (0.004, 0.004, 0.0045), 0.9)

if 'keys' in which:
    for name, pressed in (('gkey-up@2x.png', False), ('gkey-down@2x.png', True)):
        transparent(66, 36)
        cat = lib.box('catcher', 0, 0, 200, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE)); cat.is_shadow_catcher = True
        lib.box('floor', 0, 0, 70, 40, -6, -2.4, FLOOR())
        lib.pocket_key(cat, 'key', 60, 30, 0, 0, pressed=pressed)
        tmp = os.path.join(out, '_key.png'); lib.render(tmp); save2x(tmp, name, True)

if 'switches' in which:
    for H in (24, 26, 28, 30):
        transparent(126, H + 6)
        cat = lib.box('catcher', 0, 0, 300, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE)); cat.is_shadow_catcher = True
        lib.cut_with(cat, lib.prism('ch', lib.rrect(120, H, H / 2), -1.4, 2.0))
        lib.box('floor', 0, 0, 124, H + 4, -2.5, -1.2, lib.blasted('floor', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
        tmp = os.path.join(out, '_tr.png'); lib.render(tmp); save2x(tmp, f'gtrack-{H}@2x.png', True)
        h = H - 4
        transparent(86, h + 6)
        cat = lib.box('catcher', 0, 0, 300, 200, -4, -1.2, lib.blasted('floor', lib.GRAPHITE)); cat.is_shadow_catcher = True
        sl = lib.prism('sl', lib.rrect(80, h, h / 2), -1.2, 0.4, lib.blasted('slider', lib.KEY_MAT))
        b = sl.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'
        tmp = os.path.join(out, '_sl.png'); lib.render(tmp); save2x(tmp, f'gslider-{H}@2x.png', True)

if 'lamps' in which:
    for name, lit in (('glamp-off@2x.png', False), ('glamp-on@2x.png', True)):
        transparent(10, 10)   # a 5.5 px hole: at UI size the kit's 2.4 px pinhole read as a speck, and a lamp is state
        top = lib.box('keytop', 0, 0, 40, 40, -4, 0, lib.blasted('plate', lib.KEY_MAT)); top.is_shadow_catcher = True
        lib.cut_with(top, lib.prism('hole', lib.rrect(5.5, 5.5, 2.75), -8, 1))
        b = top.modifiers.new('chamfer', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
        mat = lib.emissive('lit', (0.85, 0.30, 0.02), 1.1, base=(0.05, 0.02, 0.0)) if lit else lib.paint('frost', (0.05, 0.045, 0.04), 0.8)
        lib.box('diff', 0, 0, 8, 8, -1.6, -0.9, mat)
        tmp = os.path.join(out, '_lamp.png'); lib.render(tmp); save2x(tmp, name, True)


if 'displays' in which:
    transparent(126, 34)
    cat = lib.box('catcher', 0, 0, 300, 200, -6, 0, lib.blasted('plate', lib.GRAPHITE)); cat.is_shadow_catcher = True
    lib.cut_with(cat, lib.prism('win', lib.rrect(120, 28, 3), -1.6, 2.0))   # below the glass top: level with it, the two fought and the glass came out half transparent
    b = cat.modifiers.new('bevel', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
    lib.prism('glass', lib.rrect(122, 30, 3), -3, -1.0, lib.paint('glass', (0.004, 0.004, 0.005), 0.06))
    tmp = os.path.join(out, '_disp.png'); lib.render(tmp); save2x(tmp, 'gdisplay@2x.png', True)

def screens(prefix, plate_mat, sizes, backing=None):
    M, D = 6, 2.0
    LCD = backing or (0.0032, 0.0049, 0.0034)                     # a little darker than screen.py's, so the buffer's drawing keeps its contrast
    for W, H in sizes:
        transparent(W + 2 * M, H + 2 * M)
        cat = lib.box('catcher', 0, 0, W + 200, H + 200, -6, 0, plate_mat()); cat.is_shadow_catcher = True
        lib.cut_with(cat, lib.prism('win', lib.rrect(W, H, 4), -D - 0.5, 2.0))
        b = cat.modifiers.new('bevel', 'BEVEL'); b.width = 0.4; b.segments = 2; b.limit_method = 'ANGLE'
        bm = lib.paint('lcd', LCD, 0.9); bm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
        lib.box('backing', 0, 0, W + 2, H + 2, -D - 2, -D, bm)
        tmp = os.path.join(out, '_scr.png'); lib.render(tmp); save2x(tmp, f'{prefix}screen-{W}-{H}@2x.png', True)
        # the glass-only pass (S5, replaces S4's soft corner): no light shape over the content. A rim where the glass
        # meets the bezel (a wider bevel on the slab, catching the studio light) and a soft sheen along the top edge only,
        # fading out over the first ~12 px (an emitter strip with a gradient, blurred by the glass roughness).
        m, nt, p = lib._new('glass')
        p.inputs['Roughness'].default_value = 0.10; p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = 1.5
        g = lib.prism('glass', lib.rrect(W, H, 4), -0.9, -0.3, m)
        gb = g.modifiers.new('bevel', 'BEVEL'); gb.width = 0.8; gb.segments = 4; gb.limit_method = 'ANGLE'
        g.visible_shadow = False
        em_m, ent, ep = lib._new('sheen')
        ep.inputs['Base Color'].default_value = (0, 0, 0, 1); ep.inputs['Emission Color'].default_value = (1, 1, 1.02, 1)
        tc = ent.nodes.new('ShaderNodeTexCoord'); sep = ent.nodes.new('ShaderNodeSeparateXYZ'); mr = ent.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = H / 2 - 14; mr.inputs['From Max'].default_value = H / 2
        mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 7.0
        ent.links.new(tc.outputs['Object'], sep.inputs[0]); ent.links.new(sep.outputs['Y'], mr.inputs['Value'])
        ent.links.new(mr.outputs['Result'], ep.inputs['Emission Strength'])
        em = lib.prism('soft', lib.rrect(W - 8, 16, 2, 0, H / 2 - 7), 200, 200.1, em_m)   # object space = world (prism at origin)
        em.visible_camera = False; em.visible_shadow = False; em.visible_diffuse = False; em.visible_transmission = False
        sc = bpy.context.scene; sc.cycles.film_transparent_glass = True
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value *= 3.0   # this pass only: the rim catches the room
        for o in sc.objects:
            if o.type == 'MESH' and o.name not in ('glass', 'soft'):
                o.is_holdout = True
        tmp = os.path.join(out, '_gl.png'); lib.render(tmp); save2x(tmp, f'{prefix}screen-{W}-{H}-glass@2x.png', True)


if 'screens' in which:
    screens('g', lambda: lib.blasted('plate', lib.GRAPHITE), ((796, 316), (220, 110)))

if 'alu' in which or 'vfd' in which:   # Lilt's feel grid as a VFD (S9): smoky black backing, the S5 glass
    screens('a', lambda: lib.brushed('plate', lib.ALU), ((684, 164),), backing=(0.0075, 0.008, 0.008))

if 'oled' in which:   # phase 5: Scatter's cloud as an OLED (screens.md: pure black backing; the S5 glass as every screen)
    screens('g', lambda: lib.blasted('plate', lib.GRAPHITE), ((800, 316), (190, 82), (578, 548)), backing=(0.0, 0.0, 0.0))   # the cloud, the envelope, Fill Maker's pattern

# ---- Aluminium (Lilt, K27-K32): the same parts as above, cut into the brushed plate, plus the aluminium-only ones.
#   plate-alu@2x.png          Lilt's plate, 736 x 480, fine straight brushing (K27)
#   walnut-left/right@2x.png  the cheeks, 22 x 480, straight dark oiled walnut, round edge (K28)
#   knob-44/56/72@2x.png      two-tone (K29): the graphite knurled body with a spun aluminium cap; body only, as gknob-*
#   ascrew-0..3@2x.png        the graphite screw on aluminium (K31: countersunk hex, black oxide), 12 px frame, 4 turns
#   akey-up/down, atrack-H / aslider-H (K30: black channel, spun aluminium slider), adisplay, ascreen-W-H(-glass):
#                             as the graphite ones, rendered with the brushed plate round them (its light, its bounce)
#   aslot@2x.png              the slider slot (K23) 120 x 6, cut through, 3 px margin, 9-slice (corner 3 px at 1x)
#   athumb@2x.png             the thumb (K32: black, one grip line) 16 x 26, 3 px margin
if 'alu' in which:
    import math
    PLATE = lambda: lib.brushed('plate', lib.ALU)


    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from walnut import WOOD, walnut as walnut_mat
    dark, light, bands, dist, rad = WOOD[lib.WALNUT]
    lib.scene(size=22, height=480, px=SS, samples=64)
    lib.box('cheek', 0, 0, 22, 560, -4, 3, walnut_mat('walnut', dark, light, bands, dist), bevel=rad, segs=6)
    lib.box('beyond', 0, 0, 200, 700, -12, -10, lib.paint('beyond', (0.004, 0.004, 0.0045), 0.9))
    tmp = os.path.join(out, '_wl.png'); lib.render(tmp); save2x(tmp, 'walnut-left@2x.png', False)
    import shutil; shutil.copy(os.path.join(out, 'walnut-left@2x.png'), os.path.join(out, 'walnut-right@2x.png'))

    A = dict(lib.KNOB, cap=(0.62, 0.63, 0.65), cap_rough=0.25, cap_aniso=0.6)   # alu_knob.py version c (K29)
if 'alu-plate' in which or 'alu' in which:
    # K38 (14 Dec): the K27 brushing at Lilt's old brightness. Under the studio rig the plate came out mid grey (~105 of
    # 255, v3 was ~214) and Lilt's dark engraving was lost; +2.6 stops on the plate alone brings it to ~202.
    sc = lib.scene(size=736, height=480, px=SS, samples=64)
    sc.view_settings.exposure = ALU_PLATE_EV
    lib.box('plate', 0, 0, 800, 560, -4, 0, lib.brushed('plate', lib.ALU))
    tmp = os.path.join(out, '_ap.png'); lib.render(tmp); save2x(tmp, 'plate-alu@2x.png', False)

if 'alu-knobs' in which or 'alu' in which:
    A = dict(lib.KNOB, cap=(0.62, 0.63, 0.65), cap_rough=0.25, cap_aniso=0.6)
    PLATE = lambda: lib.brushed('plate', lib.ALU)
    for knob, body in ((44, 61), (56, 78), (72, 100)):
        sc = transparent(body, body); sc.cycles.samples = 128
        # a matte catcher: the brushed one caught the knob's blocked reflections over the whole frame (a dark square)
        cat = lib.box('catcher', 0, 0, 400, 400, -4, 0, lib.paint('catcher', lib.ALU['base'], 0.6)); cat.is_shadow_catcher = True
        R = knob * 24.0 / 56.0
        hold = lib.knob(knob, r=A, x=0, y=0, style=lib.KNOB_STYLE, height=(R * 13 / 24 * lib.HERO_HEIGHT) if knob == 72 else None)
        for ch in hold.children:
            if ch.data and ch.data.materials and ch.data.materials[0].name.startswith('pointer'):
                ch.hide_render = True
        tmp = os.path.join(out, f'_ak{knob}.png'); lib.render(tmp); save2x(tmp, f'knob-{knob}@2x.png', True)
        fade_edge(os.path.join(out, f'knob-{knob}@2x.png'), knob)

if 'alu' in which:
    import math
    PLATE = lambda: lib.brushed('plate', lib.ALU)
    R = 3.0
    for turn in range(4):
        transparent(12, 12)
        cat = lib.box('catcher', 0, 0, 60, 60, -4, 0, PLATE()); cat.is_shadow_catcher = True
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=R * 0.5, radius2=R + 0.3, depth=1.6, location=(0, 0, -0.8))
        lib.cut_with(cat, bpy.context.object)
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=R * 0.5, radius2=R, depth=1.5, location=(0, 0, -0.75))
        head = bpy.context.object
        head.data.materials.append(lib.blasted('oxide', dict(lib.GRAPHITE, base=(0.02, 0.02, 0.022), rough=0.38, grain_depth=0.05)))
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=R * 0.36, depth=1.4, location=(0, 0, 0))
        sock = bpy.context.object; sock.rotation_euler.z = math.radians(17 + 23 * turn)
        m = head.modifiers.new('socket', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = sock; m.solver = 'EXACT'
        sock.hide_render = True
        lib.box('under', 0, 0, 10, 10, -3, -2.5, FLOOR())
        tmp = os.path.join(out, '_as.png'); lib.render(tmp); save2x(tmp, f'ascrew-{turn}@2x.png', True)

    for name, pressed in (('akey-up@2x.png', False), ('akey-down@2x.png', True)):
        transparent(66, 36)
        cat = lib.box('catcher', 0, 0, 200, 200, -6, 0, PLATE()); cat.is_shadow_catcher = True
        lib.box('floor', 0, 0, 70, 40, -6, -2.4, FLOOR())
        lib.pocket_key(cat, 'key', 60, 30, 0, 0, pressed=pressed)
        tmp = os.path.join(out, '_akey.png'); lib.render(tmp); save2x(tmp, name, True)

    for H in (24, 26, 28, 30):
        transparent(126, H + 6)
        cat = lib.box('catcher', 0, 0, 300, 200, -6, 0, PLATE()); cat.is_shadow_catcher = True
        lib.cut_with(cat, lib.prism('ch', lib.rrect(120, H, H / 2), -1.4, 2.0))
        lib.box('floor', 0, 0, 124, H + 4, -2.5, -1.2, lib.blasted('floor', dict(lib.GRAPHITE, base=lib.PANEL['floor'])))
        tmp = os.path.join(out, '_atr.png'); lib.render(tmp); save2x(tmp, f'atrack-{H}@2x.png', True)
        h = H - 4
        transparent(86, h + 6)
        cat = lib.box('catcher', 0, 0, 300, 200, -4, -1.2, lib.blasted('floor', dict(lib.GRAPHITE, base=lib.PANEL['floor']))); cat.is_shadow_catcher = True
        sl = lib.prism('sl', lib.rrect(80, h, h / 2), -1.2, 0.4, lib.spun('slider', (0.62, 0.63, 0.65), 0.28, 0.4))
        b = sl.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'
        tmp = os.path.join(out, '_asl.png'); lib.render(tmp); save2x(tmp, f'aslider-{H}@2x.png', True)

    transparent(126, 34)
    cat = lib.box('catcher', 0, 0, 300, 200, -6, 0, PLATE()); cat.is_shadow_catcher = True
    lib.cut_with(cat, lib.prism('win', lib.rrect(120, 28, 3), -1.6, 2.0))
    b = cat.modifiers.new('bevel', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
    lib.prism('glass', lib.rrect(122, 30, 3), -3, -1.0, lib.paint('glass', (0.004, 0.004, 0.005), 0.06))
    tmp = os.path.join(out, '_adisp.png'); lib.render(tmp); save2x(tmp, 'adisplay@2x.png', True)

    transparent(126, 12)
    cat = lib.box('catcher', 0, 0, 300, 100, -8, 0, PLATE()); cat.is_shadow_catcher = True
    lib.cut_with(cat, lib.prism('slot', lib.rrect(120, 6, 3), -9, 2.0))
    b = cat.modifiers.new('bevel', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
    lib.box('under', 0, 0, 130, 20, -11, -10, lib.paint('under', (0.004, 0.004, 0.005), 0.9))
    tmp = os.path.join(out, '_aslot.png'); lib.render(tmp); save2x(tmp, 'aslot@2x.png', True)

    transparent(22, 32)
    cat = lib.box('catcher', 0, 0, 100, 100, -6, 0, PLATE()); cat.is_shadow_catcher = True
    th = lib.prism('thumb', lib.rrect(16, 26, 3), -0.5, 2.0, lib.blasted('thumb', lib.KEY_MAT))
    b = th.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'
    lib.cut_with(th, lib.prism('grip', lib.rrect(13, 1.0, 0.5), 1.5, 3))
    tmp = os.path.join(out, '_ath.png'); lib.render(tmp); save2x(tmp, 'athumb@2x.png', True)



# Graphite slot and thumb (K23 a: a narrow slot cut through the plate, a plain block thumb), as the aluminium ones:
#   gslot@2x.png 120 x 6 with a 3 px margin (9-slice, corner 3 px), gthumb@2x.png 16 x 26 with a 3 px margin.
if 'gslider' in which:
    transparent(126, 12)
    cat = lib.box('catcher', 0, 0, 300, 100, -8, 0, lib.blasted('plate', lib.GRAPHITE)); cat.is_shadow_catcher = True
    lib.cut_with(cat, lib.prism('slot', lib.rrect(120, 6, 3), -9, 2.0))
    b = cat.modifiers.new('bevel', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
    lib.box('under', 0, 0, 130, 20, -11, -10, lib.paint('under', (0.004, 0.004, 0.005), 0.9))
    tmp = os.path.join(out, '_gslot.png'); lib.render(tmp); save2x(tmp, 'gslot@2x.png', True)
    transparent(22, 32)
    cat = lib.box('catcher', 0, 0, 100, 100, -6, 0, lib.blasted('plate', lib.GRAPHITE)); cat.is_shadow_catcher = True
    th = lib.prism('thumb', lib.rrect(16, 26, 3), -0.5, 2.0, lib.blasted('thumb', lib.KEY_MAT))
    b = th.modifiers.new('bevel', 'BEVEL'); b.width = 0.5; b.segments = 3; b.limit_method = 'ANGLE'
    tmp = os.path.join(out, '_gth.png'); lib.render(tmp); save2x(tmp, 'gthumb@2x.png', True)
