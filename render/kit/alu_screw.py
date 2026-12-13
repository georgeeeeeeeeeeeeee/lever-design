"""Aluminium part 5, the screw (Lilt's corners), close up on the brushed plate (K27). Made from screw.py's heads:
a: raised dome, bright stainless, one slot at an angle (the brief). b: countersunk hex, stainless, flush.
c: countersunk hex in black oxide, the agreed graphite screw (K9) on aluminium.

    blender -b -P render/kit/alu_screw.py -- render/out/alu-screw [a b c]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

out, which = lib.args()
os.makedirs(out, exist_ok=True)
R = 3.0
HEAD = {'a': 'c', 'b': 'a', 'c': 'a'}   # this part's version -> screw.py's head shape
for av in which or ['a', 'b', 'c']:
    v = HEAD[av]
    lib.scene(size=24, px=40)
    plate = lib.box('plate', 0, 0, 60, 60, -4, 0, lib.brushed('plate', lib.ALU))
    oxide = lib.blasted('oxide', dict(lib.GRAPHITE, base=(0.02, 0.02, 0.022), rough=0.38, grain_depth=0.05))
    steel = lib.polished('steel', base=(0.55, 0.56, 0.58), rough=0.25)
    if v == 'a':      # countersunk, flush, hex socket, black oxide
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=R * 0.5, radius2=R + 0.3, depth=1.6, location=(0, 0, -0.8))
        sink = bpy.context.object; lib.cut_with(plate, sink)
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=R * 0.5, radius2=R, depth=1.5, location=(0, 0, -0.75))
        head = bpy.context.object; head.data.materials.append(steel if av == 'b' else oxide); top = 0.0
    elif v == 'b':    # button head, slightly proud, hex socket, black oxide
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R, location=(0, 0, 0.6 - R * 0.55))
        head = bpy.context.object; head.scale.z = 0.55; head.data.materials.append(oxide); top = 0.6
        head.data.shade_smooth()
    else:             # dome head, bright stainless, single slot
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R, location=(0, 0, 0.7 - R * 0.55))
        head = bpy.context.object; head.scale.z = 0.55; head.data.materials.append(steel); top = 0.7
        head.data.shade_smooth()
    if v in ('a', 'b'):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=R * 0.36, depth=1.4, location=(0, 0, top))
        sock = bpy.context.object; sock.rotation_euler.z = math.radians(17)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, top))
        sock = bpy.context.object; sock.scale = (R * 2.4, 0.55, 1.2); sock.rotation_euler.z = math.radians(-28)
    sock.name = 'socket'
    m = head.modifiers.new('socket', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = sock; m.solver = 'EXACT'
    sock.hide_render = True
    lib.render(os.path.join(out, f'alu-screw-{av}.png'))
