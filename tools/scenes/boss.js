startRun(); const G = T.G; const h = G.heroes[0]; let i = 0;
h.parts = [T.makePart('hand', true), T.makePart('legs', true), T.makePart('sign', true), T.makePart('banana', true), T.makePart('hand', false), T.makePart('legs', false), T.makePart('sign', false)];
G.seen.meet_hand = G.seen.meet_banana = G.seen.meet_steve = G.seen.meet_sign = G.seen.charged = G.seen.lastPart = G.seen.firstPart = G.seen.firstPair = true; G.time = 224.5; T.Director.met = { hand: 1, banana: 1, steve: 1, sign: 1 };
const times = [60, 150, 190, 260, 380, 520, 600, 640, 700, 760, 820, 900, 960, 1040, 1080, 1120, 1200, 1280, 1340, 1400]; const s = playRun(['ok'], 120, n => { if (times.includes(n)) snap('boss' + String(i++).padStart(2, '0')); if (G.boss && G.boss.st === 'dead' && !G.b1) { G.b1 = n; } if (G.b1 && (n - G.b1) % 40 === 5 && i < 25) snap('boss' + String(i++).padStart(2, '0')); });
log('fight', s, G.won, 'hits', G.stats.hits); for (let k = 0; k < 6; k++) { T.go(70); snap('win' + k); }
