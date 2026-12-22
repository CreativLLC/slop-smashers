"""The little blacksmith: Andrew, small and chunky. Layers are put together in the game."""
import math
from lib import *

P = {'o': INK, 'L': R['hair'][4], 'H': R['hair'][3], 'h': R['hair'][2], 'd': R['hair'][1], 'D': R['hair'][0],
     'W': '#ffffff', 'E': '#1a3a78', 'e': '#120c20',
     'S': R['skin'][3], 's': R['skin'][2], 't': R['skin'][1], 'u': R['skin'][0], 'G': R['skin'][4],
     'B': R['beard'][3], 'b': R['beard'][2], 'n': R['beard'][1], 'N': R['beard'][0], 'A': R['beard'][4],
     'm': '#5a1420', 'T': '#fff6ea',
     'k': R['tee'][0], 'K': R['tee'][1], 'c': R['tee'][2], 'C': R['tee'][3], 'R': R['tee'][4],
     'g': R['olive'][3], 'f': R['olive'][2], 'v': R['olive'][1], 'V': R['olive'][0], 'y': R['olive'][4],
     'x': '#23233a', 'X': '#3c3c5a', 'w': '#f4f8ff', 'q': '#c8324a', 'z': '#d4d8ee', 'Z': '#8f95b8'}

HAIR = """
........HH...HHH.....
...HH..HLHH.HHLH..H..
..HLHHHLLHHHLLHHHHH..
.HHLLHHHHHHLLHHHHHhHH
.hHHHHHLHHHHHHHLHHHh.
hHHhHHLLHHhHHHLHHhHHH
hhhhhHHHHhhHHHHHhhHh.
.dhhdhhHhhdhhHhhdhhH.
hdddhddhhd.dhhd.dhhd.
.Ddtdd.dhd..dh...dhd.
...D.....d........d..
"""
# rows 7.. of the face sit under the hair fringe
FACE = """
...................
...................
...................
...................
...................
...ttsssssssss.....
..tttsSSSSSSSSSs...
..utssSSSSSSSSSS...
..uttsSSSSSSSSSS...
.ustsSSnnnSSSnnS...
sStssSSWeeSSSWeeS..
SstssSSWEeSSSWEeSs.
tsutsGSWEeSSSWEeSS.
.ttnbGSSSSSSsSSSs..
..NnbbSSSSSSttSSb..
..NnbbBBBBBBBBBBb..
..NnbbBBTTTTTTBBb..
...NnbbBBmmmmBBb...
...NNnbbBBBBBBbn...
....NNnnbbbbbnn....
"""
FACES = {
 'idle': {},
 'blink': {9: ".ustsSSSSSSSSSSS...", 10: "sStssSSSSSSSSSSSS..", 11: "SstssSSSSSSSSSSSSs.", 12: "tsutsGSuuuSSSuuuSS."},
 'yell': {9: ".ustnnnSSSSSSSnn...", 10: "sStssSnnWSSSWnnSS..", 11: "SstssSSWEeSSWEeSSs.",
          15: "..NnbbBTTTTTTTTBb..", 16: "..NnbbBmmmmmmmmBb..", 17: "...NnbBmqqqqqmBb..."},
 'hurt': {9: ".ustsSnnSSSSSnnS...", 10: "sStssSWWWSSSWWWSS..", 11: "SstssSWeWSSSWeWSSs.", 12: "tsutsGWWWSSSWWWSSS.",
          15: "..NnbbBBTTTTTTBBb..", 16: "..NnbbBTmTmTmTBBb..", 17: "...NnbbBBBBBBBBb..."},
 'happy': {9: ".ustsSSSSSSSSSSS...", 10: "sStssSSeeeSSSeeeS..", 11: "SstssSeSSSeSeSSSes.", 12: "tsutsGSSSSSSSSSSSS.",
           15: "..NnbbBTTTTTTTTBb..", 16: "..NnbbBTTTTTTTTBb..", 17: "...NnbBmmqqqmmBb..."},
 'out': {9: ".ustsSeSeSSeSeSS...", 10: "sStssSSeSSSSeSSSS..", 11: "SstssSeSeSSeSeSSSs.", 12: "tsutsGSSSSSSSSSSSS.",
         15: "..NnbbBBBBBBBBBBb..", 16: "..NnbbBBmmmmmBBBb..", 17: "...NnbbBBqqqBBBb..."},
}


def head(face='idle'):
    rows = FACE.strip('\n').split('\n')
    for k, v in FACES[face].items():
        rows[k] = v
    a = pix('\n'.join(rows), P)
    a = pad(a, 2, 3, 3, 1)
    paste(a, pix(HAIR, P), 1, 1)
    return outline(a)


TORSO = """
...CCCCCCCCCC...
.CCccccccccccCR.
CccccccccccccccR
CcccKcwzzzwcccKR
KccKKcwewewccKcK
.KKKKczzwzzccKK.
...KKccwzwcccR..
...KKccccccccR..
...KkKccccccKR..
...kkkkkkkkkkk..
"""

# legs: cargo pants and dark sneakers with white soles. 18 wide, hip in the middle.
LEGS = {
 'idle': """
...vffffggffff....
...vfffggffffg....
..vvffggVVffffg...
..Vvffgg.Vvfffg...
..Vvffg..Vvfffg...
..xxXXx...xxXXx...
.xxXqXXx..xxqXXX..
.wwwwwwww.wwwwwwz.
""",
 'run0': """
...vffffggffff....
...vfffggfffffg...
..VvffgfVvfffffg..
.VvffgV..Vvfffffg.
xxffgV.....vfffXX.
xqXxV........xqXXw
wXXx.........xXXXw
.ww...........wwz.
""",
 'run1': """
...vffffggffff....
...vfffggfffffg...
...VvffgVvffffg...
..xVvffgV.vffffg..
.xXxvffV..Vvfffg..
.xqXxV.....xxXXx..
..wxX......xqXXXX.
...w.......wwwwwz.
""",
 'run2': """
...vffffggffff....
...vffffgffffg....
...Vvffffffffg....
...VVvffffffg.....
..xxxVvffffg......
.xqXXxVvfffg......
.wwwwxxxXXXx......
.....xqXXXXww.....
""",
 'run3': """
...vffffggffff....
...vfffgfffffg....
..VvffgfVvffffg...
.VvffffgVVvfffg...
VvffffV....vffXx..
xxXXx.......xqXXw.
xqXXX.......xXXww.
wwwww........ww...
""",
 'run4': """
...vffffggffff....
...vffffgffffg....
...vfffffVvfffg...
...Vffffg.Vvffgx..
...Vvfffg..VvxXXx.
....xxXXx...xqXxw.
....xqXXXx...xxw..
....wwwwwz....w...
""",
 'run5': """
...vffffggffff....
...vffffggfffg....
....vffffvffg.....
....VvffffgVg.....
....Vvffffgxx.....
.....xxXXxqXXx....
.....xqXXXwwww....
.....wwwwwz.......
""",
 'tuck': """
...vffffggffff....
..vvffffggfffffg..
..vfffggVvffffggg.
..VvfffgVVvfffggx.
...VvxXXx.VvxXXXw.
....xqXXw..xqXXww.
....wwww...wwww...
..................
""",
 'fall': """
...vffffggffff....
..vvfffggfffffg...
.vvfffgVVvfffffg..
VvfffV....Vvffffx.
xxffV......VvfXXx.
xqXx........xqXXw.
wXXw........xXww..
.ww..........w....
""",
 'slam': """
...vffffggffff....
.vvfffffgffffffg..
vvffffgVVvffffffg.
VvffV......VvffXx.
xxXx........xqXXXw
xqXXx.......wwwwww
wwwww.............
..................
""",
}


def torso():
    return outline(pad(pix(TORSO, P), 1))


def legs(name):
    return outline(pad(pix(LEGS[name], P), 1))


# ---- hammer and arms, drawn at many angles so nothing is ever a rotated bitmap ----
NA = 32


def hammer(i, n=NA, scale=1.0, size=56, glow=False):
    """Angle 0 points right. Pivot (the grip) is in the middle of the canvas."""
    s = Sprite(size, size); c = size / 2; a = i * 2 * math.pi / n; k = scale

    def T(pts): return rot([(c + x * k, c + y * k) for x, y in pts], a, c, c)
    s.cap(T([(-5, 0), (17, 0)]), 3.0 * k, 'wood', r=1.4 * k)
    s.cap(T([(-5, 0), (-3.6, 0)]), 4.2 * k, 'brass', r=1.6 * k)
    s.fill(s.m_poly(T([(-1.5, -2), (3, -2), (3, 2), (-1.5, 2)])), 'red', r=1.6 * k)
    # the head: a fat steel block with two brass bands
    s.fill(s.m_poly(T([(14, -9), (24, -9), (25, -8), (25, 8), (24, 9), (14, 9), (13, 8), (13, -8)])), 'steel', r=2.4 * k)
    for y in (-6.2, 4.2):
        s.fill(s.m_poly(T([(12.6, y), (25.4, y), (25.4, y + 2.0), (12.6, y + 2.0)])), 'ember', r=1.0 * k, sep=False)
    if k > 1.5:      # the giant one gets a star stamped on its cheek
        pts = []
        for j in range(10):
            rr = 4.4 if j % 2 == 0 else 1.9
            t = -math.pi / 2 + j * math.pi / 5
            pts.append((19 + rr * math.cos(t), rr * math.sin(t)))
        s.fill(s.m_poly(T(pts)), 'gold', r=1.2 * k)
    return s.done()


SWORD_LEN = (25, 31, 38, 47, 58)        # blade length for sword level 1 to 5


def sword(lv, i, n=NA):
    """The sword from the channel logo. It gets bigger, and then it gets silly. Angle 0 points right, the grip is in the middle."""
    L = SWORD_LEN[lv]; size = int(2 * (L + 14)); s = Sprite(size, size, 5); c = size / 2; a = i * 2 * math.pi / n; k = 1 + lv * .13
    def T(pts): return rot([(c + x, c + y) for x, y in pts], a, c, c)
    hw = (2.3, 3.0, 3.8, 4.9, 6.3)[lv]; x0 = 5.4 * k; tip = x0 + L
    steel = ['#2a3a6a', '#6a86c4', '#9fbbe8', '#d6e6ff', '#ffffff'] if lv < 4 else ['#0d5a66', '#2ab8b4', '#74f0e0', '#c8fff6', '#ffffff']
    if lv >= 3: s.fill(s.m_poly(T([(x0, -hw - 1.5), (tip - hw * 1.1, -hw - 1.5), (tip + 2.6, 0), (tip - hw * 1.1, hw + 1.5), (x0, hw + 1.5)])), 'gold', r=1.6)
    s.fill(s.m_poly(T([(x0, -hw), (tip - hw * 1.3, -hw), (tip, 0), (tip - hw * 1.3, hw), (x0, hw)])), steel, r=hw * .9, sep=lv >= 3)
    s.flat(s.m_poly(T([(x0 + 1, -hw * .16), (tip - hw * 2.2, -hw * .16), (tip - hw * 2.2, hw * .2), (x0 + 1, hw * .2)])), steel[1], .4)            # the groove
    if lv >= 2:
        for j in range(lv + 1): x = x0 + 5 + j * L * .15; s.fill(s.m_poly(T([(x - 1.7, 0), (x, -1.7), (x + 1.7, 0), (x, 1.7)])), 'teal' if lv < 4 else 'gold', r=1, sep=False)
    s.cap(T([(-4 * k, 0), (x0, 0)]), 2.8 * k, 'leather', r=1.3)
    g = 5.2 + lv * 1.5; gw = 2.8 + lv * .35
    s.cap(T([(x0 + lv * .8, -g), (x0 - .6, 0), (x0 + lv * .8, g)]), gw, 'brass' if lv < 2 else 'gold', r=1.6)
    s.ell(*T([(-5 * k, 0)])[0], 2.2 * k, 2.2 * k, 'brass' if lv < 2 else 'gold', r=2)
    if lv >= 1: s.ell(*T([(x0 - .2, 0)])[0], 1.5 + lv * .25, 1.5 + lv * .25, 'teal' if lv < 4 else 'red', r=1.4, sep=False)
    return s.done()


def arm(i, n=NA):
    """Shoulder in the middle, fist at the end. Bare forearm, black sleeve."""
    s = Sprite(26, 26); c = 13; a = i * 2 * math.pi / n
    def T(x, y=0): return rot([(c + x, c + y)], a, c, c)[0]
    s.cap([T(1), T(8)], 3.6, 'skin', r=1.8)
    s.cap([T(0), T(3)], [5.2, 4.8], R['tee'][1:] + [R['tee'][4]], r=2.2)
    s.ell(*T(9), 2.7, 2.7, 'skin', r=2.2)
    return s.done()


def player2(a):
    """Same guy, other colours: brown hair and beard, plum shirt, sandy pants."""
    m = {}
    for s, d in (('hair', '2a1420 4c2430 74383a a05a48 d08c60'), ('beard', '2a1018 4a1c22 70302a 984a34 c07044'),
                 ('tee', '2a0c34 5a1c5c 8c3080 c04ca0 f490d0'), ('olive', '4c3018 86602c c0954a e4c06c fff0a4')):
        for c1, c2 in zip(R[s], d.split()):
            m[c1] = c2
    m['#23233a'] = '#7a2430'; m['#3c3c5a'] = '#c84c3c'; m['#c8324a'] = '#ffe27a'
    return recolor(a, m)


def portrait():
    """Andrew's own portrait from the channel (brand/sprites-v9), used in text boxes."""
    import os
    im = np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref', 'status-portrait-art.png')).convert('RGBA'))
    im[..., 3] = np.where(im[..., 3] > 127, 255, 0); return im


def portrait2(a):
    """Player two: brown hair and beard, plum shirt. Shifted by colour family."""
    out = a.copy(); f = a[..., :3].astype(float); r, g, b = f[..., 0], f[..., 1], f[..., 2]; v = f.max(-1); s = v - f.min(-1); yy = np.indices(v.shape)[0]
    hair = (yy < 17) & (r > g) & (g > b) & (g > r * .62) & (g < r * .85) & (b < g * .72)
    beard = (r > 90) & (b < r * .32) & (g < r * .55)
    shirt = (v < 85) & (yy > 24) & (s < 30) & (v > 24)
    for m, t in ((hair, (.62, .5, .62)), (beard, (.62, .72, 1.3)), (shirt, None)):
        out[m, :3] = (f[m] * np.array(t) if t else np.stack([v[m] * 2.5 + 12, v[m] * .7, v[m] * 2.1 + 10], -1)).clip(0, 255)
    return out


def sprites(big=True):
    out = {}
    for f in FACES:
        out['head_' + f] = head(f)
    out['torso'] = torso()
    for l in LEGS:
        out['legs_' + l] = legs(l)
    for i in range(NA):
        out['arm_%d' % i] = arm(i)
    p2 = {('p2_' + k): player2(v) for k, v in out.items()}
    p1 = {('p1_' + k): v for k, v in out.items()}
    ham = {"hammer_%d" % i: hammer(i) for i in range(NA)}
    ham.update({'sword_%d_%d' % (l + 1, i): sword(l, i) for l in range(5) for i in range(NA)})
    big = {} if not big else {'mega_%d' % i: hammer(i, 16, 2.6, 144) for i in range(16)}
    big['p1_portrait'] = portrait(); big['p2_portrait'] = portrait2(big['p1_portrait']); big['cursor'] = hammer(0, 32, .55, 32)
    return {**p1, **p2, **ham, **big}


def compose(who='p1', face='idle', leg='idle', S=None, ham=26, armf=28, armb=30, w=72, h=72, headoff=(0, 0), hx=0, hy=0):
    """Preview of what the game does."""
    S = S or sprites(); a = blank(w, h); cx, base = w // 2, h - 8
    lg = S[who + '_legs_' + leg]; t = S[who + '_torso']; hd = S[who + '_head_' + face]
    ab, af, hm = S['%s_arm_%d' % (who, armb)], S['%s_arm_%d' % (who, armf)], S['hammer_%d' % ham]
    ty = base - 10 - 8
    ang = armf * 2 * math.pi / NA
    gx, gy = cx - 5 + 9 * math.cos(ang) + hx, ty + 4 + 9 * math.sin(ang) + hy
    paste(a, ab, cx + 6 - 13, ty + 3 - 13)
    paste(a, lg, cx - lg.shape[1] // 2, base - 9)
    paste(a, t, cx - t.shape[1] // 2, ty)
    paste(a, hd, cx - hd.shape[1] // 2 + 1 + headoff[0], ty - 20 + headoff[1])
    paste(a, hm, gx - 28, gy - 28)
    paste(a, af, cx - 5 - 13, ty + 4 - 13)
    return a


if __name__ == '__main__':
    import sys
    S = sprites(False)
    L = [compose('p1', S=S), compose('p1', 'yell', 'run0', S, 24, 26), compose('p1', 'happy', 'tuck', S, 22, 24),
         compose('p1', 'hurt', 'fall', S, 0, 0), compose('p1', 'out', 'slam', S, 6, 6), compose('p1', 'blink', 'idle', S),
         compose('p2', S=S), compose('p2', 'yell', 'run3', S, 24, 26)]
    sheet(L, '/tmp/ss/hero1.png', 5, 4); sheet([S['p1_portrait'], S['p2_portrait'], S['cursor']], '/tmp/ss/port.png', 8, 4)
    sheet([S['p1_legs_' + l] for l in LEGS] + [S['p1_torso']], '/tmp/ss/legs.png', 8, 6)
    sheet([S['hammer_%d' % i] for i in range(0, 32, 4)], '/tmp/ss/ham.png', 4, 8)
