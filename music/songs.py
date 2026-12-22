"""The two songs. Every melody here is Andrew's, from music/takes. The chords, bass, drums and second voices are new.
One step in a text line = an eighth note."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from snes import *

def chords(s, tr, beat, text, vel=.6, **k):
    """'D4+F#4+A4:8 ...' long chords"""
    return s.seq(tr, beat, text, vel, **k)
def arp(s, tr, beat, bars, notes, order, step=.5, vel=.5, **k):
    """broken chords. notes: one chord for each bar (or two with /)"""
    for b in range(bars):
        ch = notes[b % len(notes)].split('/'); n = int(4 / step)
        for i in range(n):
            c = ch[i * len(ch) // n].split('+'); s.note(tr, beat + b * 4 + i * step, step * k.get('ring', 1.6), c[order[i % len(order)] % len(c)], vel * (1.12 if i % 4 == 0 else .92), **{q: v for q, v in k.items() if q != 'ring'})

# ================================================================ TITLE: D major, night, warm, then a parade
def title():
    B = 128; bar = lambda n: n * 4; s = Song(B, bar(4) + bar(60), 4)
    t = s.track
    t('lead', 'ocarina', .5, .08, .5, .93); t('lead2', 'trumpet', .66, .16, .4, .86); t('fl', 'flute', .34, .3, .55, .92); t('low', 'marimba', .42, -.3, .35, 1)
    t('str', 'strings', .30, -.22, .4, 1.0); t('cnt', 'horn', .42, -.36, .45, .97); t('harp', 'harp', .40, .36, .5, 1.); t('brs', 'brass', .5, -.1, .35, .8); t('box', 'glock', .26, .45, .6, 1.)
    t('bass', 'bass', .54, 0, .06, .88); t('pz', 'pizz', .34, .22, .35, 1.); t('timp', 'timp', .55, -.1, .3, 1.); t('dr', 'drum', .5, 0, .12); t('hh', 'drum', .36, .25, .1); t('sn', 'drum', .36, -.06, .26)
    # ---- opening: the "D D D - A - G - F#" call from title take 2
    for tr, up, v in (('brs', 0, .95), ('lead2', 0, .85)):
        s.seq(tr, bar(0), 'D5:1 D5:.5 D5:1 A4:1 G4:1 F#4:3.5', v, up); s.seq(tr, bar(1), 'D5:1 D5:.5 D5:1 A4:1 G4:1 F#4:1.5 A4:2', v, up); s.seq(tr, bar(2), 'D5:1 D5:.5 D5:1.5 A4:1 F#4:1 G4:1 E4:2', v, up); s.seq(tr, bar(3), 'D5:1 D5:.5 D5:1 A4:1 G4:1 F#4:1.5 E4:2', v, up)
    s.seq('brs', bar(0), 'A4:1 A4:.5 A4:1 F#4:1 D4:1 D4:3.5 | B4:1 B4:.5 B4:1 F#4:1 D4:1 D4:1.5 D4:2 | B4:1 B4:.5 B4:1.5 G4:1 D4:1 D4:1 B3:2 | A4:1 A4:.5 A4:1 E4:1 D4:1 D4:1.5 C#4:2', .6)
    chords(s, 'str', bar(0), 'D4+F#4+A4:8 D4+G4+B4:8 E4+G4+B4:8 D4+E4+A4:4 C#4+E4+A4:4', .8); s.seq('bass', bar(0), 'D2:3 D2:1 A2:2 F#2:2 G2:3 G2:1 D3:2 B2:2 E2:3 E2:1 B2:2 G2:2 A2:3 A2:1 A2:2 A2:2', .85)
    s.seq('timp', bar(0), 'D2:3 D2 A2:2 D2:2 G2:3 G2 D2:2 G2:2 E2:3 E2 B2:2 E2:2 A2 A2 A2 A2 A2 A2 A2 A2', .75)
    s.beat('dr', 0, crash='X...............'); s.beat('sn', bar(3), snare='..............oo')
    arp(s, 'harp', bar(0), 3, ['D4+F#4+A4+D5+F#5+A5', 'D4+G4+B4+D5+G5+B5', 'E4+G4+B4+E5+G5+B5'], [0, 1, 2, 3, 4, 5, 4, 3], .5, .5)
    s.seq('harp', bar(3), 'A3:.5 C#4:.5 E4:.5 G4:.5 A4:.5 C#5:.5 E5:.5 G5:.5 A5:.5 G5:.5 E5:.5 C#5:.5 A4:.5 B4:.5 C#5:.5 E5:.5', .5)

    def loop(o):
        a1, a2, b1, c1 = o, o + bar(4), o + bar(12), o + bar(22)
        # ---- his riff (title takes 6 and 7): two bars of riff, two bars of answer. Soft only once: more was too much of the same
        P = 'C#5 A4 G4 F#4 G4:2 E4:2 | C#5 A4 G4 F#4 G4 A4 E4:2 | A4 G4 F#4 G4 A4:2 F#4:2 | E4:2 D4:2 E4 F#4 E4 D4'; Q = 'C#5 A4 G4 F#4 A4:2 E4:2 | C#5 A4 G4 F#4 G4 A4 C#5:2 | A4 G4 F#4 G4 A4:2 F#4:2 | E4 F#4 A4:6'
        ch = ['G3+B3+D4+E4', 'A3+C#4+E4+A4', 'B3+D4+F#4+A4', 'G3+B3+D4+E4/A3+D4+E4+G4', 'A3+D4+F#4+A4', 'G3+A3+C#4+E4', 'A3+D4+F#4+A4', 'A3+C#4+E4+G4']; ro = ['G2', 'A2', 'B2', 'E2/A2', 'F#2', 'A2', 'D2', 'A2']
        pad = lambda cs: ' '.join('+'.join(q.split('+')[1:]) + ':%d' % (8 // len(c.split('/'))) for c in cs for q in c.split('/')); up2 = [c.replace('4', '5').replace('3', '4') for c in ch]
        s.seq('lead', a1, P, .82); s.seq('low', a1, 'E4:8 E4:8 D4:8 B3:4 A3:4', .7); s.seq('box', a1, P, .55, 12)
        arp(s, 'harp', a1, 4, ch[:4], [0, 1, 2, 3, 2, 1, 2, 3], .5, .52); chords(s, 'str', a1, pad(ch[:4]), .42, a=.25)
        for b in range(4):
            q = ro[b].split('/'); s.seq('bass', a1 + bar(b), '%s:3 %s:1 %s:4' % (q[0], q[0], q[-1]), .7); s.seq('pz', a1 + bar(b), '-:2 %s:2 -:2 %s:2' % ('+'.join(ch[b].split('/')[0].split('+')[1:3]), '+'.join(ch[b].split('/')[-1].split('+')[1:3])), .5)
            if b > 1: s.beat('hh', a1 + bar(b), tamb='....o.......o...')
        s.beat('sn', a1 + bar(3), snare='........o.o.xoxx')
        # ---- again, bigger: trumpet, a second voice on the horn, a light parade drum
        big = P + ' | ' + Q; s.seq('lead2', a2, big, .8); s.seq('fl', a2, big, .8, 12)
        s.seq('cnt', a2, 'B3:4 D4:4 | C#4:4 E4:4 | D4:4 F#4:4 | B3:4 A3:4 | D4:4 F#4:4 | C#4:2 E4:2 G4:4 | F#4:6 D4:2 | C#4:4 E4:2 G4:2', .85)
        chords(s, 'str', a2, pad(ch), .62); arp(s, 'harp', a2, 8, up2, [0, 1, 2, 3, 2, 1, 2, 3], .5, .34)
        for b in range(8):
            q = ro[b].split('/'); r, r2 = q[0], q[-1]; h = r2[:-1] + str(int(r2[-1]) + 1); s.seq('bass', a2 + bar(b), '%s:3 %s:1 %s:2 %s:2' % (r, r, h if pitch(h) < 48 else r2, r2), .82); s.beat('dr', a2 + bar(b), kick='x.....x.x.......'); s.beat('sn', a2 + bar(b), snare='....x..o....x.oo' if b % 4 < 3 else '....x..o..x.xoxx'); s.beat('hh', a2 + bar(b), hat='x.o.x.o.x.o.x.o.')
        s.beat('dr', a2, crash='x...............')
        # ---- his long tune: end of title take 7, note for note
        long = 'C#5 A4 G4 F#4 G4 A4 C#5:2 | A4 G4 F#4 G4 A4:2 F#4:2 | E4:2 D4:2 E4 F#4 E4 D4 | E4 F#4 A4:6 | D4 E4 F#4 D4 D4 E4 F#4:2 | D4 E4 F#4 G4 A4:2 F#4:2 | C#5!:2 C#5!:2 C#5!:2 C#5!:2 | C#5 A4 G4 F#4 A4:2 A4!:2 | G4:2 F#4:2 A4! A4! A4!:2 | D5!:8'
        s.seq('lead2', b1, long, .92); s.seq('fl', b1, long, .8, 12); s.seq('lead', b1, long, .55, 0)
        s.seq('cnt', b1, 'E4:4 E4:2 G4:2 | F#4:4 D4:4 | D4:4 B3:4 | C#4:4 E4:4 | B3:4 D4:4 | B3:4 D4:4 | E4:2 E4:2 E4:2 E4:2 | E4:4 F#4:4 | D4:2 D4:2 F#4 F#4 F#4:2 | F#4:8', .85)
        chords(s, 'str', b1, 'C#4+E4+G4:8 D4+F#4+A4:8 D4+F#4+B4:8 C#4+E4+A4:8 B3+D4+B4:8 D4+E4+G4:4 D4+F#4+A4:4 C#4+E4+A4:8 C#4+E4+G4:4 D4+F#4+A4:4 B3+D4+G4:2 A3+D4+F#4:2 D4+F#4+A4:4 D4+F#4+A4:8', .72)
        s.seq('bass', b1, 'A2:3 A2 A2:2 G2:2 | F#2:3 F#2 D2:2 F#2:2 | B2:3 B2 B2:2 F#2:2 | A2:3 A2 E2:2 A2:2 | G2:3 G2 G2:2 D2:2 | E2:3 E2 F#2:2 F#2:2 | A2:2 B2:2 C#3:2 E3:2 | A2:3 A2 D2:2 F#2:2 | G2:2 A2:2 D2 D2 D2:2 | D2:4 D2:2 -:2', .88)
        for b in range(10):
            if b not in (6, 8, 9): s.beat('dr', b1 + bar(b), kick='x.....x.x.x.....'); s.beat('sn', b1 + bar(b), snare='....x..o....x..o'); s.beat('hh', b1 + bar(b), hat='x.oox.oox.oox.oo', tamb='....o.......o...')
        s.beat('dr', b1 + bar(6), kick='x...x...x...x...'); s.beat('sn', b1 + bar(6), snare='o.o.o.o.x.x.xxxx'); s.seq('timp', b1 + bar(6), 'A2:2 A2:2 A2:2 A2:2 | A2:4 D2:4 | G2:2 A2:2 D2 D2 D2:2 | D2:4', .8)
        s.beat('dr', b1 + bar(8), kick='x...x...x.x.x...'); s.beat('sn', b1 + bar(8), snare='....x...x.x.x...'); s.beat('dr', b1 + bar(9), crash='X...............', kick='x...............'); s.beat('dr', b1, crash='x...............'); s.beat('sn', b1 + bar(9), snare='........o.o.o.oo', tomh='....x.x.........', tomm='........x.......')
        s.seq('brs', b1 + bar(6), 'A4+E4!:2 A4+E4!:2 A4+E4!:2 A4+E4!:2 -:16 F#4+D4 F#4+D4 F#4+D4:2 F#4+A4:6', .6); arp(s, 'harp', b1, 6, ['A4+C#5+E5+G5', 'A4+D5+F#5+A5', 'B4+D5+F#5+B5', 'A4+C#5+E5+A5', 'B4+D5+E5+B5', 'B4+D5+E5+G5/A4+D5+F#5+A5'], [0, 1, 2, 3, 2, 1, 2, 3], .5, .32)
        # ---- his D - C - D hits (title take 5), and the high answer
        hits = lambda n: ' '.join('%s:%s' % (n, l) for l in ('1.5', '1.5', '2', '1', '1', '1'))
        s.seq('brs', c1, hits('D4+A4+D5') + ' ' + hits('C4+G4+C5') + ' ' + hits('B3+G4+B4') + ' ' + hits('C#4+A4+C#5'), .95, gate=.7); s.seq('lead2', c1, hits('D5') + ' ' + hits('C5') + ' ' + hits('D5') + ' ' + hits('E5'), .6, gate=.7)
        s.seq('bass', c1, hits('D2') + ' ' + hits('C2') + ' ' + hits('G2') + ' ' + hits('A2'), .95, gate=.75)
        for b in range(4): s.beat('dr', c1 + bar(b), kick='x..x..x...x.x.x.'); s.beat('sn', c1 + bar(b), snare='....x.......x..o'); s.beat('hh', c1 + bar(b), hat='x.x.x.x.x.x.x.x.'); s.seq('timp', c1 + bar(b), hits(['D2', 'C2', 'G2', 'A2'][b]), .5)
        s.beat('dr', c1, crash='X...............')
        hi = 'F#5:1.5 G5:1.5 F#5 E5 D5 A4:2 | G4:1.5 F#4:1.5 E4 D4 E4 F#4 E4 | D4:3 E4 F#4:2 A4:2 | D5:1 D5:.5 D5:1 A4:1 G4:1 F#4:3.5'
        s.seq('lead2', c1 + bar(4), hi, .85); s.seq('fl', c1 + bar(4), hi, .85, 12); s.seq('lead', c1 + bar(4), hi, .5)
        s.seq('cnt', c1 + bar(4), 'D4:4 F#4:4 | E4:4 B3:4 | B3:3 B3 C#4:2 E4:2 | F#4:1 F#4:.5 F#4:1 D4:1 D4:1 D4:3.5', .85); chords(s, 'str', c1, 'D4+F#4+A4:8 E4+G4+C5:8 D4+G4+B4:8 C#4+E4+A4:8 D4+F#4+B4:8 D4+E4+G4:8 D4+E4+G4:4 C#4+E4+A4:4 D4+F#4+A4:8', .62)
        s.seq('bass', c1 + bar(4), 'G2:3 G2 G2:2 D2:2 | E2:3 E2 E2:2 B2:2 | A2:3 A2 A2:2 A2:2 | D2 D2:.5 D2:1 A2:1 F#2:1 D2:3.5', .88)
        for b in range(4, 7): s.beat('dr', c1 + bar(b), kick='x.....x.x.x.....'); s.beat('sn', c1 + bar(b), snare='....x..o....x..o' if b < 6 else '....x..ox.x.xxxx'); s.beat('hh', c1 + bar(b), hat='x.oox.oox.oox.oo')
        s.beat('dr', c1 + bar(7), kick='x.xx.x.x.x......', crash='x...............'); s.beat('sn', c1 + bar(7), snare='x.xx.x.x.x......'); arp(s, 'harp', c1 + bar(4), 3, ['G4+B4+D5+F#5', 'G4+B4+D5+E5', 'A4+D5+E5+G5/A4+C#5+E5+A5'], [0, 1, 2, 3, 2, 1, 2, 3], .5, .32); s.seq('harp', c1 + bar(7), 'D4:.5 F#4:.5 A4:.5 D5:.5 F#5:.5 A5:.5 D6:.5 A5:.5 F#5:.5 D5:.5 A4:.5 F#4:.5 D4:.5 F#4:.5 A4:.5 B4:.5', .45)
    loop(bar(4)); loop(bar(34)); return s, bar(4), bar(30), dict(delay=60 / B / 2, fb=.34, wet=.3)

# ================================================================ GAMEPLAY: D minor, quick
def play(B=146):
    bar = lambda n: n * 4; s = Song(B, bar(4) + bar(96), 4); t = s.track
    t('lead', 'trumpet', .78, .06, .32, .84); t('brs', 'brass', .5, -.14, .3, .8); t('tb', 'trombone', .46, -.2, .25, .84); t('sq', 'square', .10, .34, .4, .8); t('fl', 'flute', .36, .2, .5, .93)
    t('str', 'strings', .30, -.25, .35, 1.); t('cnt', 'strings', .34, .3, .4, .97); t('hs', 'harpsi', .20, .4, .3, .9); t('harp', 'harp', .44, -.3, .55, 1.); t('oc', 'ocarina', .42, .12, .55, .95); t('ch', 'choir', .30, 0, .45, 1.)
    t('bass', 'slap', .66, 0, .03, .8); t('timp', 'timp', .45, -.1, .25, 1.); t('hit', 'hit', .3, 0, .4, 1.); t('dr', 'drum', .5, 0, .06); t('hh', 'drum', .34, .28, .08); t('sn', 'drum', .46, -.05, .2)
    L6 = ('1.5', '1.5', '2', '1', '1', '1'); hits = lambda n: ' '.join('%s:%s' % (n, l) for l in L6)
    def drive(tr, at, roots, vel=.85):       # bass that never stops: low low high low
        for i, r in enumerate(roots):
            for q, x in enumerate(r.split('/')):
                h = x[:-1] + str(int(x[-1]) + 1); n = 8 // len(r.split('/')); s.seq(tr, at + bar(i) + q * n / 2, ' '.join([x, x, h, x, x, h, x, h][:n]), vel)
    def rock(at, n, fill=True, ride=False):
        for b in range(n):
            last = fill and b == n - 1; s.beat('dr', at + bar(b), kick='x..x..x.x.....x.' if b % 2 else 'x.....x.x..x....'); s.beat('sn', at + bar(b), snare='....X.......X...' if not last else '....X...x.xxxxxx'); s.beat('hh', at + bar(b), **({'ride': 'x...x...x...x...', 'hat': '..o...o...o...o.'} if ride else {'hat': 'x.oox.oox.oox.oo'}))
            if last: s.beat('dr', at + bar(b), tomh='........x.......', tomm='..........x.....', toml='............x.x.')
        s.beat('dr', at, crash='X...............')
    # ---- opening: his "x..x..x...x.x.x." hits (title take 5), falling down to the tune
    O = 0
    for i, (c, b_) in enumerate((('D4+F4+A4', 'D2'), ('C4+E4+G4', 'C2'), ('Bb3+D4+F4', 'Bb1'), ('A3+C#4+E4', 'A1'))): s.seq('brs', bar(i), hits(c), .8, gate=.6); s.seq('tb', bar(i), hits(c.split('+')[0]), .8, 0, gate=.6); s.seq('bass', bar(i), hits(b_), .95, gate=.7); s.beat('dr', bar(i), kick='x..x..x...x.x.x.'); s.seq('str', bar(i), c + ':8', .5 + i * .1)
    s.beat('hh', bar(1), hat='x.x.x.x.x.x.x.x.'); s.beat('hh', bar(2), hat='x.x.x.x.x.x.x.x.'); s.beat('hh', bar(3), hat='xoxoxoxoxoxoxoxo'); s.beat('sn', bar(2), snare='....x.......x...'); s.beat('sn', bar(3), snare='x.x.x.x.xxxxxxxx'); s.beat('dr', 0, crash='X...............'); s.seq('hit', 0, 'D4:8', .8)

    def loop(o):
        A1, A2, P2, A3, C, D = o, o + bar(8), o + bar(16), o + bar(28), o + bar(36), o + bar(44)
        # ---- his gameplay take, 8 bars, note for note. First low like he played it, then higher
        low = 'D3:2 A3:2 F3:2 D3:2 | A3:2 F3:2 D4:2 G4:2 | A4:2 F4:2 D4 F4 G4 F4 | E4:2 D4:2 A4:2 F4:2 | D3 F3 A3 D4 F4:2 G4:2 | A4:2 F4:2 D4:2 F4:2 | A4 F4 D4 F4 A4:2 G4 F4 | D4:2 D3:2 F3:2 D4:2'
        roots = ['D2', 'Bb1', 'F2', 'C2/D2', 'D2/D2', 'Bb1', 'G2/A2', 'D2']
        ch = ['D4+F4+A4:8', 'D4+F4:8', 'C4+F4+A4:8', 'C4+E4+G4:4 D4+F4+A4:4', 'D4+F4+A4:8', 'D4+F4:8', 'D4+G4+Bb4:4 C#4+E4+A4:4', 'D4+F4+A4:8']
        ar = ['D4+F4+A4+D5', 'D4+F4+Bb4+D5', 'C4+F4+A4+C5', 'C4+E4+G4+C5/D4+F4+A4+D5', 'D4+F4+A4+D5', 'D4+F4+Bb4+D5', 'D4+G4+Bb4+D5/C#4+E4+A4+C#5', 'D4+F4+A4+D5']
        stab = lambda at, v: [s.seq('str', at + bar(i), ' '.join('%s:%s' % (q.split(':')[0], l) for q in c.split() for l in (('1.5', '1.5', '1') if ':4' in q else ('1.5', '1.5', '2', '1.5', '1.5'))), v, gate=.55, a=.02, rel=.08) for i, c in enumerate(ch)]
        s.seq('tb', A1, low, .95); s.seq('lead', A1, low, .5, 0); s.seq('sq', A1, low, .8, 12); drive('bass', A1, roots); stab(A1, .5); rock(A1, 8); arp(s, 'hs', A1, 8, ar, [0, 2, 1, 3, 2, 1, 2, 3], .25, .55, ring=1)
        s.seq('lead', A2, low, .92, 12); s.seq('brs', A2, low, .8, 0); s.seq('sq', A2, low, .8, 12); drive('bass', A2, roots, .9); chords(s, 'str', A2, ' '.join(ch), .6); rock(A2, 8); arp(s, 'hs', A2, 8, ar, [0, 2, 1, 3, 2, 1, 2, 3], .25, .6, ring=1)
        s.seq('cnt', A2, 'F5:8 | D5:4 F5:4 | C5:4 A5:4 | G5:4 F5:4 | A5:4 F5:4 | F5:4 D6:4 | Bb5:4 C#6:4 | D6:6 -:2', .62)
        # ---- second part: title take 4, with the B natural that makes it sound old
        two = 'D4 D4 D4 D4 D4:2 D4:2 | F4:2 G4:2 A4:2 G4:2 | F4:2 D5:2 D5:2 D5:2 | C5 B4 A4 G4 A4:2 G4:2 | F4:2 G4:2 A4:2 G4:2 | F4 G4 A4 G4 F4:2 D4:2 | E4:2 F4:2 D4:4 | D4:4 -:4 | D4 D4 D4 D4 D4:2 D4:2 | G4:2 A4:2 G4:2 F4:2 | E4 D4 E4:2 F4:2 G4:2 | E4:4 D4:4'
        rt = ['D2', 'F2', 'Bb1', 'G2', 'F2/C2', 'Bb1', 'A1/D2', 'D2', 'Bb1', 'G2', 'C2', 'A1/D2']; c2 = ['D4+F4+A4:8', 'C4+F4+A4:8', 'D4+F4+Bb4:8', 'D4+G4+B4:8', 'C4+F4+A4:4 C4+E4+G4:4', 'D4+F4+Bb4:8', 'A3+C#4+A4:4 D4+F4+A4:4', 'D4+F4+A4:8', 'D4+F4+Bb4:8', 'Bb3+D4+G4:8', 'C4+G4+C5:8', 'C#4+E4+A4:4 D4+F4+A4:4']
        s.seq('fl', P2, two, .9, 12); s.seq('oc', P2, two, .7, 0); s.seq('brs', P2 + bar(8), ' '.join(two.split('|')[8:]), .75); drive('bass', P2, rt, .82); chords(s, 'str', P2, ' '.join(c2), .66); rock(P2, 8, True, True); rock(P2 + bar(8), 4)
        arp(s, 'harp', P2, 12, ['/'.join('+'.join(q.split(':')[0].split('+') + [q.split('+')[0][:-1] + '5']) for q in c.split()) for c in c2], [0, 1, 2, 3, 2, 1, 2, 3], .5, .42)
        s.seq('cnt', P2, 'A4:8 | C5:8 | Bb4:4 F5:4 | D5:8 | C5:4 E5:4 | F5:4 D5:4 | C#5:4 A4:4 | -:4 D5 F5 A5 D6 | F5:8 | D5:4 Bb4:4 | C5:8 | C#5:4 F5:4', .6)
        # ---- the tune again, everybody
        s.seq('lead', A3, low, .95, 12); s.seq('brs', A3, low, .85, 0); s.seq('tb', A3, low, .7, 0); s.seq('fl', A3, low, .6, 24 if False else 12); drive('bass', A3, roots, .92); stab(A3, .62); s.seq('ch', A3, ' '.join(ch), .7); rock(A3, 8); arp(s, 'hs', A3, 8, ar, [0, 2, 1, 3, 2, 1, 2, 3], .25, .6, ring=1)
        s.seq('cnt', A3, 'A5:4 F5:4 | F5:4 D5:4 | A5:4 C6:4 | G5:4 A5:4 | F5:4 A5:4 | D6:4 Bb5:4 | G5:4 E5:4 | F5:6 -:2', .55)
        # ---- a quiet place: title take 3. It ends on a bright D major, like his
        qt = 'D4 F4 A4 D5 E5 F5 G5:2 | F5 E5 D5:6 | D4 F4 A4 D5 F5 A5 G5 F5 | G5 F5 E5 D5 E5 F5:3 | E5:2 D5:2 E5:2 D5:2 | C5:4 A4:4 | E5:8 | D5:8'
        s.seq('harp', C, qt, .95); s.seq('oc', C, qt, .8); c3 = ['D4+F4+A4:8', 'D4+F4+Bb4:8', 'D4+F4+A4:8', 'C4+E4+G4:5 C4+F4+G4:3', 'D4+G4+B4:8', 'C4+F4+A4:8', 'D4+F4+A4:8', 'D4+F#4+A4:8']; chords(s, 'str', C, ' '.join(c3), .62, a=.15); s.seq('ch', C, ' '.join(c3), .45, a=.2)
        s.seq('bass', C, 'D2:6 A2:2 Bb1:6 F2:2 D2:6 A2:2 C2:6 G2:2 G2:6 D2:2 F2:6 C2:2 D2:6 A2:2 D2:4 F#2:2 A2:2', .8, gate=.95)
        for b in range(8): s.beat('dr', C + bar(b), kick='x.........x.....'); s.beat('sn', C + bar(b), side='........x.......'); s.beat('hh', C + bar(b), tamb='....o.......o...')
        s.beat('dr', C, crash='x...............'); s.beat('dr', C + bar(7), tomh='........x.x.....', toml='............x.xx')
        # ---- climb back: his hit rhythm again
        for i, (c, b_) in enumerate((('G3+Bb3+D4', 'G1'), ('A3+C#4+E4', 'A1'), ('Bb3+D4+F4', 'Bb1'), ('C4+E4+G4', 'C2'))):
            s.seq('brs', D + bar(i), hits(c), .7 + i * .08, 12 if i > 1 else 0, gate=.6); s.seq('tb', D + bar(i), hits(c.split('+')[0]), .8, gate=.6); s.seq('bass', D + bar(i), hits(b_), .95, gate=.7); s.beat('dr', D + bar(i), kick='x..x..x...x.x.x.'); s.beat('hh', D + bar(i), hat='x.x.x.x.x.x.x.x.'); s.seq('str', D + bar(i), c + ':8', .5 + i * .08, 12 if i > 1 else 0)
        s.beat('dr', D, crash='X...............'); s.beat('sn', D + bar(1), snare='....x.......x...'); s.beat('sn', D + bar(2), snare='....x.......x.x.'); s.beat('sn', D + bar(3), snare='x.x.x.x.xxxxxxxx'); s.seq('timp', D + bar(3), 'C2 C2 C2 C2 C2 C2 C2 C2', .7)
    loop(bar(4)); loop(bar(52)); return s, bar(4), bar(48), dict(delay=60 / B / 2, fb=.3, wet=.26)

# ================================================================ BOSS: D minor, heavy and a little silly
R6 = ('1', '1', '1', '1.5', '1.5', '2')      # his own rhythm: short short short long long longer. It is in all his boss and win takes
g6 = lambda t: ' '.join('%s:%s' % q for b in t.split('|') for q in zip(b.split(), R6))
def boss():
    B = 152; bar = lambda n: n * 4; s = Song(B, bar(4) + bar(64), 4); t = s.track
    t('lead', 'trumpet', .72, .08, .3, .84); t('brs', 'brass', .5, -.14, .28, .8); t('tb', 'trombone', .58, -.2, .22, .84); t('mar', 'marimba', .5, .32, .35, 1.); t('hs', 'harpsi', .24, .42, .3, .9); t('fl', 'flute', .38, .22, .5, .92); t('box', 'glock', .2, .45, .6, 1.)
    t('str', 'strings', .34, -.25, .32, 1.); t('cnt', 'strings', .3, .3, .4, .97); t('ch', 'choir', .34, 0, .5, 1.); t('pz', 'pizz', .5, -.3, .4, 1.)
    t('bass', 'slap', .64, 0, .03, .8); t('timp', 'timp', .6, -.1, .28, 1.); t('hit', 'hit', .42, 0, .4, 1.); t('dr', 'drum', .52, 0, .07); t('hh', 'drum', .34, .28, .08); t('sn', 'drum', .46, -.05, .2)
    M = lambda k='D4 E4 F4': '%s:.5 %s:.5 %s:.5 %s:.5 %s:2 ' % (*k.split(), k.split()[1], k.split()[0])
    acc = lambda a, b=None: '%s:1 -:2 %s:1.5 %s:1.5 %s:2' % (a, a, a, b or a)
    def low(at, text, v=.88):       # text: root for each half bar
        for i, r in enumerate(text.split()): h = r[:-1] + str(int(r[-1]) + 1); s.seq('bass', at + i * 2, '%s %s:.5 %s:.5 %s %s' % (r, r, r, h, r), v)
    def kit(at, n, kick='x.xxx.x.x.xxx.x.', snare='....X.......X...', hat='x.oox.oox.oox.oo', crash=True, fill=True, ride=None):
        for b in range(n):
            f = fill and b == n - 1; s.beat('dr', at + bar(b), kick=kick if not f else 'x.x.x...x.......'); s.beat('sn', at + bar(b), snare=snare if not f else '....X...xxxxXXXX'); s.beat('hh', at + bar(b), hat=hat, **({'ride': ride} if ride else {}))
            if f: s.beat('dr', at + bar(b), tomh='........x.......', tomm='..........x.....', toml='............x.xx')
        if crash: s.beat('dr', at, crash='X...............')
    # ---- opening: his fast "D E F E D" alone in the dark, then a big answer
    for tr, up, v in (('tb', -12, .95), ('mar', 0, .8), ('hs', 0, .7), ('brs', -12, .5)): s.seq(tr, 0, M() * 2 + M() + 'D4:4' + ' ' + M() * 2, v, up)
    s.seq('ch', 0, 'D4+F4:16 D4+F4+Ab4:8 C#4+E4+A4:8', .8, a=.4); s.seq('hit', 0, '-:12 D4:4 -:8', .9); s.seq('timp', 0, 'D2:4 D2:4 D2:4 A2 A2 D2:2 D2:4 D2:4', .9); s.seq('bass', 0, 'D2:4 D2:4 D2:4 D2:4 D2:4 D2:4', .9); s.beat('dr', 0, crash='x...............', kick='x.......x.......'); s.beat('dr', bar(1), kick='x.......x.......'); s.beat('dr', bar(2), kick='x.......x.......')
    for tr, up in (('brs', 0), ('tb', -12)): s.seq(tr, bar(3), g6('A4 A4 A4 B4 C#5 E5'), .9, up, gate=.7)
    s.seq('str', bar(3), acc('C#4+E4+A4'), .8, gate=.7); s.seq('bass', bar(3), g6('A1 A1 A1 A1 A1 A1'), .95, gate=.7); s.beat('dr', bar(3), kick='x.x.x.x..x..x...'); s.beat('sn', bar(3), snare='x.x.x.x..x..xxxx'); s.beat('hh', bar(2), hat='x...x...x.x.xxxx')

    def loop(o):
        A1, A2, H, C = o, o + bar(8), o + bar(16), o + bar(24)
        # ---- boss take 1 and 2: the fast notes four times, then the snake that climbs one step each bar
        one = M() * 4 + g6('D4 C#4 D4 C#4 B3 D4 | C#4 D4 E4 F4 E4 D4') + ' ' + M() * 4 + g6('E4 F4 G4 F4 E4 F4 | F4 G4 A4 G4 F4 G4')
        s.seq('tb', A1, one, .95, -12); s.seq('mar', A1, one, .85); s.seq('hs', A1, one, .8); s.seq('brs', A1, one, .62); s.seq('lead', A1 + bar(4), M() * 4 + g6('E4 F4 G4 F4 E4 F4 | F4 G4 A4 G4 F4 G4'), .72)
        low(A1, 'D2 D2 Bb1 G1 A1 D2 A1 D2 D2 D2 Bb1 G1 C2 F2 F2 C2'); kit(A1, 4, fill=False); kit(A1 + bar(4), 4)
        an = lambda *c: ' '.join('-:2 %s:1.5 -:.5' % q for q in c); Dm, Bb, Gm = 'D4+F4+A4', 'D4+F4+Bb4', 'D4+G4+Bb4'
        for q in (0, 4): s.seq('str', A1 + bar(q), an(Dm, Dm, Bb, Gm), .85, gate=.8, a=.02); s.seq('cnt', A1 + bar(q), an('A5', 'A5', 'Bb5', 'D6' if q else 'Bb5'), .6, gate=.8, a=.02)
        s.seq('str', A1 + bar(2), acc('C#4+E4+A4', 'D4+F4+A4') + ' ' + acc('C#4+E4+A4', 'D4+F4+A4'), .75, gate=.8, a=.02); s.seq('str', A1 + bar(6), acc('C4+E4+G4', 'C4+F4+A4') + ' ' + acc('C4+F4+A4', 'C4+E4+G4'), .8, gate=.8, a=.02)
        for q in (0, 1, 4, 5): s.seq('timp', A1 + bar(q), 'D2:2 D2:2 D2:2 D2:2' if q % 4 == 0 else '-:2 D2:2 -:2 D2:2', .7)
        # ---- the climb, everybody (boss take 2)
        two = g6('G4 A4 B4 A4 G4 A4 | A4 B4 C5 B4 A4 B4 | C#5 B4 C#5 B4 C#5 D5 | C#5 B4 C#5 B4 A4 G4 | A4 B4 A4 G4 F4 A4') + ' B4 A4:2 F4:3 G4:2 ' + g6('A4 B4 A4 G4 F4 D4') + ' D4:4 ' + M()
        s.seq('lead', A2, two, .95); s.seq('brs', A2, two, .8); s.seq('tb', A2, two, .75, -12); s.seq('fl', A2, two, .65, 12); s.seq('mar', A2 + bar(7) + 2, M(), .8)
        low(A2, 'G1 G1 A1 E2 A1 A1 A1 A1 D2 D2 G1 F2 D2 D2 D2 A1'); kit(A2, 8)
        s.seq('str', A2, ' '.join(acc(*c.split()) for c in ('D4+G4+B4 D4+F4+A4', 'C4+E4+A4 B3+E4+Ab4', 'C#4+E4+A4 D4+F4+A4', 'C#4+E4+A4 C#4+E4+G4', 'D4+F4+A4', 'D4+G4 C4+E4+G4', 'D4+F4+A4', 'D4+F4+A4')), .8, gate=.85, a=.02)
        s.seq('ch', A2, 'D4+G4+B4:6 D4+F4+A4:2 C4+E4+A4:6 B3+E4+Ab4:2 C#4+E4+A4:6 D4+F4+A4:2 C#4+E4+G4:8 D4+F4+A4:8 D4+G4:3 C4+F4:3 C4+E4:2 D4+F4+A4:16', .7); s.seq('cnt', A2, 'D5:8 | E5:8 | E5:6 F5:2 | G5:8 | F5:8 | D5:3 F5:3 E5:2 | F5:6 A5:2 | D5:8', .6)
        # ---- the hero answers: the second half of boss take 1, in bright F major
        h1 = g6('F4 F4 G4 A4 G4 F4 | F4 F4 F4 G4 A4 C5 | C5 C5 C5 D5 C5 A4 | G4 A4 G4 F4 E4 A4'); h2 = g6('F4 F4 G4 A4 G4 F4 | F4 F4 F4 G4 A4 C5 | C5 C5 C5 D5 E5 F5 | E5 D5 C#5 B4 C#5 A4')
        s.seq('lead', H, h1 + ' ' + h2, .92); s.seq('fl', H, h1 + ' ' + h2, .85, 12); s.seq('brs', H + bar(4), h2, .8); s.seq('box', H + bar(4), h2, .6, 12)
        low(H, 'F2 F2 D2 C2 A1 A1 G1 A1 Bb1 Bb1 F2 C2 F2 C2 A1 A1', .85); kit(H, 8, 'x.....x.x.x.....', '....X.......X..o', 'x.x.x.x.x.x.x.x.', ride='....x.......x...')
        s.seq('str', H, 'C4+F4+A4:8 D4+F4+A4:6 C4+E4+G4:2 C4+E4+A4:8 D4+G4+Bb4:4 C#4+E4+A4:4 D4+F4:8 C4+F4+A4:6 C4+E4+G4:2 C4+F4+A4:3 D4+F4+Bb4:1.5 C4+E4+G4:1.5 D4+F4+A4:2 C#4+E4+A4:8', .75)
        s.seq('tb', H, 'F3:4 C4:4 | D4:6 C4:2 | A3:4 E3:4 | Bb3:4 C#4:4 | Bb3:4 D4:4 | C4:4 A3:4 | A3:3 Bb3:1.5 C4:1.5 D4:2 | C#4:4 E3:4', .8)
        # ---- it hides: the high end of boss take 2, small and sneaky over one low note
        hi = '-:3 C#5:1.5 D5:1.5 C#5:2 ' + g6('B4 C#5 D5 C#5 B4 A4 | B4 C#5 D5 C#5 B4 D5 | C#5 B4 C#5 D5 C#5 B4')
        s.seq('fl', C, hi, .85); s.seq('box', C, hi, .75, 12); s.seq('mar', C, hi, .6); s.seq('pz', C, 'A2:2 E3:2 A2:2 E3:2 ' * 4, .9); s.seq('ch', C, 'A3+C#4+E4:8 G3+B3+E4:8 G3+B3+D4:8 A3+C#4+E4:8', .6, a=.2); s.seq('str', C, 'A3+E4:32', .35, a=.6)
        for b in range(4): s.beat('hh', C + bar(b), hat='o...o...o...o.o.'); s.beat('dr', C + bar(b), kick='x...............'); s.beat('sn', C + bar(b), side='....x.......x...')
        s.beat('dr', C, crash='x...............')
        # ---- the fast notes climb a stair, one big hit, everything stops, and the fast notes start again alone
        up = M('D4 E4 F4') + M('E4 F4 G4') + M('F4 G4 A4') + M('G4 A4 Bb4') + M('A4 B4 C#5') * 2
        for tr, k, v in (('brs', 0, .85), ('tb', -12, .9), ('mar', 0, .8), ('hs', 0, .8), ('lead', 0, .6)): s.seq(tr, C + bar(4), up, v, k); s.seq(tr, C + bar(7), 'A4:1', .95, k)
        s.seq('str', C + bar(4), an('D4+F4+A4', 'C4+E4+G4', 'C4+F4+A4', 'D4+G4+Bb4', 'C#4+E4+A4', 'C#4+E4+A4') + ' C#4+E4+A4:1', .85, gate=.8, a=.02); low(C + bar(4), 'D2 C2 F2 G2 A1 A1'); s.seq('bass', C + bar(7), 'A1:1', .95); s.seq('hit', C + bar(7), 'A3:2', .9); s.seq('timp', C + bar(7), 'A2:1', 1.)
        s.beat('sn', C + bar(4), snare='....x.......x...'); s.beat('sn', C + bar(5), snare='....x...x...x.x.'); s.beat('sn', C + bar(6), snare='x.x.x.x.xxxxXXXX'); s.beat('dr', C + bar(4), kick='x...x...x...x...'); s.beat('dr', C + bar(5), kick='x...x...x...x...'); s.beat('dr', C + bar(6), kick='x.x.x.x.x.x.x.x.'); s.beat('dr', C + bar(7), kick='x...............', crash='x...............')
        s.seq('mar', C + bar(7) + 2, M(), .9); s.seq('hs', C + bar(7) + 2, M(), .8); s.seq('pz', C + bar(7) + 2, '-:2 D3:2', .8)
    loop(bar(4)); loop(bar(36)); return s, bar(4), bar(32), dict(delay=60 / B / 2, fb=.3, wet=.26)

# ================================================================ WIN: D major. A climbing call (win take 1), then his warm tune (win take 2)
def win():
    B = 126; bar = lambda n: n * 4; s = Song(B, bar(3) + bar(60), 4); t = s.track
    t('lead', 'ocarina', .5, .08, .5, .93); t('lead2', 'trumpet', .62, .14, .4, .86); t('fl', 'flute', .34, .28, .55, .92); t('brs', 'brass', .52, -.1, .35, .82); t('cnt', 'horn', .44, -.34, .45, .97); t('str', 'strings', .32, -.22, .4, 1.); t('hs', 'strings', .26, .3, .5, 1.); t('ch', 'choir', .32, 0, .5, 1.)
    t('harp', 'harp', .44, .34, .5, 1.); t('mb', 'musicbox', .42, .3, .6, 1.); t('box', 'glock', .24, .45, .6, 1.); t('bass', 'bass', .56, 0, .06, .88); t('pz', 'pizz', .4, -.25, .35, 1.); t('timp', 'timp', .58, -.1, .3, 1.); t('dr', 'drum', .5, 0, .12); t('hh', 'drum', .36, .25, .1); t('sn', 'drum', .38, -.06, .26); t('hit', 'hit', .5, 0, .4, 1.); t('tb', 'trombone', .5, -.2, .3, .84)
    five = lambda p: '%s:1.5 %s:1.5 %s:2 %s:1 %s:2 ' % ((p,) * 5)
    def call(o, soft=False):      # win take 1: five times D, five times F#, five times A, high D
        v = .7 if soft else .95; top = five('D5') + five('F#5') + five('A5') + 'D6:5 C#6:1 A5:2'; mid = five('D4+F#4+A4') + five('D4+F#4+B4') + five('C4+F4+A4') + 'D4+G4+B4:5 C#4+E4+A4:3'
        s.seq('lead2', o, top, v * .8); s.seq('brs', o, top, v, -12); s.seq('fl', o, top, v * .8); s.seq('cnt', o, five('F#4') + five('D4') + five('F4') + 'G4:5 E4:3', v); s.seq('str', o, mid, v * .8, gate=.8); s.seq('bass', o, five('D2') + five('B1') + five('F2') + 'G2:5 A2:1 A2:2', v)
        s.seq('timp', o, five('D2') + five('B1') + five('F2') + 'G2 G2 G2 G2 G2 A2 A2 A2', v * .7); s.seq('box', o, top, .5)
        for b, r in enumerate(('x..x..x...x.x...', 'x..x..x...x.x...', 'x..x..x...x.x.xx', 'x.oox.oox.x.xxxx')): s.beat('sn', o + bar(b), snare=r); s.beat('dr', o + bar(b), kick='x..x..x...x.x...' if b < 3 else 'x...x...x.x.x...')
    end = 'G5:2 F#5:3 E5 D5 E5 | F#5:1.5 E5:1.5 D5:5'
    def close(o):
        for tr, k, v in (('lead2', 0, .8), ('brs', -12, .95), ('fl', 0, .75), ('box', 0, .5)): s.seq(tr, o, end, v, k)
        s.seq('cnt', o, 'D4:2 D4:3 C#4:3 | D4:1.5 C#4:1.5 D4:5', .9); s.seq('str', o, 'D4+G4+B4:2 D4+F#4+A4:3 C#4+E4+A4:3 D4+G4+B4:1.5 C#4+E4+A4:1.5 D4+F#4+A4:5', .8); s.seq('bass', o, 'G2:2 D2:3 A2:3 G2:1.5 A2:1.5 D2:2 A2 D2:2', .92); s.seq('timp', o, 'G2:2 D2:3 A2 A2 A2 G2:1.5 A2:1.5 D2:2 D2 D2:2', .75)
        s.beat('sn', o, snare='x...x.....x.x.x.'); s.beat('dr', o, kick='x...x.....x.....'); s.beat('sn', o + bar(1), snare='x..x..x...x.x...'); s.beat('dr', o + bar(1), kick='x..x..x...x.x...'); s.beat('dr', o + 5.5, crash='X...............')
    # ---- the opening: only the second half of the call. It starts on the high D with everybody at once, because this is the moment you win.
    # The last chord comes 9.5 beats later (4.52 s). In the game the sword goes up on that chord: see afterWin in src/scenes.js
    for tr, k, v in (('lead2', 0, .95), ('lead2', -12, .7), ('brs', -12, 1.), ('fl', 0, .8), ('box', 0, .6)): s.seq(tr, 0, 'D6:5 C#6:1 A5:2', v, k)
    s.seq('cnt', 0, 'G4:5 E4:3', 1.); s.seq('tb', 0, 'G3:5 A3:3 G3:2 D3:3 A3:3 G3:1.5 A3:1.5 D3:5', .9); s.seq('str', 0, 'D4+G4+B4:5 C#4+E4+A4:3', .95); s.seq('ch', 0, 'D4+G4+B4:5 C#4+E4+A4:3 D4+G4+B4:2 D4+F#4+A4:3 C#4+E4+A4:3 D4+G4+B4:1.5 C#4+E4+A4:1.5 D4+F#4+A4:5', .8, a=.02)
    s.seq('bass', 0, 'G2:3 G2 G2 A2 A2:2', 1.); s.seq('timp', 0, 'G2!:3 G2 G2 A2 A2 A2', .95); s.seq('hit', 0, 'G4:3', 1.); s.seq('hit', 9.5, 'D4:4', 1.); s.seq('timp', 9.5, 'D2!:4', .9)
    s.beat('dr', 0, crash='X...............', kick='X.....x.x.x.x...'); s.beat('sn', 0, snare='X.....oox.x.xxxx'); s.beat('dr', 0, tomh='............x...', tomm='.............x..', toml='..............xx')
    close(bar(1)); s.seq('harp', bar(2) + 2, 'A4:.5 D5:.5 F#5:.5 A5:.5 D6:.5 A5:.5 F#5:.5 D5:.5', .5)
    tune = 'A4:1.5 A4:.5 B4:6 | ' + g6('D5 F#5 D5 B4 A4 G4 | D4 F#4 G4 A4 G4 F#4 | E4 D4 E4 F#4 E4 D4')       # win take 2, note for note
    tc = 'D4+F#4+A4:2 D4+G4+B4:6 D4+F#4+B4:4 B3+D4+G4:4 D4+F#4+A4:4 B3+D4+F#4:4 B3+E4+G4:3 A3+C#4+E4:3 A3+D4+F#4:2'; tb = 'D2:2 G2:3 G2 D2:2 | B1:2 F#2:2 G2:2 D2:2 | D2:2 A2:2 B1:2 F#2:2 | E2:2 E2 A2:2 A2 D2:2'; ta = ['D4+F#4+A4+D5/D4+G4+B4+D5', 'B3+D4+F#4+B4/G3+B3+D4+G4', 'A3+D4+F#4+A4/B3+D4+F#4+B4', 'B3+E4+G4+B4/A3+C#4+E4+A4']
    def loop(o):
        W1, W2, W3, W4, W5, W6 = o, o + bar(8), o + bar(12), o + bar(16), o + bar(20), o + bar(28)
        # ---- his tune, soft, then with a flute on top
        s.seq('lead', W1, tune, .85); s.seq('harp', W1, tune, .7); arp(s, 'harp', W1, 8, ta, [0, 1, 2, 3, 2, 1, 2, 3], .5, .42); chords(s, 'str', W1, tc + ' ' + tc, .5, a=.15); s.seq('bass', W1, tb + ' | ' + tb, .75)
        s.seq('fl', W1 + bar(4), tune, .85, 12); s.seq('lead', W1 + bar(4), tune, .7); s.seq('mb', W1 + bar(4), tune, .5, 12); s.seq('cnt', W1 + bar(4), 'F#4:2 G4:6 | F#4:4 D4:4 | F#4:4 D4:4 | E4:3 C#4:3 D4:2', .75)
        for b in range(4, 8): s.beat('dr', W1 + bar(b), kick='x.......x.......'); s.beat('hh', W1 + bar(b), hat='o...o...o...o...', tamb='....o.......o...'); s.beat('sn', W1 + bar(b), side='....x.......x...' if b < 7 else '....x...', **({'snare': '........o.o.xoxx'} if b == 7 else {}))
        # ---- a happy walk: the start of win take 1
        walk = 'D5 F#5 D5 D5 F#5 F#5 F#5:2 | D5 F#5 F#5 F#5:2 D5 F#5 G5 | A5:1.5 G5:1.5 F#5:2 E5 F#5 E5 | D5:5 A4 B4 C#5'
        s.seq('lead2', W2, walk, .78); s.seq('fl', W2, walk, .8); s.seq('box', W2, walk, .5); wc = ['F#4+A4', 'F#4+B4', 'G4+B4/F#4+A4', 'F#4+A4/E4+G4']
        for b, c in enumerate(wc): q = c.split('/'); s.seq('pz', W2 + bar(b), '- %s - %s - %s - %s' % (q[0], q[0], q[-1], q[-1]), .8); s.seq('str', W2 + bar(b), '- %s - %s - %s - %s' % (q[0], q[0], q[-1], q[-1]), .5, gate=.5, a=.02); s.beat('dr', W2 + bar(b), kick='x...x...x...x...'); s.beat('sn', W2 + bar(b), snare='..o...o...o...oo' if b < 3 else '..o...o.x.x.xxxx'); s.beat('hh', W2 + bar(b), hat='..x...x...x...x.', tamb='....x.......x...')
        s.seq('bass', W2, 'D2:2 A2:2 D2:2 A2:2 | B1:2 F#2:2 B1:2 F#2:2 | G2:3 D2:2 A2:3 | D2:2 A2:2 A2 A2 A2:2', .88); s.seq('cnt', W2, 'F#4:4 D4:4 | F#4:4 D4:4 | B3:3 D4:2 C#4:3 | D4:4 E4:4', .7); s.beat('dr', W2, crash='x...............')
        # ---- a music box by the fire: the short D major take (play take 2)
        fire = 'D4:2 F#4:2 G4:2 F#4:2 | D4 E4 F#4 A4 F#4 G4 D4:2'
        for k in (0, 2): s.seq('mb', W3 + bar(k), fire, .95, 12); s.seq('harp', W3 + bar(k), fire, .6)
        s.seq('ch', W3, 'D4+F#4+A4:4 D4+G4+B4:2 D4+F#4+A4:2 D4+F#4+B4:4 D4+G4+B4:2 D4+F#4+A4:2 D4+F#4+B4:4 B3+E4+G4:2 B3+D4+F#4:2 A3+D4+F#4:4 A3+D4+E4:4', .6, a=.2); s.seq('str', W3, 'D4+A4:8 D4+B4:8 D4+B4:8 D4+A4:4 D4+E4:4', .45, a=.2); s.seq('bass', W3, 'D2:4 G2:4 | B1:4 G2:2 D2:2 | B1:4 E2:4 | A2:4 A2:4', .7)
        for b in range(4): s.beat('hh', W3 + bar(b), tamb='....o.......o...')
        s.beat('sn', W3 + bar(3), snare='........o.o.oooo')
        # ---- the climb again, and his tune with everybody
        call(W4, True); s.beat('dr', W5, crash='X...............')
        for k in (0, 4):
            s.seq('lead2', W5 + bar(k), tune, .95); s.seq('brs', W5 + bar(k), tune, .7); s.seq('fl', W5 + bar(k), tune, .9, 12); s.seq('box', W5 + bar(k), tune, .5, 12) if k else None; chords(s, 'str', W5 + bar(k), tc, .75); chords(s, 'ch', W5 + bar(k), tc, .55); s.seq('bass', W5 + bar(k), tb, .9)
            s.seq('cnt', W5 + bar(k), 'F#4:2 G4:6 | F#4:4 D4:4 | F#4:4 D4:4 | E4:3 C#4:3 D4:2', .85); s.seq('hs', W5 + bar(k), 'F#5:2 D5:6 | F#5:4 G5:4 | A5:4 F#5:4 | G5:3 E5:3 F#5:2' if not k else 'A5:2 G5:6 | B5:4 G5:4 | F#5:4 D5:4 | G5:3 E5:3 F#5:2', .7)
            for b in range(4): s.beat('dr', W5 + bar(k + b), kick='x.....x.x.x.....'); s.beat('sn', W5 + bar(k + b), snare='....x..o....x..o' if b < 3 else '....x..ox.x.xxxx'); s.beat('hh', W5 + bar(k + b), hat='x.oox.oox.oox.oo', tamb='....o.......o...')
        close(W6)
    loop(bar(3)); loop(bar(33)); return s, bar(3), bar(30), dict(delay=60 / B / 2, fb=.34, wet=.3)

# ================================================================ LOST: his win tune, slow and sad, with a kind end. Plays once
def lose():
    B = 104; bar = lambda n: n * 4; s = Song(B, bar(5), 4); t = s.track
    t('lead', 'ocarina', .55, .08, .6, .95); t('harp', 'harp', .5, .3, .55, 1.); t('str', 'strings', .34, -.2, .45, 1.); t('tb', 'trombone', .6, -.2, .3, .8); t('bass', 'bass', .5, 0, .06, .95); t('pz', 'pizz', .5, .2, .4, 1.)
    x = g6('D5 F5 D5 Bb4 A4 G4 | D4 F4 G4 A4 G4 F4 | E4 D4 E4 F4 E4 D4'); s.seq('lead', 0, x, .9); s.seq('harp', 0, x, .8); s.seq('str', 0, 'D4+F4+Bb4:4 Bb3+D4+G4:4 A3+D4+F4:8 Bb3+E4+G4:3 A3+C#4+E4:3 A3+D4+F#4:8', .6, a=.12); s.seq('bass', 0, 'Bb1:4 G1:4 D2:4 D2:4 G1:3 A1:3 D2:8', .8)
    s.seq('pz', bar(3), '- F#4 A4 D5', .7); s.seq('tb', bar(3) + 2, 'D3:1.5 D2:3', .9); return s, 0, 0, dict(delay=60 / B / 2, fb=.34, wet=.3)

SONGS = dict(title=title, play=play, boss=boss, win=win, lose=lose)
def clashes(s, lo=0, hi=1e9):
    """long notes one half step apart (or 13) at the same time: they may sound wrong"""
    N = sorted(q for q in s.log if q[1] >= .9 and lo <= q[0] < hi); out = {}
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            if b[0] >= a[0] + a[1] - .05: 
                if b[0] > a[0] + 8: break
                continue
            d = abs(a[2] - b[2]); ov = min(a[0] + a[1], b[0] + b[1]) - b[0]
            if d in (1, 13) and ov >= .9: out.setdefault((int(b[0] // 4) + 1), set()).add('%s %s / %s %s' % (a[3], NAMES[a[2] % 12] + str(a[2] // 12 - 1), b[3], NAMES[b[2] % 12] + str(b[2] // 12 - 1)))
    return out
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
if __name__ == '__main__':
    import subprocess; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or SONGS):
        s, a, n, m = SONGS[k](); x = finish(s.mix(**m)); q = s.spb * SR; i0, i1, i2 = int(a * q), int((a + n) * q), int((a + 2 * n) * q)
        np.save(out + '/' + k + '.npy', x[:, :i2 + SR * 3].astype(np.float32)); print(k, 'loop', round(n * s.spb, 1), 's, opening', round(a * s.spb, 1), 's, notes', len(s.log))
        for b, v in sorted(clashes(s, 0, a + n + (99 if not n else 0)).items()): print('  bar', b, '|'.join(sorted(v))[:170])
        # to listen: opening, the loop once, and a soft end
        y = x[:, :i1 + int(6 * SR)].copy() if n else x.copy(); f = int((5 if n else 2) * SR); y[:, -f:] *= np.linspace(1, 0, f) ** 1.5; save(y, out + '/' + k + '.wav')
