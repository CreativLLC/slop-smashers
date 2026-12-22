"""Pixel art kit for Slop Smashers.

Two ways to draw, and both end on the same 1x pixel grid:
  pix()    a hand-placed pixel map (faces, small bodies)
  Sprite   shapes drawn at 8x, lit from the upper left like a clay model, then
           snapped to one pixel per cell and to a small colour ramp
No smoothing is left in the result: a pixel is one ramp colour or empty.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

SS = 8
INK = (20, 12, 30)          # outline: dark plum, softer than black on grass
LIGHT = np.array([-0.52, -0.66, 0.55]); LIGHT = LIGHT / np.linalg.norm(LIGHT)


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


R = {k: [rgb(c) for c in v.split()] for k, v in dict(
    skin='7a3b3a b9694f e59b6d f8c697 ffe6c4',
    plastic='6b2560 b04372 ea7687 ffab9c ffdcc9',
    hair='5e3420 98602a d29c3c f2ca5c fff2a8',
    beard='5c1e14 9c3614 d25420 f47e34 ffac5c',
    tee='0c0c18 1a1c2c 2b2f44 474e6b 7a86ac',
    olive='1c2c2c 32502f 557b39 82a84c b4d070',
    wood='3c2020 6b3a26 9e6034 cb8c4c eec07a',
    steel='1f2740 4f5d86 8d9bc0 c9d6ee f8fbff',
    gold='6a2c10 b8641a f0a01e ffd742 fff8bc',
    brass='4a2416 85501f bd8432 e8bc58 fff0a8',
    slop='3a1560 7a2bb0 c241da ff74d2 ffcaf2',
    banana='6a3f10 b8861a ecc628 ffea54 fffcc4',
    bruise='4c3018 7a5420 a8843a c8ac58 e0cc84',
    teal='0d3a40 1f8a86 4fe6d4 b8fff4 ffffff',
    stone='262b4c 48507e 7884b4 a9b4da dbe3f6',
    red='4c1026 961c34 e03a40 ff7258 ffb48c',
    ember='5a1a14 b03a1c ff6a30 ffa24a ffdc94',
    navy='10142c 1e2850 32457e 4f6cae 86a6dc',
    shirt='1c3a78 2f62b4 4f94e4 8cc6ff d4eeff',
    grey='22243a 474a66 777c98 a8aec4 dee2ee',
    white='6c6e96 a4a8cc d4d8ee f2f5ff ffffff',
    beige='5a4a44 96826c ccb894 ece0c0 fffbe8',
    green='0c3c34 16704a 34b05a 84e268 dcffa0',
    screen='0c1224 13203a 1b3050 2c4c74 4f7ca8',
    leather='301c1c 58302a 864c36 b4744a dca46c',
    plum='2a1440 4a2470 7440a4 a46cd4 d4a8f4',
    cream='8a5a4c c49a78 f0d4ac fff0d4 ffffff',
).items()}


# ---------- 1x pixel maps ----------
def pix(rows, pal):
    rows = [r for r in rows.strip('\n').split('\n')]
    w = max(len(r) for r in rows)
    a = np.zeros((len(rows), w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            if ch not in pal:
                raise KeyError('no colour for %r in row %d: %s' % (ch, y, r))
            a[y, x] = (*rgb(pal[ch]), 255)
    return a


def blank(w, h):
    return np.zeros((h, w, 4), np.uint8)


def paste(dst, src, x, y):
    """Hard paste (alpha is 0 or 255), clipped."""
    x, y = int(round(x)), int(round(y))
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3] > 0
    dst[y0:y1, x0:x1][m] = s[m]
    return dst


def outline(a, color=INK, diag=False):
    """Add a 1 px outline around everything opaque. The canvas must have room."""
    m = a[..., 3] > 0
    st = np.ones((3, 3), bool) if diag else ndi.generate_binary_structure(2, 1)
    ring = ndi.binary_dilation(m, st) & ~m
    a = a.copy()
    a[ring] = (*rgb(color), 255)
    return a


def pad(a, l, t=None, r=None, b=None):
    t = l if t is None else t; r = l if r is None else r; b = t if b is None else b
    return np.pad(a, ((t, b), (l, r), (0, 0)))


def crop(a):
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], xs.min(), ys.min()


def flip(a):
    return a[:, ::-1].copy()


def recolor(a, mapping):
    out = a.copy()
    for src, dst in mapping.items():
        m = (a[..., :3] == rgb(src)).all(-1) & (a[..., 3] > 0)
        out[m, :3] = rgb(dst)
    return out


def ramp_swap(a, pairs):
    m = {}
    for s, d in pairs:
        for c1, c2 in zip(R[s], R[d]):
            m[c1] = c2
    return recolor(a, m)


# ---------- shapes at 8x ----------
def rot(pts, ang, cx=0, cy=0):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


class Sprite:
    def __init__(self, w, h, ss=None):
        self.w, self.h = w, h
        self.ss = ss or (8 if w * h < 5000 else 4)
        self.a = blank(w, h)

    # masks -------------------------------------------------
    def _mask(self, fn):
        im = Image.new('L', (self.w * self.ss, self.h * self.ss), 0)
        fn(ImageDraw.Draw(im))
        return np.array(im) > 0

    def m_poly(self, pts):
        return self._mask(lambda d: d.polygon([(x * self.ss, y * self.ss) for x, y in pts], fill=1))

    def m_ell(self, cx, cy, rx, ry, ang=0):
        n = 48
        p = [(cx + rx * math.cos(t * 2 * math.pi / n), cy + ry * math.sin(t * 2 * math.pi / n)) for t in range(n)]
        return self.m_poly(rot(p, ang, cx, cy))

    def m_cap(self, pts, widths):
        """Tapered line through points; widths is one number or one per point."""
        if not hasattr(widths, '__len__'):
            widths = [widths] * len(pts)

        def f(d):
            for i, (x, y) in enumerate(pts):
                r = widths[i] / 2
                d.ellipse([(x - r) * self.ss, (y - r) * self.ss, (x + r) * self.ss, (y + r) * self.ss], fill=1)
                if i:
                    x0, y0 = pts[i - 1]; r0 = widths[i - 1] / 2
                    L = math.hypot(x - x0, y - y0) or 1
                    nx, ny = -(y - y0) / L, (x - x0) / L
                    d.polygon([((x0 + nx * r0) * self.ss, (y0 + ny * r0) * self.ss), ((x + nx * r) * self.ss, (y + ny * r) * self.ss),
                               ((x - nx * r) * self.ss, (y - ny * r) * self.ss), ((x0 - nx * r0) * self.ss, (y0 - ny * r0) * self.ss)], fill=1)
        return self._mask(f)

    def m_rrect(self, x, y, w, h, r=0, ang=0):
        if ang == 0:
            return self._mask(lambda d: d.rounded_rectangle([x * self.ss, y * self.ss, (x + w) * self.ss - 1, (y + h) * self.ss - 1], r * self.ss, fill=1))
        pts = [(x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r), (x + w - r, y + h), (x + r, y + h), (x, y + h - r), (x, y + r)]
        return self.m_poly(rot(pts, ang, x + w / 2, y + h / 2))

    # paint -------------------------------------------------
    def fill(self, mask, ramp, r=3.0, bias=0.0, sep=True, levels=None, gain=1.0, cover=0.5):
        """Light the mask as if it were clay with edges rounded over r pixels."""
        ramp = R[ramp] if isinstance(ramp, str) else [rgb(c) for c in ramp]
        if not mask.any():
            return np.zeros((self.h, self.w), bool)
        # work only in the box around the shape: much faster
        q = self.ss; ys, xs = np.where(mask.any(1))[0], np.where(mask.any(0))[0]
        y0, y1 = max(0, ys[0] // q - 1), min(self.h, ys[-1] // q + 2)
        x0, x1 = max(0, xs[0] // q - 1), min(self.w, xs[-1] // q + 2)
        box = Sprite.__new__(Sprite); box.w, box.h, box.ss = x1 - x0, y1 - y0, q
        box.a = self.a[y0:y1, x0:x1]
        got = box._fill(mask[y0 * q:y1 * q, x0 * q:x1 * q], ramp, r, bias, sep, levels, gain, cover)
        full = np.zeros((self.h, self.w), bool); full[y0:y1, x0:x1] = got
        return full

    def _fill(self, mask, ramp, r, bias, sep, levels, gain, cover):
        d = ndi.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1] / self.ss
        t = np.clip(d / r, 0, 1)
        hgt = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * r
        hgt = ndi.gaussian_filter(hgt, self.ss * 0.55)
        gy, gx = np.gradient(hgt, 1 / self.ss)
        n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        sh = (n @ LIGHT) * gain + bias
        lo = self._down(mask.astype(float))
        opaque = lo >= cover
        s = self._down(np.where(mask, sh, 0)) / np.maximum(lo, 1e-6)
        # flat facing the viewer gives 0.55: that is the main colour (index 2)
        edges = levels or [0.10, 0.36, 0.70, 0.90]
        idx = np.digitize(s, edges)
        idx = np.clip(idx, 0, len(ramp) - 1)
        idx = self._clean(idx, opaque)
        pal = np.array(ramp, np.uint8)
        if sep:                       # dark line where this shape sits on top of another one
            under = self.a[..., 3] > 0
            edge = ndi.binary_dilation(opaque) & ~opaque & under
            self.a[edge, :3] = pal[0]
        self.a[opaque, :3] = pal[idx[opaque]]
        self.a[opaque, 3] = 255
        return opaque

    def _down(self, m):
        return m.reshape(self.h, self.ss, self.w, self.ss).mean((1, 3))

    @staticmethod
    def _clean(idx, op):
        """Remove lonely pixels so the shading stays in clusters."""
        p = np.pad(idx, 1, constant_values=-1); o = np.pad(op, 1)
        nb = np.stack([np.roll(p, s, ax)[1:-1, 1:-1] for ax in (0, 1) for s in (1, -1)])
        no = np.stack([np.roll(o, s, ax)[1:-1, 1:-1] for ax in (0, 1) for s in (1, -1)])
        same = ((nb == idx) & no).any(0)
        lone = op & ~same & (no.sum(0) >= 3)
        med = np.sort(np.where(no, nb, 99), 0)
        k = no.sum(0) // 2
        pick = np.take_along_axis(med, np.clip(k, 0, 3)[None], 0)[0]
        return np.where(lone, pick, idx)

    def flat(self, mask, color, cover=0.5):
        op = self._down(mask.astype(float)) >= cover
        self.a[op] = (*rgb(color), 255)
        return op

    # shortcuts
    def poly(self, pts, ramp, r=3, **k): return self.fill(self.m_poly(pts), ramp, r, **k)
    def ell(self, cx, cy, rx, ry, ramp, r=None, ang=0, **k):
        return self.fill(self.m_ell(cx, cy, rx, ry, ang), ramp, r or min(rx, ry), **k)
    def cap(self, pts, widths, ramp, r=None, **k):
        mw = min(widths) if hasattr(widths, '__len__') else widths
        return self.fill(self.m_cap(pts, widths), ramp, r or max(1, mw / 2), **k)
    def rrect(self, x, y, w, h, ramp, rad=0, r=1.2, ang=0, **k):
        return self.fill(self.m_rrect(x, y, w, h, rad, ang), ramp, r, **k)

    # 1x details
    def dot(self, x, y, c, w=1, h=1):
        w, h = int(round(w)), int(round(h))
        x, y = int(round(x)), int(round(y))
        self.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*rgb(c), 255)

    def map(self, rows, pal, x, y):
        paste(self.a, pix(rows, pal), x, y); return self

    def done(self, color=INK, diag=False):
        return outline(self.a, color, diag)


def eye(s, x, y, r=2, look=(1, 0), white='#ffffff', pupil='#140c1e'):
    """A googly eye. r=2 is a 4x4 eye, r=3 is a 6x6 eye."""
    n = r * 2
    for j in range(n):
        for i in range(n):
            if (i in (0, n - 1)) and (j in (0, n - 1)):
                continue
            s.dot(x + i, y + j, white)
    px = x + r - 1 + look[0]; py = y + r - 1 + look[1]
    s.dot(px, py, pupil, 2, 2)
    if r > 2:
        s.dot(px, py, '#ffffff')


def dither(x, y):
    return ((np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16)[y % 4, x % 4]


# ---------- sheets for looking at the work ----------
def sheet(sprites, path, scale=6, cols=8, bg='#4fae52', gap=4):
    items = list(sprites.items()) if isinstance(sprites, dict) else [(str(i), s) for i, s in enumerate(sprites)]
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    W = max(sum(s.shape[1] + gap for _, s in r) for r in rows) + gap
    H = sum(max(s.shape[0] for _, s in r) + gap for r in rows) + gap
    im = Image.new('RGBA', (W, H), rgb(bg) + (255,))
    y = gap
    for r in rows:
        x = gap; mh = max(s.shape[0] for _, s in r)
        for _, s in r:
            si = Image.fromarray(s); im.alpha_composite(si, (x, y + mh - s.shape[0])); x += s.shape[1] + gap
        y += mh + gap
    im.resize((W * scale, H * scale), 0).convert('RGB').save(path)
