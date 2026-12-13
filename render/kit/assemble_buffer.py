"""Phase 3, the kitset test: Splinter's Buffer plate built only from kit parts (lib.py's locked choices), at the
positions measured for Splinter (~/claude/fault/design/splinter_build.py body(): plate px, y down).
Region: plate x 10..580, y 386..586. Parts: plate (K6), V-groove seams (K7) at y 396 / 576 and x 568, knobs 56 and 36
(K12 cap), the engraving recipe (K25: cut and filled) for the caption and names; the values are live text in the
plug-in, printed flat here only so the comparison is fair.

    blender -b -P render/kit/assemble_buffer.py -- render/out/assemble [px]      (px: render pixels per plate px, default 2)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
bpy = lib.bpy

out, rest = lib.args()
os.makedirs(out, exist_ok=True)
PX = int(rest[0]) if rest else 2
X0, Y0, FW, FH = 295.0, 486.0, 570, 200             # frame centre and size, plate px
P = lambda x, y: (x - X0, -(y - Y0))                 # plate px (y down) -> Blender (y up)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts')
FILL = (0.62, 0.60, 0.56)                            # K25 fill
VALC = (0.78, 0.79, 0.81)                            # #e4e6ea, the value text colour (code layer)
FS = 1.3                                             # Blender's text size reads ~1/1.3 of a CSS px size (measured against the snapshot)


def text(body, font, size, x, y, z0, z1, spacing=1.0, align='CENTER'):
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object; t.data.body = body; t.data.font = bpy.data.fonts.load(os.path.join(FONTS, font))
    t.data.size = size * FS; t.data.space_character = spacing; t.data.align_x = align; t.data.align_y = 'CENTER'
    t.data.extrude = (z1 - z0) / 2
    bx, by = P(x, y); t.location = (bx, by, (z0 + z1) / 2)
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object


def engrave(plate, body, font, size, x, y, spacing=1.0, align='CENTER'):
    lib.cut_with(plate, text(body, font, size, x, y, -0.6, 1.0, spacing, align))
    f = text(body, font, size, x, y, -0.6, -0.15, spacing, align); f.data.materials.append(lib.paint('fill', FILL, 0.6))


PLATE, KNOBR = lib.GRAPHITE, lib.KNOB      # the locked kit (K33-K37 included)
sc = lib.scene(size=FW, height=FH, px=PX, samples=int(os.environ.get('LEVER_SAMPLES', '96')))
m = lib.blasted('plate', PLATE)
# the plates, edge to edge, each edge chamfered: the seams are where they meet (K7)
def plate(name, x0, y0, x1, y1):
    cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2)
    return lib.box(name, cx, cy, x1 - x0, y1 - y0, -4, 0, m, bevel=lib.SEAM_CHAMFER, segs=2)
plate('upper', -100, 200, 700, 396)
buf = plate('buffer', -100, 396, 568, 576)
plate('break', 568, 396, 900, 576)
plate('lower', -100, 576, 700, 800)

engrave(buf, 'BUFFER', 'barlow-condensed-latin-600-normal.ttf', 10.5, 28, 417.5, spacing=1.45, align='LEFT')
ang = lambda t: -135 + 270 * t
# the values of the snapshot it is compared with (preset Gate Chop), so the two match control for control
CTL = ((56, 76, 456, 0.5, 'Time', '1/4'), (56, 172, 456, math.log(4) / math.log(32), 'Repeats', '4'), (56, 268, 456, 1.0, 'Mix', '100%'),
       (36, 356, 455.5, math.sqrt(0.02), 'Windowing', '2%'), (36, 436, 455.5, 0.5, 'Width', '50%'), (36, 516, 455.5, 23.5 / 36, 'Output', '-0.5 dB'))
for size, cx, cy, t, name, val in CTL:
    bx, by = P(cx, cy)
    lib.knob(size, r=KNOBR, x=bx, y=by, angle=ang(t), style=lib.KNOB_STYLE)
    ly = cy + (44.5 if size >= 56 else 35)
    engrave(buf, name, 'barlow-latin-500-normal.ttf', 13, cx, ly)
    v = text(val, 'ibm-plex-mono-latin-400-normal.ttf', 12.5, cx, ly + 16, 0.0, 0.03); v.data.materials.append(lib.paint('val', VALC, 0.5))
lib.render(os.path.join(out, os.environ.get('LEVER_NAME', f'buffer-kit@{PX}x') + '.png'))
