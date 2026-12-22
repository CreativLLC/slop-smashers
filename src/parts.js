'use strict';
// Parts on the hero. Each part is a weapon, a piece of armour, and a joke.
const makePart = (type, good) => ({ type, good, g: good ? 1 : 0, cd: rnd(.2, .7), a: rnd(TAU), pop: 1, st: '', t: 0, x: 0, y: 0, z: 0, kick: 0, kx: 1 });
const PV = (p, k) => CFG.part[p.type][k][p.g];

function splash(x, y, r, dmg, power, hero, how) { for (const e of G.slop) if (alive(e) && dist(x, y, e.x, e.y) < r + e.r) hurtSlop(e, dmg, e.x - x, e.y - y, power, hero, how); if (G.boss && G.boss.canHit() && G.boss.gap(x, y) < r) G.boss.hurt(dmg, hero, how); }

function updateParts(h, dt) {
  let hi = 0; const hands = h.parts.filter(p => p.type === 'hand').length, active = h.canPlay();
  for (const p of h.parts) {
    p.t += dt; if (p.pop > 0) p.pop = Math.max(0, p.pop - dt * 4); if (p.kick > 0) p.kick -= dt; if (active && !G.quiet) p.cd -= dt;
    if (p.type === 'hand') {
      const a = h.orbit + hi++ / hands * TAU, R = (p.good ? 34 : 27) + h.r, ox = h.x + Math.cos(a) * R, oy = h.y + 1 + Math.sin(a) * R * .5, oz = h.z + 15 + Math.sin(p.t * 5) * 2;
      if (p.st === 'go') {
        const e = p.goal, k = Math.min(1, p.t / .13); const tx = e.x, ty = e.y + 1; p.x = lerp(p.sx, tx, ease.in(k)); p.y = lerp(p.sy, ty, ease.in(k)); p.z = lerp(p.sz, 16, k);
        if (k >= 1) {
          const dx = p.x - h.x, dy = p.y - h.y; if (alive(e)) hurtSlop(e, PV(p, 'damage'), dx || h.face, dy, p.good ? 260 : 170, h, 'slap'); if (p.good) { splash(p.x, p.y, PV(p, 'splash'), 2, 210, h, 'slap'); FX.kick(Math.sign(dx) * 50, 20); }
          snd(p.good ? 'bigslap' : 'slap'); FX.hit(p.x, p.y, 16); p.st = 'back'; p.t = 0; p.sx = p.x; p.sy = p.y; p.sz = p.z;
        }
      } else if (p.st === 'back') { const k = Math.min(1, p.t / .24); p.x = lerp(p.sx, ox, ease.io(k)); p.y = lerp(p.sy, oy, ease.io(k)); p.z = lerp(p.sz, oz, k); if (k >= 1) p.st = ''; }
      else {
        p.x = ox; p.y = oy; p.z = oz;
        if (p.cd <= 0 && active) { const e = nearestSlop(h.x, h.y, PV(p, 'range')); if (e) { p.st = 'go'; p.t = 0; p.goal = e; p.sx = p.x; p.sy = p.y; p.sz = p.z; p.dir = Math.atan2(e.y - p.y, e.x - p.x); p.cd = PV(p, 'every') * rnd(.9, 1.1); } else p.cd = .08; }
      }
    } else if (p.type === 'legs') {
      if (p.cd <= 0 && active && h.z < 10) { const e = nearestSlop(h.x, h.y, PV(p, 'range') + h.r * .4 + 8); if (e) { p.cd = PV(p, 'every') * rnd(.9, 1.1); p.kick = .2; p.kx = e.x >= h.x ? 1 : -1; hurtSlop(e, PV(p, 'damage'), e.x - h.x, e.y - h.y, p.good ? 280 : 165, h, 'kick'); if (p.good) { splash(e.x, e.y, 18, 2, 200, h, 'kick'); } snd('kick'); FX.hit(lerp(h.x, e.x, .7), lerp(h.y, e.y, .7), 10); } else p.cd = .08; }
    } else if (p.type === 'sign') {
      if (p.cd <= 0 && active) { const e = nearestSlop(h.x, h.y, PV(p, 'range')); if (e) {
        p.cd = PV(p, 'every') * rnd(.92, 1.08); p.pop = .7; const str = pick(p.good ? WORDS.good : WORDS.bad), a = Math.atan2(e.y - h.y, e.x - h.x), v = PV(p, 'speed');
        G.shots.push({ kind: 'word', str, good: p.good, by: h, x: h.x + Math.cos(a) * 8, y: h.y + Math.sin(a) * 5, z: 20 + h.z * .5, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0, life: PV(p, 'range') / v + .25, w: textW('label', str, 1), dmg: PV(p, 'damage'), pierce: PV(p, 'pierce'), hit: [] }); snd(p.good ? 'goodword' : 'word'); } else p.cd = .1; }
    } else if (p.type === 'banana') {
      if (p.st === 'fly') {
        const R = PV(p, 'range'), k = p.t / .85; p.a += dt * 24;
        if (k < .5) { const q = Math.sin(k * Math.PI); p.x = p.sx + Math.cos(p.dir) * R * q; p.y = p.sy + Math.sin(p.dir) * R * q; }
        else { const q = ease.in(Math.min(1, (k - .5) * 2)), fx = p.sx + Math.cos(p.dir) * R, fy = p.sy + Math.sin(p.dir) * R; p.x = lerp(fx, h.x, q); p.y = lerp(fy, h.y, q); if (k >= 1) { p.st = ''; p.pop = .8; p.cd = PV(p, 'every') * rnd(.9, 1.1); } if (!p.back) { p.back = true; p.hit = []; } }
        p.z = 14 + h.z * .3; const s = PV(p, 'size'); if ((p.t * 12 | 0) !== p.w) { p.w = p.t * 12 | 0; if (p.good) FX.anim('twinkle', 4, 14, p.x + rnd(-6, 6), p.y, p.z + rnd(-6, 6)); }
        for (const e of G.slop) if (alive(e) && !p.hit.includes(e) && dist(p.x, p.y, e.x, e.y) < s + e.r * .8) { p.hit.push(e); hurtSlop(e, PV(p, 'damage'), Math.cos(p.dir) + rnd(-.5, .5), Math.sin(p.dir) + rnd(-.5, .5), p.good ? 220 : 130, h, 'banana'); FX.hit(e.x, e.y, 16); snd('thud'); }
        if (G.boss && G.boss.canHit() && !p.hit.includes(G.boss) && G.boss.gap(p.x, p.y) < s) { p.hit.push(G.boss); G.boss.hurt(PV(p, 'damage'), h, 'banana'); }
      } else if (p.cd <= 0 && active) { const e = nearestSlop(h.x, h.y, PV(p, 'range')); if (e) { p.st = 'fly'; p.t = 0; p.back = false; p.hit = []; p.w = 0; p.sx = h.x; p.sy = h.y; p.x = h.x; p.y = h.y; p.dir = Math.atan2(e.y - h.y, e.x - h.x); snd('throw'); } else p.cd = .08; }
    }
  }
}

const isFree = p => p.type === 'hand' || (p.type === 'banana' && p.st === 'fly');       // drawn on their own, not on the body
function drawFree(p, cx, cy) {
  const x = p.x - cx, y = p.y - p.z - cy, q = p.good ? 'good' : 'ugly'; let i;
  if (p.type === 'banana') i = Math.floor(p.a / TAU * 16) & 15;
  else if (p.st === 'go') i = Math.round((p.dir + Math.PI / 2) / TAU * 16) & 15; else i = Math.round(Math.sin(p.t * 3 + p.a) * 1.6) & 15;
  const s = 1 + p.pop * .5; if (p.pop > .02) sprX('part_' + p.type + '_' + q + '_' + i, x, y, null, null, s, s, 0, p.pop > .8 ? IMG.flash : undefined); else spr('part_' + p.type + '_' + q + '_' + i, x, y);
}

// ---- parts lying on the ground
function dropPart(type, good, x, y, o) { const p = Object.assign({ type, good, x, y, z: 14, vx: rnd(-50, 50), vy: rnd(-30, 30), vz: rnd(170, 220), t: 0, life: CFG.pickupLife, lock: .35, knocked: false, lx: x, ly: y }, o); G.picks.push(p); return p; }
// a new part from a monster. It must be easy to see: gold light, gold edge, a sound, an arrow (src/ui.js)
function giftPart(type, x, y, o) { const p = dropPart(type, false, x, y, Object.assign({ gift: true }, o)); snd('drop'); FX.stars(x, y, 16, 7); return p; }
const giftPics = {};
function giftPic(type) {       // the part, bigger, with a gold edge and a dark line. Made once
  if (giftPics[type]) return giftPics[type]; const S = 84, X = 42, Y = 76, [f, ax, ay] = PICK[type], k = 'part_' + type + '_ugly' + f, s = 1.35, old = ctx, ink = mkCanvas(S, S), gold = mkCanvas(S, S);
  const edge = ([c, g], r, col) => { ctx = g; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; sprX(k, X + Math.round(Math.cos(a) * r), Y + Math.round(Math.sin(a) * r), ax, ay, s, s, 0); } g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'source-over'; };
  edge(ink, 4, INK); edge(gold, 3, K.gold); ctx = ink[1]; ctx.drawImage(gold[0], 0, 0); sprX(k, X, Y, ax, ay, s, s, 0); ctx = old; return giftPics[type] = [ink[0], X, Y];
}
function updatePicks(dt) {
  const L = G.picks; let n = 0;
  for (const p of L) {
    p.t += dt; p.lock -= dt; p.vz -= 560 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; World.block(p, 8);
    if (p.z <= 0) { p.z = 0; if (p.vz < -60) { p.vz *= -.45; FX.dust(p.x, p.y, 1); } else p.vz = 0; p.vx *= .72; p.vy *= .72; }
    let got = false;
    if (p.lock <= 0) for (const h of G.heroes) if (h.canPlay()) {
      const d = dist(p.x, p.y, h.x, h.y); if (d < 34 && p.z < 12) { p.x += (h.x - p.x) * .1; p.y += (h.y - p.y) * .1; }
      if (d < 15 + h.r * .4 && h.z < (p.knocked ? 10 : 26)) { h.take(p); got = true; break; }
    }
    if (!got && p.t > p.life) { got = true; FX.anim('puff', 5, 16, p.x, p.y, 6); snd('partgone'); }
    if (!got) L[n++] = p;
  } L.length = n;
}
const PICK = { hand: ['_0', 18, 30], legs: ['_1', 14, 24], sign: ['_4', 38, 39], banana: ['_1', 15, 24] }, PICKG = { hand: ['_0', 26, 44], legs: ['_1', 20, 34], sign: ['_4', 44, 45], banana: ['_1', 24, 38] };
const pickTop = p => p.gift ? PICK[p.type][2] * 1.35 + 6 : p.good ? PICKG[p.type][2] * 1.2 : PICK[p.type][2] * 1.5;       // how high a lost part is
function drawPick(p, cx, cy) {
  const left = p.life - p.t; if (left < 2.6 && (p.t * (left < 1.2 ? 16 : 8) | 0) % 2) return;
  const [f, ax, ay] = (p.good ? PICKG : PICK)[p.type], bob = p.z > 0 ? 0 : Math.abs(Math.sin(p.t * 4.4)) * 4, x = p.x - cx, y = p.y - cy - p.z - bob;
  const w = p.z > 0 ? 0 : Math.sin(p.t * 8.8) * .06;
  if (p.knocked) { const k = 'part_' + p.type + '_' + (p.good ? 'good' : 'ugly') + f, s = p.good ? 1.2 : 1.5; for (const [i, j] of [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, 1], [1, -1], [-1, 1]]) sprX(k, x + i, y + j, ax, ay, s + w, s - w, 0, IMG.flash); sprX(k, x, y, ax, ay, s + w, s - w, 0); return; }      // yours: big, with a white edge
  if (p.gift) { const [c, X, Y] = giftPic(p.type), b = p.z > 0 ? 0 : Math.abs(Math.sin(p.t * 4.4)) * 6; ctx.save(); ctx.translate(Math.round(p.x - cx), Math.round(p.y - cy - p.z - b)); ctx.scale(1 + w, 1 - w); ctx.drawImage(c, -X, -Y); ctx.restore(); if ((p.t * 4 | 0) % 2) spr('twinkle_' + ((p.t * 16 | 0) % 4), x + ((p.t * 4 | 0) * 13 % 36) - 18, y - 6 - ((p.t * 4 | 0) * 17 % 34)); return; }
  sprX('part_' + p.type + '_' + (p.good ? 'good' : 'ugly') + f, x, y, ax, ay, 1 + w, 1 - w, 0);
  if (p.good && (p.t * 6 | 0) % 3 === 0) spr('twinkle_' + ((p.t * 12 | 0) % 4), x + ((p.t * 6 | 0) * 7 % 24) - 12, y - 8 - ((p.t * 6 | 0) * 11 % 26));
}
function pickRing(p, cx, cy) {       // a ring that runs out: this part was yours a moment ago
  spr('shadow_9', p.x - cx, p.y - cy); if (p.gift) {       // new: gold light from the sky, and one ring that runs out when it falls
    const X = Math.round(p.x - cx), Y = Math.round(p.y - cy), q = Math.sin(p.t * 5) * 2, k = Math.min(1, p.t * 5), end = p.life - p.t < 2.6 ? .5 : 1; for (const [w, a] of [[32 + q, .2], [20 + q, .26], [8, .4]]) { ctx.fillStyle = 'rgba(255,220,90,' + a * end + ')'; ctx.fillRect(Math.round(X - w * k / 2), 0, Math.round(w * k), Math.max(0, Y)); }
    dotRing(X, Y, 19 + q, 10 + q * .5, 14, K.gold); if (p.t < .45) dotRing(X, Y, 20 + p.t * 130, 11 + p.t * 70, 20, '#ffffff'); return;
  } if (!p.knocked) return; const k = 1 - p.t / p.life, hot = k < .4 && (p.t * 8 | 0) % 2, X = Math.round(p.x - cx), Y = Math.round(p.y - cy), q = Math.sin(p.t * 7) * 2;
  // a red light from the sky on the part, and dots that run from you to it
  for (const [w, a] of [[34 + q, .16], [22 + q, .22], [10, .34]]) { ctx.fillStyle = 'rgba(255,96,110,' + a + ')'; ctx.fillRect(Math.round(X - w / 2), 0, Math.round(w), Math.max(0, Y)); }
  const h = p.owner; if (h && h.canPlay()) { const d = dist(h.x, h.y, p.x, p.y), n = Math.floor(d / 14); for (let i = 0; i < n; i++) { const u = (i + (p.t * 2.4) % 1) / n; if (u * d > 16 && u * d < d - 24) { const u0 = Math.round(lerp(h.x, p.x, u) - cx), v0 = Math.round(lerp(h.y, p.y, u) - cy); box(u0 - 3, v0 - 2, 6, 4, INK); box(u0 - 2, v0 - 1, 4, 2, '#ff8a92'); } } }
  dotRing(p.x - cx, p.y - cy, 22, 12, 18, hot ? '#ff5a5f' : '#ffffff', 2, k);
}
// how many seconds are left, big, over the part you lost
function pickCount(p, cx, cy) { if (p.gift && p.t > .3 && (G.stats.grabs < 2 || LV('arrow'))) text('label', WORDS.grab, p.x - cx, p.y - cy - pickTop(p) - 15, (p.t * 5 | 0) % 2 ? '#ffffff' : K.gold, .5, INK, 1); if (!p.knocked || p.t > p.life) return; const n = Math.ceil(p.life - p.t); const c = textCanvas('big', String(n), n < 4 ? '#ff7258' : '#ffffff', INK), s = p.t % 1 < .15 ? 3 : 0; ctx.drawImage(c, Math.round(p.x - cx - c.width / 2), Math.round(p.y - cy - pickTop(p) - 32 - s)); text('label', WORDS.yours[p.type], p.x - cx, p.y - cy - pickTop(p) - 38, (p.t * 5 | 0) % 2 ? '#ffffff' : '#ffb0a0', .5, INK, 1); }
