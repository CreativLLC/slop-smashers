'use strict';
// What each monster does (THINK) and what is left when it is gone (ENDING).
// small: hand = crowd, banana = dives, steve = charges, sign = shoots, bomb = blows up
// strong: palm = slams, chief = calls more Steves, board = stands still and shoots a lot
const LETTERS = { welcmoe: 'WLCOE', stpo: 'STPO', exti: 'EXTI', sael: 'SAEL' };
const kindOf = { hand: 'hand', steve: 'steve', banana: 'banana', sign: 'sign', palm: 'hand', bomb: 'banana', chief: 'steve', board: 'sign' };
const STRONG = ['palm', 'chief', 'board'];

function walkTo(e, h, dt, sp) { if (e.hurry > 0) sp *= 1.6; const dx = h.x - e.x, dy = h.y - e.y, d = Math.hypot(dx, dy) || 1; e.vx = dx / d * sp; e.vy = dy / d * sp; e.x += e.vx * dt; e.y += e.vy * dt; e.ph += dt * SHAPE[e.type].fps / 6 * Math.min(2, Math.abs(sp) / e.speed); return d; }
// walk away, or walk past: keeps this far from the hero
function keepOff(e, h, dt, near, far) {
  const dx = h.x - e.x, dy = h.y - e.y, d = Math.hypot(dx, dy) || 1; if (d > far) { walkTo(e, h, dt, e.speed); return d; }
  const s = e.side || (e.side = rnd() < .5 ? -1 : 1), k = d < near ? -1 : 0; walkTo(e, { x: e.x + dx * k * 2 - dy * s, y: e.y + dy * k * 2 + dx * s }, dt, d < near ? e.speed * 1.35 : e.speed * .7); if (rnd() < dt * .3) e.side = -s; return d;
}
function shootLetter(ch, x, y, a, v, o) { v *= LV('shot'); G.shots.push(Object.assign({ kind: 'letter', bad: true, ch, x, y, z: 15, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0, life: 3.4, r: 6 }, o)); }
const aimAt = (e, h, lead) => Math.atan2(h.y + h.vy * lead - e.y, h.x + h.vx * lead - e.x);
function go(e, st) { e.st = st; e.t = 0; }

const THINK = {
  // ---- the crowd: slow, simple, always one hit
  hand(e, h, dt) {
    if (e.st === 'wave') { e.ph += dt * 2.2; if (e.t > .8) { go(e, 'walk'); e.cd = rnd(4, 9); } return; }
    walkTo(e, h, dt, e.speed); e.cd -= dt; if (e.cd < 0 && G.time > 2) { go(e, 'wave'); e.vz = 90; e.z = .1; }
  },
  // ---- jumps at you, then lies there with stars round its head
  banana(e, h, dt) {
    const d = dist(e.x, e.y, h.x, h.y);
    if (e.st === 'walk') { walkTo(e, h, dt, e.speed); e.cd -= dt; if (d < 96 && e.cd < 0) { go(e, 'ready'); snd('warn'); } }
    else if (e.st === 'ready') { e.ph += dt * 5; e.sq = -.18 + Math.sin(e.t * 50) * .06; if (e.t > .62) { const a = aimAt(e, h, .22); e.dx = Math.cos(a); e.dy = Math.sin(a); go(e, 'lunge'); e.sq = .3; snd('dive'); } }
    else if (e.st === 'lunge') { const v = (160 + Math.min(60, G.time * .22)) * LV('shot'); e.vx = e.dx * v; e.vy = e.dy * v; e.x += e.vx * dt; e.y += e.vy * dt; e.z = Math.sin(Math.min(1, e.t / .5) * Math.PI) * 12; e.rot += dt * 22 * e.dx || .1; if (e.t > .5) { go(e, 'dizzy'); e.rot = 0; e.z = 0; e.sq = -.4; FX.dust(e.x, e.y, 2); } }
    else if (e.t > 1.1) { go(e, 'walk'); e.cd = rnd(1.8, 3.4); }
  },
  // ---- runs on the spot, then charges in a straight line through everybody. Hits a wall if you step aside
  steve(e, h, dt) {
    const C = CFG.slop.steve;
    if (e.st === 'dizzy') { e.ph += dt * .4; if (e.t > .8) { go(e, 'walk'); e.cd = rnd(1.2, 2.6); } return; }
    if (e.st === 'skid') { e.vx *= .9; e.vy *= .9; e.x += e.vx * dt; e.y += e.vy * dt; if (e.t > .4) go(e, 'dizzy'); return; }
    if (e.st === 'ready') { e.ph += dt * 5; e.face = h.x > e.x ? 1 : -1; e.sq = Math.sin(e.t * 46) * .05; if (e.t < .42) { const a = aimAt(e, h, .3); e.dx = Math.cos(a); e.dy = Math.sin(a); } if ((e.puff -= dt) < 0) { e.puff = .13; FX.anim('puff', 5, 20, e.x - e.dx * 12, e.y - e.dy * 8, 2, { over: -2 }); } if (e.t > .72) { go(e, 'run'); snd('dash'); } return; }
    if (e.st === 'run') {
      const v = C.run * Math.min(1, e.t * 6) * LV('shot'); e.vx = e.dx * v; e.vy = e.dy * v; const x = e.x + e.vx * dt, y = e.y + e.vy * dt; e.x = x; e.y = y; e.ph += dt * 4.4; World.block(e, e.r * .7);
      if (e.t > .15 && Math.hypot(e.x - x, e.y - y) > .8 * v * dt * .6) { go(e, 'dizzy'); e.t = -1; e.kx = -e.dx * 90; e.ky = -e.dy * 70; e.vz = 120; e.z = 1; snd('thud'); FX.hit(x, y, 16); FX.stars(e.x, e.y, 26, 5); return; }
      if ((e.puff -= dt) < 0) { e.puff = .09; FX.anim('puff', 5, 22, e.x, e.y, 1, { over: -2 }); }
      for (const o of G.slop) if (o !== e && !o.strong && alive(o) && o.z <= 0 && Math.abs(o.x - e.x) < 17 && Math.abs(o.y - e.y) < 12) { const s = (o.x - e.x) * -e.dy + (o.y - e.y) * e.dx > 0 ? 1 : -1; o.kx += -e.dy * s * 130; o.ky += e.dx * s * 130; o.vz = 110; o.z = .1; o.sqv = -6; }      // out of the way!
      if (e.t > C.runTime) { go(e, 'skid'); e.sq = .2; FX.dust(e.x, e.y, 2); } return;
    }
    const d = walkTo(e, h, dt, e.speed); e.cd -= dt; if (d < 165 && e.cd < 0) { go(e, 'ready'); e.puff = 0; snd('warn'); }
  },
  // ---- keeps its distance and shoots letters
  sign(e, h, dt) {
    if (e.st === 'dizzy') { if (e.t > .4) go(e, 'walk'); return; }
    if (e.st === 'ready') { e.sq = -.16 + Math.sin(e.t * 40) * .04; if (e.t > .6) { go(e, 'walk'); e.cd = rnd(2.4, 3.8); e.sq = .35; const late = G.time > CFG.run.wordsAt, w = late ? pick(['HLEP', 'WAT', 'SOPT', 'OOSP']) : pick('AEGHKMRSW?'.split('')), a = aimAt(e, h, .5), v = late ? 78 : 66;
      [...w].forEach((ch, i) => shootLetter(ch, e.x - Math.cos(a) * i * 15, e.y + 2 - Math.sin(a) * i * 15, a, v)); snd('shoot'); } return; }
    const d = keepOff(e, h, dt, 78, 140); e.cd -= dt; if (e.cd < 0 && d < 190 && d > 30) go(e, 'ready');
  },
  // ---- runs to you with a short fuse. Hit it away, or lead it into the crowd
  bomb(e, h, dt) {
    if (e.st === 'dizzy') { if (e.t > .3) go(e, 'walk'); return; }
    if (e.st === 'ready') { e.ph += dt * 4; const k = e.t / CFG.slop.bomb.fuse; e.sq = Math.sin(e.t * (20 + k * 50)) * .08; if (Math.floor(k * 6) !== e.beep) { e.beep = Math.floor(k * 6); snd('tick', 2 + e.beep); } walkTo(e, h, dt, 16); if (k >= 1) { e.dead = true; boom(e.x, e.y, null, true); } return; }
    const d = walkTo(e, { x: h.x + Math.sin(e.t * 5 + e.speed) * 22, y: h.y + Math.cos(e.t * 4) * 12 }, dt, e.speed); if (d < 46) { go(e, 'ready'); e.beep = -1; }
  },

  // ---- STRONG. goes up, follows you, and comes down
  palm(e, h, dt) {
    const C = CFG.slop.palm;
    if (e.st === 'dizzy') { e.sq = lerp(e.sq, -.3, .3); if (e.t > 1.15) { go(e, 'walk'); e.sqv = 6; e.cd = rnd(2.4, 3.6); } return; }
    if (e.st === 'ready') {
      const up = .5, stay = up + .75; if (e.t < up) { e.z = ease.out(e.t / up) * 74; e.sq = .12; } else e.z = 74 + Math.sin(e.t * 30) * 1.5;
      if (e.t < stay) { const dx = h.x - e.x, dy = h.y - e.y, d = Math.hypot(dx, dy) || 1, v = Math.min(d * 5, C.chase); e.x += dx / d * v * dt; e.y += dy / d * v * dt; }
      if (e.t > stay + .3) { go(e, 'drop'); snd('dive'); } return;
    }
    if (e.st === 'drop') { e.z = 74 * (1 - ease.in(Math.min(1, e.t / .13))); if (e.t >= .13) { e.z = 0; go(e, 'dizzy'); e.sq = -.5; e.sqv = 0; slapGround(e); } return; }
    const d = walkTo(e, h, dt, e.speed); e.cd -= dt; if (d < 130 && e.cd < 0) { go(e, 'ready'); snd('rise'); FX.dust(e.x, e.y, 5); }
  },
  // stays away from you, phones for more Steves, and makes everybody near him hurry
  chief(e, h, dt) {
    if (e.st === 'dizzy') { if (e.t > .4) go(e, 'walk'); return; }
    if (e.st === 'call') {
      e.ph += dt * 1.4; e.sq = Math.sin(e.t * 34) * .03; if (e.t > 1 && !e.done) { e.done = true; snd('bell'); FX.pop(pick(WORDS.meeting), e.x, e.y - 88, { c: '#ffffff', life: 1.2 }); const n = G.slop.length > 40 ? 1 : LV('crowd') < 1 ? 2 : 3; for (let i = 0; i < n; i++) { const a = i * TAU / 3 + rnd(1); Director.put('steve', e.x + Math.cos(a) * 44, e.y + Math.sin(a) * 30, { cd: rnd(.8, 1.6) }); }
        for (const o of G.slop) if (o !== e && !o.strong && alive(o) && dist(o.x, o.y, e.x, e.y) < 170) { o.hurry = 4; o.vz = 90; o.z = .1; } }
      if (e.t > 1.6) { go(e, 'walk'); e.cd = rnd(6, 7.5); } return;
    }
    keepOff(e, h, dt, 118, 200); e.cd -= dt; if (e.cd < 0) { go(e, 'call'); e.done = false; e.vx = e.vy = 0; snd('warn'); }
  },
  // walks up, puts its feet in the ground, and shoots rows of letters with gaps
  board(e, h, dt) {
    if (e.st === 'dizzy') { if (e.t > .4) go(e, 'walk'); return; }
    if (e.st === 'plant') {
      const T = .75, G_ = .78; if (e.n < 4 && e.t > T + e.n * G_) { const a = aimAt(e, h, .15), odd = e.n % 2, n = odd ? 4 : 5; for (let i = 0; i < n; i++) { const b = a + (i - (n - 1) / 2) * .36; shootLetter(pick('GRANDOPENI'.split('')), e.x + Math.cos(b) * 18, e.y + 3 + Math.sin(b) * 10, b, 70, { z: 22, life: 2.5 }); } e.n++; e.sqv = 5; snd('shoot'); snd('dash'); }
      if (e.t > T + 4 * G_ + .3) { go(e, 'walk'); e.cd = rnd(2, 3); } return;
    }
    const d = walkTo(e, h, dt, e.speed); e.cd -= dt; if (e.cd < 0 && d < 175) { go(e, 'plant'); e.n = 0; e.sq = -.2; e.vx = e.vy = 0; snd('thud'); FX.dust(e.x - 20, e.y, 2); FX.dust(e.x + 20, e.y, 2); }
  }
};

// the big hand lands: hurts you on the ground, not in the air. Small slop only hops
function slapGround(e) {
  const M = CFG.slop.palm.mark; FX.shake(6, .3); FX.kick(0, 210); FX.freeze(5); snd('slam'); World.crack(e.x, e.y); FX.ring(e.x, e.y, 'goo', 5, 26); FX.dust(e.x, e.y, 8);
  for (const h of G.heroes) if (h.canBeHit() && Math.hypot((h.x - e.x) / M[0], (h.y - e.y) / M[1]) < 1) h.hurt(e.x, e.y - 2);
  for (const o of G.slop) if (o !== e && !o.strong && alive(o) && o.z <= 0 && dist(o.x, o.y, e.x, e.y) < 80) { o.vz = 150; o.z = .1; }
}
// bang. A bomb you hit away does not hurt you
function boom(x, y, by, hurtsYou) {
  const B = CFG.slop.bomb; FX.shake(6, .3); FX.kick(0, 150); FX.freeze(4); snd('boom'); snd('squish'); FX.ring(x, y, 'gold', 5, 28); FX.hit(x, y, 14, true); FX.anim('burstbig', 5, 20, x + 16, y + 2, 30, { over: 31 }); FX.anim('burstbig', 5, 17, x - 18, y + 2, 22, { over: 32 }); FX.dust(x, y, 7);
  for (let i = 0; i < 16; i++) { const a = rnd(TAU), v = rnd(60, 190); FX.bit({ x, y, z: 12, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6, vz: rnd(90, 260), t: rnd(.5, .95), spr: 'mash_' + irnd(4) }); }
  if (hurtsYou) for (const h of G.heroes) if (h.canBeHit() && Math.hypot((h.x - x) / B.mark[0], (h.y - y) / B.mark[1]) < 1) h.hurt(x, y);
  for (const o of G.slop) if (alive(o) && dist(o.x, o.y, x, y) < B.blast + o.r * .5) hurtSlop(o, B.damage, o.x - x, o.y - y, 190, by, 'boom');
  if (G.boss && G.boss.canHit() && G.boss.gap(x, y) < 24) G.boss.hurt(B.damage * 1.5, by, 'boom');
}

// a banana peel: slop slips on it and knocks the others over. You slide
function updatePeels(dt) {
  let n = 0; for (const p of G.peels) { p.t += dt; let gone = p.t > 11;
    if (p.t > .25) { for (const e of G.slop) if (!gone && alive(e) && !e.strong && e.z < 3 && Math.abs(e.x - p.x) < 9 && Math.abs(e.y - p.y) < 6 && Math.hypot(e.vx, e.vy) > 8) { gone = true; snd('miss'); FX.pop('SLIP!', e.x, e.y - 40, { c: '#ffea54', life: .6 }); e.hp = 0; launch(e, e.vx, e.vy, 210); e.by = p.by; countSmash(e, p.by, 'peel'); }
      for (const h of G.heroes) if (!gone && h.st === 'ground' && !G.quiet && h.ouch <= 0 && Math.abs(h.x - p.x) < 11 && Math.abs(h.y - p.y) < 8) { const v = Math.hypot(h.vx, h.vy); if (v > 40) { gone = true; h.slide(h.vx / v, h.vy / v); } } }
    if (gone) FX.anim('puff', 5, 20, p.x, p.y, 3); else G.peels[n++] = p; } G.peels.length = n;
}
function drawPeel(p, cx, cy) { if (p.t > 9.5 && (p.t * 12 | 0) % 2) return; const k = p.t < .12 ? p.t / .12 : 1; spr('shadow_9', p.x - cx, p.y - cy); sprX('peel', p.x - cx, p.y - cy + 1, 17, 17, k, k, 0); }

// ---- how each one goes
const ENDING = {
  // the top half flies away. The legs do not know that yet
  steve(e, dx, dy) { e.top = true; const a = Math.atan2(dy, dx) + (rnd() < .5 ? 1 : -1) * rnd(1.2, 2.4); G.slop.push(makeSlop('steve', e.x, e.y, { st: 'legs', dx: Math.cos(a), dy: Math.sin(a), side: rnd(-3.4, 3.4), puff: 0, life: rnd(1.1, 1.7) })); },
  // the letters fall out and hit the others
  sign(e, dx, dy, by) { const a = Math.atan2(dy, dx), L = [...LETTERS[e.look]]; L.forEach((ch, i) => { const b = a + (i - (L.length - 1) / 2) * .5, v = rnd(150, 200); G.shots.push({ kind: 'bit', ch, by, x: e.x, y: e.y, z: 16, vx: Math.cos(b) * v, vy: Math.sin(b) * v * .85, t: 0, life: rnd(.4, .6), w: 13, dmg: CFG.slop.sign.bits, pierce: 1, hit: [e] }); }); },
  // splits: one big hand, six small ones
  palm(e, dx, dy, by) { go(e, 'split'); e.by = by; snd('hurt'); },
  // the meeting is over. All Steves stop and look round
  chief(e, dx, dy, by) {
    launch(e, dx, dy, 190, by);
    snd('partgone'); FX.pop('MEETING OVER!', e.x, e.y - 96, { font: 'big', c: ['#ffffff', '#b8fff4', '#4fe6d4'], life: 1.3 }); for (let i = 0; i < 12; i++) { const a = rnd(TAU), v = rnd(20, 110); FX.bit({ x: e.x, y: e.y, z: 40, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6, vz: rnd(120, 280), g: 210, t: rnd(1, 1.7), spr: 'paper_' + irnd(3) }); }
    FX.bit({ x: e.x, y: e.y, z: 40, vx: rnd(-60, 60), vy: 30, vz: 260, t: 1.6, spr: 'mug' }); for (const o of G.slop) if (o.type === 'steve' && alive(o)) { go(o, 'dizzy'); o.t = -1.2; o.z = 0; }
  },
  // falls over, onto everybody on that side
  board(e, dx, dy, by) { go(e, 'fall'); e.by = by; e.dx = dx >= 0 ? 1 : -1; e.rot = 0; snd('miss'); }
};
function updateEnding(e, dt) {          // true: it was one of these
  if (e.st === 'legs') { const a = Math.atan2(e.dy, e.dx) + e.side * dt, v = 92; e.dx = Math.cos(a); e.dy = Math.sin(a); e.vx = e.dx * v; e.vy = e.dy * v; e.x += e.vx * dt; e.y += e.vy * dt; e.ph += dt * 4; e.face = e.vx > 0 ? 1 : -1; const x = e.x, y = e.y; World.block(e, 8); if (Math.abs(e.x - x) + Math.abs(e.y - y) > .5) { e.dx = -e.dx; e.dy = -e.dy; } if (e.t > e.life) { e.dead = true; FX.goo(e.x, e.y, 8, 3); FX.anim('puff', 5, 18, e.x, e.y, 6); snd('pop'); } return true; }
  if (e.st === 'split') { e.sq = Math.sin(e.t * 60) * .14; if (e.t > .5) { e.dead = true; FX.shake(5, .3); FX.flash = 2; snd('boom'); snd('squish'); FX.goo(e.x, e.y, 34, 14, 1.5); FX.hit(e.x, e.y, 30, true); for (let i = 0; i < 3; i++) World.stain(e.x + rnd(-26, 26), e.y + rnd(-12, 12), irnd(6)); FX.pop('HIGH SIX! x6', e.x, e.y - 76, { c: '#ffcaf2', life: 1 }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + .4; G.slop.push(makeSlop('hand', e.x, e.y, { st: 'spat', z: 30, vx: Math.cos(a) * 105, vy: Math.sin(a) * 78, vz: rnd(150, 210), sq: .3 })); } } return true; }
  if (e.st === 'fall') { const k = Math.min(1, Math.max(0, e.t - .12) / .42); e.rot = e.dx * ease.in(k) * Math.PI / 2; if (k >= 1 && !e.done) { e.done = true; e.t = 1; FX.shake(7, .35); FX.kick(0, 220); FX.freeze(5); snd('slam'); for (let i = 0; i < 5; i++) FX.dust(e.x + e.dx * (12 + i * 16), e.y + 2, 3); FX.sparks(e.x + e.dx * 50, e.y, 10, 18, ['#ffffff', '#ffd742', '#ff7258'], 1.2); for (const o of G.slop) if (o !== e && alive(o)) { const x = (o.x - e.x) * e.dx; if (x > -10 && x < 96 && Math.abs(o.y - e.y) < 30) { if (o.strong) hurtSlop(o, 14, e.dx, 0, 100, e.by, 'fall'); else flatten(o, e.by, 'fall'); } } if (G.boss && G.boss.canHit() && G.boss.gap(e.x + e.dx * 50, e.y) < 40) G.boss.hurt(30, e.by, 'fall'); }
    if (e.done && e.t > 1.7) { e.dead = true; for (let i = 0; i < 3; i++) { FX.goo(e.x + e.dx * (14 + i * 28), e.y, 8, 4); FX.anim('puff', 5, 16, e.x + e.dx * (14 + i * 28), e.y, 6, { over: 4 }); } snd('pop'); } return true; }
  return false;
}
