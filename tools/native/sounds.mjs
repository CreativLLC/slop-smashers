// Records every hit sound of the game to one file for the small engine: node tools/native/sounds.mjs <out dir>
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'), out = process.argv[2]; const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--mute-audio'] }), p = await b.newPage(); await p.goto('file://' + root + '/index.html'); await p.waitForTimeout(600);
const R = await p.evaluate(async () => {
  const N = (a, b) => [...Array(b - a + 1)].map((_, i) => a + i), V = { slash: N(1, 5), cut: N(0, 5), perfect: N(0, 10), boing: N(0, 10), tick: N(0, 10), forge: N(1, 3), clang: N(0, 2), talk: ['boss', 'p1', 'any'] }, TAKES = { talk: 5 }, all = [], sounds = {}; let at = 0;
  const RATE = 32000; noiseBuf = null;
  for (const name in SND) for (const arg of V[name] || ['any']) for (let k = 0; k < (TAKES[name] || 1); k++) {
    const c = new OfflineAudioContext(1, RATE * 3, RATE); AC = c; noiseBuf = c.createBuffer(1, RATE, RATE); { const d = noiseBuf.getChannelData(0); let hold = 0; for (let i = 0; i < d.length; i++) { if (i % 2 === 0) hold = Math.random() * 2 - 1; d[i] = hold; } }
    master = c.createGain(); master.gain.value = SFX_VOL; const q = c.createDynamicsCompressor(); q.threshold.value = -16; q.ratio.value = 6; master.connect(q); q.connect(c.destination); SND[name](arg === 'any' ? 1 : arg);
    const d = (await c.startRendering()).getChannelData(0); let e = d.length; while (e > 0 && Math.abs(d[e - 1]) < .0006) e--; let s = 0; while (s < e && Math.abs(d[s]) < .0006) s++; const w = []; for (let i = s; i < e; i++) w.push(Math.max(-32767, Math.min(32767, Math.round(d[i] * 32767)))); for (let i = 1; i <= 64 && i <= w.length; i++) w[w.length - i] = Math.round(w[w.length - i] * i / 64);
    (sounds[name] = sounds[name] || {})[arg] = (sounds[name][arg] || []).concat([[at, w.length]]); at += w.length; all.push(...w); }
  if (sounds.talk) { sounds.talk.p2 = sounds.talk.p1; } let s = ''; const u = new Uint8Array(new Int16Array(all).buffer); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return { sounds, pcm: btoa(s) };
});
await b.close(); fs.mkdirSync(out, { recursive: true }); const pcm = Buffer.from(R.pcm, 'base64'); fs.writeFileSync(out + '/sounds.pcm', pcm); fs.writeFileSync(out + '/sounds.json', JSON.stringify(R.sounds)); console.log(Object.keys(R.sounds).length, 'sounds', Object.values(R.sounds).reduce((n, v) => n + Object.values(v).flat().length, 0), 'takes', (pcm.length / 64000).toFixed(1), 's', pcm.length >> 10, 'KB');
