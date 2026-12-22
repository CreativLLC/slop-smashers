'use strict';
// The blacksmith. st: ground, air, slam, bubble (2 players: waiting for help), out, craft
const RUN = ['run0', 'run1', 'run2', 'run3', 'run4', 'run5'], SIGN_FAN = [6, 2, 7, 4, 0, 8, 1, 5], BAN_FAN = [[1, 0, 15], [-8, 3, 13], [9, 3, 1], [-13, 9, 12], [14, 9, 3], [0, -6, 0]];
class Hero {
  constructor(n, charId, srcs) {
    const c = CHARACTERS[charId]; Object.assign(this, { n, char: c, skin: c.skins[n], srcs, x: CFG.ANVIL.x + (n ? 26 : -2) + (G.two ? -14 : 0), y: CFG.ANVIL.y + 84, z: 0, vx: 0, vy: 0, vz: 0, face: 1, st: 'ground', t: 0, run: 0, parts: [], orbit: 0,
      inv: 1.5, charge: 0, wasFull: false, combo: 0, best: 0, smashed: 0, made: 0, slams: 0, sq: 0, sqv: 0, spin: 0, spinV: 0, hcd: .5, mcd: 0, bbuf: 0, weapon: G.scene === 'play' ? -1 : 0, pressT: 9, used: false, learned: 0, late: 0, slip: false, lostIcon: null, sw: null, sl: null, buf: 0, rest: 0, hurtT: 0, farT: 0, trip: null, blink: 2, ouch: 0, help: 0, gone: false, r: 6, lift: 0, joy: 0, safe: 0, luck: LV('luck'), findT: 0, trail: [], guide: { move: 0, hop: 0, slam: 0 } });
    for (const [t, g] of c.startParts) this.parts.push(makePart(t, g));
  }
  wp() { return CFG.weapon[Math.max(0, this.weapon)]; }
  canPlay() { return this.st === 'ground' || this.st === 'air' || this.st === 'slam'; }
  canBeHit() { return this.st === 'ground' && this.inv <= 0 && !G.quiet; }
  count(type, good) { let n = 0; for (const p of this.parts) if (p.type === type && (good === undefined || p.good === good)) n++; return n; }
  pair() { for (const t of ['hand', 'legs', 'sign', 'banana']) if (this.count(t, false) >= 2) return t; return null; }
  legUp(key) { let v = 0; for (const p of this.parts) if (p.type === 'legs') v += CFG.part.legs[key][p.g]; return v; }
  addCharge(v) { this.charge = Math.min(1, this.charge + v); if (this.charge >= 1 && !this.wasFull) { this.wasFull = true; snd('full'); FX.pop('B!', this.x, this.y - 60, { c: '#ff7258', line: '#ffffff', life: 1 }); G.hint('charged', this); } }
  take(p) {
    if (this.parts.length >= CFG.hero.maxParts && !p.good) { this.addCharge(.12); FX.pop('POWER!', this.x, this.y - 50, { c: K.gold }); snd('grab'); return; }
    if (this.parts.length >= CFG.hero.maxParts) { const i = this.parts.findIndex(q => !q.good); if (i >= 0) this.parts.splice(i, 1); }
    const q = makePart(p.type, p.good); q.x = p.x; q.y = p.y; q.z = p.z; if (p.type === 'hand') { q.st = 'back'; q.sx = p.x; q.sy = p.y; q.sz = p.z; }
    const had = this.pair(); this.parts.push(q); this.sqv = 7; snd('grab'); FX.stars(this.x, this.y, 20, 5); this.joy = .5;
    if (p.gift) G.stats.grabs++; if (p.knocked) G.stats.back++; FX.pop(p.knocked ? 'GOT IT!' : p.good ? WORDS.made[p.type][0] : WORDS.partName[p.type], this.x, this.y - 48, { c: p.good ? K.gold : '#ffffff', life: 1 });
    if (!p.knocked) G.hint('firstPart', this); if (!had && this.pair()) G.callAnvil(this, this.pair());
  }
  hurt(sx, sy) {
    if (!this.canBeHit()) return; const a = Math.atan2(this.y - sy, this.x - sx); this.vx = Math.cos(a) * 170; this.vy = Math.sin(a) * 130; this.ouch = .28; this.hurtT = .5; this.sqv = -9; FX.freeze(7); FX.shake(3, .22); FX.hit(this.x, this.y, 16, true); snd('hurt');
    for (const e of G.slop) if (alive(e) && dist(e.x, e.y, this.x, this.y) < 74) { const d = Math.atan2(e.y - this.y, e.x - this.x), k = e.strong ? .35 : 1; e.kx = Math.cos(d) * 230 * k; e.ky = Math.sin(d) * 185 * k; }
    if (!this.parts.length) { if (G.time < CFG.run.luckyUntil * LV('luckyTime') || this.luck-- > 0) { this.inv = this.safe = 2; Director.partIn = 0; G.stats.hits++; FX.pop('LUCKY!', this.x, this.y - 48, { c: K.gold, life: 1.2 }); return; } this.fall(); return; }
    let i = this.parts.findIndex(p => !p.good); if (i < 0) i = 0; const p = this.parts.splice(i, 1)[0];       // ugly parts fall off first
    const to = this.farSpot(a); snd('partoff'); this.lostIcon = { type: p.type, good: p.good, t: 0, slot: this.parts.length };
    this.inv = this.safe = hardness(CFG.hero.hitSafe) * LV('safe'); G.stats.hits++; FX.freeze(0); FX.stop = 0; G.loss = { h: this, p, t: 0, dur: CFG.lossTime[G.stats.hits < 3 ? 0 : G.time - (G.lastLoss || -99) > 9 || !this.parts.length ? 1 : 2], x0: this.x, y0: this.y, x1: to.x, y1: to.y, last: !this.parts.length }; G.lastLoss = G.time;
  }
  // where a lost part lands: far away, in the yard, on the screen. Later in the game it likes to land behind the slop
  farSpot(a) {
    const D = hardness(CFG.hero.dropFar) * LV('lostFar'), k = clamp((G.time - CFG.run.hardFrom) / (CFG.run.hardTo - CFG.run.hardFrom), 0, 1); let best = null, bs = -1e9;
    for (let i = 0; i < 14; i++) {
      const b = a + (i % 2 ? 1 : -1) * i * .23, to = { x: this.x + Math.cos(b) * D, y: this.y + Math.sin(b) * D * .74 }; World.block(to, 14); World.block(to, 14); if (inSmithy(to.x, to.y)) continue; const d = dist(to.x, to.y * 1.2, this.x, this.y * 1.2);
      let n = 0; for (const e of G.slop) if (alive(e) && dist(e.x, e.y, to.x, to.y) < 60) n++; let s = -Math.abs(d - D) * .1 - i * .15 + Math.min(n, 6) * lerp(-.6, .5, k) + rnd(1.5); if (G.boss && !G.boss.dead && G.boss.gap(to.x, to.y) < 30) s -= 6; if (G.two && (Math.abs(to.x - World.cam.x - W / 2) > W / 2 - 24 || to.y < World.cam.y + 60 || to.y > World.cam.y + H - 20)) s -= 9; if (s > bs) { bs = s; best = to; }
    }
    return best || { x: this.x + 74, y: this.y };
  }
  fall() {
    this.sw = null; this.combo = 0; snd('die'); FX.freeze(14); FX.goo(this.x, this.y, 16, 14, 1.3);
    if (G.two && G.heroes.some(h => h !== this && (h.canPlay() || h.st === 'ride'))) { this.st = 'bubble'; this.help = 0; this.t = 0; FX.pop('SMASH ' + CFG.reviveSmashes + ' TO FREE ME!', this.x, this.y - 74, { life: 2, c: '#ffcaf2' }); }
    else { this.st = 'out'; this.t = 0; this.vz = 260; this.z = 1; this.spinV = 14; G.over(); }
  }
  helped() { this.help++; snd('move'); FX.pop(String(CFG.reviveSmashes - this.help), this.x, this.y - 58, { c: '#ffcaf2' }); if (this.help >= CFG.reviveSmashes) this.revive(); }
  revive() {
    this.st = 'air'; this.z = 16; this.vz = 200; this.inv = 3; this.parts = [makePart(pick(['hand', 'legs', 'sign', 'banana']), false)]; snd('revive'); FX.goo(this.x, this.y, 20, 14, 1.4); FX.ring(this.x, this.y, 'goo', 6); FX.pop('I AM BACK!', this.x, this.y - 60, { life: 1.2, c: K.gold });
    for (const e of G.slop) if (alive(e) && dist(e.x, e.y, this.x, this.y) < 60) hurtSlop(e, 9, e.x - this.x, e.y - this.y, 200, this, 'special');
  }

  // remember a press for a moment, so no press is lost (also in the short stops when something is hit)
  listen(c, dt = 1 / 60) {
    this.pressT += dt; if (c.aHit) { this.buf = .18; if (this.st === 'air' && (!this.used || LV('mash')) && (this.vz < 0 || this.late > 0)) { this.pressT = 0; this.used = true; } }      // one press each time you come down, so mashing does not work
    if (c.bHit) this.bbuf = this.charge >= 1 ? .4 : .12; }
  update(dt) {
    const c = this.srcs ? pad(this.srcs) : blankSrc(), C = CFG.hero; this.ctl = c; this.t += dt; this.orbit += dt * 2.1; this.r = C.radius + this.parts.length * C.radiusPerPart;
    this.sqv += (-this.sq * 300 - this.sqv * 17) * dt; this.sq = clamp(this.sq + this.sqv * dt, -.45, .45); if (this.inv > 0) this.inv -= dt; if (this.hurtT > 0) this.hurtT -= dt; if (this.ouch > 0) this.ouch -= dt; if (this.joy > 0) this.joy -= dt;
    this.blink -= dt; if (this.blink < -.12) this.blink = rnd(1.5, 4); this.hcd -= dt; this.mcd -= dt; if (this.rest > 0) this.rest -= dt; if (this.hopT > 0) this.hopT -= dt; if (this.buf > 0) this.buf -= dt; if (this.bbuf > 0) this.bbuf -= dt; this.listen(c);
    const lift = Math.min(9, this.count('legs', true) ? 9 : this.count('legs', false) ? 3 : 0); this.lift += (lift - this.lift) * .2;
    if (this.st === 'bubble') { this.vx = lerp(this.vx, c.x * 52, .1); this.vy = lerp(this.vy, c.y * 42, .1); this.x += this.vx * dt; this.y += this.vy * dt; this.z = 10 + Math.sin(this.t * 2.4) * 4; if (c.aHit || c.bHit) this.sqv = 6 * (rnd() < .5 ? -1 : 1); World.block(this, 14); this.keepIn(); return; }
    if (this.st === 'ride') { const r = this.trip, A = G.lead(), k = Math.min(1, (r.t += dt) / r.dur), e = ease.io(k); this.x = lerp(r.x, A.x - A.face * 28, e); this.y = lerp(r.y, A.y + 5, e); this.z = 12 + Math.sin(k * Math.PI) * 36; if (rnd() < .4) FX.anim('twinkleT', 4, 14, this.x + rnd(-14, 14), this.y, this.z + rnd(0, 30)); if (k >= 1) this.arrive(); return; }
    if (this.st === 'out') { if (this.z > 0 || this.vz > 0) { this.vz -= 560 * dt; this.z += this.vz * dt; this.spin += this.spinV * dt; if (this.z <= 0) { this.z = 0; this.vz = 0; this.spin = -Math.PI / 2; this.sqv = -6; FX.dust(this.x, this.y, 4); FX.shake(3, .15); snd('slam'); } } return; }
    if (this.st === 'slam') { this.updateSlam(dt); updateParts(this, dt); return; }
    // walk
    const sp = Math.min(150, C.speed * this.char.speed * (1 + this.legUp('speed'))) * (this.st === 'air' ? C.airSpeed : this.rest > 0 ? C.landSpeed : this.sw && this.sw.t < .15 ? C.swingSpeed : 1);
    if (this.ouch <= 0) { this.vx = lerp(this.vx, c.x * sp, C.accel); this.vy = lerp(this.vy, c.y * sp * .86, C.accel); if (!c.x && Math.abs(this.vx) < 6) this.vx = 0; if (!c.y && Math.abs(this.vy) < 6) this.vy = 0; } else { this.vx *= .92; this.vy *= .92; }
    this.x += this.vx * dt; this.y += this.vy * dt; const v = Math.hypot(this.vx, this.vy); if (v > 30) this.guide.move += dt; if (Math.abs(c.x) > .2 && !this.sw) this.face = c.x > 0 ? 1 : -1;
    if (this.st === 'ground') { if (v > 14) { const o = this.run; this.run += v * dt / 7.4; if ((o % 6 < 3) !== (this.run % 6 < 3) && v > 60) { FX.anim('puff', 5, 22, this.x - this.vx * .08, this.y, 1, { over: -2 }); } } else this.run = 0; }
    if (this.st === 'air') this.air(dt, c); World.block(this, this.st === 'air' && this.z > 20 ? 0 : 7); this.keepIn();
    if (this.st === 'ground') {
      if (this.buf > 0 && this.rest <= 0 && !(this.hopT > 0) && this.ouch <= 0) this.hop(); else { this.hammer(dt, c); if (this.bbuf > 0 && this.ouch <= 0 && !G.quiet) { this.bbuf = 0; this.special(); } }
      if (this.st === 'ground' && !G.quiet && this.ouch <= 0 && dist(this.x, this.y, CFG.ANVIL.x, CFG.ANVIL.y) < CFG.ANVIL.r) { const p = this.pair(); if (p) { G.startCraft(this, p); return; } }
      if (this.canBeHit()) { for (const e of G.slop) if (alive(e) && e.st !== 'dizzy' && Math.abs(e.x - this.x) < this.r + e.r * .72 && Math.abs(e.y - this.y) < (this.r + e.r * .72) * .72 && e.z < 14) { this.hurt(e.x, e.y); break; } }
    } else if (this.st === 'air' && this.bbuf > 0 && this.charge >= 1 && !G.quiet) { this.bbuf = 0; this.special(); }
    updateParts(this, dt);
  }
  // 2 players on one screen. The screen follows the first player. The other one stays on the screen, and if he is held at the edge too long, a bubble brings him to his friend
  keepIn() {
    if (!G.two) return; const A = G.lead(); if (A === this) { this.farT = 0; return; } const m = 24, x = this.x, y = this.y; this.x = clamp(x, World.cam.x + m, World.cam.x + W - m); this.y = clamp(y, World.cam.y + 44, World.cam.y + H - 8); if (!this.canPlay()) return;
    if ((x !== this.x || y !== this.y) && (Math.abs(A.x - x) > 200 || Math.abs(A.y - y) > 150)) { this.farT += 1 / 60; if (this.farT > CFG.apart.wait && this.st !== 'slam') this.ride(A); } else this.farT = Math.max(0, this.farT - 1 / 30);
  }
  ride(A) { this.st = 'ride'; this.trip = { x: this.x, y: this.y, t: 0, dur: clamp(dist(this.x, this.y, A.x, A.y) / 420, .5, .95) }; this.farT = 0; this.sw = null; this.combo = 0; this.spin = 0; this.spinV = 0; this.late = 0; this.slip = false; this.trail.length = 0; this.vx = this.vy = this.vz = 0; this.sqv = 7; snd('float'); }
  arrive() { this.st = 'ground'; this.trip = null; this.z = 0; this.rest = 0; this.inv = this.safe = 1.6; this.sqv = -7; this.findT = 1.6; World.block(this, 7); snd('pop'); FX.ring(this.x, this.y, 'white', 4); FX.stars(this.x, this.y, 16, 6); FX.dust(this.x, this.y, 4); }

  // a banana peel: a fast slide the way you were going
  slide(dx, dy) { this.vx = dx * 290; this.vy = dy * 240; this.ouch = .32; this.inv = Math.max(this.inv, .5); this.joy = .8; this.sqv = 8; snd('miss'); snd('hop'); FX.dust(this.x, this.y, 4); FX.pop('WHEEE!', this.x, this.y - 50, { c: '#ffea54' }); }

  // ---- button 1: bounce
  hop() { this.st = 'air'; this.vz = CFG.hero.hop + this.legUp('bounce'); this.z = 1; this.buf = 0; this.combo = 0; this.sqv = 9; this.sw = null; this.spin = 0; this.spinV = 0; this.air_t = 0; this.pressT = 9; this.used = false; this.late = 0; this.slip = false; snd('hop'); FX.dust(this.x, this.y, 3); this.guide.hop = 1; }
  air(dt, c) {
    const C = CFG.hero, TM = CFG.timing; this.air_t += dt;
    if (this.late > 0) {       // you are on top of it now: a last moment to press
      this.z = this.lateZ; this.vz = 0; if (this.pressT < 1) { this.late = 0; this.bounce(this.lateX, this.lateY, this.lateBoss, true); return; }
      if ((this.late -= dt) <= 0) { this.slip = true; this.vz = 120; this.combo = 0; this.spin = 0; this.spinV = 0; snd('miss'); FX.pop(this.used ? 'TOO SOON' : 'TOO LATE', this.x, this.y - 50, { c: '#ffb0a0' }); this.missed = (this.missed || 0) + 1; if (this.missed === 1) G.hint('pressTime', this); } return;
    }
    this.vz -= C.gravity * dt; this.z += this.vz * dt; this.spin += this.spinV * dt * this.face;
    if (this.combo > 1) { this.trail.push([this.x, this.y - this.z - 18]); if (this.trail.length > 9) this.trail.shift(); }
    if (this.vz < 0 && this.z < 74 && !this.slip) {       // a little help: lean towards the slop under you
      let b = null, bd = C.magnet + this.combo; for (const e of G.slop) if (alive(e)) { const d = dist(this.x + c.x * 16, this.y + c.y * 12, e.x, e.y); if (d < bd) { bd = d; b = e; } }
      if (b) { const k = this.z < 40 ? .1 : .04; this.x += (b.x - this.x) * k; this.y += (b.y + 1 - this.y) * k; }
      if (this.z < 18) {
        let hit = null, hd = C.landRadius + Math.min(8, this.combo) + this.r * .3; for (const e of G.slop) if (alive(e) && e.z < 24) { const d = Math.hypot(e.x - this.x, (e.y - this.y) * 1.25) - (e.strong ? 9 : 0); if (d < hd) { hd = d; hit = e; } }
        if (hit) { flatten(hit, this); if (hit.strong) this.y = Math.max(this.y, hit.y + 2); this.touch(hit.x, hit.y, false, hit.strong ? 15 : 9); return; }
      }
    }
    if (G.boss && this.vz < 0 && !this.slip && G.boss.canHit() && G.boss.gap(this.x, this.y) < 12 && this.z < G.boss.top()) { this.y = Math.max(this.y, G.boss.y + 2); G.boss.hurt(6 + this.combo, this, 'bounce'); G.boss.sqv = -7; this.z = G.boss.top(); this.touch(this.x, this.y + 8, true); return; }
    if (this.z <= 0) this.landed();
  }
  // feet touch slop: did you press at the right time?
  touch(x, y, boss, z = 9) { const T_ = CFG.timing; this.lateZ = z; if (this.pressT <= T_.early * LV('press')) { this.bounce(x, y, boss, this.pressT <= T_.perfect); return; } this.late = T_.late * LV('press'); this.pressT = 9; this.lateX = x; this.lateY = y; this.lateBoss = boss; this.sq = -.36; this.sqv = 0; FX.hit(x, y, 6); FX.freeze(2); }
  bounce(x, y, onBoss, perfect) {
    const C = CFG.hero, n = ++this.combo; this.best = Math.max(this.best, n); this.pressT = 9; this.used = false; this.learned++; this.z = Math.max(this.z, 10); this.vz = C.bounce + Math.min(n, C.bounceMax) * C.bounceUp + (perfect ? CFG.timing.perfectUp : 0) + this.legUp('bounce'); if (perfect) { snd('perfect', n); FX.anim('ring_white', 4, 20, x, y, 0, { ground: 1 }); for (let i = 0; i < 6; i++) FX.anim(pick(['twinkle', 'twinkleT']), 4, 14, x + rnd(-20, 20), y + rnd(-8, 8), rnd(2, 26), { over: 30 }); } this.sq = -.42; this.sqv = 10; this.buf = 0; this.joy = .6;
    this.spin = 0; this.spinV = n < 2 ? 0 : (n % 2 ? 1 : 2) * TAU / (2 * this.vz / C.gravity) * (n > 6 ? 2 : 1);
    snd('boing', n); FX.freeze(n > 4 ? 4 : 3); FX.kick(0, 60 + Math.min(n, 8) * 14); FX.hit(x, y, 6, n > 3); const s = WORDS.boing[Math.min(n, WORDS.boing.length) - 1];
    FX.pops = FX.pops.filter(p => !p.boing); FX.pop(n > 2 ? s + ' x' + n : s, x, y - 46, { boing: 1, font: n > 4 ? 'big' : 'label', c: ['#ffffff', '#b8fff4', '#4fe6d4', '#ffe27a', '#ffd742', '#ffa24a', '#ff7258', '#ff74d2', '#ffcaf2', '#ffffff'][Math.min(n - 1, 9)], life: .8 }); FX.stars(x, y, 8, Math.min(9, 2 + n));
    if (n >= 2 || perfect) { const g = CFG.timing.ring, R = g[0] + Math.min(n, 10) * g[1] + (perfect ? g[2] : 0); FX.ring(x, y, 'gold', clamp(Math.round(R / 14), 2, 6)); for (const e of G.slop) if (alive(e) && dist(x, y, e.x, e.y) < R) hurtSlop(e, CFG.timing.ringDamage + (n >> 2), e.x - x, e.y - y, 150 + n * 8, this, 'bounce'); }
  }
  landed() {
    this.z = 0; this.vz = 0; this.st = 'ground'; this.rest = CFG.hero.landPause; this.sq = -.34; this.sqv = 0; this.spin = 0; this.spinV = 0; this.trail.length = 0; FX.dust(this.x, this.y, 4); snd('land'); this.hcd = Math.min(this.hcd, .12);
    this.inv = Math.max(this.inv, this.slip ? CFG.hero.slipSafe : .06); this.hopT = this.combo ? CFG.hero.bounceWait : CFG.hero.hopWait; this.slip = false; this.late = 0;
    if (this.combo >= 4) { const R = 34 + this.combo * 5; FX.ring(this.x, this.y, 'gold', 7); FX.shake(4, .2); snd('boom'); for (const e of G.slop) if (alive(e) && dist(this.x, this.y, e.x, e.y) < R) hurtSlop(e, 5, e.x - this.x, e.y - this.y, 210, this, 'bounce'); this.inv = .6; }
    this.combo = 0;
  }

  // ---- the hammer that swings by itself
  hammer(dt, c) {
    const s = this.sw;
    if (s) {
      s.t += dt; if (!s.hit && s.t >= .125) { s.hit = true; if (this.wp().arc) this.swordHit(s); else this.hammerHit(s); } if (s.t > .36) this.sw = null; return;
    }
    if (this.hcd <= 0 && !G.quiet) { const e = nearestSlop(this.x, this.y, this.wp().range + this.r * .4); if (e) this.swing(Math.atan2((e === G.boss ? e.y - 6 : e.y) - this.y, e.x - this.x), this.wp().every); else this.hcd = .05; }
  }
  swing(a, cd) { this.sw = { t: 0, a, hit: false }; this.hcd = cd; if (Math.abs(Math.cos(a)) > .12) this.face = Math.cos(a) > 0 ? 1 : -1; let l = this.face > 0 ? a : Math.PI - a; this.sw.l = clamp(wrapA(l), -1.35, 1.35); snd(this.weapon > 0 ? 'slash' : 'swing', this.weapon); this.sqv = 4; }
  hammerHit(s) {
    const H_ = CFG.weapon[0], x = this.x + Math.cos(s.a) * H_.reach, y = this.y + Math.sin(s.a) * H_.reach * .8; let n = 0;
    for (const e of G.slop) if (alive(e) && dist(x, y, e.x, e.y) < H_.radius + e.r * .5) { hurtSlop(e, H_.damage, e.x - this.x + Math.cos(s.a) * 12, e.y - this.y + Math.sin(s.a) * 8, 215, this, 'hammer'); n++; }
    for (const b of G.shots) if (b.bad && dist(x, y, b.x, b.y) < H_.radius + 6) { b.t = 99; n++; }
    if (G.boss && G.boss.canHit() && G.boss.gap(x, y) < H_.radius * .7) { G.boss.hurt(H_.damage + 1, this, 'hammer'); n++; }
    for (const p of World.props) if (p.rx && p.k !== 'smithy' && dist(x, y, p.x, p.y) < 22 + p.rx * .5) p.wob = 1;
    this.sq = -.16; if (n) { FX.hit(x, y, 9, n > 2); FX.sparks(x, y, 8, 5 + n * 2); FX.freeze(n > 2 ? 4 : 2); FX.kick(Math.cos(s.a) * (70 + n * 14), 60 + n * 12); snd('bonk'); if (n > 3) FX.pop(pick(['BONK!', 'SMASH!', 'WHAM!']), x, y - 34, { c: K.gold }); } else { FX.kick(Math.cos(s.a) * 20, 26); snd('thud'); }
    FX.dust(x, y, 3);
  }

  // the sword cuts everything in a wide curve
  swordHit(s) {
    const w = this.wp(), lv = this.weapon; let n = 0, fx = 0, fy = 0; const inArc = (o, r) => { const dx = o.x - this.x, dy = (o.y - this.y) * 1.2, d = Math.hypot(dx, dy); return d < w.reach + r && (d < 20 || Math.abs(wrapA(Math.atan2(dy, dx) - s.a)) < w.arc); };
    for (const e of G.slop) if (alive(e) && inArc(e, e.r * .6)) { if (n < 4) FX.anim('burst', 5, 30, e.x, e.y, 14, { over: 30 }); hurtSlop(e, w.damage, e.x - this.x, e.y - this.y, 190 + lv * 16, this, 'sword'); n++; }
    for (const b of G.shots) if (b.bad && inArc(b, 6)) { b.t = 99; n++; FX.anim('puff', 5, 20, b.x, b.y, b.z); }
    if (G.boss && G.boss.canHit() && G.boss.gap(this.x + Math.cos(s.a) * w.reach * .6, this.y + Math.sin(s.a) * w.reach * .5) < w.reach * .4) { G.boss.hurt(w.damage * 1.3 + 1, this, 'sword'); n++; }
    for (const p of World.props) if (p.rx && p.k !== 'smithy' && inArc(p, p.rx * .5)) p.wob = .7;
    if (w.wave && n) G.shots.push({ kind: 'wave', by: this, a: s.a, x: this.x + Math.cos(s.a) * 30, y: this.y + Math.sin(s.a) * 24, z: 12, vx: Math.cos(s.a) * 250, vy: Math.sin(s.a) * 215, t: 0, life: .5, w: 44, dmg: w.wave, pierce: 9, hit: [] });
    this.sq = -.1; FX.kick(Math.cos(s.a) * (30 + n * 12), 20 + n * 8); if (n) { if (n > 4) FX.freeze(2); snd('cut', lv); }
  }

  // ---- button 2: the giant hammer
  special() {
    if (this.charge < 1) { if (this.mcd <= 0 && !this.sw) { this.mcd = CFG.manualEvery; const e = nearestSlop(this.x, this.y, 70); this.swing(e ? Math.atan2(e.y - this.y, e.x - this.x) : this.ctl.x || this.ctl.y ? Math.atan2(this.ctl.y, this.ctl.x) : this.face > 0 ? .3 : Math.PI - .3, .34); } return; }
    this.charge = 0; this.wasFull = false; this.slams++; this.st = 'slam'; this.sl = { t: 0, z0: this.z, hit: false }; this.sw = null; this.spin = 0; this.spinV = 0; this.vx = this.vy = 0; this.combo = 0; this.trail.length = 0; snd('rise'); FX.dust(this.x, this.y, 5); FX.flash = 2; this.sqv = 10;
  }
  updateSlam(dt) {
    const s = this.sl; s.t += 1 / 60;      // real time: the world goes slow, he does not
    if (s.t < .3) this.z = lerp(s.z0, 56, ease.out(s.t / .3)); else if (s.t < .44) this.z = 56 + Math.sin(s.t * 60); else if (s.t < .52) this.z = lerp(56, 0, ease.in((s.t - .44) / .08)); else this.z = 0;
    if (s.t < .44) { G.slow = .15; if (rnd() < .5) { const a = rnd(TAU), r = rnd(30, 60); FX.bit({ x: this.x + Math.cos(a) * r, y: this.y, z: this.z + 26 + Math.sin(a) * r, vx: -Math.cos(a) * r * 4, vz: -Math.sin(a) * r * 4, g: 0, t: .22, c: pick(['#ffe27a', '#ffffff', '#ff9a4a']), s: 2 }); } }
    if (!s.hit && s.t >= .52) {
      s.hit = true; const x = this.x + this.face * 34, y = this.y + 2, R = CFG.special.radius; this.sq = -.4; FX.freeze(13); FX.shake(8, .5); FX.kick(0, 330); FX.flash = 3; snd('slam'); World.crack(x, y); FX.ring(x, y, 'gold', 10, 34); FX.anim('ring_white', 6, 16, x, y, 0, { ground: 1 }); FX.hit(x, y, 6, true); FX.sparks(x, y, 6, 26, undefined, 1.7); FX.stars(x, y, 10, 10); FX.dust(x, y, 8);
      let n = 0; for (const e of G.slop) if (!e.dead && e.st !== 'fly' && dist(x, y, e.x, e.y) < R) { if (e.st === 'rise') { e.dead = true; continue; } if (e.strong && alive(e)) { hurtSlop(e, CFG.special.damage, e.x - x || 1, e.y - y, 200, this, 'special'); n++; continue; } if (GONE.has(e.st) && e.st !== 'spat') continue; const d = dist(x, y, e.x, e.y); e.hp = 0; launch(e, e.x - x || rnd(-1, 1), e.y - y, 210 + (R - d)); e.vz = 330 + rnd(130) + (R - d); e.high = true; e.big = 1; countSmash(e, this, 'special'); n++; }
      for (const b of G.shots) if (b.bad) b.t = 99; if (G.boss && G.boss.canHit() && G.boss.gap(x, y) < R * .7) G.boss.hurt(CFG.special.damage, this, 'special');
      for (const p of World.props) if (dist(x, y, p.x, p.y) < R * 1.2) p.wob = 1.4; FX.pop(n > 9 ? 'MEGA SMASH!!' : 'SMASH!!', x, y - 66, { font: 'big', c: ['#fff6c0', '#ffd742', '#ff8a30'], line: '#4a1c10', life: 1.1 }); if (n > 1) FX.pop('x' + n, x, y - 34, { c: '#ffffff', life: 1.1 });
    }
    if (s.t > .9) { this.st = 'ground'; this.sl = null; this.inv = Math.max(this.inv, .7); this.z = 0; }
  }

  // ---- drawing, layer by layer, in local space: feet at 0,0, looking right
  draw(cx, cy) {
    this.line = null; const x = Math.round(this.x - cx), y = Math.round(this.y - this.z - cy), S = this.skin + '_';
    if (this.st === 'bubble') { ctx.save(); ctx.translate(x, y - 20); ctx.scale(1 - this.sq, 1 + this.sq); ctx.rotate(Math.sin(this.t * 1.7) * .3); this.inside(S, 'out'); ctx.restore(); sprX('bubble_' + ((this.t * 6 | 0) % 4), x, y - 20, null, null, 1 - this.sq, 1 + this.sq, 0); for (let i = 0; i < CFG.reviveSmashes; i++) { const a = -Math.PI / 2 + i / CFG.reviveSmashes * TAU; box(Math.round(x + Math.cos(a) * 29) - 2, Math.round(y - 20 + Math.sin(a) * 29) - 2, 4, 4, INK); box(Math.round(x + Math.cos(a) * 29) - 1, Math.round(y - 20 + Math.sin(a) * 29) - 1, 2, 2, i < this.help ? K.gold : '#7a2bb0'); } return; }
    if (this.st === 'ride') { ctx.save(); ctx.translate(x, y - 20); ctx.scale(1 - this.sq, 1 + this.sq); ctx.rotate(Math.sin(this.t * 5) * .15); this.inside(S, 'happy'); ctx.restore(); this.ball(x, y - 20, 1); text('label', WORDS.wait, clamp(x, 50, W - 50), Math.max(64, y - 66), '#9af4ff', .5, INK, 1); return; }
    const gone = this.inv > 0 && this.st === 'ground' && !G.quiet && this.hurtT <= 0 && this.inv < this.safe && (this.inv * 15 | 0) % 2;      // he blinks, the line round him stays
    if (this.trail.length) this.trail.forEach(([tx, ty], i) => { if (i % 2) spr('twinkle' + ['', 'T', 'P'][(i >> 1) % 3] + '_' + (i > 6 ? 2 : i > 3 ? 1 : 0), tx - cx, ty - cy); });
    let leg = 'idle', face = this.blink < 0 ? 'blink' : 'idle', bob = 0; const v = Math.hypot(this.vx, this.vy);
    if (this.st === 'air') { leg = this.combo > 1 && this.spinV ? 'tuck' : this.vz > 30 ? 'tuck' : 'fall'; } else if (this.st === 'slam') leg = this.sl.t < .44 ? 'tuck' : 'slam'; else if (this.st === 'out') leg = 'slam'; else if (v > 14 && this.st === 'ground') { leg = RUN[Math.floor(this.run) % 6]; bob = [0, -1, -2, 0, -1, -2][Math.floor(this.run) % 6]; } else bob = Math.sin(this.t * 3.4) > .2 ? 1 : 0;
    if (this.st === 'out') face = 'out'; else if (this.hurtT > 0) face = 'hurt'; else if (this.sw && this.sw.t < .28 || this.st === 'slam') face = 'yell'; else if (this.joy > 0 || this.combo > 0 || this.st === 'craft') face = 'happy'; else if (!this.parts.length && !G.quiet && G.scene === 'play' && (this.t * 2 | 0) % 2) face = 'hurt';
    let ha = -2.2 + (v > 14 ? Math.sin(this.run * 1.05) * .1 : 0), mega = 0;
    if (this.sw) { const t = this.sw.t, l = this.sw.l, w = l - 2.5; const e = l + (this.weapon > 0 ? 1.15 : .1); ha = t < .075 ? lerp(-2.2, w, ease.out(t / .075)) : t < .13 ? lerp(w, e, ease.in((t - .075) / .055)) : t < .23 ? e - Math.sin((t - .13) / .1 * Math.PI) * .14 : lerp(e, -2.2, ease.io(Math.min(1, (t - .23) / .13))); }
    if (this.weapon < 0) ha = v > 14 ? 1.5 + Math.sin(this.run) * .7 : 1.9;
    if (this.st === 'air' && this.weapon >= 0) ha = this.combo > 0 ? -1.75 : -2.5; if (this.pose) ha = this.pose;
    if (this.st === 'slam') { const t = this.sl.t; ha = t < .44 ? lerp(-1.6, -2.5, ease.out(Math.min(1, t / .3))) : t < .52 ? lerp(-2.5, .62, ease.in((t - .44) / .08)) : t < .78 ? .62 : lerp(.62, -2.2, (t - .78) / .12); mega = t < .3 ? ease.back(clamp(t / .26, 0, 1)) : t < .78 ? 1 : 0; }
    if (this.st === 'craft') { ha = this.craftA; }
    const me = () => { ctx.save(); ctx.translate(x, y); if (this.spin) { ctx.translate(0, -18); ctx.rotate(this.spin); ctx.translate(0, 18); } ctx.scale(this.face * (1 - this.sq * .7), 1 + this.sq);
    if (this.st === 'out' && this.z === 0) ctx.translate(16, -8);
    this.body(S, face, leg, ha, bob, mega, v, !!this.pose || this.st === 'craft' && !!G.craft && (G.craft.ph === 'sword' || G.craft.ph === 'part')); ctx.restore(); };
    if (mega) me(); else { const c = Find.paint(this, x, y, me); if (!gone) ctx.drawImage(c, this.line.x, this.line.y); Find.over(this); } if (gone) return;
    if (this.farT > .2) this.ball(x, y - 20, .35 + .65 * Math.min(1, this.farT / CFG.apart.wait));
    if (this.sw && this.sw.t > .08 && this.sw.t < .24 && this.weapon > 0) { const w = this.wp(), f = this.sw.t < .15 ? 0 : this.sw.t < .195 ? 1 : 2, i = Math.round((this.sw.l + 1.25) / TAU * 16) & 15, k = (w.reach + 4) / [44, 58, 78][w.slash]; sprX('slash' + w.slash + '_' + i + '_' + f, x, y - 14 - this.lift, null, null, this.face * k, k * .92, 0); }
    else if (this.sw && this.sw.t > .08 && this.sw.t < .24) { const f = this.sw.t < .15 ? 0 : this.sw.t < .195 ? 1 : 2, i = Math.round((this.sw.l + .15) / TAU * 16) & 15; spr('smear_' + i + '_' + f, x - this.face * 3, y - 14 - this.lift, 42, 42, this.face < 0); }
    if (this.charge >= 1 && this.st !== 'slam' && (this.t * 10 | 0) % 2) { const a = this.t * 3; spr('twinkle_' + ((this.t * 12 | 0) % 4), x + Math.cos(a) * 18, y - 20 + Math.sin(a * 1.7) * 18); }
  }
  // in a bubble: only he fits in, in the middle
  inside(S, face) { const p = this.parts, w = this.weapon, l = this.lift; this.parts = []; this.weapon = -1; this.lift = 0; ctx.translate(0, 20); this.body(S, face, 'tuck', 1.9); this.parts = p; this.weapon = w; this.lift = l; }
  // the light blue bubble of the ride. It grows round him while he pushes against the edge
  ball(x, y, k) { const q = 1 + Math.sin(this.t * 6) * .04; sprX('ride_' + ((this.t * 6 | 0) % 4), x, y, null, null, k * q, k / q, 0); }
  // show: he holds the weapon up for you to see. It goes in front of his head, and the hand goes round the grip
  body(S, face, leg, ha, bob = 0, mega = 0, v = 0, show = false) {
    const L = Math.round(this.lift), up = -L, ty = up - 18 + bob, P = this.parts; let ns = 0, nl = 0, nb = 0;
    for (const p of P) if (p.type === 'sign') { const j = SIGN_FAN[ns++ % 8], q = p.good ? 'good' : 'ugly', s = 1 + p.pop * .35; sprX('part_sign_' + q + '_' + j, j < 4 ? (p.good ? -6 : -9) : j > 4 ? (p.good ? 5 : 9) : 0, ty + (p.good ? 4 : 0) + bob, null, null, s, s, 0, p.pop > .8 ? IMG.flash : undefined); }
    const drawLeg = (p, i, back) => { const side = i % 2 ? -1 : 1; if ((side < 0) !== back) return; const q = p.good ? 'good' : 'ugly', hx = side * ((p.good ? 9 : 7) + 5 * (i >> 1)), hy = p.good ? -25 : -17, k = p.kick > 0, f = k ? 'kick' : v > 14 ? (Math.floor(this.run * 1.2) + i * 2) % 6 : (i * 3 + (this.st === 'air' ? 2 : 0)) % 6;
      ctx.save(); ctx.translate(hx, hy + (this.st === 'air' ? -4 : 0)); const d = k ? p.kx * this.face : side; ctx.scale(d * (1 + p.pop * .4), 1 + p.pop * .4); spr('part_legs_' + q + '_' + f, 0, 0, p.good ? 18 : 9, p.good ? 8 : 5, false, p.pop > .8 ? IMG.flash : undefined); ctx.restore(); };
    let i = 0; for (const p of P) if (p.type === 'legs') drawLeg(p, i++, true);
    const front = ha > -1.45 || mega || show, gx = -5 + 9 * Math.cos(ha), gy = ty + 4 + 9 * Math.sin(ha), hi = Math.round(ha / TAU * 32) & 31;
    const ham = () => { if (mega) sprX('mega_' + (Math.round(ha / TAU * 16) & 15), gx, gy, null, null, mega, mega, 0); else if (this.st === 'craft' ? !this.showSword : this.weapon === 0) spr('hammer_' + hi, gx, gy); else if (this.weapon > 0) spr('sword_' + this.weapon + '_' + hi, gx, gy); };
    // the other arm: helps to hold the hammer in front of him. If not, it hangs beside the body where you can see it, and swings against the first arm
    const holds = front && (this.weapon >= 0 || this.st === 'craft'), ba = Math.round((holds ? Math.atan2(gy - (ty + 3), gx - 6) : v > 14 ? .85 - Math.sin(this.run) * .6 : this.st === 'air' ? -.5 : .9) / TAU * 32) & 31; spr(S + 'arm_' + ba, holds ? 6 : 8, ty + 3);
    if (!front) ham();
    spr(S + 'legs_' + leg, 0, up - 9, 10, 0); spr(S + 'torso', 0, ty, 9, 0);
    const hb = bob + (this.st === 'air' ? (this.vz > 0 ? 1 : -1) : 0);
    for (const p of P) if (p.type === 'banana') { const [bx, by, bi] = BAN_FAN[nb++ % BAN_FAN.length]; if (p.st === 'fly') continue; const q = p.good ? 'good' : 'ugly', s = 1 + p.pop * .4; sprX('part_banana_' + q + '_' + bi, bx, ty - 20 + by + hb - (p.good ? 4 : 0), null, null, s, s, 0, p.pop > .8 ? IMG.flash : undefined); }
    spr(S + 'head_' + face, 1, ty - 20 + (hb > 1 ? 1 : hb), 12, 0);
    i = 0; for (const p of P) if (p.type === 'legs') drawLeg(p, i++, false);
    if (front) ham();
    spr(S + 'arm_' + hi, -5, ty + 4);
  }
}
