"""A small Super Nintendo style sound machine.
Short, low quality samples (BRR, like the real chip), soft gaussian pitch change, 32 kHz, and the famous echo with a filter."""
import numpy as np, os, math
from numba import njit
from scipy.signal import resample_poly, lfilter
SR = 32000; HERE = os.path.dirname(os.path.abspath(__file__)); BANK = os.path.join(HERE, 'bank.npz')
N_ = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pitch(s):
    p = N_[s[0]]; i = 1
    while s[i] in '#b': p += 1 if s[i] == '#' else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)

@njit(cache=True)
def brr(x):
    """The sound format of the console: 16 samples in 9 bytes. Gives a little grit."""
    n = len(x) // 16 * 16; out = np.zeros(n); p1 = 0.0; p2 = 0.0; F = ((0.0, 0.0), (15 / 16, 0.0), (61 / 32, -15 / 16), (115 / 64, -13 / 16))
    for b in range(0, n, 16):
        be = 1e30; bo = np.zeros(16)
        for f in range(4):
            if b == 0 and f: break
            for sh in range(13):
                a, c = p1, p2; e = 0.0; o = np.zeros(16); st = 2.0 ** sh / 2
                for i in range(16):
                    pr = a * F[f][0] + c * F[f][1]; q = min(7, max(-8, round((x[b + i] - pr) / st))); v = min(32767.0, max(-32768.0, pr + q * st)); e += (v - x[b + i]) ** 2; o[i] = v; c = a; a = v
                    if e > be: break
                if e < be: be = e; bo = o
        out[b:b + 16] = bo; p1 = bo[15]; p2 = bo[14]
    return out

@njit(cache=True)
def voice(out, x, start, step, n, a, d, s, sd, r, gate, vib, vrate, vdelay, bend):
    """One note: gaussian interpolation, envelope, vibrato. out is a mono bus."""
    pos = 0.0; m = len(x) - 3; env = 0.0; L = len(out)
    for i in range(n):
        t = i / 32000.0
        if t < a: env = t / a
        elif t < a + d: env = 1 - (1 - s) * (t - a) / d
        else: env = s * math.exp(-(t - a - d) * sd)
        if t > gate:
            env *= math.exp(-(t - gate) / r * 5)
            if t > gate + r: break
        k = int(pos)
        if k >= m: break
        f = pos - k; g0 = math.exp(-1.35 * (1 + f) ** 2); g1 = math.exp(-1.35 * f * f); g2 = math.exp(-1.35 * (1 - f) ** 2); g3 = math.exp(-1.35 * (2 - f) ** 2)
        v = (x[k] * g0 + x[k + 1] * g1 + x[k + 2] * g2 + x[k + 3] * g3) / (g0 + g1 + g2 + g3)
        if start + i < L: out[start + i] += v * env
        w = step
        if vib > 0 and t > vdelay: w *= 2 ** (vib * min(1.0, (t - vdelay) * 4) * math.sin(6.2831853 * vrate * t) / 1200)
        if bend != 0 and t < .09: w *= 2 ** (bend * (1 - t / .09) / 12)
        pos += w

# ---- instruments: preset, keys whose sample we keep (few, so it sounds stretched like the console), sample rate, envelope
#            bank prog keys          rate   a     d     s    fall  release vib
INST = dict(
    piano=   (0,   0, (50, 62, 74),  22050, .002, .1,  1.0, .9,   .15,  0),
    strings= (0,  48, (48, 60, 72),  16000, .06,  .1,  .9,  0,    .22,  9),
    slow=    (0,  49, (48, 60, 72),  16000, .16,  .1,  .95, 0,    .35,  9),
    brass=   (0,  61, (54, 65, 74),  22050, .012, .16, .74, .15,  .09,  11),
    trumpet= (0,  56, (64, 72, 80),  22050, .01,  .12, .8,  .1,   .08,  16),
    trombone=(0,  57, (48, 58),      16000, .015, .15, .78, .1,   .1,   8),
    horn=    (0,  60, (50, 62),      16000, .04,  .15, .85, 0,    .16,  8),
    flute=   (0,  73, (67, 74, 84),  22050, .025, .1,  .9,  0,    .1,   18),
    ocarina= (0,  79, (62, 76),      16000, .02,  .08, .92, 0,    .1,   16),
    oboe=    (0,  68, (67, 78),      22050, .02,  .1,  .85, 0,    .09,  14),
    harp=    (0,  46, (50, 61, 74),  22050, .002, .05, 1.0, 1.6,  .3,   0),
    pizz=    (0,  45, (50, 62, 74),  22050, .001, .05, 1.0, .8,   .2,   0),
    marimba= (0,  12, (56, 72),      22050, .001, .05, 1.0, .8,   .25,  0),
    glock=   (0,   9, (79, 90),      32000, .001, .05, 1.0, 1.5,  .4,   0),
    musicbox=(0,  10, (62, 74),      32000, .001, .05, 1.0, 1.4,  .4,   0),
    harpsi=  (0,   6, (50, 62, 74),  22050, .001, .05, 1.0, 1.8,  .1,   0),
    choir=   (0,  52, (50, 62, 70),  16000, .09,  .1,  .95, 0,    .3,   7),
    slap=    (0,  36, (33, 41),      16000, .002, .12, .8,  1.0,  .05,  0),
    bass=    (0,  33, (33, 41),      16000, .002, .12, .85, .8,   .06,  0),
    hit=     (0,  55, (62,),         22050, .001, .05, 1.0, 2.0,  .2,   0),
    timp=    (0,  47, (38, 45),      16000, .001, .05, 1.0, 1.2,  .5,   0),
    square=  (0,  80, (57, 69, 81),  32000, .004, .08, .7,  .2,   .05,  14))
DRUM = dict(kick=(16, 36), snare=(16, 38), snare2=(0, 40), hat=(0, 42), open=(0, 46), crash=(0, 49), ride=(0, 51), tomh=(16, 50), tomm=(16, 47), toml=(16, 43), tamb=(0, 54), taiko=(0, 87), tri=(0, 81), side=(0, 37), clap=(0, 39))
def build(sf2path):
    """Cut the samples we need out of the FluidR3 sound bank (MIT licence) and squeeze them into the console format."""
    import sys; sys.path.insert(0, HERE); from sf2 import SF2
    f = SF2(sf2path); out = {}; pcm = f.pcm.astype(np.float64)
    def cut(z, rate, sec):
        x = pcm[z['start']:z['end']]
        if z['loop']:
            a, b = z['ls'] - z['start'], z['le'] - z['start']; x = x[:b]; need = int(sec * z['rate']) - len(x)
            if need > 0: x = np.concatenate([x, np.resize(x[a:b], need)])
        x = x[:int(sec * z['rate'])]; g = math.gcd(rate, z['rate']); x = resample_poly(np.concatenate([x, np.zeros(64)]), rate // g, z['rate'] // g); x = x / np.abs(x).max() * 26000; q = brr(np.concatenate([np.zeros(16), x])); return (q / 32768).astype(np.float32)
    def zone(b, p, key):
        return [z for z in f.zones(b, p)[1] if z['lo'] <= key <= z['hi'] and z['vlo'] <= 100 <= z['vhi'] and z['typ'] != 2][0]
    for k, v in INST.items():
        for i, key in enumerate(v[2]):
            z = zone(v[0], v[1], key); root = z['root'] - (z['tune'] + z['corr']) / 100; out['%s|%d|%.3f|%d' % (k, key, root, v[3])] = cut(z, v[3], 5.0 if v[4] > .01 else 3.0)
    for k, (p, key) in DRUM.items():
        try: z = zone(128, p, key)
        except IndexError: z = zone(128, 0, key)
        z = dict(z, loop=0); out['drum|%s|0|22050' % k] = cut(z, 22050, 2.2)
    np.savez_compressed(BANK, **out); print(len(out), 'samples', os.path.getsize(BANK) // 1024, 'KB')
_S = None
def bank():
    global _S
    if _S is None:
        _S = {}; d = np.load(BANK)
        for k in d.files: a, b, c, r = k.split('|'); _S.setdefault(a, []).append((float(b) if a != 'drum' else b, float(c), int(r), d[k].astype(np.float64)))
    return _S

class Song:
    def __init__(s, bpm, beats, tail=3.0): s.spb = 60 / bpm; s.beats = beats; s.n = int((beats * s.spb + tail) * SR); s.tr = {}; s.log = []
    def track(s, name, inst, vol=.5, pan=0., echo=.3, gate=.92, **k): s.tr[name] = dict(inst=inst, vol=vol, pan=pan, echo=echo, gate=gate, bus=np.zeros(s.n), k=k); return name
    def note(s, tr, beat, dur, p, vel=.8, **k):
        T = s.tr[tr]; I = INST[T['inst']]; p = pitch(p) if isinstance(p, str) else p; z = min(bank()[T['inst']], key=lambda q: abs(q[0] - p)); step = 2 ** ((p - z[1]) / 12) * z[2] / SR; k = {**T['k'], **k}
        a, d, su, fall, rel, vib = I[4:]; a = k.get('a', a); rel = k.get('rel', rel); gate = max(.03, dur * s.spb * k.get('gate', T['gate'])); n = int((gate + rel) * SR) + 8; s.log.append((beat, dur, p, tr))
        b = np.zeros(n); voice(b, z[3], 0, step, n, a, d, su, fall, rel, gate, k.get('vib', vib) if dur * s.spb > .3 else 0, 5.6, .2, k.get('bend', 0)); i = int(round(beat * s.spb * SR)); m = min(n, s.n - i)
        if m > 0: T['bus'][i:i + m] += b[:m] * vel
    def drum(s, tr, beat, name, vel=.8, rate=1.):
        T = s.tr[tr]; z = [q for q in bank()['drum'] if q[0] == name][0]; n = int(2.2 * SR); b = np.zeros(n); voice(b, z[3], 0, z[2] / SR * rate, n, .001, .05, 1., 0., .05, 2.1, 0., 0., 0., 0.); i = int(round(beat * s.spb * SR)); m = min(n, s.n - i)
        if m > 0: T['bus'][i:i + m] += b[:m] * vel
    def seq(s, tr, beat, text, vel=.8, up=0, **k):
        """'D5:2 A4 - ...'  one step = an eighth. note:length. '-' is a rest. '+' joins notes of a chord. '!' is a loud note"""
        t = beat
        for w in text.split():
            if w == '|': continue
            q, _, l = w.partition(':'); l = float(l) / 2 if l else .5
            if q != '-':
                v = vel * (1.15 if '!' in q else 1)
                for p in q.replace('!', '').split('+'): s.note(tr, t, l, pitch(p) + up, v, **k)
            t += l
        return t
    def beat(s, tr, beat, **rows):
        """drums: one letter per sixteenth. x = normal, X = loud, o = soft"""
        for nm, r in rows.items():
            for i, c in enumerate(r.replace(' ', '')):
                if c != '.': s.drum(tr, beat + i / 4, nm, dict(x=.75, X=1., o=.42)[c])
    def mix(s, delay=.23, fb=.36, wet=.34, solo=None):
        L = np.zeros(s.n); R = np.zeros(s.n); eL = np.zeros(s.n); eR = np.zeros(s.n)
        for nm, T in s.tr.items():
            if solo and nm not in solo: continue
            l, r = math.cos((T['pan'] + 1) * math.pi / 4) * 1.414, math.sin((T['pan'] + 1) * math.pi / 4) * 1.414; b = T['bus'] * T['vol']; L += b * l; R += b * r; eL += b * l * T['echo']; eR += b * r * T['echo']
        # echo with a soft filter in the loop, and one side turned round: that is the wide console sound
        D = int(delay * SR); fir = np.array([.06, .14, .22, .24, .18, .1, .05, .01]); oL = np.zeros(s.n); oR = np.zeros(s.n); cL, cR = eL, eR; g = 1.
        for k in range(1, 9):
            cL = lfilter(fir, 1, cL); cR = lfilter(fir, 1, cR); i = D * k
            if i >= s.n: break
            oL[i:] += cL[:s.n - i] * g; oR[i:] += cR[:s.n - i] * g * (-1 if k % 2 else 1); g *= fb; cL, cR = cL * .6 + cR * .4, cR * .6 + cL * .4
        L += oL * wet * 2; R += oR * wet * 2; return np.stack([L, R])
def finish(x, peak=.89, drive=1.):
    x = x - x.mean(1, keepdims=True); b = np.array([1, -1.]); a = np.array([1, -.9955]); x = lfilter(b, a, x, axis=1); p = np.quantile(np.abs(x), .9995); x = np.tanh(x / p * .85 * drive) ; return x / np.abs(x).max() * peak
def save(x, path):
    import wave
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1).T * 32767).astype('<i2').tobytes())
