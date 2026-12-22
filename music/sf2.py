import numpy as np, struct
class SF2:
    """just enough of the SoundFont format: samples, presets with their zones"""
    def __init__(s, path):
        b = open(path, 'rb').read(); s.b = b; s.ch = {}; s.walk(12, len(b)); L = lambda k, n: [s.ch[k][i:i + n] for i in range(0, len(s.ch[k]), n)]
        s.pcm = np.frombuffer(s.ch['smpl'], '<i2'); nm = lambda x: x.split(b'\0')[0].decode('latin1')
        s.shdr = [(nm(r[:20]),) + struct.unpack('<IIIIIBbHH', r[20:46]) for r in L('shdr', 46)]
        s.phdr = [(nm(r[:20]),) + struct.unpack('<HHH', r[20:26]) for r in L('phdr', 38)]; s.inst = [(nm(r[:20]), struct.unpack('<H', r[20:22])[0]) for r in L('inst', 22)]
        bag = lambda k: [struct.unpack('<HH', r) for r in L(k, 4)]; gen = lambda k: [struct.unpack('<Hh', r) for r in L(k, 4)]; s.pbag, s.ibag, s.pgen, s.igen = bag('pbag'), bag('ibag'), gen('pgen'), gen('igen')
    def walk(s, i, e):
        while i + 8 <= e:
            k = s.b[i:i + 4].decode('latin1'); n = struct.unpack('<I', s.b[i + 4:i + 8])[0]
            if k == 'LIST': s.walk(i + 12, i + 8 + n)
            else: s.ch[k] = s.b[i + 8:i + 8 + n]
            i += 8 + n + (n & 1)
    def zones(s, bank, prog):
        out = []
        for p in range(len(s.phdr) - 1):
            if (s.phdr[p][2], s.phdr[p][1]) != (bank, prog): continue
            for z in range(s.phdr[p][3], s.phdr[p + 1][3]):
                g = dict(s.pgen[s.pbag[z][0]:s.pbag[z + 1][0]])
                if 41 not in g: continue
                i = g[41]
                for q in range(s.inst[i][1], s.inst[i + 1][1]):
                    h = dict(s.igen[s.ibag[q][0]:s.ibag[q + 1][0]])
                    if 53 not in h: continue
                    kr = h.get(43, 127 << 8) & 0xffff; vr = h.get(44, 127 << 8) & 0xffff; S = s.shdr[h[53]]; out.append(dict(inst=s.inst[i][0], name=S[0], lo=kr & 255, hi=kr >> 8, vlo=vr & 255, vhi=vr >> 8, root=h.get(58, S[6]) if h.get(58, -1) >= 0 else S[6], corr=S[7], tune=h.get(52, 0) + 100 * h.get(51, 0), rate=S[5], start=S[1], end=S[2], ls=S[3], le=S[4], loop=h.get(54, 0) & 1, typ=S[9]))
        return s.phdr[[(q[2], q[1]) for q in s.phdr].index((bank, prog))][0], out
