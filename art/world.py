"""The castle courtyard, seen from above: floor, gardens, walls and towers. The things that stand in it are in props.py."""
import sys, math
from functools import lru_cache
from scipy.spatial import cKDTree
from rich import *
W, H = 1024, 768
CX, CY = 512, 396
S_, C_ = math.sin, math.cos
GR = [rgb(c) for c in '#1f6b4a #2f8f4c #48ad4a #6cc84e #a2e25c'.split()]
FL = [rgb(c) for c in '#574c66 #74687a #897b88 #9a8c96 #a99c9f #baada8 #d0c4b8'.split()]           # floor stones: calm and a little warm
BEDS = dict(flowers=(66, 128, 398, 318), trees=(626, 128, 958, 318), training=(66, 508, 398, 700), farm=(626, 508, 958, 700))
rng = np.random.RandomState(7)
INKC = rgb(INK)


def noise(w, h, cell, seed):
    r = np.random.RandomState(seed); g = r.rand(h // cell + 3, w // cell + 3)
    y, x = np.mgrid[0:h, 0:w] / cell; iy, ix = y.astype(int), x.astype(int); fy, fx = y - iy, x - ix
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[iy, ix] * (1 - fx) + g[iy, ix + 1] * fx) * (1 - fy) + (g[iy + 1, ix] * (1 - fx) + g[iy + 1, ix + 1] * fx) * fy


SH = np.array([.60, .57, .76])
def shade(a, v, k=1.0):
    """Shadow. v: picture 0..1. Two steps and a thin dithered edge, so it stays pixel art."""
    yy, xx = np.indices(v.shape); q = np.clip(np.floor(v * 2 + (dither(xx, yy) - .5) * .5 + .5), 0, 2) / 2 * k; m = q > 0
    a[m, :3] = (a[m, :3] * (1 - q[m, None] * (1 - SH))).astype(np.uint8)


def cast(m, n=8, sy=.6):
    """Where the shadow of a low thing falls: to the lower right."""
    o = np.zeros_like(m)
    for k in range(1, n + 1): o |= shift(m, int(round(k * sy)), k)
    return o & ~m


def shift(m, dy, dx):
    o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]; return o


def flagstones(seed=4):
    """Big flat stones in rows. Each has its own shade, a lit upper edge, a dark lower edge, and wear."""
    r = np.random.RandomState(seed); a = np.zeros((H, W), int); y = 0; big = noise(W, H, 90, 70); fine = noise(W, H, 4, 71); yy, xx = np.indices((H, W))
    while y < H:
        rh = r.choice([14, 16, 18, 20]); x = -r.randint(0, 24)
        while x < W:
            rw = r.choice([18, 22, 26, 30, 36]); xa, xb, yb = max(0, x), min(W, x + rw), min(H, y + rh)
            if xb > xa:
                t = 3 + int(np.clip(round((big[min(H - 1, y + 8), min(W - 1, xa + 8)] - .5) * 3 + r.uniform(-.75, .75)), -1, 1)); b = a[y:yb, xa:xb]; b[:] = t
                f = fine[y:yb, xa:xb]; b[f > .8] = t - 1; b[f < .13] = t + 1; low = (yy[y:yb, xa:xb] - y) / rh + (xx[y:yb, xa:xb] - x) / rw > 1.62; b[low & (f > .42)] = t - 1
                b[0] = min(5, t + 2); b[:, 0] = min(5, t + 1); b[-2:] = np.maximum(1, t - 1); b[-1] = 0; b[:, -1] = 0
                if xb - xa > 6: b[0, 0] = b[-2, -2] = 1; b[0, -2] = b[-2, 0] = 1; b[1, 1] = min(5, t + 2)
                q = r.rand()
                if q < .1 and xb - xa > 12:                     # a crack: dark, with a lit lip
                    u, v = xa + 3, y + 3
                    while u < xb - 3 and v < yb - 3: a[v, u] = 1; a[v + 1, u] = min(5, t + 1); u += 1; v += r.randint(0, 2)
                elif q < .2 and xb - xa > 12: a[yb - 5:yb - 2, xb - 5:xb - 2] = 1; a[yb - 5, xb - 5:xb - 2] = 0      # a broken corner
            x += rw
        y += rh
    return a


def rbox(x0, y0, x1, y1, r):
    yy, xx = np.mgrid[0:H, 0:W]; dx = np.maximum(np.maximum(x0 + r - xx, xx - (x1 - r)), 0); dy = np.maximum(np.maximum(y0 + r - yy, yy - (y1 - r)), 0)
    return np.hypot(dx, dy) < r


def disc(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]; return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1


def lawn(a, m, seed=1):
    """Grass: soft light and dark places, then many small blades."""
    yy, xx = np.indices((H, W)); dm = dither(xx, yy) - .5; n = noise(W, H, 44, seed) * .55 + noise(W, H, 17, seed + 1) * .45; t = np.where(n + dm * .07 > .6, 4, np.where(n + dm * .07 < .36, 2, 3)); G_ = np.array(GRASS, np.uint8); a[m, :3] = G_[t][m]
    r = np.random.RandomState(seed); ys, xs = np.where(m)
    for i in r.permutation(len(ys))[:len(ys) // 17]:
        y, x = ys[i], xs[i]; k = t[y, x]; w = r.randint(4); tall = n[y, x] < .33 and r.rand() < .5
        for dx, dy, d in (((0, 0, -1), (0, -1, 0), (-1, -2, 1), (2, 0, -1), (2, -1, 1), (3, -2, 1)), ((0, 0, -1), (0, -1, 1), (1, 0, -1), (2, -1, 1)), ((0, 0, -1), (1, 0, -1), (1, -1, 0), (1, -2, 1)), ((0, 0, -1), (-1, -1, 1), (1, -1, 1)))[w] + (((0, -3, 2), (1, -2, 1), (-2, -1, 0), (4, -1, 0)) if tall else ()):
            v, u = y + dy, x + dx
            if 0 <= v < H and 0 <= u < W and m[v, u]: a[v, u, :3] = G_[max(1, min(6, k + d))]
    for i in r.permutation(len(ys))[:len(ys) // 420]:                                   # small wild flowers and clover
        y, x = ys[i], xs[i]; q = r.randint(4)
        if not m[max(0, y - 2):y + 3, max(0, x - 2):x + 3].all(): continue
        if q < 2:
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): a[y + dy, x + dx, :3] = rgb(('#ffffff', '#ffe27a')[q])
            a[y, x, :3] = rgb(('#ffc83c', '#e09a22')[q]); a[y + 2, x, :3] = GRASS[1]
        else:
            for dx, dy, c in ((0, 0, 5), (2, 0, 5), (1, -1, 6), (1, 1, 1), (0, 1, 1), (2, 1, 1)): a[y + dy, x + dx, :3] = GRASS[c]


def curb(a, m, rp=STONE, gap=None, th=7, hi=4, L=20, seed=0):
    """A low wall round a garden: lit top, dark front, and a shadow to the lower right. gap: no wall here (a path goes in)."""
    top = ndi.binary_dilation(m, iterations=th) & ~m
    if gap is not None: top &= ~gap
    front = np.zeros_like(top)
    for k in range(1, hi + 1): front |= shift(top, k, 0)
    front &= ~top; all_ = top | front; shade(a, cast(all_, 7).astype(float), .95); a[ndi.binary_dilation(all_) & ~all_, :3] = INKC
    yy, xx = np.indices(m.shape); r = np.random.RandomState(seed); tab = r.choice([0, 0, 0, 1, -1], 199)
    side = shift(m, 0, th) | shift(m, 0, -th); flat = shift(m, th, 0) | shift(m, -th, 0); run = np.where(flat, xx, yy + 7); bi = run // L; bf = run % L; k = np.where(flat, 4, 3) + tab[(bi * 7 + (xx > CX) * 3 + (yy > CY) * 5) % 199]
    lit = top & ~shift(top, 1, 0) | top & ~shift(top, 0, 1); dark = top & ~shift(top, -1, 0) | top & ~shift(top, 0, -1); k = np.where(lit, k + 1, np.where(dark, k - 1, k)); k = np.where((bf == 0) & (flat | side), 1, np.where((bf == 1) & (flat | side), k + 1, k)); pal = np.array(rp, np.uint8)
    a[top, :3] = pal[np.clip(k, 0, 6)][top]; f = np.where(bf == 0, 0, 2 + (tab[(bi * 7) % 199] > 0)); f = np.where(front & ~shift(front, -1, 0), 1, f); a[front, :3] = pal[np.clip(f, 0, 6)][front]; return all_


# ---------- flowers: small drawings, planted from the back to the front
FCOL = {'red': '9c1c3c e03a48 ff7a66', 'yellow': 'b8701c ffc42c fff09a', 'pink': 'b04078 ff7eb0 ffd0e4', 'white': '9aa4cc f0f2ff ffffff', 'blue': '3c3c9c 6a78e8 b4c4ff', 'orange': 'a83c14 ff8a30 ffc478', 'purple': '5c2c94 a064e0 dcb4ff'}
def plant(a, m, order, seed=0, dx=6, dy=6):
    r = np.random.RandomState(seed); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); row = 0
    def px(x, y, c):
        if 0 <= y < H and 0 <= x < W: a[y, x, :3] = c
    for y in range(y0 + 7, y1 + 1, dy):
        row += 1
        for x in range(x0 + 2 + (row % 2) * (dx // 2), x1, dx):
            u, v = x + r.randint(0, 2), y + r.randint(-1, 1)
            if not (v < H and m[v, min(W - 1, u)] and m[v - 5, max(0, u - 1)] and m[min(H - 1, v + 1), u]): continue
            kind, col = order(u, v, row); c = [rgb(q) for q in FCOL[col].split()]; px(u + 1, v + 1, SOIL[0]); px(u + 2, v + 1, SOIL[0]); px(u, v, GRASS[1]); px(u, v - 1, GRASS[2]); px(u - 1, v - 1, GRASS[3]); px(u + 1, v, GRASS[2]); px(u + 2, v - 1, GRASS[3]); px(u - 2, v - 2, GRASS[4])
            if kind == 'tulip':
                for i, j, k in ((-1, -5, 2), (1, -5, 1), (-1, -4, 2), (0, -4, 1), (1, -4, 1), (-1, -3, 1), (0, -3, 1), (1, -3, 0), (0, -2, 0)): px(u + i, v + j, c[k])
            elif kind == 'daisy':
                for i, j, k in ((0, -5, 2), (-1, -4, 2), (1, -4, 1), (-2, -3, 1), (2, -3, 1), (-1, -2, 1), (1, -2, 0), (0, -1, 0), (-1, -3, 2), (1, -3, 1)): px(u + i, v + j, c[k])
                px(u, v - 3, rgb('#ffc42c')); px(u, v - 4, rgb('#fff09a'))
            else:
                for j in range(2, 8): px(u, v - j, c[1 + (j % 2)]); px(u + 1, v - j + 1, c[j % 2]) if j < 7 else None


def flowerbed(a, m, order, seed=0, dx=6, dy=6):
    """Dark soil with a stone rim all the way round, full of flowers."""
    rim = ndi.binary_dilation(m, iterations=3) & ~m; shade(a, cast(rim | m, 4).astype(float), .8); a[ndi.binary_dilation(rim | m) & ~rim & ~m, :3] = INKC; yy, xx = np.indices(m.shape); j = (xx // 2 + yy // 2 * 3) % 5 == 0; a[rim, :3] = WARM[4]; a[rim & ~shift(rim, 1, 0), :3] = WARM[6]; a[rim & ~shift(rim, -1, 0), :3] = WARM[2]; a[rim & (((xx + yy * 2) % 9) == 0), :3] = WARM[1]
    n = noise(W, H, 4, seed + 50); a[m, :3] = np.array(SOIL, np.uint8)[np.where(n > .7, 3, np.where(n < .3, 1, 2))][m]; shade(a, (m & (cast(rim, 4))).astype(float), 1); plant(a, m, order, seed, dx, dy)


def cobbles(a, m, cx, cy, rx, ry, rp, seed=3, d2=92):
    """Round stones that fit together."""
    r = np.random.RandomState(seed); pts = []
    for _ in range(int(rx * ry * 1.1)):
        t = r.rand() * TAU; q = np.sqrt(r.rand()) * 1.06; x, y = cx + q * rx * C_(t), cy + q * ry * S_(t)
        if all((x - u) ** 2 + ((y - v) * 1.35) ** 2 > d2 for u, v in pts): pts.append((x, y))
    pts = np.array(pts); ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; sy, sx = np.mgrid[y0:y1, x0:x1]; o, two = cKDTree(pts * (1, 1.35)).query(np.stack([sx, sy * 1.35], -1), k=2); near = two[..., 0]; gap = o[..., 1] - o[..., 0]
    k = r.choice([-1, 0, 0, 0, 1], len(pts))[near] + 3; lx = (sx - pts[near, 0]) + (sy - pts[near, 1]) * 1.35; k = k + (lx < -4.4) + (lx < -7.4) - (lx > 4) - (lx > 7); k[gap < 2.7] -= 1; k[gap < 1.6] = 0; sub = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]; sub[mm, :3] = np.array(rp, np.uint8)[np.clip(k, 0, 6)][mm]


@lru_cache(1)
def ground():
    a = blank(W, H); a[..., 3] = 255; yy, xx = np.mgrid[0:H, 0:W]; dm = dither(xx, yy); a[..., :3] = np.array(FL, np.uint8)[flagstones()]
    # moss in the joints
    mo = noise(W, H, 46, 21) * .6 + noise(W, H, 15, 22) * .4; joint = (a[..., :3] == FL[0]).all(-1); a[joint & (mo > .56), :3] = rgb('#4c7a54'); a[ndi.binary_dilation(joint) & ~joint & (mo + (dm - .5) * .16 > .66), :3] = rgb('#7a9c66')
    beds = {k: rbox(*v, 26) for k, v in BEDS.items()}; anybed = np.any(list(beds.values()), 0); d = np.hypot((xx - CX), (yy - (CY + 12)) * 1.45); e = np.hypot(xx - CX, (yy - 622) * 1.3)
    # the two main ways: lighter stones with a dark edge
    def way(m):
        c = a[m, :3].astype(int); a[m, :3] = np.clip(c + np.array([16, 14, 9]), 0, 255); ed = m & ~ndi.binary_erosion(m, iterations=4); a[ed, :3] = np.where((((xx + yy) // 9) % 2 == 0)[ed][:, None], np.array(FL[2]), np.array(FL[3])); a[m & ~ndi.binary_erosion(m), :3] = FL[0]; i4 = ndi.binary_erosion(m, iterations=4); a[i4 & ~ndi.binary_erosion(i4), :3] = FL[1]
    way((np.abs(xx - CX) < 36) & (yy > 80)); way((np.abs(yy - CY - 16) < 27) & (xx > 16) & (xx < W - 16))
    # places where stones are gone and grass grows: thicker than the floor, so it has an edge and a shadow
    hole = (ndi.gaussian_filter(noise(W, H, 34, 36) * .6 + noise(W, H, 16, 32) * .4, 3.4) > .672) & (yy > 112) & (yy < H - 30) & (xx > 32) & (xx < W - 32) & (d > 156) & (e > 74) & ~ndi.binary_dilation(anybed, iterations=16) & (np.abs(xx - CX) > 42); hole = ndi.binary_opening(hole, np.hypot(*np.mgrid[-6:7, -6:7]) < 6.4); lab, n_ = ndi.label(hole); size = np.bincount(lab.ravel()); hole &= size[lab] > 130; r = np.random.RandomState(14); ey, ex = np.where(hole & ~ndi.binary_erosion(hole))
    for i in r.permutation(len(ey))[:len(ey) // 3]:                                     # blades that hang over the edge, so the edge is soft
        for k, h_ in ((-1, 1), (0, r.randint(2, 4)), (1, 1)): hole[max(0, ey[i] - h_):ey[i] + 1, min(W - 1, max(0, ex[i] + k))] = True
    shade(a, cast(hole, 4).astype(float), .9); lawn(a, hole | beds['flowers'] | beds['trees'], 1); rim = hole & ~ndi.binary_erosion(hole); a[rim, :3] = GRASS[1]; a[hole & ~shift(hole, 1, 0), :3] = GRASS[5]; a[hole & ~shift(hole, -1, 0), :3] = GRASS[0]
    # --- garden 1: fountain in the middle, four flower beds, paths between
    g = beds['flowers']; fx, fy = 232, 246
    path = (disc(fx, fy, 78, 47) | (np.abs(xx - fx) < 17) & (yy > fy) & (yy < 334) | (np.abs(yy - fy) < 13) & (np.abs(xx - fx) < 142)); pin = path & (g | (np.abs(xx - fx) < 17) & (yy > 300)); shade(a, cast(pin, 3).astype(float) * g, .5); a[ndi.binary_dilation(pin, iterations=2) & g & ~pin, :3] = WARM[1]; cobbles(a, pin, fx, 252, 150, 86, WARM, 5, 110)
    KIND = {'flowers': None}
    def ring_order(cx, cy, rx, ry, cols, kinds):
        def o(u, v, row): q = max(abs(u - cx) / rx, abs(v - cy) / ry); i = 0 if q > .62 else 1 if q > .3 else 2; return kinds[i], cols[i]
        return o
    for i, (x0, y0) in enumerate(((82, 144), (308, 144), (82, 266), (308, 266))):
        w, h = 74, (62 if y0 < 200 else 38); m = rbox(x0, y0, x0 + w, y0 + h, 11); cols = (('white', 'pink', 'red'), ('blue', 'white', 'purple'), ('yellow', 'orange', 'red'), ('pink', 'white', 'yellow'))[i]; flowerbed(a, m, ring_order(x0 + w / 2, y0 + h / 2, w / 2, h / 2, cols, (('daisy', 'tulip', 'tulip'), ('spike', 'daisy', 'spike'), ('tulip', 'tulip', 'tulip'), ('tulip', 'daisy', 'daisy'))[i]), 3 + i)
    curb(a, g, WARM, (np.abs(xx - fx) < 19) & (yy > 300), seed=1)
    # --- garden 2: the old knight, one closed ring of flowers round him, and four trees
    g = beds['trees']; kx, ky = 792, 240; gap = (np.abs(xx - kx) < 15) & (yy > ky)
    path = disc(kx, ky, 56, 35) | gap & (yy < 334); pin = path & (g | gap & (yy > 300)); a[ndi.binary_dilation(pin, iterations=2) & g & ~pin, :3] = WARM[1]; cobbles(a, pin, kx, 262, 60, 76, WARM, 9, 110)
    ring = disc(kx, ky, 92, 58) & ~disc(kx, ky, 64, 41) & ~((np.abs(xx - kx) < 20) & (yy > ky)); flowerbed(a, ring, lambda u, v, row: (('tulip', 'red'), ('daisy', 'white'), ('tulip', 'yellow'), ('daisy', 'pink'), ('spike', 'purple'))[int((math.atan2((v - ky) * 1.55, u - kx) / TAU + 1) * 15 + .5) % 5], 21)
    for tx, ty, pink in ((668, 204, 1), (916, 204, 0), (664, 306, 0), (920, 306, 1)):                        # darker grass and fallen leaves under the trees
        sp = disc(tx, ty - 2, 40, 17) & g; tone(a, sp & ~ring, GRASS, -1); r = np.random.RandomState(tx + ty)
        for _ in range(46):
            t = r.rand() * TAU; q = np.sqrt(r.rand()); u, v = int(tx + C_(t) * q * 46), int(ty + S_(t) * q * 20)
            if v < H and u < W and g[v, u] and not ring[v, u]: a[v, u:u + 2, :3] = (PINK if pink else GRASS)[r.choice([4, 5, 6])]
    curb(a, g, WARM, (np.abs(xx - kx) < 17) & (yy > 300), seed=2)
    # --- training place: sand, raked by hand, with footprints
    m = beds['training']; sand = ramp('8c5c3c a87850 c4946a d6ac80 e4c296 f0d6b0 fff0d4'); n = noise(W, H, 26, 41) * .6 + noise(W, H, 8, 42) * .4 + (dm - .5) * .07; a[m, :3] = np.array(sand, np.uint8)[np.where(n > .62, 4, np.where(n < .36, 2, 3))][m]
    rr = np.hypot(xx - 232, (yy - 604) * 1.5); q = rr.astype(int) % 11; rk = m & (noise(W, H, 30, 43) > .4); a[rk & (q == 0), :3] = sand[2]; a[rk & (q == 1), :3] = sand[5]; ln = m & (np.abs(rr - 118) < 2.4) & (noise(W, H, 9, 44) > .26); a[ln, :3] = sand[6]; a[shift(ln, 1, 0) & ~ln & m, :3] = sand[1]
    r = np.random.RandomState(31)
    for _ in range(26):
        x, y, t = r.randint(84, 380), r.randint(526, 686), r.rand() * TAU
        for k in range(5):
            u, v = int(x + C_(t) * k * 9 - S_(t) * (3 if k % 2 else -3)), int(y + S_(t) * k * 7 + C_(t) * (3 if k % 2 else -3))
            if m[min(H - 1, v + 2), min(W - 1, u + 2)] and m[v - 2, u - 2]: a[v:v + 2, u:u + 2, :3] = sand[1]; a[v + 2, u:u + 2, :3] = sand[5]
    curb(a, m, WOOD, L=30, seed=3)
    # --- farm: a dirt lane for the wagon, and tidy plots with real plants on both sides
    m = beds['farm']; n = noise(W, H, 5, 45); n2 = noise(W, H, 14, 46); DIRT = ramp('3c2430 5a3634 7a4e3c 946648 aa7c56 c0946a d8b088'); k = np.clip(3 + (n2 > .62) - (n2 < .36) + (n > .86) - (n < .12), 1, 5); a[m, :3] = np.array(DIRT, np.uint8)[k][m]; r = np.random.RandomState(12)
    for y0 in (606, 621):                                                              # wheel tracks, from the ramp to the end of the lane
        w = np.round(np.sin(xx / 21.0) * 1.1 + np.sin(xx / 8.0) * .5) + y0; t = m & (xx < 870) & (yy >= w) & (yy < w + 4) & (n < .9); a[t, :3] = DIRT[2]; a[t & (yy < w + 1), :3] = DIRT[1]; b_ = m & (xx < 870) & (yy == w + 4); a[b_, :3] = DIRT[5]; a[t & ((xx + 2) % 6 < 1) & (yy > w), :3] = DIRT[1]
    for _ in range(46):                                                                # small stones in the lane
        x, y = r.randint(634, 948), r.randint(592, 638); a[y, x:x + 2, :3] = DIRT[6]; a[y + 1, x:x + 3, :3] = DIRT[1]
    PK = ramp('5a1e14 8c3410 c4541c f07c28 ff9c48 ffc478 ffe8b8'); CB = ramp('135045 1f7a4c 3c9c54 66bc64 98d884 c8f0a8 eaffd0'); STEP = 22
    def plot(x0, y0, x1, rows):
        y1 = y0 + STEP * len(rows) + 2; q = 5; dx = np.maximum(np.maximum(x0 + q - xx, xx - (x1 - q)), 0); dy = np.maximum(np.maximum(y0 + q - yy, yy - (y1 - q)), 0); pm = np.hypot(dx, dy) < q + .4
        lip = shift(pm, 3, 0) & ~pm; shade(a, cast(pm | lip, 3).astype(float), .9); a[lip, :3] = SOIL[1]; a[ndi.binary_dilation(pm | lip) & ~(pm | lip), :3] = rgb('#3a1c24')
        row = (yy - y0) % STEP; k = np.where(row < 2, 1, np.where(row < 5, 2, np.where(row < 7, 5, np.where(row < 13, 4, np.where(row < 17, 3, np.where(row < 20, 2, 1)))))); k = np.clip(k + (n > .78) - (n < .2), 0, 6); a[pm, :3] = np.array(SOIL, np.uint8)[k][pm]; a[pm & ~shift(pm, 1, 0), :3] = SOIL[6]; a[pm & ~shift(pm, 0, 1), :3] = SOIL[5]
        for i, kind in enumerate(rows):
            y = y0 + i * STEP + 15; gap = (15, 19, 21, 13)[kind]; c = int((x1 - x0 - 14) // gap); x = (x0 + x1) // 2 - (c - 1) * gap // 2
            for q in range(c):
                u, v = x + q * gap, y + r.randint(0, 2); s = S7(24, 28, 6); hole = kind == 2 and r.rand() < .3
                if hole:                                                                 # this one is in the wagon now
                    for g in range(-5, 6): a[v - 1 + (abs(g) > 3):v + 3 - (abs(g) > 3), u + g, :3] = SOIL[0]
                    a[v + 3, u - 4:u + 5, :3] = SOIL[5]; continue
                if kind == 0: s.b(10, 21, 4, 3, PK, 1, 1.4); [s.c([(12, 21), (12 + e_, 21 - z)], 1.7, GRASS, r=.8, sep=False) for e_, z in ((-5, 5), (5, 5), (-2.4, 8), (2.6, 8), (0, 9))]
                elif kind == 1: s.e(12, 19, 8, 6, CB[:6] + [CB[5]], r=4); s.e(8, 18, 3.6, 4, CB, r=2.4); s.e(16, 18.6, 3.6, 4, CB, r=2.4); s.e(12, 17, 4.6, 4, CB[1:] + [CB[6]], r=3); s.dot(11, 15, CB[6], 2, 1)
                elif kind == 2: s.e(12, 19, 8, 6, PK, r=6); tone(s, box(s, 9, 12, 10, 26) | box(s, 14, 12, 15, 26), PK, -1); s.c([(12, 14), (13, 11)], 2.4, LEAF, r=1.1); s.c([(5, 23), (2, 24)], 1.6, GRASS, r=.8); s.e(20, 22, 2.6, 1.8, GRASS, r=1.4)
                else:                                                                    # corn: a tall plant with one ear
                    s.c([(12, 25), (12, 8)], 2.4, GRASS, r=1.1); [s.c([(12, h_), (12 + d_ * 4, h_ - 5), (12 + d_ * 7, h_ - 2)], [2.4, 2.2, 1.2], GRASS, r=1, sep=False) for d_, h_ in ((-1, 22), (1, 19), (-1, 15), (1, 12))]; s.c([(13.6, 15), (14.6, 9.6)], 3.6, GOLD, r=1.7); s.c([(12, 7), (11, 4)], 1.4, HAY_, r=.7); s.c([(12, 7), (13.6, 4)], 1.4, HAY_, r=.7)
                gm = shift(s.a[..., 3] > 0, 2, 3); vv, uu = v - 24, u - 12; reg = a[vv:vv + 28, uu:uu + 24]; reg[gm, :3] = (reg[gm, :3] * SH).astype(np.uint8); paste(a, outline(s.a, '#3a1c24'), uu, vv)
    HAY_ = ramp('5c3414 8c5a1c c08c28 e4b63c f8d45c ffea94 fffad0')
    plot(638, 521, 784, (3, 1, 0)); plot(800, 521, 947, (3, 0, 1)); plot(638, 641, 784, (2, 1)); plot(800, 641, 947, (0, 2))
    for u, v in ((654, 612), (752, 634)):                                              # two that fell off
        s = S7(24, 28, 6); s.e(12, 19, 8, 6.4, PK, r=6); tone(s, box(s, 9, 12, 10, 26) | box(s, 14, 12, 15, 26), PK, -1); s.c([(12, 14), (13.4, 11)], 2.4, LEAF, r=1.1); gm = shift(s.a[..., 3] > 0, 2, 3); reg = a[v - 25:v + 3, u - 12:u + 12]; reg[gm, :3] = (reg[gm, :3] * SH).astype(np.uint8); paste(a, outline(s.a, '#3a1c24'), u - 12, v - 25)
    curb(a, m, WOOD, L=30, seed=4)
    s = S7(24, 48, 6)                                                                  # boards over the edge, so the wagon can get out
    for i in range(4): s.b(2 + i * 5, 3 + (i % 2), 4.8, 41 - (i % 2) * 2, WOOD, .6, 1.4, bias=(.1, 0, .06, -.04)[i]); s.dot(4 + i * 5, 6, IRON[5]); s.dot(4 + i * 5, 40, IRON[5])
    s = s.done(); gm = shift(s[..., 3] > 0, 2, 2); reg = a[592:640, 613:637]; reg[gm, :3] = (reg[gm, :3] * SH).astype(np.uint8); paste(a, s, 613, 592)
    # the royal carpet from the gate. Slop is on it now
    cp = (np.abs(xx - CX) < 23) & (yy > 80) & (yy < 306); shade(a, cast(cp, 3).astype(float), .9); CP = ramp('4c1430 742038 98304a b03c52 c24c5e d86a74 f09a94'); wv = np.sin(yy / 9.0 + np.sin(xx / 13.0)) ; a[cp, :3] = np.array(CP, np.uint8)[np.where(wv > .72, 4, np.where(wv < -.82, 2, 3))][cp]
    a[cp & ((xx + yy) % 12 < 2) & (np.abs(xx - CX) < 16), :3] = CP[4]; a[cp & ((xx - yy) % 12 < 2) & (np.abs(xx - CX) < 16), :3] = CP[4]; ad = np.abs(xx - CX + .5); a[cp & (ad > 16.5), :3] = GOLD[3]; a[cp & (ad > 16.5) & ((yy // 3) % 3 == 0), :3] = GOLD[5]; a[cp & (ad > 19.5), :3] = CP[1]; a[cp & (ad > 21.5), :3] = CP[0]
    # round place in the middle: one step high, with a front and a shadow
    def disc_step(cx, cy, r0, ky_, hi): m = np.hypot(xx - cx, (yy - cy) * ky_) < r0; f = np.zeros_like(m); [np.logical_or(f, shift(m, k, 0), out=f) for k in range(1, hi + 1)]; return m, f & ~m
    disk, fr = disc_step(CX, CY + 12, 136, 1.45, 5); shade(a, cast(disk | fr, 8).astype(float), 1); a[ndi.binary_dilation(fr) & ~fr & ~disk, :3] = INKC; ang = np.arctan2((yy - CY - 12) * 1.45, xx - CX); seg = (ang / TAU * 44) % 1; a[fr, :3] = STONE[1]; a[fr & shift(disk, 1, 0), :3] = STONE[2]; a[fr & (seg < .1), :3] = STONE[0]
    outer = (d < 136) & (d >= 112); st = np.random.RandomState(6).choice([-1, 0, 0, 1], 44)[np.clip(((ang / TAU + 1) * 44).astype(int) % 44, 0, 43)]; lx = C_(-2.3) * np.cos(ang) + S_(-2.3) * np.sin(ang); k = 3 + st + (d > 131) * 1 - (d < 116) * 1; k = np.where(seg < .1, 0, np.where(seg < .16, k + 1, k)); a[outer, :3] = np.array(STONE, np.uint8)[np.clip(k, 0, 6)][outer]
    for q in range(4): w = outer & (np.abs(((ang - q * TAU / 4 - TAU / 8 + math.pi) % TAU) - math.pi) < .07) & (d > 117) & (d < 130); a[w, :3] = GOLD[3]; a[w & ~shift(w, 1, 0), :3] = GOLD[5]; a[w & ~shift(w, -1, 0), :3] = GOLD[2]
    inn = d < 112; cobbles(a, inn, CX, CY + 12, 112, 112 / 1.45, STONE, 7); a[(d >= 111) & (d < 113), :3] = STONE[0]; shade(a, ((d < 111) & (np.hypot(xx - CX - 4, (yy - CY - 12 - 3) * 1.45) > 111)).astype(float), .9)
    # a picture in the floor: the sword on a shield
    mx, my = CX, 622; fr = np.zeros_like(e, bool); a[e < 60, :3] = STONE[1]; a[e < 57, :3] = GOLD[3]; a[(e < 57) & (np.hypot(xx - mx + 2, (yy - my + 2) * 1.3) > 55.5) & (xx + yy > mx + my), :3] = GOLD[2]; a[(e < 57) & (np.hypot(xx - mx - 2, (yy - my - 2) * 1.3) > 55.5) & (xx + yy < mx + my), :3] = GOLD[5]
    a[e < 51, :3] = rgb('#566a9c'); tl = (e < 51) & ((np.arctan2((yy - my) * 1.3, xx - mx) / TAU * 16 % 1) < .5); a[tl, :3] = rgb('#6b80b0'); a[(e < 51) & (e > 49), :3] = STONE[0]; shade(a, ((e < 50) & (np.hypot(xx - mx - 3, (yy - my - 2.4) * 1.3) > 50)).astype(float), .9)
    s = S7(80, 70, 6); s.p([(38, 6), (42, 6), (44, 9), (44, 42), (36, 42), (36, 9)], IRON[2:] + [IRON[6]] * 2, r=2.4, sep=False); s.dot(40, 9, IRON[4], 1, 30); s.p([(26, 41), (54, 41), (54, 46), (26, 46)], GOLD, r=2, sep=False); s.p([(38, 46), (42, 46), (42, 60), (38, 60)], WOOD, r=2, sep=False); s.e(40, 62, 4, 4, GOLD, r=3, sep=False); em = outline(s.a[::-1], '#34426c'); pm = np.zeros((H, W), bool); pm[my - 36:my + 34, mx - 40:mx + 40] = em[..., 3] > 0; shade(a, cast(pm, 3).astype(float), .7); paste(a, em, mx - 40, my - 36); a[(e < 60) & (noise(W, H, 5, 61) > .84), :3] = FL[2]
    # small stones and leaves that lie around
    r = np.random.RandomState(77)
    for _ in range(420):
        x, y = r.randint(30, W - 30), r.randint(116, H - 30)
        if ndi_near(anybed, y, x) or d[y, x] < 146 or e[y, x] < 64 or cp[y, x]: continue
        if r.rand() < .5: a[y, x:x + 3, :3] = FL[4]; a[y - 1, x:x + 2, :3] = FL[6]; a[y + 1, x + 1:x + 4, :3] = FL[0]
        else: c = (GRASS, PINK, GOLD)[r.randint(3)]; a[y, x:x + 2, :3] = c[4]; a[y - 1, x + 1, :3] = c[5]; a[y + 1, x + 1:x + 3, :3] = FL[1]
    walls(a); return a


def ndi_near(m, y, x): return m[max(0, y - 12):y + 13, max(0, x - 12):x + 13].any()


def brickwall(a, x0, y0, x1, y1, base=3, seed=1, bw=17, bh=9, rp=STONE):
    r = np.random.RandomState(seed); pal = np.array(rp, np.uint8)
    for row, y in enumerate(range(y0, y1, bh)):
        x = x0 - (row % 2) * (bw // 2) - r.randint(0, 3)
        while x < x1:
            w = bw + r.randint(-3, 4); xa, xb, yb = max(x, x0), min(x + w, x1), min(y + bh, y1); k = base + r.choice([-1, 0, 0, 0, 1])
            if xb > xa:
                a[y:yb, xa:xb, :3] = pal[k]; a[y, xa:xb, :3] = pal[min(6, k + 1)]; a[y:yb, xa, :3] = pal[min(6, k + 1)] if xa == x else pal[k]; a[yb - 1, xa:xb, :3] = pal[max(0, k - 2)]; a[yb - 2, xa + 1:xb, :3] = pal[max(0, k - 1)]
                if xb == x + w: a[y:yb, xb - 1, :3] = pal[max(0, k - 2)]
                if r.rand() < .25 and xb - xa > 8: v = min(y1 - 1, y + r.randint(2, bh - 3)); a[v, xa + 3:xa + 3 + r.randint(2, 6), :3] = pal[max(0, k - 1)]
            x += w


def tower_sprite():
    s = S7(104, 138, 4); cx = 52; tx = bricktex(8, 9, 10, 4)
    cyl(s, cx, 44, 122, 41, STONE, 11, tx); cyl(s, cx, 114, 124, lambda v: 42 + v * 2, STONE, 11, bricktex(1, 6, 9, 2), bias=.04)
    for k in range(11):                                                                 # small stone arms under the walkway
        t = -math.pi / 2 + (k + .5) / 11 * math.pi; u, w = S_(t), max(.25, C_(t)); s.b(cx + u * 43 - 3.4 * w, 42 + C_(t) * 11, 6.8 * w, 9, STONE, 1, 1.6, bias=-u * .24)
    tone(s, box(s, 0, 50, 104, 56), STONE, -1); s.e(cx, 32, 47, 12, STONE, r=3); s.e(cx, 32, 41, 9, [STONE[0], STONE[0], STONE[1], STONE[1], STONE[1], STONE[2], STONE[2]], r=4, sep=False)
    for k in range(7): t = math.pi + (k + .5) / 7 * math.pi; s.b(cx + C_(t) * 43 - 4.5, 32 + S_(t) * 10 - 11, 9, 12, STONE, 1, 1.6, bias=-.16)
    cyl(s, cx, 31, 44, 47.5, STONE, 11, bricktex(1, 8, 12, 8), bias=.06)
    for k in range(7):
        t = (k + .5) / 7 * math.pi; w = max(.34, S_(t)); s.b(cx + C_(t) * -44 - 6 * w, 20 + S_(t) * 11, 12 * w, 13, STONE, 1, 2, bias=C_(t) * .2)
    s.f(s.m_poly([(cx - 9, 98), (cx - 9, 78), (cx - 5, 71), (cx, 68), (cx + 5, 71), (cx + 9, 78), (cx + 9, 98)]), STONE, 2, bias=.12); s.f(s.m_poly([(cx - 5, 95), (cx - 5, 79), (cx, 73), (cx + 5, 79), (cx + 5, 95)]), FIRE[1:] + [FIRE[6]], 5, sep=False); s.dot(cx, 74, WOOD[1], 1, 21); s.dot(cx - 5, 84, WOOD[1], 10, 1); s.b(cx - 11, 96, 22, 4, STONE, 1, 1.4, bias=.1); tone(s, box(s, cx - 11, 100, cx + 11, 104), STONE, -1)
    m = np.zeros((s.h, s.w), bool); yy, xx = np.indices(m.shape); r = np.random.RandomState(3)
    for x0, top, w in ((18, 74, 9), (28, 96, 11), (84, 88, 7)): m |= (np.abs(xx - x0 - np.sin(yy / 7) * 3) < w * (.35 + (yy - top) / 50)) & (yy > top) & (yy < 132)
    m &= s.a[..., 3] > 0; leaves(s, m, .62 - (xx - 52) / 52 * .3 + r.rand(*m.shape) * .1, LEAF, 5, step=(3.2, 2.7), small=True, spill=0); s.c([(cx + 22, 18), (cx + 22, 1)], 2, IRON, r=1); s.p([(cx + 23, 2), (cx + 41, 5), (cx + 33, 8), (cx + 40, 12), (cx + 23, 13)], TILE, r=2.4); tufts(s, [(12, 40, 135), (56, 92, 134)], 5); return s.done()


def walls(a):
    # back wall. Behind it: far roofs in the haze
    yy, xx = np.indices((H, W)); a[0:24, :, :3] = np.array(ramp('1c2a5a 24356c 2c417c 344c8a 3e5898'), np.uint8)[np.clip(yy[0:24] // 5, 0, 4)]
    for x, w, h in ((150, 40, 14), (206, 24, 18), (330, 56, 11), (420, 22, 18), (610, 26, 17), (700, 60, 12), (836, 26, 19)): a[24 - h:24, x:x + w, :3] = rgb('#1a2452'); a[24 - h, x:x + w, :3] = rgb('#4a62a8')
    brickwall(a, 0, 26, W, 84, 3, 3)
    for x in range(-6, W, 30):                                                          # battlements: front, lit top, dark side
        xa, xb = max(0, x), min(W, x + 20)
        if xb <= xa: continue
        brickwall(a, xa, 9, xb, 27, 3, x + 50, 11, 8); a[7:10, xa:xb, :3] = STONE[5]; a[10, xa:xb, :3] = STONE[2]; a[6, xa:xb, :3] = INKC; a[6:27, xa, :3] = INKC; a[6:27, xb - 1, :3] = INKC; a[9:27, max(xa, xb - 4):xb - 1, :3] = STONE[1]
    a[26:31, :, :3] = STONE[4]; a[26, :, :3] = STONE[6]; a[30, :, :3] = STONE[2]; a[31, :, :3] = INKC; v = np.zeros((H, W)); v[32:40] = 1; v[40:44] = .5; shade(a, v, .9)
    a[76:84, :, :3] = STONE[3]; a[76, :, :3] = STONE[5]; a[83, :, :3] = STONE[1]; a[77:83, ::23, :3] = STONE[1]; a[84, :, :3] = INKC
    # ivy that hangs from the top
    m = np.zeros((90, W), bool); n1 = noise(W, 90, 26, 15); n2 = noise(W, 90, 7, 16); y9, x9 = np.indices((90, W)); m = (y9 > 30) & (y9 < 32 + np.clip((n1[40][None, :] - .52) * 150, 0, 48) * (.7 + n2[60][None, :] * .6)) & (np.abs(x9 - CX) > 62); s = S7(W, 90, 1); s.a = a[:90].copy(); shade(s.a, cast(m, 4).astype(float) * (y9 < 84), 1); leaves(s, m, .66 - (y9 - 30) / 90 + n2 * .16 - .08, LEAF, 5, step=(3.4, 2.9), small=True); a[:90] = s.a
    for x in (90, 210, 330, 694, 814, 934):                                              # windows with warm light, in a stone frame
        g = S7(28, 40, 6); g.f(g.m_poly([(2, 37), (2, 14), (6, 6), (14, 2), (22, 6), (26, 14), (26, 37)]), STONE, 2.6, bias=.1); g.f(g.m_poly([(6, 35), (6, 15), (9, 9), (14, 6), (19, 9), (22, 15), (22, 35)]), FIRE[1:] + [FIRE[6]], 7, sep=False); g.dot(13.6, 6, WOOD[1], 1, 30); g.dot(6, 17, WOOD[1], 16, 1); g.dot(6, 26, WOOD[1], 16, 1); g.b(0.6, 34, 26.8, 4.4, STONE, 1, 1.6, bias=.14); sp = outline(pad(g.a, 1)); pm = np.zeros((H, W), bool); pm[32:32 + 42, x - 15:x + 15] = sp[..., 3] > 0; shade(a, cast(pm, 5).astype(float) * (yy < 84), 1); paste(a, sp, x - 15, 32)
    for x in (30, 150, 270, 390, 634, 754, 874, 994):                                    # pillars that come out of the wall
        if x < 60 or x > W - 60: continue
        pm = (np.abs(xx - x) < 9) & (yy > 36) & (yy < 90); shade(a, cast(pm, 9, .3).astype(float) * (yy < 86), 1); brickwall(a, x - 9, 38, x + 9, 90, 4, x, 18, 9); a[38:90, x + 5:x + 9, :3] = np.array(STONE, np.uint8)[2]; a[36:41, x - 11:x + 11, :3] = STONE[5]; a[40, x - 11:x + 11, :3] = STONE[2]; a[35, x - 11:x + 11, :3] = INKC; a[41:90, x - 10, :3] = INKC; a[41:90, x + 9, :3] = INKC; a[84:90, x - 12:x + 12, :3] = STONE[4]; a[84, x - 12:x + 12, :3] = STONE[5]; a[89, x - 12:x + 12, :3] = STONE[1]; a[90, x - 12:x + 12, :3] = INKC
        b = S7(26, 48, 6); b.c([(2.6, 4), (23.4, 4)], 3, GOLD, r=1.4); RB = ramp('5a1a14 8c2a18 b83c1c e8582a ff7e44 ffae74 ffdcb0'); m = b.p([(5, 5), (21, 5), (21, 41), (13, 34), (5, 41)], RB, r=2)
        for u, q in ((8, -1), (12, 1), (16, -1), (18, 1)): tone(b, box(b, u, 6, u + 1, 42), RB, q)
        b.map(".www.\nwwwww\nwkwkw\nwwwww\n.www.\n.wkw.", {'w': '#fff0d4', 'k': RB[0]}, 11, 12); sp = b.done(); pm = np.zeros((H, W), bool); pm[42:90, x - 13:x + 13] = sp[..., 3] > 0; shade(a, cast(pm, 4).astype(float) * (yy < 88), .9); paste(a, sp, x - 13, 42)
    # gate: big arch stones, iron bars, slop drips
    g = S7(116, 96, 4); g.b(6, 2, 104, 92, STONE, 28, 5); IN = ramp('0a0618 120c26 1a1232 22183e 2c204c 382a5c 46366e')
    for k in range(13): t = math.pi + (k + .5) / 13 * math.pi; q = [(58 + C_(t + e_) * rr_, 50 + S_(t + e_) * rr_ * .98) for e_, rr_ in ((-.115, 34), (-.115, 47), (.115, 47), (.115, 34))]; g.p(q, STONE, r=2.4, bias=.1)
    for y in range(50, 92, 10): g.b(10, y, 14, 10, STONE, 1, 1.8, bias=.08); g.b(92, y, 14, 10, STONE, 1, 1.8, bias=-.08)
    g.p([(54, 2), (62, 2), (64, 17), (52, 17)], GOLD, r=2.6); g.f(g.m_poly([(25, 95), (25, 48), (30, 32), (42, 21), (58, 17), (74, 21), (86, 32), (91, 48), (91, 95)]), IN, 10)
    for x in range(31, 90, 9): g.c([(x, 20 + abs(x - 58) * .5), (x, 56)], 2.8, IRON, r=1.4, sep=False); g.p([(x - 2.2, 55), (x + 2.2, 55), (x, 62)], IRON, r=1.2, sep=False)
    for y in (33, 46): g.c([(28, y), (88, y)], 2.8, IRON, r=1.4, sep=False)
    tone(g, box(g, 25, 17, 91, 34), IRON, -1); g.ell(58, 90, 31, 6, 'slop', r=4)
    for x, L in ((30, 20), (40, 12), (53, 28), (67, 15), (80, 24), (87, 12)): y0 = 15 + abs(x - 58) * .5; g.cap([(x, y0), (x, y0 + 2 + L)], [5.4, 3.2], 'slop', r=2.6)
    sp = outline(g.done()); pm = np.zeros((H, W), bool); pm[0:96, CX - 58:CX + 58] = sp[..., 3] > 0; shade(a, cast(pm, 8).astype(float), 1); paste(a, sp, CX - 58, -4)
    # the back wall throws a deep shadow on the floor
    v = np.zeros((H, W)); v[85:104] = 1; v[104:113] = .5; v[:, CX - 56:CX + 56] *= (yy[:, CX - 56:CX + 56] > 90); keep = a.copy(); shade(a, v, .85); pil = np.zeros((H, W), bool)
    for x in (150, 270, 390, 634, 754, 874): pil[85:91, x - 12:x + 12] = True
    a[pil] = keep[pil]
    # side walls and front wall from above: a walkway of stone, with battlements on both sides
    def topwall(x0, y0, x1, y1, down):
        sub = np.zeros((H, W), bool); sub[y0:y1, x0:x1] = True; brickwall(a, x0, y0, x1, y1, 2, x0 + 9, 14, 9); Ln = (y1 - y0) if down else (x1 - x0); mer = np.zeros((H, W), bool)
        for k in range(0, Ln, 24):
            for side in (0, 1):
                if down: xa = x0 + 1 if side == 0 else x1 - 8; ya = y0 + k; xb, yb = xa + 7, min(y1, ya + 14)
                else: ya = y0 + 1 if side == 0 else y1 - 8; xa = x0 + k; xb, yb = min(x1, xa + 15), ya + 7
                mer[ya:yb, xa:xb] = True
        shade(a, (cast(mer, 4) & sub).astype(float), 1); fr = shift(mer, 3, 0) & ~mer & sub; a[fr, :3] = STONE[1]; a[mer, :3] = STONE[4]; a[mer & ~shift(mer, 1, 0), :3] = STONE[6]; a[mer & ~shift(mer, 0, 1), :3] = STONE[5]; a[mer & ~shift(mer, -1, 0), :3] = STONE[2]; a[mer & ~shift(mer, 0, -1), :3] = STONE[3]
        if down: a[y0:y1, x0, :3] = INKC; a[y0:y1, x1 - 1, :3] = INKC
        else: a[y0, x0:x1, :3] = INKC; a[y1 - 1, x0:x1, :3] = INKC
    v = np.zeros((H, W)); v[84:, 22:36] = 1; v[84:, 36:42] = .5; shade(a, v, .85)
    topwall(0, 84, 22, H, True); topwall(W - 22, 84, W, H, True); topwall(0, H - 22, W, H, False); a[H - 23, 22:W - 22, :3] = INKC
    t = tower_sprite(); f = flip(t)                                                       # corner towers
    for sp, x in ((t, -6), (f, W - 98)): pm = np.zeros((H, W), bool); x0, x1 = max(0, x), min(W, x + 104); pm[0:138, x0:x1] = sp[:, x0 - x:x1 - x, 3] > 0; q = cast(pm, 26, .34) & (yy > 88); shade(a, q.astype(float), .95); paste(a, sp if sp is t else relight(f), x, 0)
    for x, y in ((-20, H - 74), (W - 66, H - 74)):                                         # two round ones in front, from above
        g = S7(90, 86, 4); g.e(45, 43, 40, 38, STONE, r=7); g.e(45, 45, 30, 28, [WOOD[0], WOOD[1], WOOD[2], WOOD[2], WOOD[3], WOOD[3], WOOD[4]], r=6)
        for k in range(18, 74, 7): tone(g, box(g, k, 10, k + 1, 80), WOOD, -1)
        g.b(38, 38, 14, 12, WOOD, 1, 1.6); g.dot(44, 43, IRON[5], 3, 2)
        for k in range(14): q = k * TAU / 14; g.e(45 + C_(q) * 35, 43 + S_(q) * 33, 5.2, 4.8, STONE, r=2.6)
        sp = g.done(); paste(a, sp, x, y)


def relight(sp):
    """A mirrored round tower has its light on the wrong side. Draw it again with only the leaves mirrored: simply use the first one."""
    return tower_sprite()


if __name__ == '__main__':
    g = ground(); Image.fromarray(g).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'ground.png')
