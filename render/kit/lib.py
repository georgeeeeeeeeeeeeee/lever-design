"""The Lever kit's Blender library: one scene setup, one light, one camera and the shared materials, so every part is
rendered the same way (craft rule 5: light from the top left; K3: seen straight down).

Part scripts do:
    import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import lib
    lib.scene(size=120)              # a fresh scene: camera, light, render settings
    lib.plate(lib.GRAPHITE)          # the faceplate patch every part sits on
    k = lib.knob(28, lib.KNOB)       # parts return an object (or an empty holding them)
    lib.render('out/name.png')

Units: 1 Blender unit = 1 px at 100 %. Run with:  blender -b -P render/kit/<part>.py -- <out_dir>
"""
import math, os, sys
import bpy

SUN = 6.5                 # key light strength (matched to the agreed plate's centre)
HORIZON = 0.35            # brightness of the room's horizon band (bright edges); overhead stays 0.01
PX = 8                     # render pixels per unit (8 = 4x the 2x assets; scaled down for delivery)

# ---- material recipes (dicts so variants are one-line changes) --------------------------------------------------
# Anodised aluminium, bead-blasted (D2 update: black anodised, bead-blasted, never brushed).
# Plate version a, George's pick 13 Dec 2026 (K6): fine grain, satin.
GRAPHITE = dict(base=(0.029, 0.030, 0.035), rough=0.46, rough_var=0.02, grain=2.5, grain_depth=0.30, sparkle=0.0)   # K6, amended K37: a touch cooler, roughness more even (the studio light showed cloudy patches)
# The knob agreed so far (13 Dec, George: less polished): black anodised body, satin spun cap, off-white pointer.
KNOB = dict(body=(0.030, 0.031, 0.034), cap=(0.070, 0.072, 0.077), cap_rough=0.42, cap_aniso=0.45,
            pointer=(0.80, 0.80, 0.78), knurl=60.0,
            edge=(0.45, 0.46, 0.48), edge_rough=0.18)        # K34: the top chamfer diamond-cut bright (the lit ring)


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return os.path.abspath(a[0] if a else 'render/out'), a[1:]


def scene(size=120, samples=128, px=PX, height=None):
    """A fresh scene: size is the frame width in px at 100 % (height defaults to square), px the render pixels per px."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    _light(s)
    bpy.ops.object.camera_add(location=(0, 0, 300))
    cam = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(size, height or size); s.camera = cam   # Blender fits the scale to the longer side
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples; s.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        s.cycles.device = 'GPU'
    except Exception as e:
        print('GPU not used:', e)
    s.render.resolution_x = size * px; s.render.resolution_y = (height or size) * px
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast' if RIG == 'studio' else 'AgX - Base Contrast'   # K33
    return s


RIG = os.environ.get('LEVER_RIG', 'studio')     # K33 (13 Dec): 'studio' for everything; 'classic' only to reproduce the first approved sheets
HDRI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hdri', 'studio_small_09_2k.hdr')
STUDIO = dict(hdri=float(os.environ.get('LEVER_HDRI', '1.4')), rot=float(os.environ.get('LEVER_ROT', '180')),
              sun=float(os.environ.get('LEVER_SUN', '6.5')), rake=float(os.environ.get('LEVER_RAKE', '1.5')), rake_el=18.0)


def _studio(s):
    """The tuning-pass rig: a photographed studio (Poly Haven Studio Small 09) for every reflection, the same sun key
    for the shadows, and a weak low raking light from the top left that skims the face (grain, engraving, chamfers)."""
    import mathutils
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 200))
    key = bpy.context.object; key.data.energy = STUDIO['sun']; key.data.angle = math.radians(14)
    d = mathutils.Vector((140, -140, -200)).normalized()
    key.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 200))
    rk = bpy.context.object; rk.data.energy = STUDIO['rake']; rk.data.angle = math.radians(6)
    el = math.radians(STUDIO['rake_el'])
    d = mathutils.Vector((math.cos(el) * 0.7071, -math.cos(el) * 0.7071, -math.sin(el)))
    rk.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('studio'); s.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = STUDIO['hdri']
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.abspath(HDRI))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(STUDIO['rot']))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])


def _light(s):
    """One big soft key from the top left, a faint overhead fill, a dark room. Every part uses exactly this."""
    if RIG == 'studio':
        return _studio(s)
    # The key is a sun (one direction everywhere), so a whole 1280 px face is lit the same as a small patch; its
    # angle gives the soft shadow the first area light had.
    import mathutils
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 200))
    key = bpy.context.object; key.data.energy = SUN; key.data.angle = math.radians(14)
    d = mathutils.Vector((140, -140, -200)).normalized()        # from the top left, as the area light was
    key.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 400))
    fill = bpy.context.object; fill.data.size = 600; fill.data.energy = 0.25e6
    # The room: dark overhead (what flat surfaces reflect, so the plate stays as agreed), a soft bright band at the
    # horizon (what 45-degree chamfers and domes reflect: the bright edges real hardware photos have).
    w = bpy.data.worlds.new('room'); s.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.45
    mr.inputs['To Min'].default_value = HORIZON; mr.inputs['To Max'].default_value = 0.01
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ab.inputs[0])
    nt.links.new(ab.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], bg.inputs['Strength'])
    bg.inputs['Color'].default_value = (1.0, 1.0, 1.02, 1)


def render(path):
    s = bpy.context.scene
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    print('wrote', s.render.filepath)


# ---- materials ----------------------------------------------------------------------------------------------------
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes['Principled BSDF']


def _link(nt, a, b):
    nt.links.new(a, b)


def blasted(name, r):
    """Bead-blasted anodised metal: fine bump grain, roughness that varies a little (the faint sparkle of blasting),
    optional bright flecks (sparkle > 0) for a coarser media."""
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*r['base'], 1)
    p.inputs['Metallic'].default_value = 1.0
    coord = nt.nodes.new('ShaderNodeTexCoord')   # object space: texture scales are per px, not per object
    grain = nt.nodes.new('ShaderNodeTexNoise'); _link(nt, coord.outputs['Object'], grain.inputs['Vector'])
    grain.inputs['Scale'].default_value = r['grain']; grain.inputs['Detail'].default_value = 12
    grain.inputs['Roughness'].default_value = 0.7
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = r['grain_depth']
    bump.inputs['Distance'].default_value = 0.25
    _link(nt, grain.outputs['Fac'], bump.inputs['Height'])
    # roughness: base +/- rough_var, driven by a second, coarser noise so the plate isn't uniform
    var = nt.nodes.new('ShaderNodeTexNoise'); var.inputs['Scale'].default_value = 0.04
    _link(nt, coord.outputs['Object'], var.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = r['rough'] - r['rough_var']; mr.inputs['To Max'].default_value = r['rough'] + r['rough_var']
    _link(nt, var.outputs['Fac'], mr.inputs['Value'])
    rough_out = mr.outputs['Result']
    if r.get('sparkle'):
        vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = r['grain'] * 1.5
        _link(nt, coord.outputs['Object'], vor.inputs['Vector'])
        thr = nt.nodes.new('ShaderNodeMath'); thr.operation = 'LESS_THAN'; thr.inputs[1].default_value = 0.06
        _link(nt, vor.outputs['Distance'], thr.inputs[0])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'FLOAT'
        mix.inputs['B'].default_value = r['rough'] - r['sparkle']
        _link(nt, thr.outputs[0], mix.inputs['Factor']); _link(nt, rough_out, mix.inputs['A'])
        rough_out = mix.outputs['Result']
    _link(nt, rough_out, p.inputs['Roughness'])
    _link(nt, bump.outputs['Normal'], p.inputs['Normal'])
    return m


def spun(name, base, rough, aniso):
    """Spun (lathe-turned) metal: concentric anisotropic sheen round the object's Z axis."""
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    p.inputs['Anisotropic'].default_value = aniso
    t = nt.nodes.new('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'
    _link(nt, t.outputs['Tangent'], p.inputs['Tangent'])
    return m


def knurled(name, base, rough, ridges):
    """Anodised metal with straight ridges round the Z axis (a knob's skirt)."""
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    coord = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ang = nt.nodes.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = ridges; wave.inputs['Distortion'].default_value = 0
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.05
    _link(nt, coord.outputs['Object'], sep.inputs[0])
    _link(nt, sep.outputs['Y'], ang.inputs[0]); _link(nt, sep.outputs['X'], ang.inputs[1])
    _link(nt, ang.outputs[0], comb.inputs['X']); _link(nt, comb.outputs[0], wave.inputs['Vector'])
    _link(nt, wave.outputs['Fac'], bump.inputs['Height']); _link(nt, bump.outputs['Normal'], p.inputs['Normal'])
    return m



def brushed(name, r):
    """Brushed metal (the aluminium finish): fine straight grain along X as bump streaks, anisotropic sheen along X.
    r: base, rough, aniso, grain (streak density across), streak (how stretched along X; smaller = longer), depth."""
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*r['base'], 1)
    p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = r['rough']
    p.inputs['Anisotropic'].default_value = r['aniso']
    tan = nt.nodes.new('ShaderNodeCombineXYZ'); tan.inputs['X'].default_value = 1.0
    _link(nt, tan.outputs[0], p.inputs['Tangent'])
    coord = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (r['streak'], 1.0, 1.0)
    _link(nt, coord.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = r['grain']; n.inputs['Detail'].default_value = 10
    _link(nt, mp.outputs['Vector'], n.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = r['depth']; bump.inputs['Distance'].default_value = 0.25
    _link(nt, n.outputs['Fac'], bump.inputs['Height']); _link(nt, bump.outputs['Normal'], p.inputs['Normal'])
    return m


ALU = dict(base=(0.56, 0.57, 0.59), rough=0.30, aniso=0.6, grain=3.0, streak=0.02, depth=0.25)   # K27, alu plate a

def paint(name, base, rough=0.45):
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = 0.0; p.inputs['Roughness'].default_value = rough
    return m


# ---- geometry helpers ---------------------------------------------------------------------------------------------
def _bevel(ob, width, segs=4):
    mod = ob.modifiers.new('bevel', 'BEVEL'); mod.width = width; mod.segments = segs; mod.limit_method = 'ANGLE'
    ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
    ob.data.shade_smooth()          # this object only (the operator smooths every selected object, plates included)


def box(name, x, y, w, h, z0, z1, mat, bevel=0.0, segs=3):
    """An axis-aligned block, x/y its centre in px, from height z0 to z1."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, (z0 + z1) / 2))
    ob = bpy.context.object; ob.name = name; ob.scale = (w, h, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if bevel: _bevel(ob, bevel, segs)
    ob.data.materials.append(mat)
    return ob


# ---- parts --------------------------------------------------------------------------------------------------------
def plate(recipe, size=120, edge=None, chamfer=1.0, name='plate'):
    """The faceplate patch, its top at z = 0. edge: None (fills the frame) or 'right' (the plate ends a third of the
    way in from the right) or 'left' (the edge facing the light, where the machined chamfer catches a bright line)."""
    mat = blasted(name, recipe)
    if edge in ('left', 'right'):
        end = size * 0.5 - size * 0.18          # where the plate stops, measured from the centre
        sign = 1 if edge == 'right' else -1
        w = size + 40
        ob = box(name, sign * (end - w / 2), 0, w, size + 40, -4, 0, mat, bevel=chamfer, segs=3)
        box('beyond', 0, 0, size * 3, size * 3, -12, -10, paint('beyond', (0.004, 0.004, 0.0045), 0.9))
        return ob
    return box(name, 0, 0, size + 40, size + 40, -4, 0, mat)


def knob(diam, r=KNOB, x=0.0, y=0.0, angle=0.0, height=None, style='cap'):
    """A knob of the agreed type, diam in px (36, 44, 56, 72). angle in degrees, 0 = 12 o'clock, clockwise."""
    R = diam * 24.0 / 56.0   # the 56 px knob has radius 24 (its 56 px image includes the shadow)
    H = height or R * 13.0 / 24.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=R, depth=H, location=(x, y, H / 2))
    body = bpy.context.object; _bevel(body, R * 0.058)
    body.data.materials.append(knurled('knob-body', r['body'], 0.32, r['knurl']))
    if r.get('edge'):        # tuning pass: the top chamfer cut bright (diamond-cut), its own material on the bevel faces
        body.data.materials.append(polished('knob-edge', base=r['edge'], rough=r.get('edge_rough', 0.18)))
        [md for md in body.modifiers if md.type == 'BEVEL'][0].material = 1
    # style: 'cap' a spun cap inset in the black body (the first test); 'solid' one piece, the spun face reaching the
    # edge over a wide chamfer; 'dished' a slightly sunk spun face with the pointer engraved and filled
    cr, cz = (R * 0.81, H + 0.2) if style == 'cap' else (R * 0.93, H + 0.1) if style == 'solid' else (R * 0.84, H - 0.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=cr, depth=1.2, location=(x, y, cz))
    cap = bpy.context.object; _bevel(cap, 1.1 if style == 'solid' else 0.5, 4 if style == 'solid' else 3)
    cap.data.materials.append(spun('knob-cap', r['cap'], r['cap_rough'], r['cap_aniso']))
    top = cz + 0.6
    if style == 'dished':
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + R * 0.48, top))
        groove = bpy.context.object; groove.scale = (max(1.0, R * 0.075), R * 0.46, 0.8)
        bpy.ops.object.transform_apply(scale=True); groove.name = 'groove'
        cut_with(cap, groove)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + R * 0.48, top - 0.3))
        ptr = bpy.context.object; ptr.scale = (max(1.0, R * 0.075) * 0.98, R * 0.46 * 0.98, 0.3)
        bpy.ops.object.transform_apply(scale=True)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + R * 0.48, top + 0.05))
        ptr = bpy.context.object; ptr.scale = (max(1.0, R * 0.067), R * 0.46, 0.15)
        bpy.ops.object.transform_apply(scale=True); _bevel(ptr, 0.3, 2)
    ptr.data.materials.append(paint('pointer', r['pointer']))
    hold = bpy.data.objects.new('knob', None); bpy.context.scene.collection.objects.link(hold)
    hold.location = (x, y, 0)
    for ob in [body, cap, ptr] + ([groove] if style == 'dished' else []):   # the groove turns with the knob
        ob.parent = hold; ob.location.x -= x; ob.location.y -= y
    hold.rotation_euler = (0, 0, math.radians(-angle))
    return hold


def cut(target, x, y, w, h, z0, z1, radius=0.0, name='cut'):
    """Cut a rounded-corner block out of target (a recess or a slot). radius rounds the corners and the floor edge."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, (z0 + z1) / 2))
    c = bpy.context.object; c.name = name; c.scale = (w, h, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if radius:
        b = c.modifiers.new('round', 'BEVEL'); b.width = radius; b.segments = 6; b.limit_method = 'NONE'
        bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply(modifier='round')
    m = target.modifiers.new(name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    # the boolean must run before the target's own bevel, so the opening's edge gets chamfered too
    while target.modifiers.find(name) > 0:
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_move_up(modifier=name)
    c.hide_render = True; c.hide_viewport = True
    return c


# ---- agreed so far (George, 13 Dec 2026) ------------------------------------------------------------------------
# K7: seam a, a hairline V-groove (two plates edge to edge, each edge chamfered 0.6 px).
SEAM_CHAMFER = 0.6
# K8: inset panel a, sunk 0.6 px with a crisp machined step (0.25 px chamfer on the opening).
PANEL = dict(depth=0.6, chamfer=0.25, floor=(0.024, 0.025, 0.028))
# K9: screw a, countersunk, flush, hex socket, black oxide (render/kit/screw.py version a).
SCREW = 'a'
# K10: rails c, flush with the plate, a seam between them, a polished 0.9 px chamfer at the seam (rails.py version c).
RAILS = 'c'
# K11: logo d, pressed 1.5 px into the plate with chamfered edges (badge.py version d).
BADGE = 'd'
# K12: knob a, a spun satin cap set into the black knurled body (knob.py version a, style 'cap').
KNOB_STYLE = 'cap'
# K14: large knob c, taller (1.45x height), ochre pointer (K13). K15: key c, set in a pocket cut into the plate.
HERO_HEIGHT = 1.45
KEY_STYLE = 'pocket'
KEY_ROW = 'b'                   # K17: a pocket for each key, plate between
ICON_KEY = 'a'                  # K18: symbols engraved and filled pale
LAMP = 'd'                      # K19: a pinhole drilled through the plate, frosted diffuser beneath, glow 0.45 deep ochre
SWITCH = 'a'                    # K20: sunk channel, raised slider
DISPLAY = 'a'                   # K21: 1 px step down to smoked glass, chevron engraved
CHIP = 'b'                      # K22: engraved outline filled with the layer colour, no tab
SLIDER = 'a'                    # K23: narrow slot cut through, block thumb
DEPTH_BAR = 'a'                 # K24: slim raised pale bar in a thin track
ENGRAVING = 'a'                 # K25: engraved and filled pale warm grey (Barlow Condensed)
EFFECT_CARD = 'b'               # K26: card set in a pocket, like the keys
REFLECTION = 'rim+top'           # S5 (replaces S4's soft corner): a rim and a soft sheen along the top edge, see export_assets.py screens
ALU_PLATE = 'a'                 # K27: fine straight brushing (lib.ALU)
WALNUT = 'a'                    # K28: straight dark oiled walnut, round edge
ALU_KNOB = 'c'                  # K29: two-tone, black knurled body, spun aluminium cap
ALU_SWITCH = 'b'                # K30: black channel, aluminium slider
ALU_SCREW = 'c'                 # K31: the graphite screw (black countersunk hex) on aluminium
ALU_THUMB = 'b'                 # K32: black thumb with one grip line
OCHRE = (0.80, 0.30, 0.02)      # #d39a3f as it reads after AgX (the plain linear value came out beige)   # #d39a3f in linear light: state and selection only (D2)


def polished(name, base=(0.32, 0.33, 0.35), rough=0.12):
    """Polished metal for bright edges and chamfers."""
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    return m


def prism(name, pts, z0, z1, mat=None):
    """A flat shape (list of (x, y) in px, counter-clockwise) extruded from z0 to z1."""
    import bmesh
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [v for v in bm.verts if v not in vs]
    for v in top: v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    return ob


def cut_with(target, cutter):
    """Cut target with an existing object (hidden afterwards); runs before the target's bevel."""
    m = target.modifiers.new(cutter.name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'EXACT'
    while target.modifiers.find(cutter.name) > 0:
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_move_up(modifier=cutter.name)
    cutter.hide_render = True; cutter.hide_viewport = True


def aperture(width, x=0.0, y=0.0):
    """The Aperture mark (assets/aperture.svg) as flat shapes, width in px, centred on x, y: four frame bars and the
    inner L. Corner rounding (5 of 210) is dropped: under a pixel at badge size."""
    s = width / 210.0
    P = lambda sx, sy: (x + (sx - 105) * s, y + (88 - sy) * s)
    rect = lambda x0, y0, x1, y1: [P(x0, y1), P(x1, y1), P(x1, y0), P(x0, y0)]
    shapes = [rect(0, 0, 210, 19), rect(0, 157, 210, 176), rect(0, 19, 19, 157), rect(191, 19, 210, 157),
              [P(51.5, 130.5), P(151, 130.5), P(151, 157), P(170, 157), P(170, 111.5), P(70.5, 111.5), P(70.5, 19), P(51.5, 19)][::-1]]   # the L stops at the frame's inner edge (it overlaps the frame in the SVG; same outline)
    return shapes


def rrect(w, h, r, x=0.0, y=0.0, n=8):
    """Points of a rounded rectangle (counter-clockwise), w x h centred on x, y, corner radius r."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((x + cx + r * math.cos(a), y + cy + r * math.sin(a)))
    return pts


def lamp_socket(x, y, z, r=3.0, target=None, lit=False):
    """The agreed lamp (K19): a pinhole 2.4 px across drilled through target (the plate or a key, its top at z),
    a frosted diffuser 1.2 px below, unlit or lit deep ochre. r is kept for old callers and ignored."""
    cut_with(target, prism(f'hole{x:.1f}', rrect(2.4, 2.4, 1.2, x, y), z - 8, z + 1))
    mat = emissive('lamp-lit', (0.85, 0.24, 0.0), 0.45, base=(0.02, 0.01, 0.0)) if lit else paint('frost', (0.05, 0.045, 0.04), 0.8)
    return box(f'diff{x:.1f}', x, y, 4, 4, z - 2.0, z - 1.2, mat)

def stroke(points, width):
    """A polyline as quads (one per segment, plus round-ish joints), for engraving symbols."""
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * width / 2, dx / L * width / 2
        out.append([(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)])
    for x, y in points[1:-1]:
        out.append([(x + width / 2 * math.cos(a), y + width / 2 * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]])
    return out


def pocket_key(plate, name, w, h, x=0.0, y=0.0, pressed=False, r=3.0, mat=None):
    """The agreed key (K15): set in a pocket 1 px round it, top 1 px above the plate (0.6 below it when pressed)."""
    cut_with(plate, prism(name + '-pocket', rrect(w + 2, h + 2, r + 1, x, y), -2.5, 1.0))
    top = 1.0 - (PRESS if pressed else 0.0)
    k = prism(name, rrect(w, h, r, x, y), -2.5, top, mat or blasted(name, KEY_PRESSED if pressed else KEY_MAT))
    b = k.modifiers.new('bevel', 'BEVEL'); b.limit_method = 'ANGLE'; b.width = 0.5; b.segments = 3
    k.modifiers.new('wn', 'WEIGHTED_NORMAL'); k.data.shade_smooth()
    return k, top


KEY_MAT = dict(GRAPHITE, base=(0.026, 0.027, 0.030), rough=0.40, grain_depth=0.15)
# pressed (the selected one): sits lower in its pocket and reads darker, as the design's pressed-dark key
KEY_PRESSED = dict(KEY_MAT, base=(0.010, 0.010, 0.011), rough=0.55)
PRESS = 2.2


def emissive(name, colour, strength, base=(0.05, 0.04, 0.03)):
    m, nt, p = _new(name)
    p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = 0.3
    p.inputs['Emission Color'].default_value = (*colour, 1); p.inputs['Emission Strength'].default_value = strength
    return m
