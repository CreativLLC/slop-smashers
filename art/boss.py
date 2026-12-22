"""SLOP-O-MATIC 9000. A chat window that got too confident."""
from lib import *
from slop import tiny, tiny_w, S_, C_, TAU, eye

W, H = 136, 116           # canvas
X0, Y0, BW, BH = 12, 14, 112, 84      # the window inside the canvas


def grad(t):              # the purple gradient every lazy app has
    a, b, c = rgb('#5b2be0'), rgb('#c241da'), rgb('#ff74b2')
    if t < .5:
        k = t * 2; p, q = a, b
    else:
        k = t * 2 - 1; p, q = b, c
    return tuple(int(p[i] + (q[i] - p[i]) * k) for i in range(3))


def body(crack=0, mouth=0):
    s = Sprite(W, H, 6)
    # antenna and side knobs
    s.cap([(X0 + 84, Y0 + 2), (X0 + 92, 5)], 2.6, 'steel', r=1.2); s.ell(X0 + 93, 5, 3.8, 3.8, 'red', r=3)
    for x in (X0 - 1, X0 + BW + 1): s.ell(x, Y0 + 46, 6, 9, 'steel', r=4)
    # shell
    s.rrect(X0, Y0, BW, BH, 'grey', rad=9, r=4, bias=.1)
    # purple title bar, banded like a 16-bit gradient
    for x in range(X0 + 4, X0 + BW - 4):
        for y in range(Y0 + 4, Y0 + 17):
            t = (x - X0) / BW
            lv = 9; q = t * lv; k = int(q) + (1 if (q % 1) > dither(x, y) else 0)
            c = grad(min(1, k / lv))
            if (x in (X0 + 4, X0 + BW - 5)) and y == Y0 + 4: continue
            s.dot(x, y, c)
    for x in range(X0 + 6, X0 + BW - 6): s.dot(x, Y0 + 5, '#ffb8f0') if (x // 2) % 9 else None
    tiny(s, 'SLOP-O-MATIC 9000', X0 + 9, Y0 + 7, '#ffffff', '#3a1560', tall=True)
    for i, c in enumerate(('#ffd742', '#84e268', '#ff5a5f')):
        x = X0 + BW - 27 + i * 7
        s.dot(x, Y0 + 8, c, 5, 5); s.dot(x, Y0 + 8, '#ffffff', 2, 1); s.dot(x, Y0 + 12, '#3a1560', 5, 1)
    # screen
    sx, sy, sw, sh = X0 + 5, Y0 + 20, BW - 10, 40
    s.dot(sx, sy, '#22243a', sw, sh)
    s.dot(sx + 1, sy + 1, '#0f1a34', sw - 2, sh - 2)
    for y in range(sy + 1, sy + sh - 1, 2): s.dot(sx + 1, y, '#13213f', sw - 2, 1)
    s.dot(sx + 2, sy + 1, '#2c4c74', sw - 4, 1)
    # the text box is the mouth
    my = Y0 + 63
    if mouth == 0:
        s.rrect(X0 + 6, my, BW - 12, 14, 'white', rad=5, r=1.6)
        tiny(s, 'ASK ME ANYTIHNG', X0 + 13, my + 4, '#8f95b8', None, tall=False)
        s.rrect(X0 + BW - 20, my + 2, 11, 10, 'plum', rad=4, r=2)
        s.map("..w..\n.www.\nwwwww\n..w..\n..w..", {'w': '#ffffff'}, X0 + BW - 17, my + 4)
    else:
        h = 12 + mouth * 4
        s.rrect(X0 + 6, my - 2, BW - 12, h + 4, 'white', rad=6, r=1.6)
        s.rrect(X0 + 9, my + 1, BW - 18, h - 2, ['#2a0c30', '#3a1240', '#4c1850', '#4c1850', '#4c1850'], rad=5, r=4)
        s.ell(X0 + BW / 2, my + h - 2, 22, 5 + mouth, 'slop', r=4)
        for x in range(X0 + 16, X0 + BW - 18, 9):            # square teeth, like keys
            s.rrect(x, my + 1, 7.4, 5 + mouth, 'white', rad=1.4, r=1.2)
    # goo drips
    for i, (x, L) in enumerate(((X0 + 14, 9), (X0 + 27, 5), (X0 + 46, 12), (X0 + 63, 6), (X0 + 81, 10), (X0 + 98, 7))):
        yy = Y0 + BH - 3 + (0 if not mouth else 1)
        s.cap([(x, yy), (x, yy + L)], [8, 4], 'slop', r=2.6)
    s.cap([(X0 + 8, Y0 + BH - 2), (X0 + BW - 8, Y0 + BH - 2)], 5, 'slop', r=2.4, sep=False)
    if crack:
        rng = np.random.RandomState(4)
        for (x, y) in ((sx + 12, sy + 6), (sx + sw - 16, sy + sh - 12), (sx + 50, sy + 4))[:crack + 1]:
            for k in range(5):
                a = k * TAU / 5 + rng.rand(); px, py = x, y
                for st in range(4 + 3 * crack):
                    a += (rng.rand() - .5) * .9; px += C_(a) * 1.5; py += S_(a) * 1.5
                    if sx < px < sx + sw - 1 and sy < py < sy + sh - 1: s.dot(px, py, '#c9d6ee' if st < 3 else '#4f7ca8')
        for x, y, w, h in ((X0 + 3, Y0 + 30, 5, 7), (X0 + BW - 9, Y0 + 70, 6, 5), (X0 + 70, Y0 + 1, 9, 4))[:crack + 1]:
            s.dot(x, y, '#22243a', w, h); s.dot(x + 1, y + 1, '#ff74d2', w - 3, 1); s.dot(x + 1, y + 2, '#4fe6d4', 1, h - 3)
    return s.done()


T, TL, TD = '#4fe6d4', '#b8fff4', '#1f8a86'


def face(kind, f=0):
    """Glowing face for the screen, 100 x 38."""
    s = Sprite(100, 38, 4); L, Rr = 33, 67
    def e(x, y, w, h):
        s.dot(x - w // 2, y - h // 2, TD, w, h); s.dot(x - w // 2 + 1, y - h // 2, T, w - 2, h); s.dot(x - w // 2, y - h // 2 + 1, T, w, h - 2)
        s.dot(x - w // 2 + 2, y - h // 2 + 2, TL, 2, 3)
    def arc(cx, cy, rx, ry, up=1, th=2, c=T):
        for i in range(60):
            a = math.pi * i / 59
            s.dot(cx - C_(a) * rx, cy + up * S_(a) * ry, c, 2, th)
    if kind == 'smile':
        e(L, 13, 8, 12); e(Rr, 13, 8, 12); arc(49, 21, 15, 8)
    elif kind == 'talk':
        e(L, 13, 8, 12); e(Rr, 13, 8, 12); o = (2, 6, 9, 4)[f % 4]
        s.ell(50, 27, 12, o, [T] * 5, r=2); s.ell(50, 27, 10, max(.6, o - 2), ['#0d3a40'] * 5, r=2, sep=False)
    elif kind == 'think':
        for i in range(8):
            a = (i + f) * TAU / 8; c = (TL, T, T, TD, TD, '#14505a', '#14505a', '#0d3a40')[(-i) % 8]
            s.ell(50 + C_(a) * 12, 18 + S_(a) * 12, 2.6, 2.6, [c] * 5, r=2)
    elif kind == 'evil':
        for x, d in ((L, 1), (Rr, -1)):
            e(x, 14, 10, 10)
            s.poly([(x - 7 * d, 8), (x + 7 * d, 14.5), (x + 7 * d, 5), (x - 7 * d, 5)], ['#0f1a34'] * 5, r=1, sep=False)
        arc(49, 22, 17, 9); s.dot(35, 22, T, 30, 2)
        for x in range(38, 64, 5): s.dot(x, 23, T, 1, 6)
    elif kind == 'hurt':
        for x in (L, Rr):
            for d in range(9): s.dot(x - 5 + d, 8 + d, T, 2, 2); s.dot(x + 3 - d, 8 + d, T, 2, 2)
        arc(49, 32, 12, 6, -1)
    elif kind == 'glitch':
        base = face('evil'); rng = np.random.RandomState(f)
        a = blank(100, 38)
        y = 0
        while y < 38:
            h = rng.randint(2, 7); a[y:y + h] = np.roll(base[y:y + h], rng.randint(-9, 10), 1); y += h
        m = (a[..., 3] > 0) & (rng.rand(38, 100) < .18); a[m, :3] = rgb('#ff74d2')
        return a
    return s.a


def glove(i):
    """The boss has two hands. Six fingers each, of course."""
    s = Sprite(48, 48, 6); c = 24; a = 0
    for k in range(5):
        x = -10 + k * 5; b = -.5 + k * .25; L = (10, 13, 14, 13, 10)[k] + (1.4 * S_(i * 1.6 + k))
        s.cap([(c + x * .9, c + 2), (c + x + S_(b) * L, c - 4 - C_(b) * L)], [6, 5.2], 'plastic', r=2.6)
        s.dot(c + x + S_(b) * L - 1, c - 6 - C_(b) * L, '#ffe9f4', 3, 2)
    s.cap([(c + 9, c + 8), (c + 16, c + 2)], [7, 5.4], 'plastic', r=3)
    s.ell(c, c + 6, 12, 10, 'plastic', r=6)
    s.cap([(c - 8, c + 15), (c + 8, c + 15)], 5, 'slop', r=2.4)
    return s.done()


def sprites():
    o = {}
    for cr in range(3):
        for m in range(3): o['boss_body_%d_%d' % (cr, m)] = body(cr, m)
    for k in ('smile', 'evil', 'hurt'): o['boss_face_%s_0' % k] = face(k)
    for f in range(4): o['boss_face_talk_%d' % f] = face('talk', f); o['boss_face_glitch_%d' % f] = face('glitch', f)
    for f in range(8): o['boss_face_think_%d' % f] = face('think', f)
    for i in range(4): o['boss_glove_%d' % i] = glove(i)
    return o


def preview(cr, m, fc):
    a = body(cr, m).copy(); f = face(*fc); paste(a, f, X0 + 6, Y0 + 21); return a


if __name__ == '__main__':
    sheet([preview(0, 0, ('smile',)), preview(0, 2, ('talk', 2)), preview(1, 0, ('think', 0)), preview(2, 1, ('glitch', 1)), preview(1, 0, ('evil',)), preview(2, 0, ('hurt',)),
           glove(0)], '/tmp/ss/boss.png', 4, 3)
