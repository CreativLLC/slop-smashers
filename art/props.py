"""The things that stand in the yard. Each has its feet on the bottom edge of its picture."""
from rich import *
C_, S_ = math.cos, math.sin


def bark(s, m, x0, x1, seed):
    grain(s, m, WOOD, seed, 'v', .5, 8); r = np.random.RandomState(seed)
    for _ in range(5): x = r.randint(x0, x1); y = r.randint(int(s.h * .68), s.h - 8); tone(s, line(s, [(x, y), (x + r.choice([-1, 0, 1]), y + 5)]), WOOD, -2)


def tree(k=0):
    s = S7(88, 104, 5); rp = LEAF if k == 0 else PINK
    # the trunk gets wide at the foot, and the roots go into the ground
    m = s.p([(38, 58), (50, 58), (50, 76), (52, 85), (58, 91), (68, 95), (66, 98), (57, 97), (51, 94), (48, 101), (43, 101), (40, 95), (33, 98), (22, 99), (21, 96), (30, 92), (35, 86), (37, 76)], WOOD, r=5.5); bark(s, m, 38, 50, 4 + k)
    for a in ([(47, 82), (50, 90), (56, 94)], [(40, 84), (36, 91), (28, 96)], [(44, 86), (44, 97)]): tone(s, line(s, a) & m, WOOD, -2); tone(s, np.roll(line(s, a), -1, 1) & m, WOOD, 1)
    s.e(41.5, 78, 2.2, 3, WOOD, r=1.2); s.dot(41, 77, WOOD[0], 2, 3); tone(s, box(s, 0, 0, 88, 72), WOOD, -2); tone(s, box(s, 0, 72, 88, 78) & (np.indices((s.h, s.w)).sum(0) % 2 == 0), WOOD, -1)
    for a in ([(40, 62), (28, 50)], [(48, 62), (60, 50)]): s.c(a, 5, WOOD, sep=False); tone(s, line(s, a), WOOD, -1)
    canopy(s, [(44, 28, 25), (23, 44, 17), (65, 43, 17), (44, 50, 19), (28, 26, 16), (61, 25, 16), (33, 56, 12), (56, 56, 12)], rp, 7 + k, step=(4, 3.4))
    if k == 0:
        for x, y in ((24, 44), (46, 30), (62, 48), (38, 58), (57, 20), (32, 22)): s.e(x, y, 2.9, 2.9, TILE, r=2.6); s.dot(x - 1, y - 2, '#ffd8c8'); s.dot(x, y - 4, WOOD[1], 1, 2); s.dot(x + 1, y - 4, LEAF[5], 2, 1)
    tufts(s, [(19, 34, 101), (36, 41, 102), (50, 71, 100)], 3 + k); return s.done()


def bush(k=0):
    s = S7(50, 36, 7); canopy(s, [(14, 22, 11), (36, 22, 11), (25, 15, 12.5), (25, 24, 11)], LEAF, 5 + k, step=(3.6, 3), fall=.5); c = (('#ff8ab8', '#ffd0e4'), ('#f8f4ff', '#fff2a8'))[k % 2]
    for x, y in ((12, 17), (22, 9), (33, 14), (26, 20), (39, 23), (17, 26), (31, 27)):
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): s.dot(x + dx, y + dy, c[0])
        s.dot(x, y, c[1] if k % 2 == 0 else '#ffd742'); s.dot(x + 1, y + 2, LEAF[1])
    tufts(s, [(5, 45, 34)], k, hi=4); return s.done()


def hedge(w=52):
    s = S7(w + 8, 36, 6); yy, xx = np.indices((s.h, s.w)); m = s._down(s.m_rrect(4, 5, w, 27, 5).astype(float)) > .5; L = np.where(yy < 15, .88 - (yy - 5) * .012, .55 - (yy - 15) * .03) - (xx - 4) / w * .16 + (_n(s, 9) - .5) * .16; L[(yy >= 13) & (yy < 16)] += .12
    leaves(s, m, L, LEAF, w, step=(3.2, 2.7), small=True); tufts(s, [(5, w + 3, 33)], 2, hi=3); return s.done()
def _n(s, seed): from rich import _noise; return _noise(s.w, s.h, 7, seed)


def topiary():
    s = S7(36, 60, 7); cyl(s, 18, 41, 54, lambda v: 10 - 2.6 * v, CLAY, 3); s.e(18, 41, 11.5, 3.6, CLAY, r=2); cyl(s, 18, 39.6, 43.4, 11.5, CLAY, 3, bias=.1); s.e(18, 39.6, 10, 2.6, SOIL, r=2, sep=False); m = box(s, 0, 47, 36, 60); grain(s, m, CLAY, 2, 'h', .12, 4)
    for x in range(10, 27, 4): s.dot(x, 50 - abs(x - 18) // 5, CLAY[4] if x < 20 else CLAY[2], 2, 2)
    s.c([(18, 28), (18, 40)], 3.4, WOOD, r=1.6); canopy(s, [(18, 26, 12.6)], LEAF, 3, step=(3.2, 2.7), small=True); canopy(s, [(18, 9.6, 8.2)], LEAF, 8, step=(3.2, 2.7), small=True); return s.done()


def barrel():
    s = S7(32, 40, 8); hw = lambda v: 11 + 2.8 * np.sin(math.pi * np.clip(v, 0, 1)); y0, y1 = 6, 33.5
    cyl(s, 16, y0, y1, hw, WOOD, 3.2, stavetex(9, 3))
    for v0, v1 in ((.1, .2), (.33, .41), (.64, .72), (.86, .96)):
        a, b = y0 + (y1 - y0) * v0, y0 + (y1 - y0) * v1; cyl(s, 16, b, b + 1.2, lambda v, q=v1: hw(np.full_like(v, q)), [WOOD[0]] * 2 + [WOOD[1]] * 5, 3.2); cyl(s, 16, a, b, lambda v, p=v0, q=v1: hw(p + (q - p) * v) + .5, IRON, 3.2, bias=.12)
    s.e(16, 7, 11.2, 4, WOOD, r=1.4, bias=.2); s.e(16, 6.8, 9, 2.7, WOOD, r=.8, sep=False); m = s._down(s.m_ell(16, 6.8, 9, 2.7).astype(float)) > .5
    for x in (11, 15, 20): tone(s, m & box(s, x, 0, x + 1, 12), WOOD, -2)
    tone(s, m & box(s, 0, 0, 32, 6), WOOD, -1); s.dot(18, 7, IRON[1], 2, 1); return s.done()


def crate():
    s = S7(38, 40, 7); s.b(3, 3, 32, 12, WOOD, 1, 1.2, bias=.32); m = box(s, 3, 3, 35, 14)
    for x in (13, 24): s.dot(x, 4, WOOD[2], 1, 9)
    grain(s, m, WOOD, 3, 'h', .25, 7); s.b(3, 14, 32, 23, WOOD, 0, 1.4, bias=-.12)
    for y in (20, 26, 31): s.dot(5, y, WOOD[1], 28, 1); s.dot(5, y + 1, WOOD[4], 28, 1)
    grain(s, box(s, 4, 15, 34, 36), WOOD, 5, 'h', .3, 7); s.c([(7, 33), (31, 18)], 4.4, WOOD, r=1.8); grain(s, box(s, 6, 16, 32, 35), WOOD, 6, 'h', .1, 4)
    for x, y, w, h in ((3, 14, 32, 4), (3, 33, 32, 4), (3, 14, 4, 23), (31, 14, 4, 23)): s.b(x, y, w, h, WOOD, 0, 1.3, bias=.08)
    tone(s, box(s, 7, 18, 31, 20), WOOD, -1); tone(s, box(s, 7, 18, 9, 33), WOOD, -1)
    for x, y in ((4, 15), (32, 15), (4, 34), (32, 34)): s.dot(x, y, IRON[1], 2, 2); s.dot(x, y, IRON[5])
    return s.done()


def well():
    s = S7(82, 100, 5); cx = 41
    for x in (14, 68): s.b(x - 4, 26, 8, 40, WOOD, 1, 2.6); grain(s, box(s, x - 4, 26, x + 4, 66), WOOD, x, 'v', .5, 9)
    # stone ring: back edge, dark inside, water, front wall
    s.e(cx, 66, 30, 11, STONE, r=4); s.e(cx, 65.5, 23, 7.4, [STONE[0], STONE[0], STONE[1], STONE[1], STONE[2], STONE[2], STONE[3]], r=3, sep=False); s.e(cx, 68, 20, 4.8, WATER, r=3, sep=False, bias=-.18); s.dot(30, 67, WATER[5], 8, 1); s.dot(44, 70, WATER[5], 6, 1); s.dot(36, 69, WATER[6], 3, 1)
    cyl(s, cx, 68, 88, lambda v: 28.5 + v * 1.5, STONE, 10, bricktex(3, 9, 7, 5)); m = cyl(s, cx, 66, 70.4, 30.5, STONE, 10.5, bricktex(1, 8, 5, 9), bias=.12); spots(s, box(s, 0, 60, 82, 100), STONE, 3, .06); moss(s, box(s, 0, 84, 40, 100), 6, .42); moss(s, box(s, 52, 74, 82, 90), 8, .3)
    s.b(8, 34, 66, 5, WOOD, 1, 2); s.b(26, 31, 30, 10, WOOD, 3, 4)                       # the drum
    for x in range(30, 52, 3): s.dot(x, 31, CLOTH[2], 2, 10); s.dot(x, 32, CLOTH[4], 1, 4); s.dot(x + 1, 39, CLOTH[1], 1, 2)
    s.c([(74, 36), (78, 36), (78, 46)], 2.6, IRON, r=1.2); s.c([(78, 46), (81, 46)], 3, WOOD, r=1.4); s.dot(cx, 41, CLOTH[4], 1, 9); s.dot(cx + 1, 41, CLOTH[1], 1, 9)
    cyl(s, cx, 51, 61, lambda v: 7.4 - v * 1.4, WOOD, 1.8, stavetex(7, 5)); cyl(s, cx, 54, 56, 7.4, IRON, 1.8); s.e(cx, 51, 7.6, 2, WOOD, r=1, bias=.1); s.e(cx, 51, 5.8, 1.2, [WATER[1], WATER[2], WATER[3], WATER[4], WATER[5]], r=1, sep=False); s.c([(34, 51), (36, 46), (41, 45), (46, 46), (48, 51)], 1.4, IRON, r=.7, sep=False)
    tone(s, box(s, 0, 26, 82, 33), WOOD, -2)
    tileroof(s, 20, 62, 5, 3, 79, 28, seed=4); s.b(18, 2, 46, 5, WOOD, 2, 2); s.b(1, 27, 80, 4, WOOD, 1, 1.6); grain(s, box(s, 0, 27, 82, 31), WOOD, 3, 'h', .3, 9); tufts(s, [(10, 24, 97), (58, 72, 97), (28, 36, 98)], 4); return s.done()


def statue():
    """A knight who keeps the sword. Nobody remembers the name. A bird lives on the shoulder."""
    s = S7(76, 128, 5); M = MARBLE; cx = 38
    # stone block
    s.b(4, 112, 68, 13, STONE, 1, 2.4); s.b(4, 112, 68, 5, STONE, 1, 1.4, bias=.2); s.b(10, 91, 56, 23, STONE, 1, 2.4); grain(s, box(s, 10, 91, 66, 114), STONE, 4, 'h', .16, 8); s.b(7, 84, 62, 9, STONE, 1, 2.4); s.b(7, 84, 62, 5, STONE, 1, 1.2, bias=.24)
    tone(s, box(s, 10, 93, 66, 96), STONE, -1); tone(s, box(s, 52, 93, 66, 114), STONE, -1); s.b(20, 97, 36, 12, GOLD, 1, 1.6); s.b(22, 99, 32, 8, GOLD, 0, 1, bias=-.3, sep=False)
    s.map("w.w.www.w.w.w", {'w': GOLD[5]}, 25, 101); s.map("ww.w.wwww.ww.w.www", {'w': GOLD[5]}, 27, 104)
    for a in ([(12, 98), (15, 103), (13, 108)], [(62, 113), (60, 118), (63, 123)]): tone(s, line(s, a), STONE, -2)
    spots(s, box(s, 0, 84, 76, 128), STONE, 2, .05)
    # cape
    m = s.p([(24, 34), (52, 34), (60, 60), (64, 84), (57, 87), (50, 83), (44, 87), (32, 87), (26, 83), (18, 87), (12, 84), (16, 60)], M, r=5, bias=-.26)
    for a in ([(20, 50), (17, 84)], [(26, 60), (24, 82)], [(56, 50), (59, 83)], [(51, 60), (53, 82)]): tone(s, line(s, a) & m, M, -1); tone(s, np.roll(line(s, a), -1, 1) & m, M, 1)
    # legs, armour plates, boots
    for x, d in ((30, -1), (46, 1)): s.c([(x + 1 * -d, 60), (x + d, 82)], [10, 8], M, r=4); s.e(x + d * .4, 69, 5, 4.4, M, r=3.4); s.b(x + d - 4.6, 75, 9.4, 2.6, M, 1, 1); s.e(x + d * 2, 83.6, 6.6, 3.6, M, r=3)
    tone(s, box(s, 22, 58, 54, 66), M, -1)
    m = s.p([(25, 50), (51, 50), (56, 66), (50, 69), (44, 66), (38, 70), (32, 66), (26, 69), (20, 66)], M, r=4)
    for a in ([(31, 54), (28, 67)], [(38, 54), (38, 69)], [(45, 54), (48, 67)]): tone(s, line(s, a) & m, M, -2); tone(s, np.roll(line(s, a), 1, 1) & m, M, 1)
    s.b(24.5, 48, 27, 5, M, 1, 2, bias=-.1); s.p([(23, 31), (53, 31), (51, 49), (25, 49)], M, r=8); tone(s, line(s, [(38, 34), (38, 47)]), M, -1); tone(s, box(s, 26, 31, 50, 36), M, -1)
    for d in (-1, 1): s.c([(cx + d * 18, 38), (cx + d * 17, 48), (cx + d * 5, 52)], [9, 8, 6.6], M, r=3.6); s.e(cx + d * 17, 34, 9, 7.6, M, r=6); tone(s, box(s, *sorted((cx + d * 24, cx + d * 10))[:1], 38, max(cx + d * 24, cx + d * 10), 39), M, -1); s.e(cx + d * 16.4, 48.6, 4.4, 3.6, M, r=2.6)
    # the sword, point down
    s.p([(35, 57), (41, 57), (41, 80), (38, 86), (35, 80)], M, r=1.6, bias=.16); s.dot(38, 58, M[2], 1, 22); s.b(27, 54, 22, 4.4, M, 1.4, 2, bias=.08); s.c([(38, 44), (38, 54)], 4, M, r=2); s.e(38, 42.4, 3.4, 3.2, M, r=3)
    s.e(35, 48.4, 5, 4, M, r=3); s.e(41.4, 51, 5, 3.8, M, r=3)
    for x, y in ((32, 47), (32, 49), (38, 50), (38, 52)): s.dot(x, y, M[2], 4, 1)
    # helmet and feathers
    s.b(29, 28, 18, 6, M, 2, 2.4); m = s.c([(38, 9), (46, 5), (55, 8), (60, 16), (59, 26)], [5, 8, 9, 8, 3], M, r=3.6)
    for a in ([(44, 5), (49, 12)], [(51, 6), (54, 15)], [(56, 11), (57, 21)]): tone(s, line(s, a) & m, M, -2)
    s.e(38, 20, 10.6, 11.6, M, r=8); s.p([(28, 20), (48, 20), (46, 30), (38, 33), (30, 30)], M, r=3, bias=-.05); s.dot(29, 20, M[0], 18, 2); s.dot(29, 22, M[5], 18, 1); s.dot(37, 22, M[1], 2, 9)
    for x, y in ((32, 25), (32, 28), (42, 25), (42, 28)): s.dot(x, y, M[1], 2, 1)
    s.c([(38, 8), (38, 18)], 3, M, r=1.4)
    # old stone: rain marks, moss, leaves at the foot, and the bird
    grain(s, box(s, 10, 6, 66, 88), M, 9, 'v', .05, 5); moss(s, box(s, 4, 84, 34, 89), 5, .5); moss(s, box(s, 4, 112, 72, 117), 9, .36); moss(s, box(s, 12, 82, 30, 88), 3, .3); canopy(s, [(64, 114, 8), (69, 120, 6), (60, 121, 6), (66, 104, 5)], LEAF, 3, step=(3.2, 2.7), small=True); tufts(s, [(4, 30, 126), (40, 74, 126)], 2)
    s.map("..bbb...\n.bbkbo..\n.bbbb...\nbbbbbb..\n.bwwbb..\n..wwb...\n...k.k..", {'b': '#4a90e0', 'k': '#1c1c34', 'o': '#ffb52c', 'w': '#ffe0c0'}, 16, 20); s.map(".aaa\naa..", {'a': '#7ab8f8'}, 17, 20); return s.done()


def lamp(f=0):
    s = S7(30, 70, 7); cyl(s, 15, 60, 66, lambda v: 6 + v * 2, NAVY, 2); cyl(s, 15, 56, 60, lambda v: 3.6 + v * 2, NAVY, 1.4); cyl(s, 15, 24, 57, 2.4, NAVY, .8); cyl(s, 15, 40, 43, 3.6, GOLD, 1); cyl(s, 15, 26, 29, 4, NAVY, 1.2)
    s.c([(8, 28), (11, 32), (15, 33)], 1.6, NAVY, r=.8, sep=False); s.c([(22, 28), (19, 32), (15, 33)], 1.6, NAVY, r=.8, sep=False)
    s.p([(9, 9), (21, 9), (19, 26), (11, 26)], FIRE[2:] + [FIRE[6]] * 2, r=6); s.e(15, 18, 2.6, 4.4, FIRE[3:] + [FIRE[6]] * 3, r=3, sep=False); s.dot(14.6, 9, NAVY[2], 1, 17); s.dot(9.4, 9, NAVY[3], 1, 8); s.dot(20, 9, NAVY[1], 1, 8)
    s.b(8, 24.6, 14, 3, NAVY, 1, 1.2); s.p([(15, 1), (24, 9), (6, 9)], NAVY, r=3); s.e(15, 2.6, 1.8, 1.8, GOLD); s.b(6, 8, 18, 2.6, NAVY, 1, 1.2); return s.done()


def torch(f=0):
    s = S7(30, 60, 7)
    for x in (7, 23): s.c([(15, 44), (x, 56)], 2.8, IRON, r=1.4)
    s.c([(15, 28), (15, 56)], 3.6, IRON, r=1.7); s.e(15, 45, 3.4, 2, IRON, r=1.6); cyl(s, 15, 20, 30, lambda v: 9.4 - v * 5, IRON, 2.6); s.e(15, 20.6, 9.6, 3, IRON, r=1.4); s.e(15, 20.6, 7.6, 1.8, [FIRE[0]] * 2 + FIRE[1:6], r=2, sep=False); cyl(s, 15, 21.4, 23.4, 9.4, GOLD, 2.6)
    k = f * TAU / 4; s.f(s.m_poly([(8, 21), (6.6, 15), (9.6 + S_(k) * 1.6, 11), (11.4 + S_(k + .6) * 2, 6), (15 + S_(k + 1) * 3, 0.8 + C_(k) * 1.4), (18.6 + S_(k + 2) * 2, 7), (21 + S_(k + 2.6) * 1.4, 12), (23.4, 15), (22, 21)]), FIRE, r=8); s.e(15 + S_(k), 17, 3, 4, FIRE[4:] + [FIRE[6]] * 4, r=3, sep=False); return s.done()


def bench():
    s = S7(56, 32, 7)
    for x in (7, 39): s.b(x, 14, 10, 15, STONE, 1, 2); s.b(x - 1, 26, 12, 4, STONE, 1, 1.4); tone(s, box(s, x, 14, x + 10, 18), STONE, -2)
    s.b(2, 5, 52, 7, STONE, 1, 1.4, bias=.26); s.b(2, 11, 52, 5, STONE, 1, 1.4, bias=-.1); spots(s, box(s, 0, 0, 56, 32), STONE, 5, .07); s.dot(28, 5, STONE[2], 1, 11); moss(s, box(s, 2, 9, 20, 16), 4, .4); tufts(s, [(6, 19, 31), (38, 51, 31)], 6, hi=4); return s.done()


def cart():
    s = S7(76, 56, 6); PR = ramp('5a1e14 8c3410 c4541c f07c28 ff9c48 ffc478 ffe8b8')
    def pumpkin(x, y, r):
        s.e(x, y, r, r * .84, PR, r=r)
        for k in (-.55, 0, .55): tone(s, line(s, [(x + k * r * .6, y - r * .7), (x + k * r, y), (x + k * r * .6, y + r * .7)]), PR, -1)
        s.c([(x, y - r * .74), (x + 1.4, y - r * .74 - 3.4)], 2.4, LEAF, r=1.1)
    for q in ((20, 17, 9), (38, 13, 10), (55, 17, 9), (29, 23, 8), (47, 23, 8)): pumpkin(*q)
    s.c([(60, 28), (74, 38)], 3.6, WOOD, r=1.7); s.b(6, 23, 58, 17, WOOD, 1, 1.8)
    for y in (28, 34): s.dot(7, y, WOOD[1], 56, 1); s.dot(7, y + 1, WOOD[4], 56, 1)
    grain(s, box(s, 6, 23, 64, 40), WOOD, 4, 'h', .35, 9)
    for x in (8, 33, 58): s.b(x, 21, 4.6, 20, WOOD, 1, 1.6, bias=.08); s.dot(x + 2, 25, IRON[5]); s.dot(x + 2, 36, IRON[5])
    tone(s, box(s, 6, 37, 64, 41), WOOD, -1)
    for x in (20, 50):
        s.e(x, 43, 10.6, 10.6, WOOD, r=2); s.e(x, 43, 7.4, 7.4, [WOOD[0]] * 7, r=1, sep=False)
        for k in range(4): a = k * math.pi / 4 + .2; s.c([(x - C_(a) * 7.6, 43 - S_(a) * 7.6), (x + C_(a) * 7.6, 43 + S_(a) * 7.6)], 2, WOOD, r=1, sep=False)
        s.e(x, 43, 3, 3, IRON, r=2.6); ring = (np.abs(np.hypot(np.indices((s.h, s.w))[1] - x + .5, np.indices((s.h, s.w))[0] - 43 + .5) - 10) < .8); s.a[ring & (s.a[..., 3] > 0), :3] = IRON[2]
    return s.done()


def hay(cat=0):
    s = S7(58, 50, 6); HR = ramp('5c3414 8c5a1c c08c28 e4b63c f8d45c ffea94 fffad0'); s.b(4, 18, 50, 12, HR, 3, 2.6, bias=.22); s.b(4, 27, 50, 20, HR, 2, 3, bias=-.08); r = np.random.RandomState(2)
    for _ in range(230):
        x, y = r.randint(5, 50), r.randint(19, 46); a = r.choice([-1, 0, 0, 1]); n = r.randint(2, 6); tone(s, line(s, [(x, y), (min(53, x + n), y + a)]), HR, r.choice([-1, -1, 1, 1, -2]))
    for x in (15, 40): s.dot(x, 18, TILE[2], 3, 29); s.dot(x, 18, TILE[4], 1, 29); s.dot(x + 3, 20, HR[1], 1, 27)
    for x, y in ((6, 47), (20, 48), (33, 47), (48, 48), (52, 46)): s.c([(x, y), (x + r.randint(-4, 5), y + r.randint(-3, 1))], 1.2, HR, r=.6)
    if cat < 0: s.c([(12, 17), (20, 15), (30, 17)], 3, HR, r=1.2); s.c([(34, 18), (41, 15), (46, 18)], 2.6, HR, r=1.2); return s.done()
    return cat_on(s, 0, 0, cat).done()


def cat_on(s, ox, oy, cat=0):
    """The cat. It sleeps on warm things. It does not care."""
    CR = ramp('3a1c1c 7c3418 b85820 f08a34 ffb45c ffd48c fff0c8'); P = lambda *q: [(x + ox, y + oy) for x, y in q]
    b = -cat * .6; s.c(P((40, 17), (45, 20), (40, 22), (26, 21)), [4, 4, 4, 3], CR, r=1.8); m = s.e(30 + ox, 14 + b + oy, 12, 6.6 - b, CR, r=5); s.e(19 + ox, 13 + oy, 6.4, 5.6, CR, r=4.4); s.p(P((13.4, 11), (13.8, 4.6), (18, 8.4)), CR, r=1.2); s.p(P((20, 8.4), (23.8, 4.6), (24.6, 11)), CR, r=1.2)
    for x in (27, 31, 35): tone(s, box(s, x + ox, 6 + oy, x + 2 + ox, 13 + oy) & m, CR, -2)
    for x, y, c, w, h in ((15, 7, '#ff9ab0', 1, 2), (22, 7, '#ff9ab0', 1, 2), (15, 13, CR[0], 3, 1), (20, 13, CR[0], 3, 1), (18, 14, '#ff8a9c', 2, 1), (17, 16, CR[1], 1, 1), (20, 16, CR[1], 1, 1)): s.dot(x + ox, y + oy, c, w, h)
    return s


def dummy():
    s = S7(46, 60, 7); s.c([(23, 30), (23, 56)], 5, WOOD, r=2.4); s.c([(5, 28), (41, 28)], 4.6, WOOD, r=2.2); grain(s, box(s, 0, 24, 46, 60), WOOD, 3, 'v', .4, 6)
    for x in (4, 42): s.c([(x, 26), (x, 31)], 6, CLOTH, r=2); s.dot(x - 2, 28, TILE[3], 5, 1)
    s.b(12, 20, 22, 25, CLOTH, 6, 6); s.e(23, 12.4, 9.2, 9, CLOTH, r=7); r = np.random.RandomState(4); m = box(s, 12, 3, 36, 46) & ((np.indices((s.h, s.w)).sum(0) % 4 == 0) | ((np.indices((s.h, s.w))[1] - np.indices((s.h, s.w))[0]) % 4 == 0)) & (r.rand(s.h, s.w) < .5); tone(s, m, CLOTH, -1)
    s.b(15, 19.6, 16, 3, TILE, 1, 1.4); s.e(23, 32, 7.6, 7.6, TILE, r=2); s.e(23, 32, 5.2, 5.2, [CLOTH[3]] * 2 + CLOTH[4:] + [CLOTH[6]] * 2, r=1.4, sep=False); s.e(23, 32, 2.8, 2.8, TILE, r=1.6, sep=False); s.c([(23, 32), (31, 25)], 1.6, WOOD, r=.8); s.c([(31, 25), (34, 23)], 3, [IRON[4], IRON[5], IRON[6]] * 2, r=1, sep=False)
    s.map("k.k...k.k\n.k.....k.\nk.k...k.k\n.........\n.kkkkkkk.\n..k.k.k..", {'k': '#5a2c2c'}, 19, 9)
    for x, y in ((14, 43), (18, 45), (23, 46), (28, 45), (32, 43)): s.c([(x, y), (x + r.choice([-1, 0, 1]), y + 5)], 1.8, GOLD, r=.9)
    for x, y in ((16, 4), (23, 2), (29, 4)): s.c([(x, y + 1), (x + r.choice([-1, 0, 1]), y - 1)], 1.6, GOLD, r=.8)
    return s.done()


def anvil(glow=0):
    """Low: the top is as high as the belt of the hero, like a real one."""
    s = S7(58, 30, 6); H_ = ramp('6a2010 b0401c e8641c ff9434 ffc060 ffe8a0 ffffff'); rp = H_ if glow else IRON
    cyl(s, 29, 20, 24, lambda v: 18 + v, WOOD, 4.4, stavetex(13, 7)); s.e(29, 20, 18, 4.6, WOOD, r=1.6, bias=.2)
    for rr in (13, 8, 4): e = s._down((s.m_ell(29, 20, rr, rr * .27) & ~s.m_ell(29, 20, rr - 1, (rr - 1) * .27 - .2)).astype(float)) > .4; tone(s, e, WOOD, -1)
    s.p([(15, 22), (43, 22), (41, 18.6), (35, 16.6), (23, 16.6), (17, 18.6)], rp, r=2.2); tone(s, box(s, 14, 15, 44, 18), rp, -2)
    s.p([(1.6, 9), (13, 7.6), (52, 7.6), (55, 9.4), (55, 13.8), (47, 17), (17, 17), (9, 13.6)], rp, r=2.8); s.p([(13, 6), (53, 6), (55, 9), (13, 9)], rp, r=1.2, bias=.3, sep=False); s.dot(47, 7, rp[0], 2, 1); tone(s, box(s, 13, 10, 14, 17), rp, -1); grain(s, box(s, 0, 10, 57, 17), rp, 4, 'h', .1, 4); return s.done()


def fountain(f=0):
    s = S7(100, 92, 5); cx = 50; yy, xx = np.indices((s.h, s.w)); s.e(cx, 58, 46, 18, STONE, r=5, bias=.06); s.e(cx, 57.5, 40, 13.6, [STONE[0]] * 7, r=2, sep=False); s.e(cx, 60, 39, 12, WATER, r=9, sep=False, bias=-.1)
    for k in range(3): q = ((f + k * 1.33) % 4) / 4; s.flat(s.m_ell(cx, 60, 10 + q * 26, 3.4 + q * 7.4) & ~s.m_ell(cx, 60, 8.8 + q * 26, 2.6 + q * 7.4) & s.m_ell(cx, 60, 38, 11.6), WATER[5], .45)
    cyl(s, cx, 62, 76, lambda v: 44.5 + v * 1.5, STONE, 12, bricktex(2, 13, 7, 3)); cyl(s, cx, 59, 63.4, 46.5, STONE, 13.6, bricktex(1, 11, 5, 8), bias=.12); spots(s, box(s, 0, 60, 100, 92), STONE, 3, .05); moss(s, box(s, 6, 78, 40, 92), 6, .26); moss(s, box(s, 66, 76, 96, 90), 7, .22)
    cyl(s, cx, 30, 58, lambda v: 5 + 2.6 * np.abs(v - .45), STONE, 2.4, stavetex(6, 2)); cyl(s, cx, 56, 60, 9.6, STONE, 3); cyl(s, cx, 30, 37, lambda v: 20 - v * 14, STONE, 6, bias=-.05); s.e(cx, 30, 20.6, 6.6, STONE, r=2.4, bias=.1); s.e(cx, 29.6, 17, 4.4, WATER, r=3, sep=False)
    cyl(s, cx, 14, 28, lambda v: 3.6 + v, STONE, 1.6); s.e(cx, 13.6, 6, 2.4, STONE, r=2); s.e(cx, 8.4, 5, 5, GOLD, r=5)
    for k in range(9):
        for sd in (-1, 1): t = (f / 4 + k / 9) % 1; s.dot(cx + sd * (4 + t * 15), 6 + (t * 2 - .5) ** 2 * 9.6, WATER[6 - k % 2], 2, 2); s.dot(cx + sd * (20.4 + t * 5), 33 + t * 25, WATER[5 + k % 2], 1, 4); s.dot(cx + sd * (12 + t * 2), 36 + t * 24, WATER[5], 1, 3)
    for sd in (-1, 1): s.dot(cx + sd * 26 - 2, 59, WATER[6], 4, 1); s.dot(cx + sd * 14 - 2, 62, WATER[6], 4, 1)
    tufts(s, [(14, 34, 89), (64, 84, 89), (42, 54, 91)], 4, hi=4); return s.done()


def stall():
    s = S7(104, 88, 5)
    for x in (9, 90): s.b(x, 26, 6, 58, WOOD, 1, 2.2); grain(s, box(s, x, 26, x + 6, 84), WOOD, x, 'v', .5, 9)
    s.b(15, 30, 75, 26, [WOOD[0], WOOD[0], WOOD[1], WOOD[1], WOOD[2], WOOD[2], WOOD[3]], 0, 3)          # dark back
    for x in (28, 46, 66): s.b(x, 34, 9, 10, (TILE, GOLD, LEAF)[(x // 10) % 3], 1, 2)
    s.dot(16, 44, WOOD[3], 73, 2); s.b(5, 56, 94, 28, WOOD, 1, 2)
    for x in range(14, 96, 9): s.dot(x, 61, WOOD[1], 1, 22); s.dot(x + 1, 61, WOOD[4], 1, 22)
    grain(s, box(s, 5, 60, 99, 84), WOOD, 5, 'v', .4, 9); s.b(3, 53, 98, 7, WOOD, 1, 1.8, bias=.12); grain(s, box(s, 3, 53, 101, 60), WOOD, 6, 'h', .3, 10); tone(s, box(s, 5, 60, 99, 63), WOOD, -2)
    for i, x in enumerate(range(10, 94, 17)):                                                      # baskets of fruit
        c = (TILE, LEAF, GOLD, ramp('5a1e14 8c3410 c4541c f07c28 ff9c48 ffc478 ffe8b8'), PINK)[i % 5]
        for dx, dy in ((3, 0), (9, 0), (6, -3), (12, -2), (1, 1), (13, 1)): s.e(x + dx, 49 + dy, 3.4, 3.3, c, r=3); 
        s.b(x - 1, 50, 16, 6, CLOTH, 1, 2, bias=-.15); tone(s, box(s, x - 1, 50, x + 15, 56) & (np.indices((s.h, s.w)).sum(0) % 3 == 0), CLOTH, -1)
    W2 = ramp('6c5a78 948aa8 bcb6cc dcd8e8 f2f0f8 ffffff ffffff')                                   # awning: it hangs down in front
    for i in range(9):
        t0, t1, b0, b1 = 8 + i * 9.8, 8 + (i + 1) * 9.8, 2 + i * 11.1, 2 + (i + 1) * 11.1; c = TILE if i % 2 else W2; s.p([(t0, 5), (t1, 5), (b1, 25), (b0, 25)], c, r=7, sep=False, bias=.1 - i * .02); s.f(s.m_ell((b0 + b1) / 2, 25, 5.6, 6) & s.m_rrect(0, 24, 104, 12), c, 3, sep=False, bias=-.16); s.dot(b0, 24, c[2], b1 - b0, 1)
        tone(s, box(s, int(t0), 5, int(t0) + 1, 25), c, -1)
    s.b(6, 2, 92, 5, WOOD, 2, 2); tone(s, box(s, 5, 30, 99, 38), WOOD, -1); return s.done()


def rack():
    s = S7(70, 56, 6)
    for x in (8, 62): s.b(x - 3, 14, 6, 39, WOOD, 1, 2.2); grain(s, box(s, x - 3, 14, x + 3, 53), WOOD, x, 'v', .5, 8); s.e(x, 13, 4, 3.4, WOOD, r=3); s.b(x - 5, 50, 10, 4, WOOD, 1, 1.6)
    s.b(4, 42, 62, 5, WOOD, 1, 1.8)
    for x, k in ((17, 0), (29, 1), (42, 2), (53, 3)):
        if k == 3: s.p([(x - 2.6, 13), (x + 2.6, 13), (x + 2.6, 40), (x, 45), (x - 2.6, 40)], IRON, r=1.4, bias=.1); s.dot(x, 14, IRON[2], 1, 25); s.b(x - 6, 10, 12, 3.4, GOLD, 1, 1.5); s.c([(x, 4), (x, 10)], 3, WOOD, r=1.4); s.e(x, 3.6, 2.4, 2.2, GOLD); continue
        s.c([(x, 8), (x, 46)], 2.6, WOOD, r=1.3)
        if k == 0: s.p([(x, 0.8), (x + 4, 9), (x, 14), (x - 4, 9)], IRON, r=2); s.dot(x, 3, IRON[1], 1, 9)
        elif k == 1: s.p([(x - 1, 5), (x + 7, 2), (x + 8.4, 9), (x + 6, 16), (x - 1, 12)], IRON, r=2.4); s.dot(x + 6, 5, IRON[6], 1, 8)
        else: s.b(x - 6, 3, 12, 9, IRON, 1, 2.4); s.dot(x - 6, 7, IRON[2], 12, 1)
    s.b(4, 22, 62, 5, WOOD, 1, 1.8); grain(s, box(s, 4, 22, 66, 27), WOOD, 5, 'h', .4, 9); grain(s, box(s, 4, 42, 66, 47), WOOD, 6, 'h', .4, 9); tone(s, box(s, 8, 27, 62, 29), WOOD, -1); return s.done()


def smithy(f=0):
    """The forge: warm, open front, big chimney."""
    s = S7(160, 138, 4); yy, xx = np.indices((s.h, s.w)); bt = bricktex
    # chimney
    s.b(106, 5, 28, 56, STONE, 0, 4); r = np.random.RandomState(5)
    for j, y in enumerate(range(12, 60, 6)):
        for i, x in enumerate(range(106 - (j % 2) * 5, 134, 10)): tone(s, box(s, max(106, x), y, min(134, x + 10), y + 6), STONE, r.choice([-1, 0, 0, 1])); tone(s, box(s, max(107, x), y, max(107, x) + 1, y + 6), STONE, -2)
        tone(s, box(s, 106, y + 5, 134, y + 6), STONE, -2)
    s.b(102, 2, 36, 9, STONE, 1, 2.6); s.e(120, 5, 13, 2.4, [STONE[0]] * 7, r=1, sep=False); tone(s, box(s, 126, 11, 134, 62), STONE, -1)
    # inside: dark wood, glow, oven
    IN = ramp('1c0e1c 2a1622 3c2028 502c30 663a38 7c4a42 96604e'); s.b(15, 58, 130, 74, IN, 0, 4)
    for x in range(20, 144, 9): s.dot(x, 60, IN[1], 1, 70)
    grain(s, box(s, 15, 58, 145, 132), IN, 3, 'v', .3, 10); dd = np.hypot((xx - 106) / 50, (yy - 108) / 42); ins = (xx > 17) & (xx < 143) & (yy > 64) & (yy < 131)
    for lim, c in ((1, '#6a2e2c'), (.8, '#96422e'), (.6, '#c8602c'), (.42, '#f08c34')): m = ins & (dd < lim - .05 + dither(xx, yy) * .1); s.a[m, :3] = rgb(c)
    s.b(82, 76, 50, 56, STONE, 12, 6); r = np.random.RandomState(8)
    for j, y in enumerate(range(82, 132, 7)):
        for x in range(82 - (j % 2) * 6, 132, 12): tone(s, box(s, max(83, x), y, min(131, x + 12), y + 7), STONE, r.choice([-1, 0, 0, 1])); tone(s, box(s, max(83, x), y, max(83, x) + 1, y + 7), STONE, -1)
        tone(s, box(s, 83, y + 6, 131, y + 7), STONE, -1)
    s.f(s.m_poly([(90, 128), (90, 104), (96, 95), (118, 95), (124, 104), (124, 128)]), STONE, 2.4, bias=.12); s.f(s.m_poly([(93, 128), (93, 105), (98, 98), (116, 98), (121, 105), (121, 128)]), ramp('240810 3a0c14 5a1418 861e18 b0341c d8582c f08c44'), 9, sep=False)
    k = f * TAU / 4
    for x, h, ph in ((99, 19, 0), (108, 27, 2), (116, 17, 4)): t = S_(k + ph) * 2.6; s.f(s.m_poly([(x - 7, 127), (x - 5.6, 119), (x - 2 + t * .5, 122 - h * .6), (x + t, 126 - h - S_(k * 2 + ph) * 2), (x + 3 + t * .4, 122 - h * .55), (x + 5.6, 119), (x + 7, 127)]), FIRE, 5.5, sep=False)
    s.c([(94, 126), (120, 126)], 5, WOOD, r=2.4); s.c([(97, 129), (118, 129)], 4, WOOD, r=2); s.dot(100, 125, FIRE[2], 5, 1); s.dot(110, 126, FIRE[3], 4, 1)
    for i, x in enumerate((27, 39, 51)):                                                                       # tools on the wall
        s.c([(x, 74), (x, 94)], 2.6, WOOD, r=1.2); (s.b(x - 5, 72, 10, 6, IRON, 1, 2) if i % 2 == 0 else s.c([(x - 3, 70), (x, 76), (x + 3, 70)], 2.2, IRON, r=1))
    s.dot(20, 71, WOOD[4], 38, 1); s.dot(20, 72, WOOD[1], 38, 1); s.b(22, 108, 42, 6, WOOD, 1, 1.8, bias=.12)
    for x in (25, 56): s.b(x, 114, 5, 17, WOOD, 0, 1.8)
    grain(s, box(s, 22, 108, 64, 114), WOOD, 3, 'h', .3, 8); TL = ramp('0d3a40 14605e 1f8a86 38bcb0 6ce8d8 b8fff4 ffffff'); s.b(28, 99, 10, 10, TL, 2, 3); s.c([(38, 101), (41, 103.6), (38, 106)], 1.8, TL, r=.9)                      # the mug
    s.dot(31, 95 - f % 2, '#ffffff', 1, 3); s.dot(35, 93 + f % 2, '#ffffff', 1, 3); s.b(46, 102, 14, 6, WOOD, 1, 2); s.c([(48, 101), (58, 101)], 2.4, IRON, r=1.2)
    for x in (12, 71, 140): s.b(x, 56, 8, 78, WOOD, 1, 2.8); grain(s, box(s, x, 56, x + 8, 134), WOOD, x, 'v', .5, 11); s.b(x - 1, 129, 10, 6, STONE, 1, 1.8)
    for a in ([(20, 74), (30, 64)], [(71, 74), (61, 64)], [(79, 74), (89, 64)], [(140, 74), (130, 64)]): s.c(a, 4, WOOD, r=1.8)
    for rp in (WOOD, STONE, IRON): tone(s, box(s, 10, 62, 150, 72), rp, -2); tone(s, box(s, 10, 72, 150, 76), rp, -1)
    sh = box(s, 15, 62, 145, 70) & (s.a[..., 3] > 0); s.a[sh, :3] = (s.a[sh, :3] * np.array([.62, .56, .72])).astype(np.uint8)       # shadow of the roof
    tileroof(s, 26, 134, 28, 3, 157, 63, rh=7, tw=9, seed=9); s.b(22, 24, 116, 6, WOOD, 2, 2.4); s.b(1, 62, 158, 6, WOOD, 1, 2.2); grain(s, box(s, 1, 62, 160, 68), WOOD, 5, 'h', .35, 12); grain(s, box(s, 22, 24, 138, 30), WOOD, 6, 'h', .3, 12)
    tone(s, box(s, 134, 30, 144, 44), TILE, -1); return s.done()


def sprites():
    o = {'prop_tree_0': tree(0), 'prop_tree_1': tree(1), 'prop_bush': bush(0), 'prop_bush_1': bush(1), 'prop_barrel': barrel(), 'prop_crate': crate(), 'prop_hay_0': hay(0), 'prop_hay_1': hay(1), 'prop_bale': hay(-1), 'prop_dummy': dummy(), 'prop_statue': statue(), 'prop_hedge': hedge(), 'prop_topiary': topiary(), 'prop_stall': stall(), 'prop_rack': rack(), 'prop_bench': bench(), 'prop_well': well(), 'prop_cart': cart(), 'prop_lamp': lamp(), 'prop_anvil': anvil(0), 'prop_anvil_hot': anvil(1)}
    for f in range(4): o['prop_smithy_%d' % f] = smithy(f); o['prop_fountain_%d' % f] = fountain(f); o['prop_torch_%d' % f] = torch(f)
    return o


if __name__ == '__main__':
    import sys; S = sprites(); n = sys.argv[2:] or ['tree_0', 'tree_1', 'bush', 'bush_1', 'well', 'statue', 'barrel', 'crate', 'hay_0', 'dummy', 'hedge', 'topiary', 'lamp', 'torch_0', 'bench', 'cart', 'anvil', 'anvil_hot', 'rack', 'stall', 'fountain_0', 'smithy_0']; sheet([S['prop_' + k] for k in n], sys.argv[1], 3, 7)
