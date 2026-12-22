"""Better materials for the things in the yard: 7 shades in place of 5, leaves, bricks round a tower, wood grain, roof tiles.
The light comes from the upper left, the same as in lib.py."""
from lib import *
TAU = math.tau
def ramp(s): return [rgb(c) for c in s.split()]
STONE = ramp('1f2342 383f6a 5a6293 818bb8 a7b1d5 cbd3ec f2f5ff')
WARM = ramp('2f2438 51425a 7a6a7e a08f9c c2b2b4 ded2ca f8f0e4')          # floor and garden stone
MARBLE = ramp('29304c 465272 6b789a 95a2c0 bcc8dc dee6f2 ffffff')
WOOD = ramp('2a1520 4a2724 6f3d2a 965a36 bc7f48 dcaa68 f6d69a')
LEAF = ramp('0b2a33 12423b 1c6043 2e8446 55aa48 8ccc50 ccee7c')
PINK = ramp('45143a 702450 a33a66 d45c82 f08aa0 ffb6c0 ffe4e2')
IRON = ramp('141a30 27304e 434f74 68769c 96a4c4 c6d2e8 f8fbff')
NAVY = ramp('0c1024 18204a 293666 41528c 6278b4 90a6d8 c8d8f8')
TILE = ramp('3c0c26 661430 961f3a c73440 ea5a4c ff8c68 ffc49c')
CLAY = ramp('3c1820 642a26 924030 bd5e3e dc8454 f2ac78 ffd8a8')
GOLD = ramp('4a1c14 7c3816 b4641a e09a22 fcc83c ffe680 fffad4')
CLOTH = ramp('5c3c40 8a6458 b48c74 d6b494 ecd4b4 faecd4 ffffff')
SOIL = ramp('2c1a24 40262c 5a3834 74493c 8e5f4a a87a5c c29a78')
WATER = ramp('123c6c 1c5a9c 2f7cc4 4fa4e4 86ccf8 c0ecff ffffff')
GRASS = ramp('135045 1c6c48 2c8a48 43a549 5cbb4c 82d054 b8e868')
FIRE = ramp('b02018 e8401c ff7a1c ffb52c ffe872 fff8c8 ffffff')
LV = [.02, .22, .42, .68, .83, .94]


class S7(Sprite):
    """A Sprite with 7 shades."""
    def f(self, mask, rp, r=3, **k): return self.fill(mask, rp, r, levels=LV, **k)
    def p(self, pts, rp, r=3, **k): return self.f(self.m_poly(pts), rp, r, **k)
    def e(self, cx, cy, rx, ry, rp, r=None, ang=0, **k): return self.f(self.m_ell(cx, cy, rx, ry, ang), rp, r or min(rx, ry), **k)
    def c(self, pts, w, rp, r=None, **k): return self.f(self.m_cap(pts, w), rp, r or max(1, (min(w) if hasattr(w, '__len__') else w) / 2), **k)
    def b(self, x, y, w, h, rp, rad=0, r=1.4, **k): return self.f(self.m_rrect(x, y, w, h, rad), rp, r, **k)


def tone(a, m, rp, d):
    """Make pixels of one material lighter (d > 0) or darker (d < 0). d may be a picture of numbers."""
    a = a.a if isinstance(a, Sprite) else a; pal = np.array(rp, np.uint8); idx = np.full(a.shape[:2], -1); op = a[..., 3] > 0
    for i, c in enumerate(rp): idx[(a[..., :3] == c).all(-1) & op] = i
    k = (idx >= 0) & m; n = np.clip(idx + d, 0, len(rp) - 1); a[k, :3] = pal[n[k]]


def box(s, x0, y0, x1, y1):
    yy, xx = np.indices((s.h, s.w)); return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)


def line(s, pts):
    im = Image.new('1', (s.w, s.h)); ImageDraw.Draw(im).line([tuple(p) for p in pts], fill=1); return np.array(im)


def grain(s, m, rp, seed=0, ang='h', p=.2, L=7):
    """Short streaks: wood fibres or scratches."""
    r = np.random.RandomState(seed); d = np.zeros((s.h, s.w), int); ys, xs = np.where(m)
    if not len(ys): return
    for _ in range(int(len(ys) * p / L * 1.6)):
        i = r.randint(len(ys)); n = r.randint(3, L + 3); v = r.choice([-1, -1, 1])
        if ang == 'h': d[ys[i], xs[i]:xs[i] + n] = v
        else: d[ys[i]:ys[i] + n, xs[i]] = v
    tone(s, m, rp, d)


def spots(s, m, rp, seed=0, p=.05):
    """Chips and stains in stone: a dark pixel with a light one under it."""
    r = np.random.RandomState(seed); d = np.zeros((s.h, s.w), int); ys, xs = np.where(m)
    for i in r.permutation(len(ys))[:int(len(ys) * p * .5)]:
        y, x = ys[i], xs[i]; n = r.randint(1, 4); d[y, x:x + n] = -1
        if y + 1 < s.h: d[y + 1, x:x + n] = 1
    tone(s, m, rp, d)


def moss(s, m, seed=0, p=.35, cols=(1, 2, 3, 4)):
    n = _noise(s.w, s.h, 5, seed); k = m & (n > 1 - p) & (s.a[..., 3] > 0); up = k & ~np.roll(k, 1, 0); s.a[k, :3] = GRASS[cols[1]]; s.a[up, :3] = GRASS[cols[3]]; dn = k & ~np.roll(k, -1, 0); s.a[dn, :3] = GRASS[cols[0]]


def _noise(w, h, cell, seed):
    r = np.random.RandomState(seed); g = r.rand(h // cell + 3, w // cell + 3); y, x = np.mgrid[0:h, 0:w] / cell; iy, ix = y.astype(int), x.astype(int); fy, fx = y - iy, x - ix
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx); return (g[iy, ix] * (1 - fx) + g[iy, ix + 1] * fx) * (1 - fy) + (g[iy + 1, ix] * (1 - fx) + g[iy + 1, ix + 1] * fx) * fy


# ---------- round things: barrel, tower, well, pot
def cyl(s, cx, y0, y1, hw, rp, bend=3, tex=None, gain=1.0, bias=0):
    """The front of a round thing. hw: half width, or a function of v (0 top, 1 bottom). tex(angle, v, x, y) gives lighter or darker."""
    yy, xx = np.indices((s.h, s.w)); w = hw(np.clip((yy + .5 - y0) / (y1 - y0), 0, 1)) if callable(hw) else np.full(xx.shape, float(hw)); u = (xx + .5 - cx) / np.maximum(w, .1)
    v = (yy + .5 - y0 - bend * np.sqrt(np.clip(1 - u * u, 0, 1))) / (y1 - y0); m = (np.abs(u) < 1) & (v >= 0) & (v <= 1); th = np.arcsin(np.clip(u, -1, 1))
    idx = np.digitize((.68 * np.cos(th) - .46 * np.sin(th) + (u > .88) * .16) * gain + bias, LV)
    if tex: idx = idx + tex(th, v, xx, yy)
    s.a[m, :3] = np.array(rp, np.uint8)[np.clip(idx, 0, len(rp) - 1)][m]; s.a[m, 3] = 255; return m


def bricktex(rows, per, hpx, seed=0, joint=-2):
    tab = np.random.RandomState(seed).choice([-1, 0, 0, 0, 1], 211)
    def t(th, v, xx, yy):
        r = np.floor(v * rows).astype(int); fv = v * rows - r; c = th / math.pi * per + (r % 2) * .5 + 40; ci = np.floor(c).astype(int); fc = c - ci; e = 1.0 / hpx; d = tab[(r * 31 + ci * 17) % 211].copy()
        d[fv < e * 1.05] += 1; d[fv > 1 - e * 1.05] = joint; d[fc < .11] = joint; return d
    return t


def stavetex(per, seed=0):
    tab = np.random.RandomState(seed).choice([-1, 0, 0, 1], 97); g = np.random.RandomState(seed + 1).rand(97, 16)
    def t(th, v, xx, yy):
        c = th / math.pi * per + 20.3; ci = np.floor(c).astype(int); fc = c - ci; d = tab[ci % 97].copy(); q = g[(ci * 5 + (fc * 4).astype(int)) % 97, np.clip((v * 9).astype(int), 0, 15)]; d[q > .8] -= 1; d[q < .1] += 1; d[fc < .16] = -2; return d
    return t


# ---------- leaves
CLUMPS = [["..###..", ".#####.", "#######", "######.", ".##.##."], [".###..", "#####.", "######", "######", ".#.##."], ["...##..", ".#####.", "#######", ".######", "..##.#."], [".##.", "####", "####", ".#.#"], ["..##.", "#####", "#####", ".#.#."]]
def leaves(s, m, L, rp, seed=0, step=(3.6, 3.0), small=False, spill=1):
    """Fill a shape with small bunches of leaves. L is the light (0..1). Lower bunches lie over higher ones, so each has a lit top and a dark foot."""
    r = np.random.RandomState(seed); pal = np.array(rp, np.uint8); base = np.clip(np.digitize(L, LV) - 2, 0, 6); s.a[m, :3] = pal[base[m]]; s.a[m, 3] = 255; y = 0.0
    while y < s.h:
        x = r.rand() * step[0]
        while x < s.w:
            px, py = int(x + r.rand() * step[0] * .7), int(y + r.rand() * step[1] * .8); x += step[0]
            if not (0 <= px < s.w and 0 <= py < s.h) or not m[py, px]: continue
            k = int(np.digitize(L[py, px] + r.uniform(-.13, .13), LV)); c = CLUMPS[r.choice([3, 4]) if small else r.randint(5)]; ch, cw = len(c), len(c[0]); fl = r.rand() < .5
            for j in range(ch):
                for i in range(cw):
                    if c[j][cw - 1 - i if fl else i] != '#': continue
                    u, v = px - cw // 2 + i, py - ch // 2 + j
                    if not (0 < u < s.w - 1 and 0 < v < s.h - 1): continue
                    if spill == 0 and not m[v, u]: continue
                    q = k + (1 if j == 0 or (j == 1 and i < cw * .45) else 0 if j < ch - 2 else -1 if j == ch - 2 else -2); s.a[v, u] = (*rp[max(0, min(6, q))], 255)
        y += step[1]


def canopy(s, balls, rp, seed=0, flat=1.08, fall=.4, **k):
    """Leaves on a group of balls: tree tops and bushes."""
    yy, xx = np.indices((s.h, s.w)); zz = np.full(xx.shape, -1.0); L = np.zeros(xx.shape); top = min(b[1] - b[2] for b in balls); bot = max(b[1] + b[2] for b in balls)
    for cx, cy, R_ in balls:
        dx, dy = (xx + .5 - cx) / R_, (yy + .5 - cy) / R_ * flat; q = dx * dx + dy * dy; nz = np.sqrt(np.clip(1 - q, 0, 1)); z = nz * R_ + cy * .22; t = (q < 1) & (z > zz); zz[t] = z[t]; L[t] = (.64 * nz - .5 * dx - .62 * dy)[t]
    L = L * .8 + .2 - fall * ((yy - top) / (bot - top) - .42); leaves(s, zz > -1, L, rp, seed, **k); return zz > -1


def tufts(s, spans, seed=0, rp=GRASS, hi=5):
    """Grass blades that stand in front of a thing, so it grows out of the ground. spans: (x0, x1, y)"""
    r = np.random.RandomState(seed)
    for x0, x1, y in spans:
        for x in range(int(x0), int(x1)):
            if r.rand() < .3: continue
            n = r.randint(2, hi); lean = r.choice([-1, 0, 0, 1])
            for i in range(n):
                u = x + (lean if i > n // 2 else 0); v = int(y) - i
                if 0 <= u < s.w and 0 <= v < s.h: s.a[v, u] = (*rp[min(5, 1 + (i * 4) // n + (1 if i == n - 1 else 0))], 255)


def tileroof(s, tx0, tx1, ty, bx0, bx1, by, rp=TILE, rh=7, tw=8, seed=0):
    """A sloping roof with round tiles, row over row."""
    r = np.random.RandomState(seed); tab = r.choice([-1, 0, 0, 0, 0, 1], 509); pal = np.array(rp, np.uint8)
    for y in range(int(ty), int(by) + 1):
        k = (y - ty) / (by - ty); x0, x1 = tx0 + (bx0 - tx0) * k, tx1 + (bx1 - tx1) * k; row = int((y - ty) // rh); fy = (y - ty) - row * rh; off = (row % 2) * tw * .5
        for x in range(int(round(x0)), int(round(x1))):
            q = (x - tx0 + off + 400) / tw; ci = int(q); fx = (q - ci) * tw; u = (x - x0) / max(1, x1 - x0); d = 3 + tab[(row * 53 + ci * 7) % 509] + (1 if u < .3 else 0) - (1 if u > .78 else 0)
            if fy < 1.5: d -= 2                                         # shadow of the row above
            elif fy > rh - 2.6 and 1 <= fx < tw - 1: d += 1            # lit round edge
            if fx < 1: d -= 2
            if fy >= rh - 1 and (fx < 2 or fx >= tw - 1): d = 0        # round corners
            if fx > 1 and fx < 3 and 1.5 <= fy < rh - 2: d += 1
            s.a[y, x] = (*pal[max(0, min(6, d))], 255)
