// cut-outs around the hero, to look at small things
const G = T.G; const cut = (n, w = 120, hh = 110) => { T.render(); const h = G.heroes[0], c = document.createElement('canvas'); c.width = w; c.height = hh; c.getContext('2d').drawImage(T.canvas, Math.round(h.x - World.cam.x - w / 2), Math.round(h.y - World.cam.y - hh + 26), w, hh, 0, 0, w, hh); shots.push([n, c.toDataURL()]); };
const wear = (list) => { const h = G.heroes[0]; h.parts = []; for (const [t, g] of list) h.take({ type: t, good: !!g, x: h.x, y: h.y, z: 0 }); FX.clear(); UI.reset(); G.seen.firstPart = G.seen.firstPair = true; };
const calm = () => { G.slop.length = 0; Director.cd = 9; Director.wave = 99; for (const k in G.seen) 0; ['hand', 'banana', 'steve', 'sign'].forEach(k => { G.seen['meet_' + k] = true; Director.met[k] = true; }); };
const id = (i) => String(i).padStart(2, '0');
startRun(); G.time = 5; calm(); const h = G.heroes[0]; h.guide = { move: 9, hop: 9, slam: 9 }; UI.ban = null;
const sets = [[['hand', 0]], [['legs', 0]], [['sign', 0]], [['banana', 0]], [['hand', 1]], [['legs', 1]], [['sign', 1]], [['banana', 1]], [['hand', 0], ['legs', 0], ['sign', 0], ['banana', 0]], [['hand', 1], ['legs', 1], ['sign', 1], ['banana', 1]], [['hand', 1], ['hand', 1], ['legs', 1], ['legs', 1], ['sign', 1], ['sign', 1], ['banana', 1], ['banana', 1]], [['sign', 0], ['sign', 1], ['sign', 1], ['banana', 0], ['banana', 1], ['banana', 1], ['legs', 0], ['legs', 1]]];
sets.forEach((s, i) => { wear(s); UI.ban = null; T.go(50); FX.clear(); UI.reset(); T.go(6); cut('a' + id(i)); });
wear([['hand', 0]]); T.go(30); calm(); G.slop.push(makeSlop('hand', h.x + 30, h.y, {})); for (let i = 0; i < 16; i++) { T.go(3); cut('b' + id(i)); }
wear([['hand', 1], ['legs', 0], ['sign', 1], ['banana', 0]]); T.go(40); calm(); h.x = 384; h.y = 400;
for (let i = 0; i < 14; i++) G.slop.push(makeSlop(['hand', 'banana', 'steve', 'sign'][i % 4], h.x + 26 + (i % 5) * 20, h.y - 30 + (i / 5 | 0) * 26, {}));
T.go(60); T.keys.KeyD = true; T.keys.Space = true; T.go(3); T.keys.Space = false; for (let i = 0; i < 24; i++) { T.go(5); cut('c' + id(i), 160, 200); if (i > 6) T.keys.KeyD = false; }
G.slop.length = 0; wear([['hand', 0], ['sign', 0]]); h.x = 384; h.y = 420; h.vx = h.vy = 0; T.go(100); calm(); for (let i = 0; i < 16; i++) G.slop.push(makeSlop(['hand', 'banana', 'steve', 'sign'][i % 4], h.x + Math.cos(i) * (40 + i * 4), h.y + Math.sin(i) * (30 + i * 2), {})); T.go(50); h.charge = 1; h.st = 'ground'; h.rest = 0; tap('KeyE'); let k = 0; for (const n of [6, 8, 8, 6, 3, 3, 4, 6, 8, 10, 14, 20]) { T.go(n); snap('d' + id(k++)); }
