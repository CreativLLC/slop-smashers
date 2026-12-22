// what each monster does and how it goes. ARG = one kind, or nothing for all
const G = T.G, kinds = ARG ? ARG.split(' ') : ['steve', 'sign', 'bomb', 'palm', 'chief', 'board', 'peel']; const id = (i) => String(i).padStart(2, '0'); startRun(); const h = G.heroes[0]; h.guide = { move: 9, hop: 9, slam: 9 };
for (const k in CFG.run.meet) { G.seen['meet_' + k] = true; Director.met[k] = true; } for (const k of ['firstPart', 'lostPart', 'lastPart', 'charged']) G.seen[k] = true;
const set = (x, y) => { G.time = 100; G.slop.length = G.shots.length = G.picks.length = G.peels.length = 0; Director.cd = Director.wave = Director.strongIn = Director.partIn = 1e9; UI.reset(); FX.clear(); h.x = x; h.y = y; h.vx = h.vy = 0; h.parts = []; h.weapon = 0; h.hcd = 1e9; h.inv = 1e9; h.safe = 0; h.sw = null; h.st = 'ground'; h.z = 0; T.go(40); };
const film = (name, n, step, each) => { for (let i = 0; i < n; i++) { for (let q = 0; q < step; q++) { if (each) each(i * step + q); T.go1(); } snap(name + '_' + id(i)); } };
const add = (t, dx, dy, o) => { const e = makeSlop(t, h.x + dx, h.y + dy, Object.assign({ st: 'walk' }, o)); G.slop.push(e); return e; };
for (const k of kinds) {
  set(330, 600);
  if (k === 'steve') { add('steve', 130, 10, { cd: 0 }); for (let i = 0; i < 4; i++) add('hand', 50 + i * 14, 4 + i * 3, { speed: 1 }); film('steve_a', 12, 10); set(330, 600); const e = add('steve', 30, 0, { cd: 9 }); T.go(4); hurtSlop(e, 99, 1, .2, 215, h, 'hammer'); film('steve_b', 6, 9); }
  if (k === 'sign') { const e = add('sign', 60, 0, { cd: 0, look: 'stpo' }); film('sign_a', 6, 14); for (let i = 0; i < 6; i++) add('hand', e.x - h.x + 34 + (i % 2) * 20, -26 + i * 11 + e.y - h.y, { speed: 1 }); hurtSlop(e, 99, 1, 0, 180, h, 'hammer'); film('sign_b', 6, 6); }
  if (k === 'bomb') { add('bomb', 120, 0); film('bomb_a', 9, 17); set(330, 600); const e = add('bomb', 30, 0); for (let i = 0; i < 9; i++) add('hand', 96 + (i % 3) * 18, -18 + (i / 3 | 0) * 16, { speed: 1 }); T.go(4); hurtSlop(e, 99, 1, 0, 215, h, 'hammer'); film('bomb_b', 6, 7); }
  if (k === 'palm') { add('palm', 100, 6, { cd: 0 }); for (let i = 0; i < 4; i++) add('hand', 34 + i * 12, 20 + i * 5, { speed: 1 }); film('palm_a', 12, 14, n => { if (n > 90) h.x += .8; }); set(330, 600); const e = add('palm', 40, 0, { cd: 99 }); T.go(5); hurtSlop(e, 9, 1, 0, 100, h, 'hammer'); film('palm_b', 1, 3); hurtSlop(e, 99, 1, 0, 100, h, 'hammer'); film('palm_c', 7, 10); }
  if (k === 'chief') { const e = add('chief', 90, 0, { cd: .3 }); for (let i = 0; i < 4; i++) add('hand', 60 + i * 12, 20 + i * 5, { speed: 10 }); film('chief_a', 8, 20); hurtSlop(e, 99, 1, 0, 100, h, 'hammer'); film('chief_b', 4, 10); }
  if (k === 'board') { const e = add('board', 110, 0, { cd: 0 }); film('board_a', 8, 24); e.x = h.x + 40; e.y = h.y; for (let i = 0; i < 6; i++) add('hand', 60 + i * 12, -14 + (i % 3) * 12, { speed: 1 }); hurtSlop(e, 199, 1, 0, 100, h, 'hammer'); film('board_b', 8, 8); }
  if (k === 'peel') { G.peels.push({ x: h.x + 60, y: h.y, t: 1, by: h }, { x: h.x - 40, y: h.y, t: 1, by: h }); add('hand', 84, 0, { face: -1 }); film('peel_a', 7, 9); T.keys.KeyA = true; film('peel_b', 6, 8); T.keys.KeyA = false; }
}
log('kinds ok', kinds.join(' '));
