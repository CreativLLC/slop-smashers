"""The parts you stick on yourself. Ugly ones are lumpy and leak goo.
Good ones are clean metal with a gem: slop in, good stuff out."""
import math
from lib import *
from slop import banana_shape, tiny, tiny_w, S_, C_, TAU
N = 16


def _T(c, a):
    return lambda x, y: rot([(c + x, c + y)], a, c, c)[0]


def gem(s, x, y, r=2.4):
    s.ell(x, y, r, r, 'teal', r=r); s.dot(x - r * .5, y - r * .6, '#ffffff')


def hand_ugly(i):
    s = Sprite(36, 36); c = 18; T = _T(c, i * TAU / N)
    for k, (x, a, L) in enumerate([(-5.6, -.42, 7), (-3, -.16, 9.5), (-.1, .02, 8), (2.7, .2, 10), (5.4, .46, 6.5)]):
        p = [T(x, -1), T(x + S_(a) * L * .55, -3 - C_(a) * L * .5), T(x + S_(a * 1.7) * L, -3 - C_(a * 1.5) * L)]
        s.cap(p, [3.6, 3.8 if k % 2 else 3.2, 2.8], 'plastic', r=1.6)
    s.cap([T(5, 3), T(9.4, .5)], [4, 3.2], 'plastic', r=1.8)
    s.ell(*T(0, 2.4), 7.2, 6, 'plastic', r=3.6, ang=i * TAU / N)
    s.ell(*T(-2, 1.6), 1.2, 1.2, 'bruise', r=1, sep=False)
    s.ell(*T(0, 7.6), 5, 2.4, 'slop', r=2, ang=i * TAU / N)
    s.cap([T(-3, 8), T(-3.4, 11.4)], [2.4, 1.6], 'slop', r=1, sep=False); s.cap([T(2.4, 8), T(2.6, 10.6)], [2.4, 1.6], 'slop', r=1, sep=False)
    return s.done()


def hand_good(i):
    """THE HIGH FIVE. Five fingers. Counted twice."""
    s = Sprite(52, 52); c = 26; an = i * TAU / N; T = _T(c, an)
    s.cap([T(8, 4), T(13.4, -1), T(14.6, -4)], [6.6, 6, 5], 'gold', r=2.6)
    for x, a, L in [(-7.4, -.2, 12.5), (-2.6, -.07, 15.5), (2.4, .06, 15), (7.2, .2, 11.5)]:
        s.cap([T(x, 0), T(x + S_(a) * L, -2 - C_(a) * L)], [5.8, 5], 'gold', r=2.5)
    s.fill(s.m_poly([T(-10.5, -3), T(10, -3), T(9.6, 7), T(7, 10.5), T(-7, 10.5), T(-10.2, 7)]), 'gold', r=4)
    s.fill(s.m_poly([T(-8.6, 10), T(8.6, 10), T(10.6, 17), T(-10.6, 17)]), 'red', r=2.6)
    s.cap([T(-10, 16.8), T(10, 16.8)], 3, 'gold', r=1.4)
    gem(s, *T(0, 3), 3.4)
    return s.done()


def banana_ugly(i):
    s = Sprite(30, 30); c = 15; a = i * TAU / N
    p = banana_shape(s, c, c, .72, a, 'banana', r=2.6)
    s.cap([p[0], (p[0][0] * 1.4 - p[1][0] * .4, p[0][1] * 1.4 - p[1][1] * .4)], 2.6, 'bruise', r=1.2)
    for j, q in ((2, 0), (4, 1), (6, 0), (5, 2)):
        s.dot(p[j][0] - 1 + q, p[j][1] + (q - 1), R['bruise'][1], 2, 1); s.dot(p[j][0] - q, p[j][1] + q - 1, R['bruise'][0])
    s.ell(p[7][0], p[7][1], 2.4, 2, 'slop', r=1.6)
    return s.done()


def banana_good(i):
    """TOP BANANA. A gold boomerang with a steel edge."""
    s = Sprite(48, 48); c = 24; a = i * TAU / N; T = _T(c, a)
    out, inn, edge = [], [], []
    for j in range(17):
        u = -1.28 + j / 16 * 2.56
        w = max(0, 1 - (abs(u) / 1.30) ** 2.2)
        out.append(T(11 - C_(u) * 19, S_(u) * 19)); edge.append(T(11 - C_(u) * (19 + 3.0 * w), S_(u) * (19 + 3.0 * w)))
        inn.append(T(11 - C_(u) * (19 - 9.5 * w), S_(u) * (19 - 9.5 * w)))
    s.fill(s.m_poly(edge + out[::-1]), 'steel', r=1.4)
    s.fill(s.m_poly(out + inn[::-1]), 'gold', r=3)
    for q in (3, 13):
        s.cap([out[q], inn[q]], 2.2, 'red', r=1, sep=False)
    gem(s, *T(-3.4, 0), 3)
    return s.done()


def leg_ugly(f, kick=False):
    """Someone's leg. Hairy ankle, brown shoe. Hip is at (9, 5)."""
    s = Sprite(30, 30); t = f / 6 * TAU
    if kick:
        k, e = (17, 6), (24, 4)
    else:
        k = (10 + S_(t) * 3.4, 13); e = (9 + S_(t) * 5.6, 20.5 - max(0, C_(t)) * 4)
    s.cap([k, e], [2.8, 2.4], 'skin', r=1.3)
    s.cap([(9, 5), k, ((k[0] * .55 + e[0] * .45), (k[1] * .55 + e[1] * .45))], [4.8, 4.2, 4.2], 'navy', r=2)
    s.dot(k[0] * .3 + e[0] * .7, k[1] * .3 + e[1] * .7, R['hair'][0])
    if kick:
        s.ell(e[0] + 1.6, e[1] - 2, 1.9, 3.6, 'wood', r=1.6)
    else:
        s.ell(e[0] + 1.8, e[1] + 1.8, 3.6, 1.9, 'wood', r=1.6)
    s.ell(8.6, 4.6, 3.4, 2.4, 'slop', r=2)
    return s.done()


def leg_good(f, kick=False):
    """BOING BOOTS. Red leather, gold trim, a real spring. Hip is at (18, 8)."""
    s = Sprite(52, 44); t = f / 6 * TAU
    if kick:
        ax, ay, an, sq = 30, 11, -1.3, 1.5
    else:
        ax, ay, an, sq = 18 + S_(t) * 4.5, 18 - max(0, C_(t)) * 4, S_(t) * -.3, .75 + .45 * abs(C_(t))
    T = lambda x, y: rot([(ax + x, ay + y)], an, ax, ay)[0]
    s.cap([(18, 8), T(0, -4)], [5.4, 5.4], 'steel', r=2.2)
    s.ell(18, 8, 3.6, 3.6, 'gold', r=2.6)
    b = 6.4 + 6 * sq
    for j in range(3):                                    # the spring
        y = 6.6 + j * 2 * sq
        s.cap([T(-3 + (j % 2), y), T(5 + (j % 2), y)], 1.7, 'steel', r=.8, sep=False)
    s.fill(s.m_poly([T(-5, b), T(8, b), T(9, b + 1.4), T(8, b + 2.8), T(-5, b + 2.8)]), 'gold', r=1.2)
    s.fill(s.m_poly([T(-4.6, -4), T(4, -4), T(4.2, -.4), T(8.6, .8), T(10, 3), T(10, 6), T(-4.6, 6)]), 'red', r=3)
    s.fill(s.m_poly([T(-5.6, -6), T(5, -6), T(5, -2.6), T(-5.6, -2.6)]), 'gold', r=1.4)
    s.fill(s.m_poly([T(-3, -1), T(-8, -4.4), T(-13, -6), T(-11.6, -3), T(-12.6, -1.6), T(-10, 0), T(-10.4, 1.8), T(-3, 3.4)]), 'white', r=1.6)
    s.dot(*T(5.4, 2.4), '#ffffff', 2, 1)
    return s.done()


ANG = [-1.0, -.75, -.5, -.25, 0, .25, .5, .75, 1.0]


def sign_ugly(i):
    """A broken bit of sign on a stick. The stick end is the middle of the canvas."""
    s = Sprite(76, 76); c = 38; a = ANG[i]; T = _T(c, a)
    s.cap([T(0, 0), T(0, -17)], 2.8, 'wood', r=1.3)
    s.fill(s.m_poly([T(-9, -26), T(6, -27.5), T(8.6, -24), T(11.5, -23), T(9, -20), T(10.6, -15), T(-8, -14), T(-10.6, -19)]), 'wood', r=2)
    s.cap([T(-3, -26), T(-1, -21), T(-4, -18)], .9, [R['wood'][0]] * 5, r=.5, sep=False)
    s.ell(*T(8, -16), 2.6, 2, 'slop', r=1.8); s.cap([T(8.6, -16), T(8.8, -11.6)], [2, 1.4], 'slop', r=1, sep=False)
    x, y = T(0, -20.5)
    tiny(s, 'OPNE', int(round(x)) - 7, int(round(y)) - 2, '#fff0c8', R['wood'][0])
    return s.done()


def sign_good(i):
    """THE PROOFREADER. Slate and gold, one big correct tick."""
    s = Sprite(88, 88); c = 44; a = ANG[i]; T = _T(c, a)
    s.cap([T(0, 0), T(0, -17)], 3.2, 'gold', r=1.5)
    def P(w, h, y=-26): return [T(-w, y - h + 3), T(-w + 3, y - h), T(w - 3, y - h), T(w, y - h + 3), T(w, y + h - 3), T(w - 3, y + h), T(-w + 3, y + h), T(-w, y + h - 3)]
    s.fill(s.m_poly(P(14, 11)), 'gold', r=2)
    s.fill(s.m_poly(P(11, 8)), ['#0d3a40', '#125058', '#187078', '#1f8a86', '#2fa8a0'], r=1.6)
    s.cap([T(-6, -26), T(-2, -21.5), T(6.6, -31)], 3.2, 'white', r=1.4, sep=False)
    for x in (-12.4, 12.4): gem(s, *T(x, -26), 1.7)
    s.ell(*T(0, -37.6), 2.8, 2.8, 'red', r=2)
    return s.done()


def sprites():
    o = {}
    for i in range(N):
        o['hand_ugly_%d' % i] = hand_ugly(i); o['hand_good_%d' % i] = hand_good(i)
        o['banana_ugly_%d' % i] = banana_ugly(i); o['banana_good_%d' % i] = banana_good(i)
    for f in range(6):
        o['legs_ugly_%d' % f] = leg_ugly(f); o['legs_good_%d' % f] = leg_good(f)
    o['legs_ugly_kick'] = leg_ugly(0, True); o['legs_good_kick'] = leg_good(0, True)
    for i in range(9):
        o['sign_ugly_%d' % i] = sign_ugly(i); o['sign_good_%d' % i] = sign_good(i)
    return {'part_' + k: v for k, v in o.items()}


if __name__ == '__main__':
    o = sprites()
    g = lambda k: crop(o['part_' + k])[0]
    sheet([g('hand_ugly_0'), g('hand_good_0'), g('banana_ugly_0'), g('banana_good_0'), g('legs_ugly_1'), g('legs_good_1'), g('sign_ugly_4'), g('sign_good_4'),
           g('hand_ugly_3'), g('hand_good_3'), g('banana_ugly_3'), g('banana_good_5'), g('legs_ugly_kick'), g('legs_good_kick'), g('sign_ugly_6'), g('sign_good_6'),
           g('legs_ugly_4'), g('legs_good_4')], '/tmp/ss/parts.png', 6, 8)
