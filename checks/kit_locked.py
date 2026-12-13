"""K33, K34, K37 (13 Dec 2026), K38 (14 Dec): the kit library still holds the locked light, knob edge and plate. Plain text check of
render/kit/lib.py (no Blender needed).   python3 checks/kit_locked.py"""
import os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'kit', 'lib.py')).read()
want = {
    'K33 rig is studio by default': r"RIG = os\.environ\.get\('LEVER_RIG', 'studio'\)",
    'K33 hdri 1.4': r"LEVER_HDRI', '1\.4'", 'K33 sun 6.5': r"LEVER_SUN', '6\.5'", 'K33 hdri rotation 180': r"LEVER_ROT', '180'",
    'K33 contrast look': r"'AgX - Medium High Contrast' if RIG == 'studio'",
    'K33 hdri file': r"studio_small_09_2k\.hdr",
    'K34 diamond-cut knob edge': r"edge=\(0\.45, 0\.46, 0\.48\), edge_rough=0\.18",
    'K37 plate': r"GRAPHITE = dict\(base=\(0\.029, 0\.030, 0\.035\), rough=0\.46, rough_var=0\.02",
}
# K38 (14 Dec 2026): the aluminium plate's exposure lift lives in the export script
exp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'kit', 'export_assets.py')).read()
want['K38 bright aluminium plate'] = r"ALU_PLATE_EV = 2\.6"
src = src + exp
# K39 (14 Dec 2026): white paint in the aluminium knobs' pointers (Swing keeps ochre, set by Lilt)
src = src + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'LeverLook.h')).read()
want['S6 LCD settings'] = r"float ghost = 0\.45f, wobble = 0\.5f, roll = 0\.38f, tear = 0\.1f, grid = 0\.04f, flicker = 0\.015f; int pitch = 2;"
want['S8 OLED settings'] = r"float bloom = 0\.4f, radius = 6\.0f, vivid = 1\.15f, lift = 0\.0f, grid = 0\.015f;"
want['S9 VFD settings'] = r"VfdFx\(\) \{ s = \{ 0\.6f, 4\.0f, 1\.0f, 0\.0f, 0\.04f \}; \}"
want['K39 white pointer on aluminium'] = r"0xffeeeeea\) /\* pointer: white paint"
bad = [k for k, rx in want.items() if not re.search(rx, src)]
for k in want: print(('FAIL ' if k in bad else 'PASS ') + k)
sys.exit(1 if bad else 0)
