"""Aluminium part 2, the walnut cheek (Lilt's ends): a 30 px cheek beside the brushed plate, grain running lengthwise.
a: straight oiled grain, round outer edge (the brief). b: more figured grain, a little lighter. c: darker, near black, tight grain, a smaller radius.

    blender -b -P render/kit/walnut.py -- render/out/walnut [a b c]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

WOOD = {'a': ((0.035, 0.016, 0.008), (0.090, 0.045, 0.022), 6.0, 2.0, 4.0),     # dark, light, bands, distortion, radius
        'b': ((0.050, 0.024, 0.011), (0.130, 0.068, 0.032), 4.0, 6.0, 4.0),
        'c': ((0.016, 0.008, 0.005), (0.045, 0.023, 0.012), 10.0, 1.0, 2.0)}


def walnut(name, dark, light, bands, dist):
    m, nt, p = lib._new(name)
    p.inputs['Roughness'].default_value = 0.42; p.inputs['Coat Weight'].default_value = 0.25; p.inputs['Coat Roughness'].default_value = 0.3
    coord = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 0.025, 1.0)
    lib._link(nt, coord.outputs['Object'], mp.inputs['Vector'])
    # grain: noise stretched hard along the length, then folded (abs of a sine) so it makes irregular fine lines
    wv = nt.nodes.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = bands * 0.05
    wv.inputs['Detail'].default_value = 8; wv.inputs['Distortion'].default_value = dist * 0.3
    lib._link(nt, mp.outputs['Vector'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*light, 1)
    lib._link(nt, wv.outputs['Fac'], ramp.inputs['Fac']); lib._link(nt, ramp.outputs['Color'], p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.04; bump.inputs['Distance'].default_value = 0.2
    lib._link(nt, wv.outputs['Fac'], bump.inputs['Height']); lib._link(nt, bump.outputs['Normal'], p.inputs['Normal'])
    return m


if __name__ == '__main__':      # export_assets.py imports walnut() and WOOD
    out, which = lib.args()
    os.makedirs(out, exist_ok=True)
    for v in which or ['a', 'b', 'c']:
        dark, light, bands, dist, rad = WOOD[v]
        lib.scene(size=120)
        lib.box('plate', 30, 0, 100, 200, -4, 0, lib.brushed('alu', lib.ALU), bevel=0.0)
        lib.box('cheek', -35, 0, 30, 200, -4, 3, walnut('walnut', dark, light, bands, dist), bevel=rad, segs=6)
        lib.box('beyond', 0, 0, 360, 360, -12, -10, lib.paint('beyond', (0.004, 0.004, 0.0045), 0.9))
        lib.render(os.path.join(out, f'walnut-{v}.png'))
