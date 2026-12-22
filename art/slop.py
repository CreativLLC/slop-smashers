"""The four slop monsters. Dumb, glossy, wrong in a way nobody checked."""
import math
from lib import *
S_ = math.sin; C_ = math.cos; TAU = 2 * math.pi
GOO = R['slop']
BLINK = '#6b2560'


def goo_ring(s, cx, cy, rx, seed=0, drips=(0, 1, 2)):
    """A band of purple goo with drips, so all slop belongs together."""
    s.ell(cx, cy, rx, 2.2, 'slop', r=2)
    for i in drips:
        x = cx - rx + 1.5 + i * (2 * rx - 3) / max(1, len(drips) - 1)
        s.cap([(x, cy), (x, cy + 2 + ((i * 7 + seed) % 3))], [2.4, 1.8], 'slop', r=1.2, sep=False)


# ---------------------------------------------------------------- HIGH SIX
def hand(f, n=6, hurt=False):
    s = Sprite(38, 42); t = f / n * TAU; cx, cy = 18, 28
    lean = S_(t) * 0.10
    def T(x, y): return rot([(x, y)], lean, cx, 38)[0]
    # two flat little feet made of goo
    for k, sx in ((0, -4), (1, 4)):
        up = max(0, S_(t + k * math.pi)) * 2.5
        s.ell(cx + sx + 1, 38.4 - up, 3.4, 1.9, 'slop', r=1.8)
    # five fingers plus a thumb makes six
    base = [(-8.2, 21, -0.52, 9.5), (-4.4, 19, -0.24, 12), (-0.2, 18.2, 0.0, 13), (4, 18.8, 0.23, 12), (7.8, 20.8, 0.5, 10)]
    for i, (x, y, a, L) in enumerate(base):
        a += S_(t * 1 + i * 1.25) * 0.09
        L += S_(t * 2 + i * 1.7) * 0.8
        x0, y0 = T(cx + x, y + 4)
        mx, my = T(cx + x + S_(a) * L * .55, y - C_(a) * L * .55)
        x1, y1 = T(cx + x + S_(a * 1.25) * L, y - C_(a * 1.25) * L)
        s.cap([(x0, y0), (mx, my), (x1, y1)], [4.8, 4.6, 4.2], 'plastic', r=2.2)
        s.dot(x1 - 1, y1 - 1.6, '#ffe9f4', 2, 2)          # painted nail
        s.dot(x1 - 1, y1 + .4, '#ff74d2', 2, 1)
    px, py = T(cx, cy)
    s.rrect(px - 10, py - 8.5, 20, 16, 'plastic', rad=6, r=5, ang=lean)
    a = -0.95 + S_(t + 1) * .12                          # the thumb
    x0, y0 = T(cx + 7.4, 31); x1, y1 = T(cx + 12.6, 27.2 + S_(t + 1)); x2, y2 = T(cx + 15.4, 22.6 + S_(t + 1) * 1.5)
    s.cap([(x0, y0), (x1, y1), (x2, y2)], [5.6, 5.2, 4.2], 'plastic', r=2.4, sep=False, bias=.1)
    s.dot(x2 - 1, y2 - 1.6, '#ffe9f4', 2, 2); s.dot(x2 - 1, y2 + .4, '#ff74d2', 2, 1)
    goo_ring(s, px, 35.6, 7.6, 1)
    # the face
    ex, ey = int(round(px)), int(round(py))
    if hurt:
        for x in (ex - 6, ex + 2):
            for d in range(4):
                s.dot(x + d, ey - 5 + d, BLINK); s.dot(x + 3 - d, ey - 5 + d, BLINK)
        s.ell(ex, ey + 3, 3, 2, ['#3a0f38'] * 5, r=2)
    else:
        eye(s, ex - 7, ey - 6, 3, (0, 1)); eye(s, ex + 2, ey - 5, 2, (0, 0))
        m = ["mmmmmmmmm", ".mTTTTTm.", "..mmqqm..", "....qq..."]
        s.map('\n'.join(m), {'m': '#6b2030', 'T': '#ffffff', 'q': '#ff5a8c'}, ex - 4, ey + 2)
    return s.done()


# ---------------------------------------------------------------- STEVE, STOCK PHOTO GUY
def steve(f, n=6, hurt=False, only=None):         # only: 'legs' or 'top', for when they part ways
    s = Sprite(44, 46); t = f / n * TAU; cx = 21; hip = 31.5
    bob = abs(S_(t)) * 1.2 - 4                           # room for the hair
    order = [0, 6, 1, 5, 2, 4, 3]
    for j in order if only != 'top' else []:             # seven legs, and each one has its own idea
        ph = t + j * 2.4
        x = cx + (j - 3) * 3.3
        kx = x + (j - 3) * 1.5 + S_(ph) * 1.6
        fy = 42.6 - max(0, C_(ph)) * 3.6
        fx = x + (j - 3) * 2.1 + S_(ph) * 3.0
        s.cap([(cx + (j - 3) * 1.7, hip - bob - 4), (kx, (hip + fy) / 2 - 1), (fx, fy - 1.4)], [3.8, 3.4, 3.0], 'navy', r=1.6)
        s.ell(fx + 1, fy, 2.7, 1.5, 'wood', r=1.4)
    y = -bob
    if only == 'legs':
        s.rrect(cx - 7, 27 + y, 14, 4.6, 'leather', rad=1, r=1.6); s.dot(cx - 1, 28 + y, R['gold'][3], 3, 3); s.ell(cx, 26.4 + y, 6.4, 1.8, 'slop', r=1.6); return s.done()
    if only == 'top': s.ell(cx, 29.6 + y, 6.6, 2.2, 'slop', r=2)
    # one long arm waves, one is stuck in the hip
    w = S_(t) * 2.4
    s.cap([(cx + 6, 20 + y), (cx + 12, 21 + y), (cx + 14 + w * .4, 14 + y + w * .4)], [4, 3.6, 3.2], 'shirt', r=1.8)
    s.ell(cx + 14.4 + w * .5, 11.8 + y + w * .4, 2.7, 2.7, 'skin', r=2)
    s.cap([(cx - 6, 20 + y), (cx - 11, 23 + y), (cx - 6.6, 26 + y)], [4, 3.6, 3], 'shirt', r=1.8)
    s.rrect(cx - 7.5, 17 + y, 15, 12, 'shirt', rad=4, r=3)
    by = int(round(17 + y))
    s.map("WW.WW\n.WrW.\n..r..\n.rrr.\n.rrr.\n.rRr.\n..R..", {'W': '#f4f8ff', 'r': R['red'][2], 'R': R['red'][1]}, cx - 2, by)
    # head: too big a smile, one eye lower than the other
    hy = 10 + y
    s.ell(cx, hy, 7.6, 7.4, 'skin', r=4.5, bias=.16)
    hx, h = cx, int(round(hy))
    s.map(""".hHHHHHHHhh...
hHHLLHHHHHHhh.
HHLHHHHhHHHHhh
HHHHHdd.ddHHhh
HHhd.......Hhd
Hd..........hd""", {'h': '#6a3a1c', 'H': '#8f5426', 'L': '#c9864a', 'd': '#4a2614'}, hx - 7, h - 9)
    if hurt:
        s.map("x.x...x.x\n.x.....x.\nx.x...x.x", {'x': '#2a1420'}, hx - 5, h - 3)
        s.map(".mmmmm.\nmTmTmTm\n.mmmmm.", {'m': '#5a1420', 'T': '#ffffff'}, hx - 3, h + 2)
    else:
        eye(s, hx - 5, h - 4, 2, (0, 0)); eye(s, hx + 1, h - 3, 2, (0, 0))
        s.map("mmmmmmmmm\nmTTTTTTTm\nmTtTtTtTm\n.mmmmmmm.", {'m': '#7a2430', 'T': '#ffffff', 't': '#d4d8ee'}, hx - 4, h + 2)
    return s.done()


# ---------------------------------------------------------------- BANANGRY
def banana_shape(s, cx, cy, k=1.0, ang=0.0, ramp='banana', r=3.2):
    pts = []
    for i in range(9):
        u = i / 8; a = -1.18 + u * 2.36
        pts.append((cx + (6 - C_(a) * 13) * k + 3.4 * k, cy + S_(a) * 13 * k))
    wd = [3.2, 6.4, 8.8, 10.2, 10.8, 10.2, 8.6, 6.2, 3]
    pts = rot(pts, ang, cx, cy)
    s.cap(pts, [w * k for w in wd], ramp, r=r * k)
    return pts


def banana(f, n=6, mode='walk'):
    s = Sprite(40, 42); t = f / n * TAU; cx, cy = 19, 21
    lean = S_(t) * .16; hop = abs(S_(t)) * 2
    if mode == 'dive':
        lean = 0; hop = 0
    if mode != 'dive':
        for k, sx in ((0, -2), (1, 5)):
            up = max(0, S_(t + k * math.pi)) * 3
            s.cap([(cx + sx, 33 - hop), (cx + sx + .5, 37.6 - up)], 2.2, R['bruise'], r=1)
            s.ell(cx + sx + 1.6, 38.6 - up, 3, 1.6, 'red', r=1.5)
    cy -= hop
    p = banana_shape(s, cx, cy, 1.0, lean)
    # stem, and a brown tip
    dx, dy = p[0][0] - p[1][0], p[0][1] - p[1][1]
    s.cap([p[0], (p[0][0] + dx * .8 + 1, p[0][1] + dy * .8)], [3.4, 3.8], 'green', r=1.6)
    s.ell(p[-1][0], p[-1][1], 1.7, 1.4, 'bruise', r=1)
    # bruises
    for (i, ox, oy) in ((5, -3, 0), (6, 1, 1), (2, -2, 0)):
        s.dot(p[i][0] + ox, p[i][1] + oy, R['banana'][1], 2, 1); s.dot(p[i][0] + ox, p[i][1] + oy + 1, R['bruise'][1], 1, 1)
    # furious face on the inside curve
    fx, fy = int(round((p[3][0] + p[4][0]) / 2)), int(round((p[3][1] + p[4][1]) / 2))
    if mode == 'hurt':
        s.map("x.x..x.x\n.x....x.\nx.x..x.x\n........\n.mmmmmm.\nmTmTmTmm", {'x': '#2a1420', 'm': '#5a1420', 'T': '#ffffff'}, fx - 4, fy - 2)
    else:
        s.map("""bb......bb
.bbb..bbb.
.WWbbbbWW.
.WeW..WeW.
.WeW..WeW.
..........
.mmmmmmmm.
.mTmTTmTm.
.mTTmTTTm.
..mmmmmm..""", {'b': '#4a1420', 'W': '#ffffff', 'e': '#e03a40', 'm': '#5a1420', 'T': '#ffffff'}, fx - 5, fy - 4)
    # tiny fists
    if mode != 'dive':
        a = S_(t) * 2.5
        s.cap([(cx - 5, cy + 6), (cx - 11, cy + 2 - a)], 2.4, R['bruise'], r=1); s.ell(cx - 11.6, cy + 1 - a, 2.3, 2.3, 'cream', r=1.8)
        s.cap([(cx + 2, cy + 7), (cx + 10, cy + 3 + a)], 2.4, R['bruise'], r=1); s.ell(cx + 10.8, cy + 2 + a, 2.3, 2.3, 'cream', r=1.8)
    return s.done()


# ---------------------------------------------------------------- TYPO, THE WALKING SIGN
F35 = {  # tiny hand letters, 4 high-contrast pixels wide at most
 'A': '.#.|#.#|###|#.#|#.#', 'B': '##.|#.#|##.|#.#|##.', 'C': '.##|#..|#..|#..|.##', 'D': '##.|#.#|#.#|#.#|##.',
 'E': '###|#..|##.|#..|###', 'F': '###|#..|##.|#..|#..', 'G': '.##|#..|#.#|#.#|.##', 'H': '#.#|#.#|###|#.#|#.#',
 'I': '#|#|#|#|#', 'K': '#.#|#.#|##.|#.#|#.#', 'L': '#..|#..|#..|#..|###', 'M': '#...#|##.##|#.#.#|#...#|#...#',
 'N': '#..#|##.#|#.##|#..#|#..#', 'O': '.#.|#.#|#.#|#.#|.#.', 'P': '##.|#.#|##.|#..|#..', 'R': '##.|#.#|##.|#.#|#.#',
 'S': '.##|#..|.#.|..#|##.', 'T': '###|.#.|.#.|.#.|.#.', 'U': '#.#|#.#|#.#|#.#|###', 'W': '#...#|#...#|#.#.#|##.##|#...#',
 'X': '#.#|#.#|.#.|#.#|#.#', 'Y': '#.#|#.#|.#.|.#.|.#.', '!': '#|#|#|.|#', '+': '...|.#.|###|.#.|...', '-': '..|..|##|..|..', '.': '.|.|.|.|#', '?': '##.|..#|.#.|...|.#.', 'V': '#.#|#.#|#.#|#.#|.#.', 'J': '..#|..#|..#|#.#|.#.', 'Q': '.#.|#.#|#.#|###|.##', ' ': '..|..|..|..|..',
 '%': '#.#|..#|.#.|#..|#.#', '0': '###|#.#|#.#|#.#|###', '9': '###|#.#|###|..#|###', '1': '#|#|#|#|#', 'Z': '###|..#|.#.|#..|###'}


def tiny(s, text, x, y, c, shadow=None, tall=False):
    for ch in text:
        g = F35[ch].split('|')
        if tall:
            g = [g[0], g[1], g[1], g[2], g[3], g[3], g[4]] if ch not in 'O' else [g[0], g[1], g[1], g[1], g[1], g[1], g[4]]
        for j, r in enumerate(g):
            for i, p in enumerate(r):
                if p == '#':
                    if shadow: s.dot(x + i, y + j + 1, shadow)
        for j, r in enumerate(g):
            for i, p in enumerate(r):
                if p == '#': s.dot(x + i, y + j, c)
        x += len(g[0]) + 1
    return x


def tiny_w(text): return sum(len(F35[c].split('|')[0]) + 1 for c in text) - 1


SIGNS = {'welcmoe': ('WELCMOE', 'wood', '#fff0c8', '#3c2020'), 'stpo': ('STPO', 'red', '#ffffff', '#961c34'),
         'exti': ('EXTI', 'green', '#f4fff0', '#16704a'), 'sael': ('SAEL!', 'gold', '#961c34', None)}


def sign(f, kind='welcmoe', n=6, hurt=False, shoot=False):
    s = Sprite(48, 44); t = f / n * TAU; cx, cy = 23, 21
    text, ramp, ink, sh = SIGNS[kind]
    tilt = S_(t) * .07; bob = abs(S_(t)) * 1.3
    for k, sx in ((0, -5), (1, 5)):
        up = max(0, S_(t + k * math.pi)) * 3; st = C_(t + k * math.pi) * 1.6
        s.cap([(cx + sx, 28 - bob), (cx + sx + st * .5, 34 - up), (cx + sx + st, 38.6 - up)], 3.2, 'wood', r=1.4)
        s.ell(cx + sx + st + 1.4, 39.8 - up, 3.4, 1.9, 'slop', r=1.8)
    y = cy - bob
    if kind == 'stpo':
        r = 13.5
        pts = [(cx + r * 1.05 * C_(TAU * (i + .5) / 8), y - .5 + r * S_(TAU * (i + .5) / 8)) for i in range(8)]
        s.poly(rot(pts, tilt, cx, y), 'white', r=1.5)
        pts = [(cx + (r - 1.6) * 1.05 * C_(TAU * (i + .5) / 8), y - .5 + (r - 1.6) * S_(TAU * (i + .5) / 8)) for i in range(8)]
        s.poly(rot(pts, tilt, cx, y), 'red', r=2, sep=False)
    elif kind == 'sael':
        pts = []
        for i in range(24):
            rr = 1 if i % 2 == 0 else .82
            pts.append((cx + 18 * rr * C_(TAU * i / 24), y + 12.5 * rr * S_(TAU * i / 24)))
        s.poly(rot(pts, tilt, cx, y), 'gold', r=2)
    else:
        w = 34 if kind == 'welcmoe' else 26
        s.rrect(cx - w / 2, y - 8, w, 17, ramp, rad=2, r=2, ang=tilt)
        if kind == 'welcmoe':
            for q in (-6, 6):
                for i in range(-13, 14, 1):
                    if (i * 7 + q) % 5 < 3: s.dot(cx + i, y + q + i * tilt, R['wood'][1])
    ty = int(round(y)) - (4 if kind in ('stpo',) else 3) + 1
    big = kind != 'welcmoe'
    tw = tiny_w(text); tiny(s, text, cx - tw // 2, ty, ink, sh, tall=True)
    # frog eyes on the top edge
    ey = int(round(y)) - (17 if kind == 'stpo' else 14 if kind == 'sael' else 12)
    if hurt:
        for ex in (cx - 7, cx + 3):
            s.map(".oooo.\noWWWWo\noxWxWo\noWxWWo\noxWxWo\n.oooo.", {'o': INK, 'W': '#ffffff', 'x': '#2a1420'}, ex - 1, ey)
    else:
        for ex, l in ((cx - 7, 0), (cx + 2, 1)):
            s.ell(ex + 2.5, ey + 3, 3.1, 3.1, 'white', r=2.6)
            s.dot(ex + 2, ey + 3 - l, '#140c1e', 2, 2)
    if shoot:
        s.ell(cx, y + 6.5, 4, 2.6, ['#3a0f20'] * 5, r=2)
    return s.done()


def sprites():
    o = {}
    for f in range(6):
        o['hand_%d' % f] = hand(f)
        o['steve_%d' % f] = steve(f)
        o['banana_%d' % f] = banana(f)
        for k in SIGNS: o['sign_%s_%d' % (k, f)] = sign(f, k)
    o['hand_hurt'] = hand(1, hurt=True); o['steve_hurt'] = steve(1, hurt=True)
    o['banana_hurt'] = banana(1, mode='hurt'); o['banana_dive'] = banana(0, mode='dive')
    for k in SIGNS: o['sign_%s_hurt' % k] = sign(1, k, hurt=True)
    return o


if __name__ == '__main__':
    o = sprites()
    sheet([o[k] for k in ('hand_0', 'hand_2', 'hand_hurt', 'steve_0', 'steve_2', 'steve_hurt', 'banana_0', 'banana_2', 'banana_hurt', 'banana_dive',
                          'sign_welcmoe_0', 'sign_stpo_0')], '/tmp/ss/slop.png', 7, 6)
    sheet([o['sign_exti_1'], o['sign_sael_2'], o['sign_stpo_hurt'], o['sign_welcmoe_hurt']], '/tmp/ss/slop2.png', 7, 6)
