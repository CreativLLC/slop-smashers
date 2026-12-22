"""Impacts, dust, goo, rings, icons."""
from lib import *
from slop import S_, C_, TAU
G = R['slop']


def star_poly(cx, cy, n, r1, r2, a0=0, sx=1, sy=1, jag=None):
    p = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        if jag is not None and i % 2 == 0: r *= jag[i // 2 % len(jag)]
        a = a0 + i * math.pi / n
        p.append((cx + C_(a) * r * sx, cy + S_(a) * r * sy))
    return p


def burst(f, big=False):
    """Comic hit star: white core, yellow, orange, then it breaks into sparks."""
    k = 1.7 if big else 1.0; n = int(56 * k); s = Sprite(n, n, 4); c = n / 2
    jag = [1, .72, .95, .66, 1, .8, .9, .7]
    if f < 3:
        r = (13, 24, 26)[f] * k; inner = (.55, .5, .42)[f]
        s.flat(s.m_poly(star_poly(c, c, 8, r, r * inner, .2, jag=jag)), '#ff6a30' if f else '#ffd742')
        s.flat(s.m_poly(star_poly(c, c, 8, r * .8, r * inner * .8, .2, jag=jag)), '#ffd742' if f else '#fff6c0')
        if f < 2: s.flat(s.m_poly(star_poly(c, c, 8, r * .55, r * inner * .6, .2, jag=jag)), '#ffffff')
        else: s.a[s._down(s.m_ell(c, c, r * .42, r * .42).astype(float)) > .5] = 0
        return outline(s.a) if f < 2 else s.a
    for i in range(8):
        a = .2 + i * TAU / 8; r0 = (18 + (f - 3) * 5) * k * jag[i]; L = (7 - (f - 3) * 3) * k
        s.flat(s.m_cap([(c + C_(a) * r0, c + S_(a) * r0), (c + C_(a) * (r0 + L), c + S_(a) * (r0 + L))], [2.4, 1.2]), '#ffd742' if f == 3 else '#ff9a4a', .4)
    return s.a


def puff(f):
    s = Sprite(24, 24); r = (4, 6.2, 6.6, 5, 3)[f]; o = (0, 1.5, 3, 4.6, 6)[f]
    for a in (0.4, 2.5, 4.4):
        x, y = 12 + C_(a) * o, 12 + S_(a) * o * .8
        s.ell(x, y, r * .8, r * .72, 'cream', r=r * .7)
    if f >= 3:
        a = s.a; yy, xx = np.indices(a.shape[:2]); a[((xx + yy) % 2 == 0) & (a[..., 3] > 0)] = 0
        return a
    return s.done('#8a5a4c')


def goo(i):
    r = (1.6, 2.4, 3.3, 4.4)[i]; s = Sprite(14, 14); s.ell(7, 7, r, r * .9, 'slop', r=r); return s.done(G[0])


def splat(i):
    """Stain on the grass. Flat and dark, so it never looks like a monster."""
    rng = np.random.RandomState(i * 7 + 3); w, h = (26, 16) if i < 2 else (36, 22) if i < 4 else (54, 32)
    s = Sprite(w, h); cx, cy = w / 2, h / 2; m = s.m_ell(cx, cy, w * .28, h * .26)
    for k in range(7 + (i > 3) * 4):
        a = rng.rand() * TAU; d = .2 + rng.rand() * .2
        m |= s.m_ell(cx + C_(a) * w * d, cy + S_(a) * h * d, 1.4 + rng.rand() * w * .06, 1 + rng.rand() * h * .07)
    op = s.flat(m, '#6f3a9c'); up = np.roll(op, 1, 0) & op & ~np.roll(op, 2, 0)
    s.a[op & ~np.roll(op, 1, 0), :3] = rgb('#8a4cb4'); s.a[op & ~np.roll(op, -1, 0), :3] = rgb('#54297e')
    s.dot(cx - w * .12, cy - h * .12, '#a86ccc', max(2, w * .12), 1); s.dot(cx - w * .16, cy - h * .12 + 1, '#8a4cb4', max(2, w * .1), 1)
    return s.a


def puddle(f):
    s = Sprite(44, 26); g = (.25, .5, .75, 1, 1, 1)[f]
    s.ell(22, 14, 17 * g, 7.5 * g, 'slop', r=3)
    if f >= 2:
        for i, (x, y) in enumerate(((14, 13), (22, 16), (30, 12), (24, 11))):
            p = (f + i * 2) % 4
            if p: s.ell(x, y - p, 1.2 + p * .8, 1.1 + p * .8, 'slop', r=2)
    return outline(s.a, G[0])


def ring(r, kind='gold'):
    w, h = int(r * 2 + 10), int(r * 1.24 + 10); s = Sprite(w, h, 4); cx, cy = w / 2, h / 2
    th = 6 if r > 40 else 4
    cols = {'gold': ('#ff8a30', '#ffd742', '#ffffff'), 'goo': ('#7a2bb0', '#ff74d2', '#ffffff'), 'white': ('#8d9bc0', '#dbe6ff', '#ffffff')}[kind]
    for k, (c, o) in enumerate(zip(cols, (0, 1.2, 2.4))):
        m = s.m_ell(cx, cy, r - o, (r - o) * .62) & ~s.m_ell(cx, cy, r - th + o, (r - th + o) * .60)
        s.flat(m, c)
    return s.a


def smear(i, f):
    """Trail behind the hammer: a fat crescent that thins out."""
    s = Sprite(84, 84, 5); c = 42; a1 = i * TAU / 16
    span, w, cols = ((2.3, 13, ('#8d9bc0', '#c9d6ee', '#ffffff')), (1.7, 9, ('#6f7fb0', '#a9b4da', '#e8f0ff')), (1.0, 5, ('#6f7fb0', '#8d9bc0', '#c9d6ee')))[f]
    for k, col in enumerate(cols):
        out, inn = [], []
        for j in range(21):
            u = j / 20; a = a1 - span * (1 - u); ww = w * (u ** .8) * (1 - k * .3)
            out.append((c + C_(a) * (37 - k * 1.4), c + S_(a) * (37 - k * 1.4))); inn.append((c + C_(a) * (37 - k * 1.4 - ww), c + S_(a) * (37 - k * 1.4 - ww)))
        s.flat(s.m_poly(out + inn[::-1]), col)
    return s.a


SLASH = (44, 58, 78)


def slash(i, f, q):
    """A thin, sharp crescent for the sword, in three sizes."""
    Rr = SLASH[q]; n = Rr * 2 + 8; s = Sprite(n, n, 3); c = n / 2; a1 = i * TAU / 16
    span, w, cols = ((2.7, Rr * .32, ('#4fe6d4', '#b8fff4', '#ffffff')), (2.0, Rr * .2, ('#5fb8d8', '#b8e8ff', '#ffffff')), (1.1, Rr * .1, ('#8d9bc0', '#c9d6ee', '#e8f0ff')))[f]
    for k, col in enumerate(cols):
        out, inn = [], []
        for j in range(29):
            u = j / 28; a = a1 - span * (1 - u); ww = w * math.sin(math.pi * min(1, u * .92 + .04)) ** .8 * (1 - k * .32); r = Rr - k * 1.3
            out.append((c + C_(a) * r, c + S_(a) * r)); inn.append((c + C_(a) * (r - ww), c + S_(a) * (r - ww)))
        s.flat(s.m_poly(out + inn[::-1]), col)
    return s.a


def twinkle(f, col='#fff6c0', c2='#ffd742'):
    n = (1, 2, 4, 2)[f]; s = Sprite(11, 11); c = 5
    s.dot(c - n, c, c2, 2 * n + 1, 1); s.dot(c, c - n, c2, 1, 2 * n + 1)
    m = n // 2; s.dot(c - m, c, col, 2 * m + 1, 1); s.dot(c, c - m, col, 1, 2 * m + 1); s.dot(c, c, '#ffffff')
    if n == 4: s.dot(c - 1, c - 1, c2, 3, 3); s.dot(c, c - 2, '#ffffff', 1, 5); s.dot(c - 2, c, '#ffffff', 5, 1)
    return s.a


def bigstar(f, ramp='gold'):
    s = Sprite(17, 17); s.poly(star_poly(8.5, 9, 5, 7, 3.2, -math.pi / 2 + f * .315), ramp, r=2.4); return s.done()


def rays(f, n=12, size=232):
    s = Sprite(size, size, 2); c = size / 2; off = f / 6 * TAU / n
    yy, xx = np.indices((size, size)); dx, dy = xx + .5 - c, yy + .5 - c; d = np.hypot(dx, dy); a = np.arctan2(dy, dx) + off
    on = ((a / TAU * n) % 1) < .5
    fade = np.clip(1.15 - d / (size / 2), 0, 1); m = on & (fade > dither(xx, yy) * .9) & (d < size / 2)
    s.a[m] = (*rgb('#ffd742'), 255); s.a[m & (d < size * .24)] = (*rgb('#fff2a8'), 255)
    return s.a


def shadow(r):
    s = Sprite(r * 2 + 2, max(4, int(r * .9) + 2)); m = s._down(s.m_ell(r + 1, s.h / 2, r, r * .42).astype(float)) > .5
    s.a[m] = (16, 20, 52, 96); return s.a


def marker(f):
    s = Sprite(36, 20); 
    for i in range(12):
        if (i + f) % 3 == 2: continue
        a0 = i * TAU / 12; p = [(18 + C_(a0 + k * TAU / 48) * 15, 10 + S_(a0 + k * TAU / 48) * 7) for k in range(4)]
        s.flat(s.m_cap(p, 1.9), '#ffffff', .4)
    return outline(s.a, '#1c2850')


def bigmark(f):
    """The boss will land here. Move!"""
    s = Sprite(124, 62, 4)
    for i in range(18):
        if (i + f) % 3 == 2: continue
        a0 = i * TAU / 18; p = [(62 + C_(a0 + k * TAU / 90) * 57, 31 + S_(a0 + k * TAU / 90) * 26) for k in range(5)]
        s.flat(s.m_cap(p, 3.2), '#ff5a5f', .4)
    return outline(s.a, '#4c1026')


def foot(k):
    """Ring on the ground, so you never lose yourself in the crowd."""
    s = Sprite(36, 20); c = ('#ffe27a', '#ff9ae0')[k]
    s.flat(s.m_ell(18, 10, 16, 7.6) & ~s.m_ell(18, 10, 14, 6.1), c); a = outline(s.a, '#2c2050'); return a


def bubble(f, ramp='slop', glass=(255, 140, 220, 80), line=None):
    s = Sprite(56, 56); sq = (0, 1, 0, -1)[f]
    s.ell(28, 28, 22 + sq, 22 - sq, ramp, r=9)
    inner = s._down(s.m_ell(28, 28, 18.5 + sq, 18.5 - sq).astype(float)) > .5
    s.a[inner] = glass
    s.a[s._down(s.m_ell(20, 19, 4, 6, .7).astype(float)) > .5] = (255, 240, 252, 255)
    s.a[s._down(s.m_ell(15.6, 28, 1.6, 2.4, .1).astype(float)) > .5] = (255, 240, 252, 255)
    a = s.a; return outline(a, line or G[0])


def arrow(i, ramp='gold'):
    s = Sprite(26, 26); a = i * TAU / 16
    s.poly(rot([(23, 13), (12, 4), (12, 9), (4, 9), (4, 17), (12, 17), (12, 22)], a, 13, 13), ramp, r=2.2); return s.done()


def button(kind, down=0):
    s = Sprite(20, 21); y = 9 + down * 2
    ramp = {'a': 'green', 'b': 'red', 'stick': 'grey'}[kind]
    if kind == 'stick':
        s.ell(10, 14, 8, 5, 'grey', r=3); s.cap([(10, 13), (10 + (down - .5) * 6, 6)], 3, 'steel', r=1.4); s.ell(10 + (down - .5) * 7, 5.4, 4.2, 4.2, 'red', r=3.4)
        return s.done()
    s.ell(10, 12, 8.4, 7, [R[ramp][0]] * 2 + [R[ramp][1]] * 3, r=3); s.ell(10, y, 8.4, 7, ramp, r=3.4)
    g = {'a': '.ww.\nw..w\nwwww\nw..w\nw..w', 'b': 'www.\nw..w\nwww.\nw..w\nwww.'}[kind]
    s.map(g, {'w': R[ramp][0]}, 8, y - 2 + 1); s.map(g, {'w': '#ffffff'}, 8, y - 2)
    return s.done()




def dash(k):
    """The boss attacks with long dashes. You know the ones."""
    s = Sprite(34, 14); s.rrect(3, 4, 28, 5.4, 'plum' if k else 'slop', rad=2, r=2); return s.done()


def letter_ball():
    s = Sprite(18, 18); s.ell(9, 9, 6.6, 6.6, 'slop', r=5); return s.done()


ICON = {
 'hand': (""".o.o.o.....
opopopo.o..
opopopoopo.
opopopopo..
opPPPPppo..
opPPPPppoo.
.opPppppppo
.oppppppoo.
..ogggoo...
..og.go....""", {'p': R['plastic'][2], 'P': R['plastic'][3], 'g': G[3], 'o': INK}),
 'legs': (""".ooooo.....
.obBbo.....
.obbbo.....
.obbbo.....
..obbbo....
..obbbo....
..ossso....
.owwWwwoo..
.owwwwwwwo.
.ooooooooo.""", {'b': R['navy'][2], 'B': R['navy'][3], 's': R['skin'][2], 'w': R['wood'][2], 'W': R['wood'][3], 'o': INK}),
 'sign': (""".ooooooooo.
oWWWWWWWWwo
owtwttwtwwo
owtwtwwttwo
owwwwwwwwdo
.oooowoooo.
....owo....
....owo....
....odo....
....ooo....""", {'w': R['wood'][2], 'W': R['wood'][3], 't': '#fff0c8', 'd': R['wood'][1], 'o': INK}),
 'banana': ("""......oo...
.....oDo...
...ooYyo...
..oYYyo....
.oYYyo.....
.oYyyo.....
.oYyyyo....
..oyyyyoo..
...oyyydDo.
....oooooo.""", {'y': R['banana'][2], 'Y': R['banana'][3], 'd': R['banana'][1], 'D': R['bruise'][1], 'o': INK}),
}
GOLD = {'hand': {R['plastic'][2]: R['gold'][2], R['plastic'][3]: R['gold'][3], G[3]: R['red'][2]},
        'legs': {R['navy'][2]: R['steel'][2], R['navy'][3]: R['steel'][3], R['skin'][2]: R['gold'][3], R['wood'][2]: R['red'][2], R['wood'][3]: R['red'][3]},
        'sign': {R['wood'][2]: R['teal'][1], R['wood'][3]: R['gold'][3], '#fff0c8': '#ffffff', R['wood'][1]: R['gold'][2]},
        'banana': {R['banana'][2]: R['gold'][2], R['banana'][3]: R['gold'][4], R['banana'][1]: R['teal'][2], R['bruise'][1]: R['steel'][3]}}


def sprites():
    o = {}
    for f in range(5): o['burst_%d' % f] = burst(f); o['burstbig_%d' % f] = burst(f, True); o['puff_%d' % f] = puff(f)
    for i in range(4): o['goo_%d' % i] = goo(i)
    for i in range(6): o['splat_%d' % i] = splat(i); o['puddle_%d' % i] = puddle(i); o['rays_%d' % i] = rays(i)
    for k in ('gold', 'goo', 'white'):
        for i, r in enumerate((10, 16, 24, 34, 46, 60, 76, 94, 114, 136)):
            if k == 'white' and i > 5: continue
            o['ring_%s_%d' % (k, i)] = ring(r, k)
    for i in range(16):
        o['arrow_%d' % i] = arrow(i); o['arrowR_%d' % i] = arrow(i, 'red')
        for q in range(3):
            for g in range(3): o['slash%d_%d_%d' % (q, i, g)] = slash(i, g, q)
        for f in range(3): o['smear_%d_%d' % (i, f)] = smear(i, f)
    for f in range(4): o['twinkle_%d' % f] = twinkle(f); o['twinkleT_%d' % f] = twinkle(f, '#b8fff4', '#4fe6d4'); o['twinkleP_%d' % f] = twinkle(f, '#ffcaf2', '#ff74d2'); o['bubble_%d' % f] = bubble(f); o['ride_%d' % f] = bubble(f, 'shirt', (150, 236, 255, 70), '#103a5c'); o['star_%d' % f] = bigstar(f)
    for r in (5, 7, 9, 11, 13, 16, 20, 28, 48): o['shadow_%d' % r] = shadow(r)
    for f in range(3): o['marker_%d' % f] = marker(f); o['bigmark_%d' % f] = bigmark(f)
    for k in ('a', 'b', 'stick'): o['btn_%s_0' % k] = button(k); o['btn_%s_1' % k] = button(k, 1)
    o['foot_0'] = foot(0); o['foot_1'] = foot(1)
    o['dash_0'] = dash(0); o['dash_1'] = dash(1); o['ball'] = letter_ball()
    for k, (m, p) in ICON.items():
        a = pix(m, p); o['icon_%s_ugly' % k] = a; o['icon_%s_good' % k] = recolor(a, GOLD[k])
    return o


if __name__ == '__main__':
    o = sprites()
    sheet([o[k] for k in ['burst_0', 'burst_1', 'burst_2', 'burst_3', 'puff_0', 'puff_1', 'puff_3', 'goo_0', 'goo_2', 'goo_3', 'splat_0', 'splat_4', 'puddle_1', 'puddle_4',
        'ring_gold_4', 'ring_goo_3', 'smear_0_0', 'smear_0_1', 'smear_4_2', 'twinkle_2', 'twinkleT_2', 'star_0', 'marker_0', 'bubble_0', 'arrow_0', 'arrow_3',
        'btn_a_0', 'btn_a_1', 'btn_b_0', 'btn_stick_0', 'btn_stick_1', 'dash_0', 'dash_1', 'shadow_13'] + ['icon_%s_%s' % (k, q) for k in ICON for q in ('ugly', 'good')]], '/tmp/ss/fx.png', 5, 8)
