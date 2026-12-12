"""Match-the-target check for any Lever plug-in (moved here from Lilt, 12 Dec 2026). Pure Python: no PIL on this Mac.

    python3 compare.py target@2x.png build@2x.png [--out compare.png] [--regions regions.json]

- Prints the mean difference (0-255) and the worst 20 x 20 px cells (window px, at 1x).
- --out: target | build | difference (x4), side by side, as a PNG.
- --regions: a JSON object {"name": [x, y, w, h], ...} in window px at 1x. For each region it prints the difference and
  the pixel shift (at 2x) that lines the build up best with the target. Shift 0,0 with a residual means rasterising
  (browser vs JUCE text and curves), not placement.
Both images must be the same size (the window rendered at 2x)."""
import json, struct, sys, zlib


def load(path, rgb=None):
    """A PNG as rows of grey levels (mean of R, G, B); if rgb is a list, each row's RGB bytes are appended to it.
    8-bit RGB or RGBA, non-interlaced."""
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', path
    pos, idat = 8, b''
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', body[:10])
            assert depth == 8 and ctype in (2, 6), f'{path}: 8-bit RGB/RGBA only'
        elif kind == b'IDAT':
            idat += body
    bpp = 3 if ctype == 2 else 4
    raw, stride, rows, prev = zlib.decompress(idat), w * bpp, [], bytearray(w * bpp)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append([(line[x * bpp] + line[x * bpp + 1] + line[x * bpp + 2]) // 3 for x in range(w)])
        if rgb is not None:
            rgb.append(bytes(line) if bpp == 3 else bytes(b for x in range(w) for b in line[x * 4:x * 4 + 3]))
        prev = line
    return rows


def save_rgb(path, lines):
    h, w = len(lines), len(lines[0]) // 3
    raw = b''.join(b'\x00' + r for r in lines)
    chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def region_diff(A, B, x, y, w, h, dx=0, dy=0):
    t = n = 0
    for j in range(y, y + h):
        ra, rb = A[j], B[j + dy]
        for i in range(x, x + w):
            t += abs(ra[i] - rb[i + dx])
            n += 1
    return t / n


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    want = '--out' in argv
    ca, cb = ([], []) if want else (None, None)
    A, B = load(argv[0], ca), load(argv[1], cb)
    if (len(A), len(A[0])) != (len(B), len(B[0])):
        print('compare: the images are different sizes'); return 1
    opts = dict(zip(argv[2::2], argv[3::2]))
    h, w = len(A), len(A[0])
    diff = [[min(255, abs(a - b) * 4) for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]
    print(f'mean difference {sum(map(sum, diff)) / 4 / (w * h):.2f} (0-255)')
    cells = []
    for cy in range(0, h - 39, 40):
        for cx in range(0, w - 39, 40):
            cells.append((sum(sum(r[cx:cx + 40]) for r in diff[cy:cy + 40]) / 4 / 1600, cx // 2, cy // 2))
    cells.sort(reverse=True)
    print('worst cells (x, y at 1x: mean difference): ' + ', '.join(f'{x},{y}: {d:.1f}' for d, x, y in cells[:20]))
    if '--out' in opts:
        save_rgb(opts['--out'], [la + lb + bytes(v for v in rd for _ in range(3)) for la, lb, rd in zip(ca, cb, diff)])
        print('wrote', opts['--out'])
    if '--regions' in opts:
        for name, (x, y, rw, rh) in json.load(open(opts['--regions'])).items():
            X, Y, W, H = 2 * x, 2 * y, 2 * rw, 2 * rh
            base = region_diff(A, B, X, Y, W, H)
            best = min((region_diff(A, B, X, Y, W, H, dx, dy), dx, dy)
                       for dx in range(-3, 4) for dy in range(-3, 4)
                       if 0 <= X + dx and X + W + dx <= w and 0 <= Y + dy and Y + H + dy <= h)
            print(f'{name:22s} diff {base:5.1f}  best shift (2x px) {best[1]:+d},{best[2]:+d} -> {best[0]:5.1f}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
