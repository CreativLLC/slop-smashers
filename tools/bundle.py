"""Makes the one-file version for the RetroArch core "jsgame" (handhelds, LaunchBox, 64-bit Linux): dist/SlopSmashers.jsgame
python3 tools/bundle.py"""
import re, os, json, shutil, base64, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; O = R + 'dist/jsgame/'; shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'assets'); os.makedirs(O + 'music')
files = re.findall(r'<script src="(src/[^"]+)"', open(R + 'index.html').read()); loops = {}
for k in ('title', 'play', 'boss', 'win', 'lose'):
    m = re.match(r'Music\.got\("(\w+)", (.*?), "(.*)"\);', open(R + 'music/game/%s.js' % k).read()); loops[k] = json.loads(m[2]); open(O + 'music/%s.mp3' % k, 'wb').write(base64.b64decode(m[3]))
head = "// Slop Smashers, packed by tools/bundle.py\nconst DEVICE = true, location = globalThis.location || { search: '' };\nwindow.SONG_FILES = %s;\n" % json.dumps(loops)
open(O + 'main.js', 'w').write(head + '\n'.join('// ==== ' + f + '\n' + open(R + f).read().replace("'use strict';\n", '', 1) for f in files))
for a in os.listdir(R + 'assets'): shutil.copy(R + 'assets/' + a, O + 'assets/')
open(O + 'package.json', 'w').write(json.dumps({'name': 'slop-smashers', 'version': '1.0.0', 'type': 'module', 'main': 'main.js', 'jsgame': {'width': 480, 'height': 360}}, indent=1)); open(O + 'Slop Smashers.jsg', 'w').write('')
z = R + 'dist/Slop Smashers.jsgame'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    for d, _, fs in os.walk(O):
        for a in fs:
            if not a.endswith('.jsg'): f.write(d + '/' + a, os.path.relpath(d + '/' + a, O))
print(z, os.path.getsize(z) // 1024, 'KB')
