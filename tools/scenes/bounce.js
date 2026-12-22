// jump test: how many bounces do you get with each way of pressing? Then pictures of a good chain.
const G = T.G; const field = (n) => { G.slop.length = 0; Director.cd = 99; for (let i = 0; i < n; i++) { const e = makeSlop(['hand', 'banana'][i % 2], 512 + (i % 9) * 26 - 90, 590 + (i / 9 | 0) * 20, { st: 'walk' }); G.slop.push(e); } };
const fresh = () => { for (const k in T.keys) T.keys[k] = false; T.go(2); startRun(0); const h = G.heroes[0]; h.guide.hop = 1; G.ready = true; h.x = 512; h.y = 600; h.hcd = 9; return h; };
const chain = (name, when) => { let sum = 0, miss = 0, best = 0; for (let k = 0; k < 6; k++) { const h = fresh(); field(27); T.keys.Space = true; T.go(2); T.keys.Space = false; let hop = 0; for (let i = 0; i < 60 * 12 && h.st !== 'out'; i++) { h.hcd = 9; h.inv = 1; h.charge = 0; if (G.slop.filter(alive).length < 14) field(27); const p = when(h, i); T.keys.Space = p; T.go1(); if (h.st === 'ground') { hop++; break; } best = Math.max(best, h.combo); } sum += h.best; miss += h.missed || 0; } log(name.padEnd(34), 'bounces per jump', (sum / 6).toFixed(1), ' misses', miss); };
let held = 0; const press = (cond) => { if (cond) held = 3; return held-- > 0; };
chain('one press only', () => false);
chain('press .05 s before (perfect)', h => press(toTouch(h) < .05 && toTouch(h) > .03));
chain('press .15 s before (good)', h => press(toTouch(h) < .15 && toTouch(h) > .13));
chain('press .3 s before (too early)', h => press(toTouch(h) < .3 && toTouch(h) > .28));
chain('press just after', h => press(h.late > 0 && h.late < CFG.timing.late - .05));
chain('mash 8 times a second', (h, i) => i % 8 < 3);
chain('mash 5 times a second', (h, i) => i % 12 < 3);
chain('hold the button', () => true);
let q = 0; chain('a person: +-.12 s wrong each time', h => { const w = .1 + q; const p = press(toTouch(h) < w && toTouch(h) > w - .02); if (p && held === 2) q = (Math.random() - .5) * .24; return p; });
const h = fresh(); field(27); h.inv = 9; T.go(1); T.keys.Space = true; T.go(2); T.keys.Space = false; let n = 0; for (let i = 0; i < 260 && n < 11; i++) { h.hcd = 9; h.inv = 1; const good = h.combo < 4; T.keys.Space = good && press(toTouch(h) < .05 && toTouch(h) > .03); T.go1(); if (i > 24 && i % 15 === 0) snap('b' + String(n++).padStart(2, '0')); }
