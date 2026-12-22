"""Title screen: the castle at night, one warm window, and somebody still at work."""
from lib import *
from slop import S_, C_, TAU, eye
import world, props
from rich import *
from lib import INK, rgb
W, H = 320, 240


def bg():
    a = blank(W, H); yy, xx = np.mgrid[0:H, 0:W]; d = dither(xx, yy)
    sky = [rgb(c) for c in '#0c1130 #131a44 #1c2659 #29356f #3b4a8a #5563a6 #7a7fc0'.split()]
    mx, my = 160, 58                                       # the moon sits behind the logo
    dist = np.hypot(xx - mx, (yy - my) * 1.05)
    t = np.clip(yy / 170 * 3.2 + np.clip(1 - dist / 170, 0, 1) * 3.4, 0, 6)
    k = np.clip(np.floor(t + d).astype(int), 0, 6); a[..., :3] = np.array(sky, np.uint8)[k]; a[..., 3] = 255
    r = np.random.RandomState(3)
    for _ in range(90):
        x, y = r.randint(0, W), r.randint(0, 150)
        if np.hypot(x - mx, y - my) > 62: a[y, x, :3] = rgb(['#8fa0e0', '#ffffff', '#c9d6ee'][r.randint(3)])
    s = Sprite(W, H, 3); s.a = a
    s.flat(s.m_ell(mx, my, 50, 50), '#dfe6ff'); s.ell(mx, my, 47, 47, ['#aab4e8', '#ccd4f8', '#eef2ff', '#fbfcff', '#ffffff'], r=20, sep=False, bias=.1)
    for x, y, q in ((-20, -8, 8), (14, 16, 10), (22, -20, 6), (-6, 26, 5), (-30, 16, 4)): s.ell(mx + x, my + y, q, q * .9, ['#c2cbf2'] * 5, r=2, sep=False)
    # clouds: long flat bands
    for x, y, w in ((262, 60, 56), (300, 92, 40), (6, 112, 40)):
        for q, dx, ww in ((0, 0, w), (-5, 9, w * .55), (4, -12, w * .6)): s.cap([(x - ww / 2 + dx, y + q), (x + ww / 2 + dx, y + q)], 7, ['#3b4a8a', '#5563a6', '#6a76b8', '#8a92d0', '#a8b0e4'], r=3, sep=False)
    a = s.a
    # far hills, then the keep
    h1 = 150 + noise1(W, 40, 1) * 16; h2 = 164 + noise1(W, 26, 2) * 12
    a[yy > h1[None, :]] = (*rgb('#2c3a78'), 255); a[(yy > h1[None, :]) & (yy < h1[None, :] + 2)] = (*rgb('#4a5aa0'), 255)
    s = Sprite(W, H, 3); s.a = a
    KR = ['#10163a', '#1a2352', '#26326c', '#36458a', '#5464ac']
    def tower(x, y, w, roof):
        s.rrect(x, y, w, 210 - y, KR, r=3)
        if roof:
            s.poly([(x - 4, y + 1), (x + w + 4, y + 1), (x + w / 2, y - roof)], ['#2a1240', '#43205c', '#5c3078', '#784494', '#a068b8'], r=4)
            s.cap([(x + w / 2, y - roof), (x + w / 2, y - roof - 8)], 1.4, KR, r=.8); s.poly([(x + w / 2, y - roof - 8), (x + w / 2 + 9, y - roof - 5.5), (x + w / 2, y - roof - 3)], 'ember', r=1)
        else:
            for q in range(0, int(w), 8): s.rrect(x + q, y - 5, 5, 6, KR, r=1.4)
    tower(22, 118, 26, 24); tower(4, 144, 24, 0); tower(46, 140, 40, 0); tower(82, 128, 18, 18); ruins(s)
    tower(276, 118, 28, 28); tower(238, 144, 44, 0); tower(300, 142, 24, 0)
    rr = np.random.RandomState(8)
    for x, y in ((32, 130), (32, 148), (60, 152), (72, 152), (88, 138), (287, 130), (287, 150), (252, 156), (266, 156), (12, 154)):
        lit = rr.rand() < .62
        s.dot(x, y + 1, '#ffb84c' if lit else '#10163a', 4, 6); s.dot(x + 1, y, '#ffe27a' if lit else '#10163a', 2, 6)
    a = s.a
    # yard: night grass and a stone path, same drawing as the game but in moonlight
    g = world.ground()[330:330 + 76, 352:672].astype(float)
    n = (g[..., :3] * np.array([.36, .44, .62]) + np.array([8, 12, 40])); n = (np.round(n / 14) * 14).clip(0, 255)
    top = 176; hedge = noise1(W, 9, 5) * 5 + 170
    a[yy > hedge[None, :]] = (*rgb('#152a4c'), 255); a[(yy > hedge[None, :]) & (yy < hedge[None, :] + 2)] = (*rgb('#2c4c74'), 255)
    a[top:H, :, :3] = n[:H - top].astype(np.uint8)
    # the forge throws light on the ground
    Lx, Ly = 246, 226
    for y in range(top, H):
        for x in range(120, W):
            q = np.hypot((x - Lx) / 120, (y - Ly) / 32); v = 1 - q
            if v > 0:
                lv = np.floor(v * 4 + dither(x, y)) / 4
                a[y, x, :3] = np.clip(a[y, x, :3] * (1 + lv * .5) + np.array([150, 74, 8]) * lv * .8, 0, 255)
    return a


def ruins(s):
    """Video 2: the cloud is gone, and this is what is left of the city."""
    RR = ['#1a1840', '#262456', '#343370', '#45468a', '#5a5ca4']; r = np.random.RandomState(4)
    for x, y, w, cut in ((117, 138, 9, 4), (127, 128, 10, -5), (150, 122, 11, 6), (162, 134, 8, -3), (139, 146, 10, 3)):
        s.poly([(x, 180), (x, y + max(0, cut)), (x + w * .4, y + 2), (x + w * .6, y + abs(cut) * .5 + 2), (x + w, y - min(0, cut)), (x + w, 180)], RR, r=1.6)
        for v in range(y + 9, 172, 5):
            for u in range(x + 2, x + w - 2, 3):
                if r.rand() < .62: s.dot(u, v, '#151336', 2, 2)
    s.cap([(155, 122), (158, 113)], 1.3, RR, r=.6); s.dot(157, 112, '#8cff6a', 2, 2); s.dot(130, 141, '#8cff6a', 2, 2); s.dot(152, 146, '#8cff6a', 2, 2)


def noise1(w, cell, seed):
    r = np.random.RandomState(seed); g = r.rand(w // cell + 3); x = np.arange(w) / cell; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return g[i] * (1 - f) + g[i + 1] * f


def night(a, warm=None, k=(.46, .5, .84), add=(8, 8, 40)):
    """The picture at night. warm: (x, y, reach, top) of a fire: near it the colours stay."""
    out = a.copy().astype(float); m = a[..., 3] > 0; yy, xx = np.indices(m.shape); cold = out[..., :3] * np.array(k) + np.array(add); v = np.zeros(m.shape)
    if warm: x, y, R_, top = warm; v = np.clip(1.5 - np.hypot(xx - x, (yy - y) * 1.1) / R_, 0, 1); v = np.floor(v * 4 + dither(xx, yy)) / 4 * (yy >= top)
    v = np.clip(v, 0, 1)[..., None]; out[..., :3] = np.round((cold * (1 - v) + out[..., :3] * v) / 6) * 6
    return out.clip(0, 255).astype(np.uint8)


# ---------------- hidden things. Each one is from a video or from the brand
BRASS = ramp('3c2010 6b4420 95692e bf934a e2bd70 f6dc9c fff4d0'); BLADE = ramp('28304c 47557c 6f82ac 97abd0 bccbe8 dde8fa ffffff'); GRIP = ramp('24120e 40221a 5e3524 7c4a30 96603e ae7850 c89468')
def sword(L=146):
    """The sword of the logo: brass, leather, and a blade with a groove."""
    s = S7(40, L + 4, 5); cx = 20
    s.p([(cx - 5.4, 29), (cx + 5.4, 29), (cx + 5.4, L - 18), (cx + 3, L - 8), (cx, L + 1), (cx - 3, L - 8), (cx - 5.4, L - 18)], BLADE, r=2.6); yy, xx = np.indices((s.h, s.w)); m = (yy > 33) & (yy < L - 20); tone(s, m & (xx >= cx - 1) & (xx < cx + 1), BLADE, -2); tone(s, m & (xx == cx + 1), BLADE, 1); tone(s, m & (xx > cx + 2), BLADE, -1)
    for a, b in (((cx - 4, 60), (cx - 2, 57)), ((cx + 2, 124), (cx + 4, 121))): tone(s, line(s, [a, b]), BLADE, 2)
    s.b(cx - 3.4, 9, 6.8, 18, GRIP, 1, 2.4)
    for y in range(11, 26, 3): tone(s, line(s, [(cx - 3, y + 1.6), (cx + 3, y - .4)]), GRIP, -2)
    s.c([(cx - 12, 29.6), (cx - 7, 27.6), (cx, 27), (cx + 7, 27.6), (cx + 12, 29.6)], [4.6, 4, 4.6, 4, 4.6], BRASS, r=2)
    s.b(cx - 6, 7, 12, 3.6, BRASS, 1, 1.4)
    for x, y, q in ((-5.6, 5.4, 2.6), (5.6, 5.4, 2.6), (-2.9, 3.8, 2.7), (2.9, 3.8, 2.7), (0, 3, 3)): s.e(cx + x, y, q, q, BRASS, r=2.2)
    return outline(s.done(), '#fff0d4')


def hot_blade(f):
    """What he makes: a blade, still soft and orange."""
    H_ = [ramp('8c2410 c8401c f07428 ffa040 ffc86a ffe8a0 fffbe0'), ramp('c8401c f07428 ffa040 ffc86a ffe8a0 fffbe0 ffffff')][f]; s = S7(52, 12, 6); s.p([(2, 6), (8, 3.4), (40, 3.4), (40, 8.6), (8, 8.6)], H_, r=2.2); s.b(40, 4.4, 9, 3, [IRON[i] for i in range(7)], 0, 1.4); s.dot(8, 6, H_[2], 31, 1); return s.done('#5a1a14')


def six():
    """Video 4: the six AIs. They sit on the roof and watch him work."""
    o = {}; K_ = rgb(INK)
    def legs(s, c, shoe, a): [s.c([(cx, 14), (cx + a * .6, 19)], 2.4, c, r=1, sep=False) for cx in (8, 13)]; [s.e(cx + a * .6 + .6, 20, 2.2, 1.6, q, r=1) for cx, q in zip((8, 13), shoe)]
    def face(s, x, y, mouth=1): s.dot(x - 2, y, K_, 1, 2); s.dot(x + 2, y, K_, 1, 2); (s.dot(x - 1, y + 3, K_, 3, 1) if mouth else None)
    CO = ramp('6a2418 98381f c45a34 dc7a4c ee9a6c f8bc94 ffe0c4'); WH = ramp('5a6484 8a96b4 b4c0d8 d8e0f0 eef2fa ffffff ffffff'); BK = ramp('0e0e1a 1c1c2c 2c2c40 40405a 5a5a78 7c7c9c a8a8c4'); BL = ramp('14247c 1f3cb4 2f58e0 4c78f8 7ca0ff acc4ff e0eaff'); VI = ramp('28187c 3c28ac 5840dc 7860f8 9c8cff c4b8ff ecE6ff'.lower()); SK = ramp('5c2c1c 7c4428 a06038 c08050 dca070 f0c094 ffe0c0')
    for a in (0, 1):
        s = S7(26, 24, 7); legs(s, CO, (WOOD, WOOD), a); 
        for k in range(12): t = k / 12 * TAU; q = 8.2 if k % 2 == 0 else 6.8; s.c([(10.5 + C_(t) * 3, 9.5 + S_(t) * 3), (10.5 + C_(t) * q, 9.5 + S_(t) * q)], [2.6, 1.5], CO, r=.9, sep=False)
        s.e(10.5, 9.5, 5, 5, CO, r=4, sep=False); face(s, 10, 8); s.b(18.6, 8 - a, 5, 4, WH, 1, 1.4); s.dot(23, 9 - a, K_); s.dot(20, 5 - a, '#ffffff', 1, 2); o['title_ai_0_%d' % a] = s.done()
        s = S7(26, 24, 7); legs(s, WH, (WH, WH), a)
        for k in range(6): t = k / 6 * TAU + .3; s.e(10.5 + C_(t) * 4.3, 9 + S_(t) * 4.3, 3.9, 3.9, WH, r=2)
        for k in range(6): t = k / 6 * TAU + .82; s.c([(10.5 + C_(t) * 4.6, 9 + S_(t) * 4.6), (10.5 + C_(t) * 7.6, 9 + S_(t) * 7.6)], 1.1, [K_] * 7, r=.5, sep=False)
        s.e(10.5, 9, 4.7, 4.7, [K_] * 7, r=1, sep=False); s.e(10.5, 9, 3.9, 3.9, WH, r=3, sep=False); face(s, 10, 7); s.c([(18, 12), (21, 9 - a)], 2.4, WH, r=1); s.c([(21, 9 - a), (21.4, 5.6 - a)], 1.9, WH, r=1); o['title_ai_1_%d' % a] = s.done()
        s = S7(26, 24, 7); legs(s, BL, (TILE, BL), a); m = s.m_poly([(10.5, .6), (13, 6.6), (19.4, 9.5), (13, 12.4), (10.5, 18.4), (8, 12.4), (1.6, 9.5), (8, 6.6)]) | s.m_ell(10.5, 9.5, 4.6, 4.6); s.f(m, WH, 3); q = s.a[..., 3] > 0; yy, xx = np.indices(q.shape); q &= yy < 18
        for z, c in ((lambda u, v: (v < 0) & (abs(u) < -v), 'ff5a4c'), (lambda u, v: (u <= 0) & (abs(v) <= -u), 'ffc83c'), (lambda u, v: (v > 0) & (abs(u) < v), '48c868'), (lambda u, v: (u > 0) & (abs(v) <= u), '4c8cff')): w = q & np.vectorize(z)(xx - 10, yy - 9) & (np.abs(xx - 10.5) + np.abs(yy - 9.5) < 16) & ~((yy > 14) & (np.abs(xx - 10) > 2)); s.a[w, :3] = (s.a[w, :3].astype(float) / 255 * np.array(rgb(c))).astype(np.uint8)
        face(s, 10, 8); s.b(17, 7 - a, 3.4, 6, BK, 1, 1); s.dot(18, 8 - a, '#7ff0ff', 1, 3); o['title_ai_2_%d' % a] = s.done()
        s = S7(26, 24, 7); legs(s, WH, (BK, BK), a); s.e(10.5, 9.5, 7.4, 7.4, WH, r=2); s.e(10.5, 9.5, 5.4, 5.4, BK, r=4, sep=False); s.c([(5, 15), (17.4, 2.4)], 1.6, WH, r=.8, sep=False); s.b(5, 7, 11, 3.6, BK, 1, 1); s.dot(6, 8, '#9cb4ff', 2, 1); s.dot(11, 8, '#9cb4ff', 2, 1); s.dot(9, 13, '#ffffff', 4, 1); s.c([(5, 3.6), (16, 3.6)], 2.6, BK, r=1.2); s.c([(17, 4), (20, 6 + a)], 1.8, BK, r=.8); o['title_ai_3_%d' % a] = s.done()
        s = S7(26, 24, 7); legs(s, BL, (SK, SK), a); s.c([(17, 9), (21, 6), (22, 3 + a)], [5, 3, 2], BL, r=1.4); s.p([(18, 2 + a), (22, 4 + a), (25, 1 + a), (24, 6 + a), (20, 6 + a)], BL, r=1); s.e(10, 9.6, 8.8, 6.4, BL, r=5); s.f(s.m_ell(8.4, 13, 7, 3.6) & s.m_ell(10, 9.6, 8.4, 6), WH, 2, sep=False); s.dot(5, 8, '#ffffff', 2, 2); s.dot(5, 8, K_, 1, 2); s.dot(4, 12, BL[1], 5, 1); o['title_ai_4_%d' % a] = s.done()
        s = S7(26, 24, 7); legs(s, VI, (STONE, STONE), a); s.p([(4, 6), (8, 3.4), (16, 5), (18, 10), (14, 16), (7, 16), (3, 11)], VI, r=3); s.p([(6, 8.4), (15, 8.4), (14, 14), (8, 14)], WH, r=2, sep=False); face(s, 10, 9); s.c([(4.4, 5), (8, 2.6), (14, 2.6), (17, 5)], 3.6, VI, r=1.6); s.dot(1, 5, VI[4], 4, 2); s.c([(18, 12), (21, 9 - a)], 1.8, VI, r=.8); s.b(20, 4 - a, 3, 5, WH, 0, 1); s.dot(20, 4 - a, GOLD[4], 3, 1); s.c([(21.4, 9 - a), (23, 14), (21, 20)], 1.1, BL, r=.5); o['title_ai_5_%d' % a] = s.done()
    return o


def speaker(f):
    """Video 3: the speaker that always listens."""
    s = S7(16, 13, 6); s.b(2, 3, 12, 8, ramp('50586c 78829a a0aabe c4ccda dfe5ee f2f5fa ffffff'), 4, 3); s.dot(4, 8, '#8c96ac', 8, 1); s.dot(5, 6, '#8c96ac', 6, 1)
    for i in range(4): s.dot(5 + i * 2, 3, ('#4c8cff', '#ff5a4c', '#ffc83c', '#48c868')[i] if f else '#6c7488', 1, 1)
    return s.done()


def tube(f):
    """Phosphor-OS: green words on an old screen."""
    G_ = ramp('04180c 08301a 0e4c28 16703c 2cb45c 6cf08c d0ffd4'); s = S7(24, 22, 6); BG = ramp('3c342c 5c5040 7c6e58 9c8e74 bcae92 d8ccb0 f0e8d0'); s.b(2, 2, 20, 16, BG, 2, 2.4); s.b(5, 17, 14, 3, BG, 1, 1.2); s.f(s.m_rrect(4.6, 4.4, 14.8, 11, 2), G_[:3] + [G_[2]] * 4, 3, sep=False)
    for y, L in ((6, 8), (8, 5), (10, 10), (12, 3)): s.dot(6, y, G_[5 if y != 10 else 4], L, 1)
    if f: s.dot(10, 12, G_[6], 2, 1)
    s.dot(17, 5, G_[4], 1, 2); s.dot(19, 16, '#8cff6a', 1, 1); return s.done()


def arcade(f):
    """Video 6: the cabinet. The cat likes it, because it is warm."""
    s = S7(40, 76, 5); CB = ramp('1c1038 2c1c5c 432c84 5c44ac 7c64cc a490e8 d4c8ff'); ox = 4
    s.b(ox + 2, 20, 28, 50, CB, 1, 3); s.b(ox + 3, 66, 26, 5, [INK] * 3 + CB[:4], 0, 1.4)
    s.b(ox + 1, 18, 30, 10, FIRE, 1, 1.6); s.b(ox + 3, 20, 26, 6, ramp('3a0c3c 5a1a5c 7c2a80 a040a4 c860c8 e88ce4 ffc8fa'), 0, 1.4, sep=False); s.map("www.w...www.www\nw...w...w.w.w.w\nwww.w...w.w.www\n..w.w...w.w.w..\nwww.www.www.w..", {'w': '#ffffff'}, ox + 9, 20)
    s.b(ox + 4, 29, 24, 18, ramp('06060e 0c0c18 141424 1c1c30 26263c 343450 484868'), 1, 1.6); s.f(s.m_rrect(ox + 6, 31, 20, 14, 1.4), ramp('0c1c4c 12286a 183488 2044a4 2c58c0 4470d8 6c94f0'), 5, sep=False)
    x = ox + 8 + (0, 3, 6, 3)[f]; s.map(".p.p.p.\nppppppp\npwkpwkp\nppppppp\n.p...p.", {'p': '#ff8ac8', 'w': '#ffffff', 'k': INK}, x, 33 + f % 2); s.dot(ox + 13 + (f % 3), 42, '#ffe27a', 3, 2); s.dot(ox + 8, 42, '#7ff0ff', 2, 1);
    s.p([(ox + 1, 48), (ox + 31, 48), (ox + 33, 54), (ox - 1, 54)], CB, r=1.6, bias=.2); s.c([(ox + 7, 51), (ox + 7, 46.6)], 1.4, IRON, r=.7); s.e(ox + 7, 45.6, 2, 2, TILE, r=1.6)
    for u, c in ((15, '#ffc83c'), (19, '#48c868'), (23, '#4c8cff')): s.dot(ox + u, 50, c, 2, 2)
    s.b(ox + 11, 58, 10, 7, IRON[:5] + [IRON[4]] * 2, 0, 1.4); s.dot(ox + 13, 60, FIRE[4], 1, 3); s.dot(ox + 18, 60, FIRE[4], 1, 3); s.f(s.m_poly([(ox + 26, 20), (ox + 30, 20), (ox + 30, 66), (ox + 26, 66)]) & s.m_rrect(ox + 2, 28, 28, 38), CB[:4] + [CB[3]] * 3, 2, sep=False); props.cat_on(s, -9, -6, f // 2); return s.done()


def book():
    """Video 1: the picture book. A dragon and a moon."""
    s = S7(30, 20, 6); PG = ramp('8c7458 b89c78 dcc49c f0dcb8 faecd0 fff6e4 ffffff'); s.p([(1.6, 6), (15, 8), (28.4, 6), (28.4, 17), (15, 19), (1.6, 17)], TILE, r=1.4); s.p([(3, 4), (9, 3), (15, 5.4), (15, 17), (9, 15), (3, 15.6)], PG, r=2, bias=.1); s.p([(27, 4), (21, 3), (15, 5.4), (15, 17), (21, 15), (27, 15.6)], PG, r=2); s.dot(14, 6, PG[1], 2, 11)
    s.b(4.6, 5, 8.6, 7.4, ramp('1c2c6c 24408c 2c54ac 3868c4 4c80d8 78a4ec b0ccff'), 0, 2, sep=False); s.dot(10, 6, '#ffe27a', 2, 2); s.map(".g.g..\nggg..g\n.ggggg\n.g..g.", {'g': '#6cf08c'}, 5, 8)
    for y, L in ((6, 8), (8, 6), (10, 8), (12, 5)): s.dot(17, y, PG[1], L, 1)
    s.dot(5, 13, PG[1], 7, 1); return s.done()


def handheld(f):
    """Video 6: the small game machine."""
    s = S7(28, 18, 6); GY = ramp('3a3848 5a586c 7e7c92 a09eb4 c0bfd2 dedee8 ffffff'); s.b(2, 2.4, 24, 13, GY, 4, 2.4); s.b(7.4, 4, 13, 9.4, [INK] * 3 + GY[:4], 1, 1); s.b(8.4, 5, 11, 7.4, ramp('0c3a44 125664 187888 209cac 38c0cc 74e4e8 c4fffc'), 0, 3, sep=False); s.dot(10 + f * 3, 8, '#ffe27a', 2, 3); s.dot(9, 11, '#6cf08c', 9, 1); s.dot(4, 7, INK, 1, 3); s.dot(3, 8, INK, 3, 1)
    s.dot(23, 7, '#ff5a4c', 1, 1); s.dot(22, 9, '#ffc83c', 1, 1); s.dot(24, 9, '#48c868', 1, 1); return s.done()


def shield():
    """Video 5: fears and shields. The skull is from his shirt."""
    s = S7(26, 30, 6); BL = ramp('14204c 1c306c 284490 345cb0 4878cc 70a0e8 b0d0ff'); m = [(3, 3), (13, 1.6), (23, 3), (23, 14), (20, 21), (13, 27.4), (6, 21), (3, 14)]; s.p(m, BRASS, r=2.4); s.p([(5.4, 5.4), (13, 4), (20.6, 5.4), (20.6, 14), (18, 19.6), (13, 24.4), (8, 19.6), (5.4, 14)], BL, r=3, sep=False); s.map(".wwwww.\nwwwwwww\nwkkwkkw\nwkkwkkw\nwwwkwww\n.wwwww.\n.wkwkw.", {'w': '#f4f6ff', 'k': BL[0]}, 10, 8); [s.dot(x, y, BRASS[6], 1, 1) for x, y in ((4, 5), (21, 5), (4, 13), (21, 13))]; return s.done()


def staff():
    """His wizard staff. No name on it."""
    s = S7(24, 92, 5); s.c([(8, 88), (11, 50), (12, 20)], [3, 3.4, 3.4], WOOD, r=1.6); s.c([(12, 21), (7, 15), (8, 7), (14, 4), (18, 8), (16, 13)], [3.4, 3.2, 3, 2.8, 2.6, 2], WOOD, r=1.4); s.e(12.4, 10, 2.8, 2.8, ramp('0d3a5a 145c8c 1f8cc0 38bce4 7ce4ff c4f8ff ffffff'), r=2.4); [s.dot(10, y, WOOD[1], 3, 1) for y in (34, 37, 40)]; return s.done()


def no_cloud():
    """Video 2 and 3: the cloud is gone. Only the dashed line is left."""
    s = Sprite(56, 32, 6); m = s._down((s.m_ell(14, 21, 11, 8) | s.m_ell(28, 13, 13, 11) | s.m_ell(42, 21, 11, 8) | s.m_rrect(10, 18, 36, 11, 5)).astype(float)) > .5; e = m & ~ndi.binary_erosion(m, iterations=2); yy, xx = np.indices(m.shape); t = np.arctan2(yy - 19, (xx - 28) * .62); k = (t / TAU * 17) % 1 < .58; b = blank(56, 32); b[e & k] = (*rgb('#c4d0ff'), 255); return b


def eyes(kind):
    """The eyes of the O. They look around."""
    s = Sprite(34, 22, 6)
    for x, y, r in ((11, 13, 5), (23, 11, 4)):
        if kind == 4: s.a[y - 1:y + 1, x - r:x + r] = (*rgb('#c040dc'), 255); s.a[y + 1, x - r:x + r] = (*rgb(INK), 255); continue
        dx, dy = ((0, 0), (-2, 1), (2, 0), (-1, 2))[kind]; s.flat(s.m_ell(x, y, r, r), '#ffffff'); s.flat(s.m_ell(x + dx, y + dy, r * .46, r * .52), INK); s.dot(x + dx - 1, y + dy - 1, '#ffffff', 1, 1)
    return outline(s.a, INK)


# ---------------- logo
def logo_slop(kx=1.0, ky=1.0):
    """kx, ky: the same letters, drawn wide or high. So the picture is never stretched in the game."""
    s = Sprite(228, 84, 4); w = 14; T = lambda P: [(114 + (x + 6 - 114) * kx, 80 + (y + 4 - 80) * ky) for x, y in P]
    s.cap(T([(44, 18), (34, 11), (22, 14), (19, 23), (28, 31), (40, 36), (43, 46), (34, 54), (20, 51), (15, 45)]), w, 'slop', r=7)
    s.cap(T([(63, 10), (62, 30), (64, 52), (78, 55), (98, 51)]), w + 1, 'slop', r=7)
    ox, oy = T([(128, 33)])[0]; s.flat(s.m_ell(ox, oy, 12 * kx, 12 * ky), '#4a1a78')
    s.fill(s.m_ell(ox, oy, 25 * kx, 25 * ky) & ~s.m_ell(ox, oy, 11 * kx, 10.4 * ky), 'slop', r=7.5)
    s.fill(s.m_cap(T([(168, 12), (167, 34), (169, 58)]), w + 1) | s.m_cap(T([(169, 13), (184, 12), (194, 20), (190, 31), (180, 35), (169, 36)]), w), 'slop', r=7)
    for x, y, L, q in ((17, 50, 12, 5), (34, 57, 9, 6), (66, 57, 8, 5), (98, 53, 13, 6), (117, 54, 9, 5), (136, 55, 14, 6), (169, 62, 9, 7), (192, 28, 14, 5)): s.cap(T([(x, y), (x, y + L * .6), (x, y + L)]), [q + 1, q - 1.4, q], 'slop', r=2.6, sep=False)
    x, y = T([(125, 45)])[0]; s.map("mmmmmmm\n.mTmTm.\n..qqq..", {'m': '#4a1040', 'T': '#ffffff', 'q': '#ff5a8c'}, int(x), int(y)); return outline(outline(s.done(), INK), '#ffe0f8')


GL = {'S': '.####|##...|##...|.###.|...##|...##|####.', 'M': '##...##|###.###|#######|##.#.##|##...##|##...##|##...##', 'A': '.###.|##.##|##.##|#####|##.##|##.##|##.##',
      'H': '##.##|##.##|##.##|#####|##.##|##.##|##.##', 'E': '#####|##...|##...|####.|##...|##...|#####', 'R': '####.|##.##|##.##|####.|###..|##.#.|##.##'}


def logo_smashers():
    """Forged letters: steel on top, still glowing at the bottom."""
    word = 'SMASHERS'; u = 4.7; vw = 6.0; widths = [len(GL[c].split('|')[0]) * u + 4.4 for c in word]
    s = Sprite(int(sum(widths)) + 16, 60, 4); x = 8
    SR = ['#1f2740', '#5b6a9a', '#a3b0d4', '#dbe5fa', '#ffffff']; ER = ['#5a1a14', '#c8401c', '#ff7a30', '#ffb44c', '#fff0a0']
    masks = np.zeros((60 * 4, s.w * 4), bool); xs = []
    for i, c in enumerate(word):
        g = GL[c].split('|'); m = np.zeros_like(masks); oy = 8 + (0, -2, 1, -1, 2, 0, -2, 1)[i]
        for r, row in enumerate(g):
            for q, ch in enumerate(row):
                if ch == '#': m |= s.m_rrect(x + q * u - .2, oy + r * vw - .2, u + .4, vw + .4)
        m = ndi.binary_opening(ndi.binary_closing(m, iterations=2), iterations=2)
        yy = np.mgrid[0:240, 0:s.w * 4][0] / 4
        cut = oy + 26 + ((np.arange(s.w * 4) // 4) % 4 < 2)[None, :] * 1.0
        save = s.a.copy(); s.fill(m, SR, r=2.6); steel = s.a.copy(); s.a = save; s.fill(m, ER, r=2.6); em = s.a
        Y = np.indices((60, s.w))[0]; dm = dither(np.indices((60, s.w))[1], Y)
        lo = Y > oy + 22 + dm * 10
        s.a = np.where(lo[..., None], em, steel); x += widths[i]
    return outline(outline(s.done(), INK), '#fff0d4')


def sprites():
    WM = dict(k=(.78, .66, .76), add=(22, 12, 24)); o = {'title_slop_%d' % i: logo_slop(*q) for i, q in enumerate(((1, 1), (1.09, .82), (.95, 1.06), (1.04, .94)))}
    o.update({'title_smashers': logo_smashers(), 'title_sword': sword(), 'title_anvil': night(props.anvil(), None, (.8, .74, .86), (26, 16, 24)), 'title_blade_0': hot_blade(0), 'title_blade_1': hot_blade(1), 'title_book': night(book(), **WM), 'title_shield': night(shield(), **WM), 'title_staff': night(staff(), **WM), 'title_nocloud': no_cloud()})
    for i in range(4): o['title_smithy_%d' % i] = night(props.smithy(i), (106, 108, 58, 66)); o['title_arcade_%d' % i] = arcade(i)
    for i in range(2): o['title_speaker_%d' % i] = speaker(i); o['title_tube_%d' % i] = tube(i); o['title_handheld_%d' % i] = handheld(i)
    for i in range(5): o['title_eyes_%d' % i] = eyes(i)
    o.update(six()); return o


if __name__ == '__main__':
    o = sprites(); A = [o[k] for k in o if 'smithy' not in k and k not in ('title_smashers',)]; sheet(A, '/tmp/ss/tt.png', 3, 8)
