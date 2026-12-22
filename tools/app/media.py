"""Pictures for LaunchBox and other menus: the logo without background, and the icon. ~/.local/share/kts-venv/bin/python -B tools/app/media.py <out>"""
import sys, re, json, os; from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'; O = sys.argv[1] + '/'; os.makedirs(O, exist_ok=True); t = open(R + 'src/atlas.js').read(); A = json.JSONDecoder().raw_decode(t, t.index('{', t.index('ATLAS')))[0]; S = Image.open(R + 'assets/atlas.png').convert('RGBA')
c = Image.new('RGBA', (320, 240))
def spr(n, x, y, ax, ay): s = A[n]; p = S.crop((s[0], s[1], s[0] + s[2], s[1] + s[3])); c.alpha_composite(p, (max(0, round(x + s[4] - ax)), max(0, round(y + s[5] - ay))))
spr('title_slop_0', 160, 0, 114, 0); spr('title_eyes_0', 180, 37, A['title_eyes_0'][6] / 2, A['title_eyes_0'][7] / 2); spr('title_sword', 138, 0, 20, 0); spr('title_smashers', 160, 64, A['title_smashers'][6] / 2, 0)
l = c.crop(c.getbbox()); l.resize((l.width * 4, l.height * 4), 0).save(O + 'logo.png'); print('logo', l.size)
# the icon: only the O with the eyes
import numpy as np; from scipy.ndimage import label, binary_dilation, binary_fill_holes
c = Image.new('RGBA', (320, 240)); spr('title_slop_0', 160, 0, 114, 0); a = np.array(c); r = a[..., :3].astype(int); body = (a[..., 3] > 0) & (r.max(2) > 90) & (r.min(2) < 170); L, n = label(body); k = L[20, 155:205]; k = np.bincount(k[k > 0]).argmax(); keep = binary_dilation(binary_fill_holes(L == k), iterations=2); a[~keep] = 0
c = Image.fromarray(a); spr('title_eyes_0', 180, 37, A['title_eyes_0'][6] / 2, A['title_eyes_0'][7] / 2); b = c.getbbox(); m = max(b[2] - b[0], b[3] - b[1]) + 2; q = Image.new('RGBA', (m, m)); q.paste(c.crop(b), ((m - b[2] + b[0]) // 2, (m - b[3] + b[1]) // 2)); q = q.resize((m * 4, m * 4), 0).resize((256, 256), Image.LANCZOS)
q.save(O + 'icon.png'); q.save(O + 'icon.ico', sizes=[(256, 256), (48, 48), (32, 32), (16, 16)])
