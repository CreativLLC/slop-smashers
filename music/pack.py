"""Packs a song for the game: mp3 inside a .js file (so the game still opens with a double click), with an exact loop.
~/.local/share/kts-venv/bin/python -B pack.py [title play boss win lose]"""
import sys, os, subprocess, base64, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from songs import *
HERE = os.path.dirname(os.path.abspath(__file__))
def pack(k):
    s, a, n, m = SONGS[k](); x = finish(s.mix(**m)); q = s.spb * SR; EXTRA = 2.5
    # the file has the opening, the loop once, and 3 seconds more. The loop runs from 2.5 s after its start to 2.5 s after its end, so the echo of the end is already there
    y = x[:, :int((a + n) * q + (EXTRA + .6) * SR)] if n else x.copy()
    if not n: f = int(2 * SR); y[:, -f:] *= np.linspace(1, 0, f) ** 1.5
    w = '/tmp/ss-pack-%s' % k; save(y, w + '.wav'); subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', w + '.wav', '-b:a', '112k', '-map_metadata', '-1', w + '.mp3'], check=True); d = open(w + '.mp3', 'rb').read(); os.remove(w + '.wav'); os.remove(w + '.mp3')
    loop = [round(a * s.spb + EXTRA, 6), round((a + n) * s.spb + EXTRA, 6)] if n else None
    open(HERE + '/game/%s.js' % k, 'w').write('Music.got(%s, %s, "%s");\n' % (json.dumps(k), json.dumps(loop), base64.b64encode(d).decode())); print(k, len(d) // 1024, 'KB', loop)
for k in sys.argv[1:] or SONGS: pack(k)
