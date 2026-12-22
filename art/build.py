"""Build all pictures: assets/*.png and src/atlas.js.   Run: art/build.sh"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from lib import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def part(name):
    m = __import__(name); return m.sprites()


def fonts():
    d = os.path.join(ROOT, 'art', 'fonts'); out, meta = {}, {}
    chars = ''.join(chr(c) for c in range(33, 127))
    for key, f, size, bold in (('body', 'DotGothic16-Regular.ttf', 16, 1), ('label', 'Jersey10-Regular.ttf', 20, 0), ('big', 'Jersey10-Regular.ttf', 40, 0), ('title', 'Jacquard24-Regular.ttf', 24, 0)):
        ft = ImageFont.truetype(os.path.join(d, f), size); asc, desc = ft.getmetrics(); adv = {' ': round(ft.getlength(' '))}
        for ch in chars:
            im = Image.new('L', (size * 2 + 8, asc + desc + 8), 0); g = ImageDraw.Draw(im); g.fontmode = '1'
            g.text((4, 4), ch, font=ft, fill=255); m = np.array(im) > 0
            if bold: m = m | np.roll(m, 1, 1)
            adv[ch] = round(ft.getlength(ch)) + (1 if bold and ft.getlength(ch) < 7 else 0)
            if not m.any(): continue
            a = blank(m.shape[1], m.shape[0]); a[m] = 255
            out['f_%s_%d' % (key, ord(ch))] = a
        meta[key] = dict(adv=adv, h=asc + desc, asc=asc)
    return out, meta


def main():
    mods = ['hero', 'slop', 'big', 'parts', 'boss', 'fx', 'props', 'title']
    S = {}
    with ProcessPoolExecutor() as ex:
        big = ex.submit(_pics)
        for o in ex.map(part, mods): S.update(o)
        big.result()
    F, meta = fonts(); S.update(F)
    items = []
    for k, a in S.items():
        if not (a[..., 3] > 0).any(): continue
        c, ox, oy = crop(a); items.append((k, c, int(ox), int(oy), a.shape[1], a.shape[0]))
    items.sort(key=lambda t: (-t[1].shape[0], -t[1].shape[1]))
    AW = 2048; x = y = rowh = 0; pos = {}
    for k, c, *_ in items:
        h, w = c.shape[:2]
        if x + w > AW: x, y, rowh = 0, y + rowh + 1, 0
        pos[k] = (x, y); x += w + 1; rowh = max(rowh, h)
    A = blank(AW, y + rowh)
    J = {}
    for k, c, ox, oy, fw, fh in items:
        px, py = pos[k]; h, w = c.shape[:2]; A[py:py + h, px:px + w] = c; J[k] = [px, py, w, h, ox, oy, fw, fh]
    im = Image.fromarray(A); im.save(os.path.join(ROOT, 'assets', 'atlas.png'), optimize=True)
    with open(os.path.join(ROOT, 'src', 'atlas.js'), 'w') as f:
        f.write('// Made by art/build.py. Do not edit.\n// name: [x, y, w, h, offsetX, offsetY, fullW, fullH]\nconst ATLAS = %s;\nconst FONTS = %s;\n' % (json.dumps(J, separators=(',', ':')), json.dumps(meta, separators=(',', ':'))))
    print(len(items), 'sprites', A.shape[1], 'x', A.shape[0], os.path.getsize(os.path.join(ROOT, 'assets', 'atlas.png')) // 1024, 'KB')


def _pics():
    import world, title
    for n, a in (('ground', world.ground()), ('title', title.bg())): Image.fromarray(a[..., :3]).quantize(200, dither=0).save(os.path.join(ROOT, 'assets', n + '.png'), optimize=True)


if __name__ == '__main__': main()
