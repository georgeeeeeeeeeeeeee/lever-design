"""K33, K34, K37 (13 Dec 2026): the kit library still holds the locked light, knob edge and plate. Plain text check of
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
bad = [k for k, rx in want.items() if not re.search(rx, src)]
for k in want: print(('FAIL ' if k in bad else 'PASS ') + k)
sys.exit(1 if bad else 0)
