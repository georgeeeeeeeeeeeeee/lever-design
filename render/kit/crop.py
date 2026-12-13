"""Crop a PNG: blender -b -P render/kit/crop.py -- in.png out.png x y w h   (x, y from the top left, in image px)."""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
src, dst, x, y, w, h = a[0], a[1], *map(int, a[2:6])
im = bpy.data.images.load(src); W, H = im.size
p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]      # top row first
c = p[y:y + h, x:x + w][::-1].copy()
o = bpy.data.images.new('crop', w, h, alpha=True); o.pixels[:] = c.ravel()
o.filepath_raw = dst; o.file_format = 'PNG'; o.save()
