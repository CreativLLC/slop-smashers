'use strict';
// The monsters: how they are hit, how they fly, and how they are drawn. What each one does is in kinds.js.
// fy = where the face is in the picture, for the text boxes
const SHAPE = {
  hand: { cx: 18, cy: 40, n: 6, fps: 9 }, steve: { cx: 21, cy: 44, n: 6, fps: 15 }, banana: { cx: 19, cy: 40, n: 6, fps: 11 }, sign: { cx: 23, cy: 42, n: 6, fps: 8 }, bomb: { cx: 24, cy: 51, n: 6, fps: 13, fy: 31 },
  palm: { cx: 45, cy: 80, n: 6, fps: 7, fy: 54 }, chief: { cx: 38, cy: 84, n: 6, fps: 11, fy: 24 }, board: { cx: 49, cy: 83, n: 6, fps: 7, fy: 30 }
};
const SIGN_KIND = ['welcmoe', 'stpo', 'exti', 'sael'];

function makeSlop(type, x, y, o) {
  const c = CFG.slop[type], e = { type, x, y, z: 0, vx: 0, vy: 0, vz: 0, hp: c.hp, r: c.r, h: c.h, strong: !!c.strong, speed: c.speed * rnd(.88, 1.14), st: 'rise', t: 0, ph: rnd(1), face: 1, flash: 0, sq: 0, sqv: 0, rot: 0, spin: 0, cd: rnd(1.4, 3.2), look: type === 'sign' ? pick(SIGN_KIND) : '', dx: 0, dy: 0, kx: 0, ky: 0, chain: 0, hurry: 0, puff: 0, dead: false };
  if (type === 'hand' && G.time < 30) e.speed *= .8; if (!e.strong) e.speed *= 1 + CFG.run.faster * clamp(G.time / CFG.run.bossAt, 0, 1); for (const t of CFG.run.tougher) if (G.time > t) e.hp += CFG.run.tougherBy * c.tough; if (e.strong && G.two) e.hp *= 1.4; if (e.strong || LV('tough') < 1) e.hp = Math.max(Math.min(c.hp, 2), e.hp * LV('tough')); e.speed *= LV('speed'); e.max = e.hp;
  return Object.assign(e, o);
}
const GONE = new Set(['fly', 'flat', 'rise', 'spat', 'legs', 'split', 'fall']);
const alive = e => !e.dead && !GONE.has(e.st);
function nearHero(x, y) { let b = null, bd = 1e9; for (const h of G.heroes) if (h.canPlay()) { const d = dist(x, y, h.x, h.y); if (d < bd) { bd = d; b = h; } } return b; }
// slop wants your lost part too: hands and bananas near it go and stand round it
function lostNear(x, y) { for (const p of G.picks) if (p.knocked && dist(x, y, p.x, p.y) < CFG.guard) return p; return null; }
function nearestSlop(x, y, r, skip) { let b = null, bd = r; for (const e of G.slop) if (alive(e) && e !== skip) { const d = dist(x, y, e.x, e.y) - (e.strong ? e.r - 8 : 0); if (d < bd) { bd = d; b = e; } } if (G.boss && G.boss.canHit()) { const d = G.boss.gap(x, y); if (d < bd) b = G.boss; } return b; }

function countSmash(e, hero, how) {
  G.stats.smashed++; G.stats.by[kindOf[e.type]]++; if (e.strong) G.stats.strong++; G.stats.how[how] = (G.stats.how[how] || 0) + 1; if (hero) { hero.smashed++; hero.addCharge(how === 'special' ? 0 : (e.strong ? 5 : 1) * (how === 'bounce' ? 1.3 : 1) / (CFG.special.smashesToFill + CFG.special.moreEachTime * hero.slams) / LV('special')); }
  for (const h of G.heroes) if (h.st === 'bubble' && hero && hero !== h) h.helped();
  Director.maybeDrop(e, hero);
}
function hurtSlop(e, dmg, dx, dy, power, hero, how) {
  if (!alive(e)) return false;
  if (e === G.boss) { G.boss.hurt(dmg, hero, how); return true; }
  e.hp -= dmg; if (e.strong && G.time - (e.lit || -9) < .45 && e.hp > 0) e.flash = Math.max(e.flash, 2); else { e.flash = 3 + (e.strong ? 1 : 0); e.lit = G.time; } const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
  if (e.hp <= 0) { e.hp = 0; if (e.strong) { FX.freeze(8); FX.shake(4, .2); snd('bigslap'); ENDING[e.type](e, dx, dy, hero); } else launch(e, dx, dy, power, hero); countSmash(e, hero, how); return true; }
  if (e.strong) { e.kx += dx * power * .14; e.ky += dy * power * .14; e.sqv -= 2.4; return true; }       // the strong ones do not stop for a small hit
  e.kx = dx * power * .9; e.ky = dy * power * .9; e.sqv = -7; if (e.st === 'ready' || e.st === 'lunge' || e.st === 'run') { e.st = 'dizzy'; e.t = .3; e.z = 0; }
  return true;
}
function launch(e, dx, dy, power, hero) {
  if (!e.strong && ENDING[e.type] && e.st !== 'legs') ENDING[e.type](e, dx, dy, hero); e.by = hero; e.top = e.type === 'steve' && e.st !== 'legs'; e.legs = e.st === 'legs';
  e.st = 'fly'; e.t = 0; e.vx = dx * power * 1.15; e.vy = dy * power * .9; e.vz = e.type === 'bomb' ? 105 : 120 + power * .55; e.spin = (dx >= 0 ? 1 : -1) * rnd(11, 19); e.z = Math.max(e.z, 6); e.sq = -.35; e.sqv = 9;
  FX.goo(e.x, e.y, 14, 2);
}
// jumped on. The strong ones only lose some life
function flatten(e, hero, how = 'bounce') {
  if (e.strong) { hurtSlop(e, CFG.timing.strongDamage + (hero ? hero.combo : 0), 0, .1, 0, hero, how); e.sq = -.3; e.sqv = 0; snd('squish'); return; }
  e.st = 'flat'; e.t = 0; e.z = 0; e.hp = 0; e.by = hero; FX.goo(e.x, e.y, 5, 4); snd('squish'); countSmash(e, hero, how);
}
function burstSlop(e) {
  e.dead = true; if (e.type === 'bomb') { boom(e.x, e.y, e.by); return; }
  FX.goo(e.x, e.y, Math.max(4, e.z), 4, 1.1); FX.anim('puff', 5, 18, e.x, e.y, 6, { over: 4 }); if (rnd() < .16) World.stain(e.x, e.y, irnd(6)); snd('pop');
  if (e.type === 'banana' && G.peels.length < 8 && rnd() < .6 && !G.quiet) G.peels.push({ x: e.x, y: e.y, t: 0, by: e.by });
}

function updateSlop(dt) {
  const L = G.slop;
  for (let i = 0; i < L.length; i++) {
    const e = L[i]; if (e.dead) continue; e.t += e.st === 'ready' || e.st === 'plant' ? dt / LV('warn') : dt; if (e.flash > 0) e.flash--; if (e.hurry > 0) { e.hurry -= dt; if (rnd() < dt * 5) FX.anim('puff', 5, 22, e.x - e.vx * .1, e.y, 2, { over: -2 }); }
    e.sqv += (-e.sq * 260 - e.sqv * 15) * dt; e.sq = clamp(e.sq + e.sqv * dt, -.55, .6);
    if (e.st === 'rise') { if (e.t > (e.strong ? 1.1 : .62)) { e.st = 'walk'; e.t = 0; e.sq = -.5; e.vz = 150; e.z = 1; snd('spawn'); FX.goo(e.x, e.y, 4, e.strong ? 12 : 3, e.strong ? 1.3 : .7); if (e.strong) { FX.shake(3, .25); FX.dust(e.x, e.y, 7); snd('thud'); } } continue; }
    if (updateEnding(e, dt)) continue;
    if (e.st === 'spat') { e.vz -= 520 * dt; e.x += e.vx * dt; e.y += e.vy * dt; e.z += e.vz * dt; World.block(e, 6); if (e.z <= 0) { e.z = 0; e.vz = 0; e.st = 'walk'; e.t = 0; e.sq = -.4; FX.dust(e.x, e.y, 2); } continue; }
    if (e.st === 'fly') {
      e.vz -= 620 * dt; e.x += e.vx * dt; e.y += e.vy * dt; e.z += e.vz * dt; e.rot += e.spin * dt;
      if (e.chain < 2 && !e.high) for (const o of L) if (o !== e && alive(o) && Math.abs(o.x - e.x) < 17 && Math.abs(o.y - e.y) < 13 && e.z < 34) {     // bowling
        e.chain++; const d = Math.hypot(e.vx, e.vy) || 1; hurtSlop(o, 1, e.vx / d + rnd(-.4, .4), e.vy / d + rnd(-.4, .4), Math.max(70, d * .75), e.by, 'bowl'); if (o.st === 'fly') { o.chain = e.chain; o.by = e.by; } snd('thud'); FX.hit((e.x + o.x) / 2, (e.y + o.y) / 2, 16); if (e.type === 'bomb') { e.z = 0; e.vz = -1; } break;
      }
      if (e.z <= 0 && e.vz < 0) burstSlop(e);
      continue;
    }
    if (e.st === 'flat') { if (e.t > .3) burstSlop(e); continue; }
    // knock-back
    if (e.kx || e.ky) { e.x += e.kx * dt; e.y += e.ky * dt; e.kx *= .86; e.ky *= .86; if (Math.abs(e.kx) + Math.abs(e.ky) < 6) e.kx = e.ky = 0; }
    if (e.st !== 'lunge' && !(e.type === 'palm' && (e.st === 'ready' || e.st === 'drop')) && e.z > 0 || e.vz > 0) { e.vz -= 700 * dt; e.z += e.vz * dt; if (e.z <= 0) { e.z = 0; e.vz = 0; e.sq = -.2; } }
    let h = nearHero(e.x, e.y); if (h && (e.type === 'hand' || e.type === 'banana') && e.st === 'walk') { const p = lostNear(e.x, e.y); if (p) h = { x: p.x + Math.cos(i * 2.4) * 28, y: p.y + Math.sin(i * 2.4) * 18, vx: 0, vy: 0 }; } if (!h) { e.ph += dt * 1.2; continue; }
    e.cd += dt * (1 - LV('attack')); THINK[e.type](e, h, dt); World.block(e, e.r * .7);
    if (Math.abs(e.vx) > 4) e.face = e.vx > 0 ? 1 : -1;
  }
  // they push each other apart, so the crowd is a crowd and not one pile
  for (let i = 0; i < L.length; i++) { const a = L[i]; if (!alive(a) || a.st === 'lunge' || a.st === 'run' || a.z > 20) continue;
    for (let j = i + 1; j < L.length; j++) { const b = L[j]; const dx = b.x - a.x; if (dx > 30 || dx < -30) continue; const dy = (b.y - a.y) * 1.35; if (dy > 30 || dy < -30 || !alive(b) || b.st === 'lunge' || b.st === 'run' || b.z > 20) continue;
      const d = dx * dx + dy * dy, m = (a.r + b.r) * .82; if (d < m * m && d > .01) { const q = Math.sqrt(d), p = (m - q) * .16, wa = a.strong && !b.strong ? .1 : 1, wb = b.strong && !a.strong ? .1 : 1; a.x -= dx / q * p * wa; b.x += dx / q * p * wb; a.y -= dy / q * p * .7 * wa; b.y += dy / q * p * .7 * wb; } } }
  let n = 0; for (const e of L) if (!e.dead) L[n++] = e; L.length = n;
}

// on the ground, under everything: shadows, and marks that say what will happen
function slopShadow(e, cx, cy) {
  const x = e.x - cx, y = e.y - cy, S = e.strong; if (e.dead) return;
  if (e.st === 'rise') { const f = Math.min(5, Math.floor(e.t * (S ? 7 : 11))); if (S) sprX('puddle_' + f, x, y, 22, 14, 1.9, 1.7, 0); else spr('puddle_' + f, x, y, 22, 14); return; }
  if (e.type === 'palm' && (e.st === 'ready' && e.t > .25 || e.st === 'drop')) { danger(x, y, CFG.slop.palm.mark, clamp((e.t - .25) / 1.2, 0, 1)); spr('palmmark_' + ((G.time * 9 | 0) % 3), x, y); }
  if (e.type === 'bomb' && e.st === 'ready') danger(x, y, CFG.slop.bomb.mark, e.t / CFG.slop.bomb.fuse), spr('boommark_' + ((G.time * 9 | 0) % 3), x, y);
  if (e.type === 'steve' && e.st === 'ready') for (let i = 1; i < 9; i++) { const k = i * 15 + (e.t * 90) % 15, px = Math.round(x + e.dx * k), py = Math.round(y + e.dy * k); box(px - 3, py - 2, 6, 4, INK); box(px - 2, py - 1, 4, 2, i % 2 ? '#ffffff' : '#ff7258'); }
  if (e.type === 'board') { if (e.st === 'fall') { spr('shadow_28', x + e.dx * 46 * Math.abs(Math.sin(e.rot)), y); return; } spr('shadow_16', x - 19, y); spr('shadow_16', x + 19, y); }
  else if (S) spr(e.z > 24 ? 'shadow_13' : 'shadow_20', x, y); else spr(e.z > 24 ? 'shadow_9' : 'shadow_13', x, y);
}
// a red spot that fills up. Full = now
function danger(x, y, m, k) { ctx.fillStyle = 'rgba(255,50,70,.2)'; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(y), m[0], m[1], 0, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,50,70,.3)'; ctx.beginPath(); ctx.ellipse(Math.round(x), Math.round(y), m[0] * k, m[1] * k, 0, 0, TAU); ctx.fill(); }
function slopPic(e) {
  const s = SHAPE[e.type], n = Math.floor(((e.ph % 1) + 1) % 1 * s.n) % s.n, hurt = e.st === 'fly' || e.st === 'flat' || e.st === 'dizzy' || e.st === 'split' || e.st === 'fall' || e.flash > 0;
  if (e.st === 'legs' || e.legs) return 'legs_' + n; if (e.top && e.st === 'fly') return 'legs_top';
  if (e.type === 'banana' && e.st === 'lunge') return 'banana_dive'; if (e.type === 'palm' && (e.st === 'ready' || e.st === 'drop')) return 'palm_up';
  if (e.type === 'bomb' && e.st === 'ready' && (e.t * (5 + e.t * 11) | 0) % 2 === 0) return 'bomb_hot_' + (e.t * 12 & 1);
  if (hurt) return e.type === 'sign' ? 'sign_' + e.look + '_hurt' : e.type + '_hurt';
  if (e.st === 'call') return 'chief_call_' + (e.t * 7 & 1); if (e.st === 'plant') return 'board_plant_' + (e.t * 7 & 1);
  return (e.type === 'sign' ? 'sign_' + e.look : e.type) + '_' + n;
}
function drawSlop(e, cx, cy) {
  if (e.st === 'rise') return; const s = SHAPE[e.type], x = e.x - cx, y = e.y - cy, k = slopPic(e);
  const img = e.flash > (e.strong ? 2 : 1) ? IMG.flash : undefined, flip = e.type !== 'sign' && e.type !== 'board' && e.face < 0 ? -1 : 1;
  if (e.st === 'flat') { const p = Math.min(1, e.t / .07); sprX(k, x, y, s.cx, s.cy, flip * lerp(1, 1.75, p), lerp(1, .22, p) + Math.sin(e.t * 40) * .03, 0); return; }
  if (e.st === 'fall') { const q = Math.abs(e.rot) / (Math.PI / 2); ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.scale(1, lerp(1, .42, q * q)); sprX(k, 0, 0, s.cx, s.cy, 1, 1, e.rot, e.done && e.t < 1.05 ? IMG.flash : undefined); ctx.restore(); return; }
  if (e.st === 'fly' || (e.st === 'lunge' && e.type === 'banana')) { sprX(k, x, y - e.z - 16, s.cx, s.cy - 17, flip * (1 - e.sq * .7) * (e.big || 1), (1 + e.sq) * (e.big || 1), e.rot, img); return; }
  const grow = e.type === 'bomb' && e.st === 'ready' ? 1 + e.t / CFG.slop.bomb.fuse * .3 : 1;
  sprX(k, x, y - e.z, s.cx, s.cy, flip * (1 - e.sq * .75) * grow, (1 + e.sq) * grow, 0, img);
  if ((e.st === 'ready' && ['banana', 'steve', 'sign'].includes(e.type)) && (e.t * 14 | 0) % 2 === 0) text('label', '!', x, y - 54, '#ff5a5f', .5, '#ffffff');
  if (e.st === 'dizzy' && ['banana', 'steve', 'palm'].includes(e.type)) { const q = e.type === 'palm' ? 2 : 1; for (let i = 0; i < 2 + q; i++) { const a = e.t * 7 + i * TAU / (2 + q); spr('twinkle_2', x + Math.cos(a) * 11 * q, y - (q > 1 ? 62 : 42) + Math.sin(a) * 4); } }
  if (e.strong && alive(e)) lifeBar(x, y - e.z - s.cy + -6, e.hp / e.max, e.type);
}
function lifeBar(x, y, k, type) { const w = 38, X = Math.round(x - w / 2); y = Math.round(Math.max(48, y)); box(X - 1, y, w + 2, 6, INK); box(X, y - 1, w, 8, INK); box(X, y, w, 6, '#4c1026'); const n = Math.max(1, Math.round(w * k)); box(X, y, n, 6, k > .5 ? '#e03a40' : '#ff7a30'); box(X, y, n, 2, k > .5 ? '#ff8a78' : '#ffd08a'); }

// ---- things that fly at the heroes, and words that fly at the slop
function updateShots(dt) {
  const S = G.shots; let n = 0;
  for (const s of S) {
    s.t += dt; s.x += s.vx * dt; s.y += s.vy * dt; let gone = s.t > s.life || s.x < 14 || s.x > CFG.WORLD_W - 14 || s.y < 84 || s.y > CFG.WORLD_H;
    if (s.bad) { for (const h of G.heroes) if (!gone && h.canBeHit() && Math.abs(h.x - s.x) < (s.rx || s.r) + h.r * .7 && Math.abs(h.y - s.y) < s.r * .8 + h.r * .6) { h.hurt(s.x - s.vx, s.y - s.vy); gone = true; } }
    else {
      for (const e of G.slop) if (alive(e) && !s.hit.includes(e) && Math.abs(e.x - s.x) < s.w / 2 + e.r * .7 && Math.abs(e.y - s.y) < 13) { s.hit.push(e); hurtSlop(e, s.dmg, s.vx, s.vy, 120, s.by, 'word'); FX.hit(e.x, e.y, 16); snd('thud'); if (--s.pierce <= 0) { gone = true; break; } }
      if (!gone && G.boss && G.boss.canHit() && !s.hit.includes(G.boss) && G.boss.gap(s.x, s.y) < 10) { s.hit.push(G.boss); G.boss.hurt(s.dmg, s.by, 'word'); gone = true; }
      if (s.good) for (const b of S) if (b.bad && Math.abs(b.x - s.x) < s.w / 2 && Math.abs(b.y - s.y) < 12) { b.t = 99; FX.hit(b.x, b.y, 14); }
    }
    if (gone) { if (s.kind === 'letter') FX.anim('puff', 5, 20, s.x, s.y, s.z); else if (!s.bad && s.kind !== 'wave' && s.kind !== 'bit') FX.anim('puff', 5, 22, s.x, s.y, 14); } else S[n++] = s;
  } S.length = n;
}
function drawShot(s, cx, cy) {
  const x = s.x - cx, y = s.y - s.z - cy;
  if (s.kind === 'bit') { text('big', s.ch, Math.round(x), Math.round(y - 20 + Math.sin(s.t * 30) * 2), '#fff0c8', .5, '#3c2020'); return; }
  if (s.kind === 'wave') { const i = Math.round((s.a + 1) / TAU * 16) & 15; sprX('slash0_' + i + '_' + (s.t > .35 ? 2 : 1), x - Math.cos(s.a) * 40, y - Math.sin(s.a) * 40, null, null, 1, 1, 0); return; }
  if (s.kind === 'letter') { spr('ball', x, y); text('label', s.ch, x + Math.sin(s.t * 12), y - 5, '#ffffff', .5, '#3a1560'); }
  else if (s.kind === 'dash') spr('dash_' + ((s.t * 10 | 0) % 2), x, y);
  else { const c = textCanvas('label', s.str, s.good ? ['#fff6c0', '#ffd742', '#ff9a2c'] : ['#ffcaf2', '#ff74d2', '#c241da'], s.good ? '#4a1c10' : '#3a1560', 1), k = Math.min(1, s.t * 9), wob = s.good ? 0 : Math.sin(s.t * 18) * .22; ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.rotate(wob); ctx.scale(k, k); ctx.drawImage(c, -Math.round(c.width / 2), -Math.round(c.height / 2)); ctx.restore(); }
}
