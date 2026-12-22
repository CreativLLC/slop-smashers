"""Makes the folder for the small engine: dist/native/game. python3 -B tools/native/pack.py   (sounds: run sounds.mjs first, it is done here if missing)"""
import re, os, json, shutil, base64, subprocess
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'; N = R + 'tools/native/'; O = R + 'dist/native/'; G = O + 'game/'; S = R + 'dist/sounds/'; shutil.rmtree(O, ignore_errors=True); os.makedirs(G + 'assets')
if not os.path.exists(S + 'sounds.pcm') or os.path.getmtime(S + 'sounds.pcm') < os.path.getmtime(R + 'src/audio.js'): subprocess.run(['node', N + 'sounds.mjs', S], check=True)
files = re.findall(r'<script src="(src/[^"]+)"', open(R + 'index.html').read()); loops = {}
def song(k):
    m = re.match(r'Music\.got\("(\w+)", (.*?), "(.*)"\);', open(R + 'music/game/%s.js' % k).read()); loops[k] = json.loads(m[2]); p = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-f', 'mp3', '-i', '-', '-f', 's16le', '-ar', '32000', '-ac', '2', G + k + '.pcm'], input=base64.b64decode(m[3]), check=True)
for k in ('title', 'play', 'boss', 'win', 'lose'): song(k)
shutil.copy(S + 'sounds.pcm', G); json.dump({'songs': loops, 'sounds': json.load(open(S + 'sounds.json'))}, open(G + 'sound.json', 'w'))
open(G + 'main.js', 'w').write("window.SONG_FILES = {};\n" + '\n'.join('// ==== ' + f + '\n' + open(R + f).read().replace("'use strict';\n", '', 1) for f in files) + '\n' + open(N + 'glue.js').read())
for a in os.listdir(R + 'assets'): shutil.copy(R + 'assets/' + a, G + 'assets/')
for a in ('run.js', 'addon.c'): shutil.copy(N + a, O)
print('dist/native', subprocess.run(['du', '-sh', O], capture_output=True, text=True).stdout.split()[0])
