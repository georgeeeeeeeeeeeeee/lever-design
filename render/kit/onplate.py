"""Preview transparent assets over the plate colour: blender -b -P render/kit/onplate.py -- out.png a.png b.png ... (side by side, 4x nearest-up)."""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
imgs = []
for f in a[1:]:
    im = bpy.data.images.load(f); W, H = im.size
    p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    bg = np.array([38, 39, 44], np.float32) / 255
    c = p[..., :3] * p[..., 3:4] + bg * (1 - p[..., 3:4])
    imgs.append(np.repeat(np.repeat(c, 3, 0), 3, 1))
Hm = max(i.shape[0] for i in imgs)
row = np.concatenate([np.pad(i, ((0, Hm - i.shape[0]), (0, 12), (0, 0)), constant_values=0.07) for i in imgs], axis=1)
h, w = row.shape[:2]
o = bpy.data.images.new('o', w, h); o.pixels[:] = np.concatenate([row, np.ones((h, w, 1))], 2).ravel()
o.filepath_raw = a[0]; o.file_format = 'PNG'; o.save()
