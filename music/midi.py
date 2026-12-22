"""Reads the small MIDI files that the recorder page makes. notes: [start s, length s, pitch, strength]"""
import sys
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
def name(p): return NAMES[p % 12] + str(p // 12 - 1)
def read(path):
    b = open(path, 'rb').read(); i = 22; end = i + int.from_bytes(b[18:22], 'big'); t = 0; run = 0; on = {}; out = []; ped = []
    while i < end:
        d = 0
        while True:
            c = b[i]; i += 1; d = d << 7 | c & 127
            if c < 128: break
        t += d; s = b[i]
        if s == 255:
            n = b[i + 2]; i += 3 + n; continue
        if s >= 128: run = s; i += 1
        k = run & 240
        if k in (0xC0, 0xD0): i += 1; continue
        p, v = b[i], b[i + 1]; i += 2
        if k == 0x90 and v: on[p] = (t, v)
        elif k in (0x80, 0x90) and p in on: s0, v0 = on.pop(p); out.append([s0 / 960, (t - s0) / 960, p, v0])
        elif k == 0xB0 and p == 64: ped.append((t / 960, v))
    for p, (s0, v0) in on.items(): out.append([s0 / 960, (t - s0) / 960, p, v0])
    return sorted(out), ped
if __name__ == '__main__':
    for f in sys.argv[1:]:
        n, ped = read(f); print('==', f.split('/')[-1], len(n), 'notes', round(n[-1][0] + n[-1][1], 1), 's', 'pedal', len(ped)); print(' '.join('%.2f:%s/%.2f(%d)' % (s, name(p), l, v) for s, l, p, v in n))
