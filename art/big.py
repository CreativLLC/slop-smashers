"""The strong slop: rare, big, takes many hits. And the bits that monsters leave behind."""
from lib import *
from slop import tiny, tiny_w, steve, banana_shape, S_, C_, TAU, BLINK
R.update({k: [rgb(c) for c in v.split()] for k, v in dict(
    coral='5c1430 a3283f e25a55 ff937c ffd3bb',
    suit='12131f 24273c 3c4263 5e678f 98a4cc',
    silver='3a3f5c 6a7296 a2acc8 d6dcee ffffff',
    ripe='2e1a12 5a3414 8f5a1c bd8a30 e2bf62',
    mash='7a4a10 c08a1c ecc628 ffea54 fffcc4').items()})


def grin(s, x, y, w, h, gum='#5a1424', up=False):
    """A wide mouth full of teeth. Nobody counted them."""
    s.dot(x + 1, y, INK, w - 2, h); s.dot(x, y + 1, INK, w, h - 2)
    s.dot(x + 1, y + 1, gum, w - 2, h - 2)
    k = max(2, (h - 3) // 2)
    for i in range(x + 1, x + w - 1):
        t = (i - x - 1) % 4
        if t == 3: continue
        s.dot(i, y + 1, '#ffffff' if t < 2 else '#d4d8ee', 1, k)
        if h > 6: s.dot(i, y + h - 1 - (k - 1), '#ffffff' if t < 2 else '#d4d8ee', 1, k - 1)


def bigeye(s, x, y, r, look=(0, 0), white='#ffffff', lid=None, red=False):
    s.ell(x, y, r, r, ['8088b0', 'c4cbe6', 'f4f7ff', 'ffffff', 'ffffff'], r=r * .7)
    if red:
        for a in (.3, 2.2, 4.1): s.dot(x + C_(a) * (r - 1.5), y + S_(a) * (r - 1.5), '#ff8aa0', 2, 1)
    p = max(2, int(r * .8)); s.dot(x - p / 2 + look[0], y - p / 2 + look[1], '#140c1e', p, p); s.dot(x - p / 2 + look[0], y - p / 2 + look[1], '#ffffff')
    if lid:
        for i in range(-int(r), int(r) + 1): s.dot(x + i, y - r + lid * (i / r) + abs(lid) * .4, INK, 1, 2)


def cross(s, x, y, n, c='#2a1420'):
    for d in range(n): s.dot(x + d, y + d, c, 2, 2); s.dot(x + n - 1 - d, y + d, c, 2, 2)


# ---------------------------------------------------------------- HIGH TWELVE: a very big hand
def palm(f, mode='walk', n=6):
    s = Sprite(92, 84, 6); t = f / n * TAU; cx, cy = 45, 55; up = mode == 'up'; lean = 0 if up else S_(t) * .06
    def T(x, y): return rot([(x, y)], lean, cx, 78)[0]
    for k, sx in ((0, -10), (1, 10)):
        q = max(0, S_(t + k * math.pi)) * 4
        s.cap([T(cx + sx * .9, 68), (cx + sx, 76 - q)], [9, 8], 'slop', r=3); s.ell(cx + sx + 2, 78 - q, 8, 3.4, 'slop', r=3)
    # the second row of fingers, behind
    sp = 1.35 if up else 1
    for i in range(6):
        a = (-.62 + i * .248) * sp + S_(t + i) * .04; L = 34 + S_(t * 2 + i * 1.3) * 1.2 + (3 if i in (2, 3) else 0); x = -14 + i * 5.6
        p = [T(cx + x, 44), T(cx + x + S_(a) * L * .6, 42 - C_(a) * L * .6), T(cx + x + S_(a) * L, 42 - C_(a) * L)]
        s.cap(p, [8.4, 8.2, 7.8], ['6a2448', '9a3c58', 'c65a6c', 'dc7a7c', 'f4a898'], r=3.4)
        s.ell(p[2][0], p[2][1] - 1, 2.3, 2.5, ['7a1234', 'b01c50', 'e8447c', 'ff8ab0', 'ffe0ee'], r=1.8)
    # five in front, and a thumb. Twelve.
    for i, (x, a, L) in enumerate(((-15.5, -.62, 19), (-8, -.28, 23.5), (0, 0, 25.5), (8, .28, 23), (15, .6, 18.5))):
        a = a * sp + S_(t + i * 1.25) * .06; L += S_(t * 2 + i * 1.7)
        p = [T(cx + x * .9, 46), T(cx + x + S_(a) * L * .55, 41 - C_(a) * L * .55), T(cx + x + S_(a) * L, 41 - C_(a) * L)]
        s.cap(p, [9.6, 9.2, 8.4], 'coral', r=4)
        k = p[1]; s.dot(k[0] - 2, k[1] + 1, R['coral'][1], 4, 1); s.dot(k[0] - 1, k[1] + 3, R['coral'][1], 3, 1)
        s.ell(p[2][0], p[2][1] - 1, 2.6, 2.9, ['7a1234', 'b01c50', 'ff3f7a', 'ff8ab0', 'ffe0ee'], r=2)
        if i == 3:                                          # a gold ring with a stone
            m = ((p[0][0] + p[1][0]) / 2 + 1, (p[0][1] + p[1][1]) / 2 - 4); s.cap([(m[0] - 3.8, m[1] + .2), (m[0], m[1] + 2), (m[0] + 3.8, m[1] + 2.6)], 3.2, 'gold', r=1.5); s.ell(m[0] - .4, m[1] + .6, 2.7, 2.6, 'teal', r=2)
    x, y = T(cx, cy); s.rrect(x - 20, y - 15, 40, 31, 'coral', rad=11, r=9, ang=lean)
    a = S_(t + 1) * 1.4; s.cap([T(cx + 14, 62), T(cx + 25, 55 + a), T(cx + 31, 45 + a * 1.5)], [11, 10, 8.4], 'coral', r=4.4, sep=False)
    q = T(cx + 31, 44 + a * 1.5); s.ell(q[0], q[1], 2.8, 3, ['7a1234', 'b01c50', 'ff3f7a', 'ff8ab0', 'ffe0ee'], r=2)
    # sticking plaster: somebody tried to fix it
    pl = rot([(x - 17, y + 6), (x - 7, y + 6), (x - 7, y + 10.5), (x - 17, y + 10.5)], -.5, x - 12, y + 8); s.poly(pl, 'cream', r=1.4)
    s.dot(x - 13, y + 7, '#c49a78'); s.dot(x - 11, y + 8, '#c49a78'); s.dot(x - 12, y + 9, '#c49a78')
    s.ell(cx, 71, 17, 3.6, 'slop', r=3)
    for i in range(5): dx = -14 + i * 7; s.cap([(cx + dx, 71), (cx + dx, 74 + (i * 7 % 4))], [4.4, 3], 'slop', r=1.8, sep=False)
    ex, ey = int(round(x)), int(round(y)) - 4
    if mode == 'hurt':
        cross(s, ex - 11, ey - 4, 6); cross(s, ex + 4, ey - 4, 6); s.ell(ex, ey + 9, 6, 3.6, ['3a0f38'] * 5, r=2); s.dot(ex - 3, ey + 10, '#ff5a8c', 6, 2)
    else:
        l = (0, 2) if up else (round(C_(t)), 1)
        bigeye(s, ex - 7.5, ey - 1, 5.6, l, red=True); bigeye(s, ex + 7, ey, 4.4, l, red=True)
        for i in range(8): s.dot(ex - 13 + i, ey - 8 + i * .55, BLINK, 2, 2); s.dot(ex + 12 - i, ey - 7 + i * .55, BLINK, 2, 2)
        if up: s.ell(ex, ey + 10, 8, 5, ['3a0f38'] * 5, r=2); grin(s, ex - 8, ey + 6, 17, 5)
        else: grin(s, ex - 9, ey + 7, 19, 7)
    return s.done()


# ---------------------------------------------------------------- STEVE FROM UPSTAIRS: calls meetings
def chief(f, mode='walk', n=6):
    s = Sprite(80, 88, 6); t = f / n * TAU; cx = 38; hip = 60; bob = abs(S_(t)) * 1.8 - 4; call = mode == 'call'
    for j in (0, 10, 1, 9, 2, 8, 3, 7, 4, 6, 5):            # eleven legs. He is management
        ph = t + j * 2.4; d = j - 5; fy = 82 - max(0, C_(ph)) * 5; fx = cx + d * 5.2 + S_(ph) * 3.6; kx = cx + d * 4.4 + S_(ph) * 2
        s.cap([(cx + d * 2.6, hip - bob - 7), (kx, (hip + fy) / 2 - 1), (fx, fy - 2)], [6, 5.2, 4.4], 'suit', r=2.4); s.ell(fx + 1.6, fy, 4.2, 2.2, 'wood', r=2)
    y = -bob
    w = S_(t) * 2
    # arm with the phone (up when he calls), arm with the mug, and one more that nobody ordered
    if call: s.cap([(cx + 11, 34 + y), (cx + 22, 33 + y), (cx + 17, 21 + y)], [7.4, 6.6, 5.6], 'suit', r=3); s.rrect(cx + 13, 10 + y, 6, 12, 'grey', rad=1.5, r=1.5); s.dot(cx + 14, 12 + y, K_TEAL, 3, 5); s.ell(cx + 17, 19 + y, 3.8, 3.4, 'skin', r=2.6)
    else: s.cap([(cx + 11, 35 + y), (cx + 21, 41 + y), (cx + 25, 33 + y + w)], [7.4, 6.6, 5.6], 'suit', r=3); s.rrect(cx + 22, 22 + y + w, 9, 10, 'white', rad=1.5, r=2); s.cap([(cx + 31, 25 + y + w), (cx + 34, 27 + y + w), (cx + 31, 30 + y + w)], 2, 'white', r=1); s.dot(cx + 23, 22 + y + w, '#5a3414', 7, 2); s.dot(cx + 24, 27 + y + w, '#e03a40', 2, 2); s.dot(cx + 27, 27 + y + w, '#e03a40', 2, 2); s.dot(cx + 25, 28 + y + w, '#e03a40', 3, 2); s.ell(cx + 25, 33 + y + w, 3.8, 3.4, 'skin', r=2.6)
    s.cap([(cx - 11, 35 + y), (cx - 21, 39 + y - (4 if call else 0)), (cx - 27, 33 + y - w - (6 if call else 0))], [7.4, 6.6, 5.6], 'suit', r=3); s.ell(cx - 28, 31 + y - w - (6 if call else 0), 3.8, 3.8, 'skin', r=2.6); s.cap([(cx - 29, 30 + y - w - (6 if call else 0)), (cx - 32, 25 + y - w - (6 if call else 0))], 2.8, 'skin', r=1.4)
    s.cap([(cx - 9, 44 + y), (cx - 18, 49 + y), (cx - 10, 53 + y)], [6, 5.6, 5], 'suit', r=2.6); s.ell(cx - 9, 53 + y, 3.2, 3, 'skin', r=2)
    # jacket, shirt, a tie that is too long
    s.rrect(cx - 14, 29 + y, 28, 28, 'suit', rad=7, r=6)
    s.poly([(cx - 7, 29 + y), (cx + 7, 29 + y), (cx, 47 + y)], 'white', r=2)
    for q in (-1, 1): s.poly([(cx + q * 7, 28.6 + y), (cx + q * 12, 33 + y), (cx + q * 1.5, 48 + y)], ['12131f', '24273c', '4b537a', '6b75a0', '98a4cc'], r=2)
    s.poly([(cx - 3, 30 + y), (cx + 3, 30 + y), (cx + 2, 34 + y), (cx + 4.6, 58 + y), (cx, 63 + y), (cx - 4.6, 58 + y), (cx - 2, 34 + y)], 'red', r=2.4)
    for i in range(3): s.dot(cx - 2, 40 + i * 6 + y, '#ffd742', 2, 2); s.dot(cx + 1, 43 + i * 6 + y, '#ffd742', 1, 1)
    s.rrect(cx + 7, 38 + y, 5, 2, 'white'); s.dot(cx - 11, 50 + y, '#ffd742', 2, 2)
    # head: grey hair with a wave, two ears on one side
    h = 18 + y
    for q in (14, 20): s.ell(cx - 12.4, q + y + 2, 2.6, 3, 'skin', r=2)
    s.ell(cx, h, 12.4, 12.6, 'skin', r=7.5, bias=.14)
    s.poly([(cx - 13, h + 3), (cx - 14, h - 7), (cx - 10, h - 12), (cx - 6, h - 9), (cx - 9.4, h - 3)], 'silver', r=2.4)                     # short side
    s.poly([(cx + 11, h + 3), (cx + 13.6, h - 6), (cx + 11, h - 10), (cx + 8, h - 8), (cx + 9.6, h - 3)], 'silver', r=2.2)
    s.poly([(cx - 9, h - 8), (cx - 10, h - 13), (cx - 5, h - 17.4), (cx + 4, h - 18.6), (cx + 13, h - 15.4), (cx + 17, h - 10.6), (cx + 13, h - 7.4), (cx + 7, h - 9.4), (cx, h - 7.6)], 'silver', r=3.6)      # the big wave
    s.cap([(cx - 6, h - 12), (cx + 1, h - 14), (cx + 9, h - 12)], 1.2, ['6a7296'] * 5, r=1, sep=False); s.cap([(cx - 4, h - 9.6), (cx + 3, h - 11), (cx + 9, h - 9.6)], 1.2, ['6a7296'] * 5, r=1, sep=False)
    H = int(round(h))
    if mode == 'hurt':
        cross(s, cx - 8, H - 4, 5); cross(s, cx + 3, H - 4, 5); s.ell(cx, H + 7, 5, 3, ['5a1420'] * 5, r=2)
    else:
        bigeye(s, cx - 5, H - 1, 3.9, (1, 0)); bigeye(s, cx + 5, H, 3.3, (0, 0))
        for q, d in ((-10, .35), (2, -.35)):
            for i in range(8): s.dot(cx + q + i, H - 7 + (d * i if d > 0 else -d * (7 - i)), '#4a5070', 1, 2)
        if call: s.ell(cx, H + 8, 4.6, 3.4, ['5a1420'] * 5, r=2); s.dot(cx - 3, H + 6, '#ffffff', 7, 2)
        else: grin(s, cx - 7, H + 5, 15, 5)
    return s.done()


K_TEAL = '#4fe6d4'


# ---------------------------------------------------------------- OVERRIPE: gets close, and then
def bomb(f, mode='walk', n=6):
    s = Sprite(50, 54); t = f / n * TAU; cx, cy = 24, 30; lean = S_(t) * .12; hop = abs(S_(t)) * 1.6; hot = mode == 'hot'
    for k, sx in ((0, -4), (1, 7)):
        q = max(0, S_(t + k * math.pi)) * 3; s.cap([(cx + sx, 44 - hop), (cx + sx + .5, 48.6 - q)], 2.6, 'ripe', r=1.2); s.ell(cx + sx + 1.8, 50 - q, 3.8, 1.9, 'red', r=1.7)
    cy -= hop; ramp = ['7a1c10', 'c23a1c', 'ff7a30', 'ffb04a', 'ffe8a0'] if hot else 'ripe'
    pts = []
    for i in range(9): u = i / 8; a = -1.12 + u * 2.24; pts.append((cx + 7 - C_(a) * 13.4 + 3, cy + S_(a) * 15.4))
    pts = rot(pts, lean, cx, cy); s.cap(pts, [5, 12, 16.4, 19, 20, 19, 16, 11, 5], ramp, r=6.5)
    if not hot:                                              # what is left of the yellow
        for i, ox, oy, r in ((2, -4, -1, 2.6), (4, -6, 2, 3.2), (6, 1, 1, 2.6), (3, 4, -2, 2)): s.ell(pts[i][0] + ox, pts[i][1] + oy, r, r * .8, ['8f5a1c', 'b8861a', 'd8ae28', 'ecc628', 'fff0a0'], r=2, sep=False)
        for i, ox, oy in ((3, -5, 1), (5, 3, 3), (6, -4, -2)): s.dot(pts[i][0] + ox, pts[i][1] + oy, R['ripe'][0], 2, 1)
    s.ell(pts[-1][0], pts[-1][1], 2.4, 2, 'bruise', r=1.4)
    # the stem is a fuse
    a, b = pts[0], (pts[0][0] + 4, pts[0][1] - 4); c = (b[0] + 4.6, b[1] - 1.6 + S_(t)); s.cap([a, b], [5, 5.4], 'ripe', r=2); s.cap([b, c], 1.8, 'cream', r=1)
    q = f % 2; s.dot(c[0] - 1, c[1] - 3 + q, '#ffd742', 4, 3); s.dot(c[0], c[1] - 4, '#ff7258', 2, 5); s.dot(c[0] - 2 + q, c[1] - 1, '#ffffff', 2, 2); s.dot(c[0] + 3, c[1] - 4 + q * 3, '#fff8bc')
    x, y = int(round(pts[4][0])) - 1, int(round(pts[4][1])) - 3
    if mode == 'hurt':
        cross(s, x - 7, y - 3, 4); cross(s, x + 3, y - 3, 4); s.ell(x, y + 7, 3.4, 2.6, ['3a0f20'] * 5, r=2)
    elif hot:
        for q in (-5, 5): s.ell(x + q, y, 4, 4, 'white', r=3); s.dot(x + q, y, '#140c1e', 1, 1)
        s.ell(x, y + 9, 5, 3.6, ['5a1420'] * 5, r=2); s.dot(x - 3, y + 7, '#ffffff', 7, 1)
    else:
        bigeye(s, x - 4.6, y, 3.8, (0, -1)); bigeye(s, x + 4.8, y - 1, 3.2, (0, 0))
        s.map("w.w.w.\n.w.w.w\nx.x.x.", {'w': '#2a1010', 'x': '#8f5a1c'}, x - 3, y + 6)       # a mouth that is not sure
        s.dot(x + 9, y - 4 + (f % 3), '#8cc6ff', 2, 3)
    s.a = s.done()
    for k in range(3):                                       # fruit flies
        a = t + k * 2.1; s.dot(cx - 14 + k * 7 + C_(a) * 4, 8 + k * 4 + S_(a * 2) * 3, '#140c1e'); s.dot(cx - 13 + k * 7 + C_(a) * 4, 7 + k * 4 + S_(a * 2) * 3, '#c9d6ee')
    return s.a


# ---------------------------------------------------------------- GRAND OPNENING: a very big sign with letters to spare
def big_text(s, txt, cx, y, c, sh):
    w = tiny_w(txt); q = Sprite(w + 2, 10, 1); tiny(q, txt, 0, 0, c, sh, tall=True); a = np.kron(q.a, np.ones((2, 2, 1), np.uint8)); paste(s.a, a, cx - w, y)


def board(f, mode='walk', n=6):
    s = Sprite(100, 88, 6); t = f / n * TAU; cx = 49; bob = abs(S_(t)) * 1.6; tilt = 0 if mode == 'plant' else S_(t) * .03
    for k, sx in ((0, -20), (1, 20)):
        q = 0 if mode == 'plant' else max(0, S_(t + k * math.pi)) * 4
        s.cap([(cx + sx, 56 - bob), (cx + sx, 78 - q)], 6.4, 'wood', r=2.6); s.ell(cx + sx + 2, 81 - q, 8, 3.4, 'slop', r=3)
        s.dot(cx + sx - 1, 64 - bob, R['wood'][1], 1, 5)
    y = 40 - bob
    s.rrect(cx - 41, y - 22, 82, 45, 'gold', rad=4, r=3, ang=tilt); s.rrect(cx - 36.5, y - 17.5, 73, 36, ['3a0a24', '7a1238', 'b01c40', 'd8323f', 'ff7258'], rad=2, r=2, ang=tilt)
    # lamps round the edge. Two of them never work
    L = [(-38 + i * 8.45, -19.6) for i in range(10)] + [(38.4, -11 + i * 7.6) for i in range(4)] + [(38 - i * 8.45, 20.6) for i in range(10)] + [(-38.4, 11.8 - i * 7.6) for i in range(4)]
    for i, (lx, ly) in enumerate(L):
        p = rot([(cx + lx, y + ly)], tilt, cx, y)[0]; on = (i + f) % 3 != 0 and i not in (6, 19); s.ell(p[0], p[1], 1.9, 1.9, ['b8641a', 'ffd742', 'fff8bc', 'ffffff', 'ffffff'] if on else ['3a1c10', '5a2c14', '7a4018', '9a5a24', 'b8742c'], r=1.6, sep=False)
    Y = int(round(y)); big_text(s, 'GRAND', cx, Y - 14, '#ffe27a', '#5c1020'); big_text(s, 'OPNENING', cx, Y + 3, '#ffffff', '#5c1020')
    # eyes on the top edge, with a brow
    for q, r, l in ((-13, 8, 0), (12, 6.6, 1)):
        e = Y - 26 + (1 if q > 0 else 0)
        if mode == 'hurt': s.ell(cx + q, e, r, r, 'white', r=r * .7); cross(s, cx + q - 3, e - 3, 5)
        else:
            bigeye(s, cx + q, e, r, (round(C_(t)) if mode != 'plant' else 0, 2 if mode == 'plant' else 1), red=True)
            for i in range(int(r * 2) + 1): s.dot(cx + q - r + i, e - r - 1 + (i * .32 if q < 0 else (r * 2 - i) * .32), INK, 1, 3)
    if mode == 'plant':
        for q in (-20, 20): s.ell(cx + q + 2, 83, 11, 2.4, 'bruise', r=2)
    return s.done()


# ---------------------------------------------------------------- what they leave behind
def peel():
    s = Sprite(34, 22)
    for a, L in ((-.35, 13), (.55, 12), (2.5, 13), (3.6, 11)): s.cap([(17, 9), (17 + C_(a) * L * .55, 10 + S_(a) * L * .32), (17 + C_(a) * L, 13 + S_(a) * L * .42)], [7, 6.4, 3], 'banana', r=2.2)
    s.cap([(17, 10), (17.6, 4)], [5.4, 3.2], 'banana', r=2); s.dot(17, 2, R['green'][2], 2, 2); s.dot(13, 12, R['bruise'][1], 2, 1); s.dot(22, 13, R['bruise'][1], 2, 1)
    return s.done()


def paper(i):
    s = Sprite(16, 16); a = (0, .6, 1.3)[i]; w = (9, 9, 5)[i]; s.rrect(8 - w / 2, 3, w, 11, 'white', r=1.2, ang=a)
    if i < 2:
        for k in range(3): p = rot([(5.4, 6 + k * 2)], a, 8, 8.5)[0]; s.dot(p[0], p[1], '#6c6e96', 4 - k % 2, 1)
    return s.done()


def mug():
    s = Sprite(18, 16); s.cap([(12, 5), (15, 7.4), (12, 10.4)], 2, 'white', r=1); s.rrect(3, 3, 9, 10, 'white', rad=1.5, r=2.4); s.dot(4, 3, '#5a3414', 7, 2); s.dot(5, 7, '#e03a40', 2, 2); s.dot(8, 7, '#e03a40', 2, 2); s.dot(6, 8, '#e03a40', 3, 2); return s.done()


def markring(f, rx=36, ry=20):
    """The big hand comes down here."""
    s = Sprite(rx * 2 + 10, ry * 2 + 10, 4); x, y = rx + 5, ry + 5
    for i in range(14):
        if (i + f) % 3 == 2: continue
        a0 = i * TAU / 14; s.flat(s.m_cap([(x + C_(a0 + k * TAU / 70) * rx, y + S_(a0 + k * TAU / 70) * ry) for k in range(5)], 3), '#ff5a5f', .4)
    return outline(s.a, '#4c1026')


def sprites():
    from fx import goo
    o = {}
    for f in range(6):
        o['palm_%d' % f] = palm(f); o['chief_%d' % f] = chief(f); o['bomb_%d' % f] = bomb(f); o['board_%d' % f] = board(f); o['legs_%d' % f] = steve(f, only='legs')
    for f in range(2): o['chief_call_%d' % f] = chief(f * 3 + 1, 'call'); o['bomb_hot_%d' % f] = bomb(f * 3, 'hot'); o['board_plant_%d' % f] = board(f, 'plant')
    o['palm_up'] = palm(0, 'up'); o['legs_top'] = steve(1, hurt=True, only='top')
    for k, fn in (('palm', palm), ('chief', chief), ('bomb', bomb), ('board', board)): o[k + '_hurt'] = fn(1, 'hurt')
    for i in range(3): o['paper_%d' % i] = paper(i); o['palmmark_%d' % i] = markring(i); o['boommark_%d' % i] = markring(i, 46, 28)
    for i in range(4): o['mash_%d' % i] = ramp_swap(goo(i), [('slop', 'mash')])
    o['peel'] = peel(); o['mug'] = mug()
    return o


if __name__ == '__main__':
    o = sprites()
    sheet([o[k] for k in ('palm_0', 'palm_2', 'palm_up', 'palm_hurt', 'chief_0', 'chief_2', 'chief_call_0', 'chief_hurt')], '/tmp/ss/big1.png', 5, 4)
    sheet([o[k] for k in ('board_0', 'board_2', 'board_plant_0', 'board_hurt', 'bomb_0', 'bomb_2', 'bomb_hot_0', 'bomb_hurt', 'legs_0', 'legs_2', 'legs_top', 'peel', 'paper_0', 'paper_1', 'paper_2', 'mug', 'mash_0', 'mash_2', 'palmmark_0')], '/tmp/ss/big2.png', 5, 4)
