"""Finishing for a 4x render (tuning pass): scale down to 2x and 1x by averaging in linear light, light unsharp mask,
and optionally a stand-in for the window-wide code layer (soft light falloff + fine grain).

    blender -b -P render/kit/post.py -- in@4x.png out_prefix [--sharpen 0.35] [--falloff 0.08 0.06] [--grain 0.015]
        [--region 38 396 1280 820]   (the crop's top-left in the 1280 x 820 window, and the window size, at 1x)
Writes out_prefix@2x.png and out_prefix@1x.png."""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
src, pre = a[0], a[1]
opt = lambda k, n, d: [float(v) for v in a[a.index(k) + 1:a.index(k) + 1 + n]] if k in a else d
sharp = opt('--sharpen', 1, [0.0])[0]; fall = opt('--falloff', 2, [0.0, 0.0]); grain = opt('--grain', 1, [0.0])[0]
rx, ry, ww, wh = opt('--region', 4, [38, 396, 1280, 820])
im = bpy.data.images.load(src); W, H = im.size
p = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1].copy()    # top row first
lin = np.power(np.clip(p[..., :3], 0, 1), 2.2)


def down(x, f):
    h, w = x.shape[0] // f * f, x.shape[1] // f * f
    return x[:h, :w].reshape(h // f, f, w // f, f, -1).mean(axis=(1, 3))


def box(x):
    y = x.copy()
    for ax in (0, 1):
        y = (np.roll(y, 1, ax) + y + np.roll(y, -1, ax)) / 3.0
    return y


for scale, f in ((2, 2), (1, 4)):
    d = np.power(down(lin, f), 1 / 2.2)
    if sharp:
        d = d + sharp * (d - box(box(d)))
    if fall[0] or fall[1]:             # brighter top left, darker bottom right, in window coordinates
        hh, w2 = d.shape[:2]
        X = (rx + np.arange(w2) / scale) / ww; Y = (ry + np.arange(hh) / scale) / wh
        t = (X[None, :] + Y[:, None]) / 2.0
        d = d * (1 + fall[0] * (1 - 2 * t).clip(0, None) - fall[1] * (2 * t - 1).clip(0, None))[..., None]
    if grain:
        rng = np.random.default_rng(7); d = d + rng.normal(0, grain, d.shape[:2])[..., None]
    out = np.concatenate([np.clip(d, 0, 1), np.ones(d.shape[:2] + (1,), np.float32)], axis=2)[::-1]
    o = bpy.data.images.new('o', out.shape[1], out.shape[0], alpha=True); o.pixels[:] = out.ravel()
    o.filepath_raw = f'{pre}@{scale}x.png'; o.file_format = 'PNG'; o.save()
    print('wrote', o.filepath_raw)
