"""A contact sheet: rows of PNGs side by side on the room colour, for George to compare versions.

    python3 render/kit/sheet.py out.png "a.png b.png c.png" "a2.png b2.png c2.png" ...   (one quoted list per row)
Images in a row should share a height; narrower rows are centred."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from compare import load, save_rgb

GAP, BG = 24, bytes((18, 18, 19))
rows = []
for spec in sys.argv[2:]:
    imgs = []
    for f in spec.split():
        rgb = []; load(f, rgb); imgs.append(rgb)
    h = max(len(i) for i in imgs)
    lines = []
    for y in range(h):
        parts = []
        for i in imgs:
            w = len(i[0]) // 3
            parts.append(i[y] if y < len(i) else BG * w)
        lines.append((BG * GAP).join(parts))
    rows.append(lines)
W = max(len(r[0]) for r in rows) // 3 + 2 * GAP
out = [BG * W] * GAP
for r in rows:
    w = len(r[0]) // 3; l = (W - w) // 2
    out += [BG * l + line + BG * (W - w - l) for line in r] + [BG * W] * GAP
save_rgb(sys.argv[1], out)
print('wrote', sys.argv[1])
