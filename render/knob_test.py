"""First realism test (13 Dec 2026): one 56 px graphite knob on a patch of plate, rendered in Blender with one fixed
light from the top left (craft rule 5). The pointer turns; the light and the knob's shading do not.

    blender -b -P render/knob_test.py -- <out_dir> [angles in degrees, 0 = 12 o'clock, clockwise]

Units: 1 Blender unit = 1 px at 100 %. The camera looks straight down (orthographic), as a UI image must.
"""
import math, os, sys
import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'render/out')
ANGLES = [float(a) for a in argv[1:]] or [-135.0, 0.0, 135.0]
PX = 8          # render pixels per unit: 8 = 4x the 2x assets, for judging detail
SIZE = 120      # the patch of plate, in px at 100 %
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, base, metallic, rough, aniso=0.0, radial=False, bump=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if aniso:
        p.inputs['Anisotropic'].default_value = aniso
        if radial:   # concentric brushing: the tangent runs round the knob's axis
            t = nt.nodes.new('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'
            nt.links.new(t.outputs['Tangent'], p.inputs['Tangent'])
    if bump:
        kind, scale, strength = bump
        tex = nt.nodes.new('ShaderNodeTexNoise' if kind == 'noise' else 'ShaderNodeTexWave')
        tex.inputs['Scale'].default_value = scale
        if kind == 'noise':
            tex.inputs['Detail'].default_value = 8
        else:        # knurling: fine ridges round the side
            tex.wave_type = 'RINGS'; tex.rings_direction = 'Z'
            tex.inputs['Distortion'].default_value = 0
            coord = nt.nodes.new('ShaderNodeTexCoord')
            sep = nt.nodes.new('ShaderNodeSeparateXYZ'); comb = nt.nodes.new('ShaderNodeCombineXYZ')
            ang = nt.nodes.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'
            nt.links.new(coord.outputs['Object'], sep.inputs[0])
            nt.links.new(sep.outputs['Y'], ang.inputs[0]); nt.links.new(sep.outputs['X'], ang.inputs[1])
            nt.links.new(ang.outputs[0], comb.inputs['X'])
            nt.links.new(comb.outputs[0], tex.inputs['Vector'])
            tex.wave_type = 'BANDS'; tex.bands_direction = 'X'
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = 0.05
        nt.links.new(tex.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def bevel(ob, width, segs=4):
    mod = ob.modifiers.new('bevel', 'BEVEL'); mod.width = width; mod.segments = segs; mod.limit_method = 'ANGLE'
    ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
    bpy.ops.object.shade_smooth()


# ---- plate: dark anodised aluminium, bead blasted ----------------------------------------------------------------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -2))
plate = bpy.context.object; plate.scale = (SIZE + 40, SIZE + 40, 4)
plate.data.materials.append(mat('plate', (0.030, 0.031, 0.034), 1.0, 0.50, bump=('noise', 3.0, 0.12)))

# ---- knob: body with knurled skirt, brushed cap, painted pointer -------------------------------------------------
R, H = 24.0, 13.0
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=R, depth=H, location=(0, 0, H / 2))
body = bpy.context.object; bevel(body, 1.4)
body.data.materials.append(mat('body', (0.030, 0.031, 0.034), 1.0, 0.32, bump=('wave', 60.0, 0.25)))

bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=R - 4.5, depth=1.2, location=(0, 0, H + 0.2))
cap = bpy.context.object; bevel(cap, 0.5, 3)
cap.data.materials.append(mat('cap', (0.070, 0.072, 0.077), 1.0, 0.42, aniso=0.45, radial=True))

knob = bpy.data.objects.new('knob', None); scene.collection.objects.link(knob)
for ob in (body, cap):
    ob.parent = knob

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 11.5, H + 0.85))
ptr = bpy.context.object; ptr.scale = (1.6, 11.0, 0.15); bevel(ptr, 0.3, 2)
ptr.data.materials.append(mat('pointer', (0.80, 0.80, 0.78), 0.0, 0.45))
ptr.parent = knob

# ---- light: one big soft key from the top left, a faint fill, a dark room ----------------------------------------
bpy.ops.object.light_add(type='AREA', location=(-140, 140, 200))
key = bpy.context.object; key.data.size = 140; key.data.energy = 2.6e6
key.rotation_euler = (math.radians(35), 0, math.radians(-135)); key.rotation_mode = 'XYZ'
c = bpy.data.objects.new('aim', None); scene.collection.objects.link(c)
tr = key.constraints.new('TRACK_TO'); tr.target = c; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
bpy.ops.object.light_add(type='AREA', location=(0, 0, 400))
fill = bpy.context.object; fill.data.size = 600; fill.data.energy = 0.25e6

world = bpy.data.worlds.new('room'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.01, 0.011, 1)

# ---- camera: straight down, orthographic ------------------------------------------------------------------------
bpy.ops.object.camera_add(location=(0, 0, 300))
cam = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.ortho_scale = SIZE; scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.samples = 128; scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = 'GPU'
except Exception as e:
    print('GPU not used:', e)
scene.render.resolution_x = scene.render.resolution_y = SIZE * PX
scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Base Contrast'
scene.render.film_transparent = False

for a in ANGLES:
    knob.rotation_euler = (0, 0, math.radians(-a))
    scene.render.filepath = os.path.join(OUT, f'knob56_{int(a):+04d}.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', scene.render.filepath)
