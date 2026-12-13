"""Part 12, the lamp (state, always ochre): three versions, each off then lit, standalone on the plate (shown 12x).
a: a small domed lens in a black bezel. b: a flat frosted lens, flush. c: a thin ring of light round a dark centre.
Round 2 (George liked none of a-c): d a pinhole drilled through the plate, a frosted diffuser lit from beneath.
e a short slit with a light pipe set just below the face. f a faceted jewel in a polished ring, the old pilot-lamp kind.
The glow on the plate is real spill from the lamp here; in the plug-in the glow is its own layer so code can fade it.

    blender -b -P render/kit/lamp.py -- render/out/lamp [d e f]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

out, which = lib.args()
os.makedirs(out, exist_ok=True)
R = 3.0
for v in which or ['d', 'e', 'f']:
    lib.scene(size=40, height=20, px=24)
    plate = lib.box('plate', 0, 0, 100, 60, -6, 0, lib.blasted('plate', lib.GRAPHITE))
    if v in ('d', 'e', 'f'):
        for x, lit in ((-10, False), (10, True)):
            glow = lib.emissive('lit', (0.85, 0.24, 0.0), 0.45, base=(0.02, 0.01, 0.0)) if lit else None   # low and deep: higher read peach under AgX
            if v == 'd':      # drilled hole 2.4 px across, chamfered; the diffuser sits 1.2 px down
                lib.cut_with(plate, lib.prism(f'hole{x}', lib.rrect(2.4, 2.4, 1.2, x, 0), -8, 1.0))
                lib.box(f'diff{x}', x, 0, 4, 4, -2.0, -1.2, glow or lib.paint('frost', (0.05, 0.045, 0.04), 0.8))
            elif v == 'e':    # slit 9 x 1.4 px, the light pipe 0.4 px below the face
                lib.cut_with(plate, lib.prism(f'slit{x}', lib.rrect(9, 1.4, 0.7, x, 0), -8, 1.0))
                lib.box(f'pipe{x}', x, 0, 9, 1.4, -3.0, -0.4, glow or lib.paint('frost', (0.05, 0.045, 0.04), 0.8))
            else:             # faceted jewel: low-poly dome, flat facets, in a polished ring
                bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.3, minor_radius=0.5, major_segments=96, minor_segments=16, location=(x, 0, 0.1))
                ring = bpy.context.object; ring.scale.z = 0.6; ring.data.shade_smooth()
                ring.data.materials.append(lib.polished('ring', base=(0.45, 0.46, 0.48), rough=0.12))
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=R, location=(x, 0, 0))
                gem = bpy.context.object; gem.scale.z = 0.45; gem.data.shade_flat()
                gem.data.materials.append(glow or lib.polished('gem', base=(0.06, 0.03, 0.01), rough=0.05))
        if v in ('d', 'e'):
            b = plate.modifiers.new('chamfer', 'BEVEL'); b.width = 0.3; b.segments = 2; b.limit_method = 'ANGLE'
        lib.render(os.path.join(out, f'lamp-{v}.png'))
        continue
    for x, lit in ((-10, False), (10, True)):
        glow = lib.emissive('lit', lib.OCHRE, 1.3) if lit else None
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R + 0.6, depth=0.6, location=(x, 0, 0.05))
        bez = bpy.context.object; lib._bevel(bez, 0.2, 2); bez.data.materials.append(lib.paint('bezel', (0.008, 0.008, 0.009), 0.4))
        if v == 'a':
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R, location=(x, 0, 0.1))
            lens = bpy.context.object; lens.scale.z = 0.35; lens.data.shade_smooth()
            lens.data.materials.append(glow or lib.polished('lens', base=(0.03, 0.025, 0.02), rough=0.15))
        elif v == 'b':
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=0.3, location=(x, 0, 0.3))
            lens = bpy.context.object
            lens.data.materials.append(glow or lib.paint('frost', (0.035, 0.03, 0.025), 0.7))
        else:
            bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.75, minor_radius=0.45, major_segments=96, minor_segments=16, location=(x, 0, 0.3))
            ring = bpy.context.object; ring.scale.z = 0.5; ring.data.shade_smooth()
            ring.data.materials.append(glow or lib.polished('ring', base=(0.03, 0.025, 0.02), rough=0.2))
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R * 0.5, depth=0.3, location=(x, 0, 0.3))
            bpy.context.object.data.materials.append(lib.paint('centre', (0.006, 0.006, 0.007), 0.5))
    lib.render(os.path.join(out, f'lamp-{v}.png'))
