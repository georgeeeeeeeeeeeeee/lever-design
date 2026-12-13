"""Mean colour (0-255, display values) of a rectangle in a PNG: blender -b -P render/kit/measure.py -- img.png x y w h [...]"""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
im = bpy.data.images.load(a[0]); W, H = im.size
p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]
for i in range(1, len(a), 4):
    x, y, w, h = map(int, a[i:i + 4]); r = p[y:y + h, x:x + w, :3]
    print('MEAN', a[0].split('/')[-1], (x, y, w, h), [round(float(v) * 255, 1) for v in r.mean(axis=(0, 1))], 'sd', round(float(r.mean(axis=2).std()) * 255, 2))
