'use strict';
// SLOP-O-MATIC 9000. It is very happy to help.
class Boss {
  constructor(x, y) { this.x = x; this.y = y; this.z = 300; this.st = 'enter'; this.t = 0; this.max = this.hp = (G.two ? CFG.boss.hpTwo : CFG.boss.hp) * LV('boss'); this.flash = 0; this.sq = 0; this.sqv = 0; this.say = ''; this.sayT = 0; this.sayN = 0; this.mouth = 0; this.face = 'smile'; this.step = 0; this.n = 0; this.cd = 0; this.half = false; this.hold = 0; this.r = 40; this.type = 'boss'; this.dead = false; this.seen = 0; this.lean = 0; this.lastHit = 0; }
  gap(x, y) { return Math.hypot(Math.max(0, Math.abs(x - this.x) - 48), Math.max(0, Math.abs(y - this.y) - 9) * 1.15); }
  canHit() { return !this.dead && this.z < 40 && !['enter', 'hello', 'dead'].includes(this.st); }
  top() { return this.st === 'think' ? 58 : 76; }
  mad() { return this.hp < this.max * .5; }
  go(st) { this.st = st; this.t = 0; this.n = 0; this.cd = 0; }
  speak(s, hold = 1.5) { this.say = this.hp < this.max * .3 && this.st !== 'dead' ? this.garble(s) : s; this.sayN = 0; this.sayT = hold + s.length * .03; }
  garble(s) { return s.split(' ').map(w => { if (w.length < 4 || rnd() < .45) return w; const i = 1 + irnd(w.length - 3); return w.slice(0, i) + w[i + 1] + w[i] + w.slice(i + 2); }).join(' '); }
  hurt(dmg, hero, how) {
    if (!this.canHit()) return; if (this.st === 'think') dmg *= 1.6; this.hp -= dmg; if (G.time - this.lastHit > .5) { this.flash = 3; this.lastHit = G.time; } this.sqv = -3.4; this.lean = clamp(this.lean + (hero && hero.x < this.x ? .05 : -.05), -.12, .12); snd('bosshit'); if (hero) hero.addCharge(.012 + dmg * .0025);
    for (let i = 0; i < 3 + dmg * .3; i++) FX.bit({ x: this.x + rnd(-46, 46), y: this.y + 4, z: this.z + rnd(20, 70), vx: rnd(-120, 120), vy: rnd(-10, 60), vz: rnd(20, 160), c: pick(['#c241da', '#ff74d2', '#4fe6d4', '#dee2ee']), s: 2 + irnd(2), t: rnd(.3, .7) });
    if (!this.half && this.hp < this.max * .5) { this.half = true; this.speak(WORDS.boss.half, 1.6); this.go('talk'); FX.shake(4, .4); snd('boss'); FX.hit(this.x, this.y, 50, true); }
    if (this.hp <= 0) { this.hp = 0; this.st = 'dead'; this.t = 0; this.n = 0; this.say = ''; G.quiet = true; G.slow = 1; FX.freeze(22); FX.flash = 4; FX.shake(7, .6); snd('boom'); for (const s of G.shots) s.t = 99; }
  }
  update(dt) {
    this.t += this.st === 'slam' ? dt / LV('warn') : dt; if (this.flash > 0) this.flash--; this.sqv += (-this.sq * 200 - this.sqv * 12) * dt; this.sq = clamp(this.sq + this.sqv * dt, -.35, .35); this.lean *= .92; if (this.sayT > 0) { this.sayT -= dt; const o = Math.floor(this.sayN); this.sayN += dt * 34; if (Math.floor(this.sayN) !== o && this.sayN < this.say.length && o % 2 === 0) snd('talk', 'boss'); }
    const h = nearHero(this.x, this.y) || G.heroes[0], hov = 7 + Math.sin(G.time * 2.4) * 3, m = this.mad(); if (!['enter', 'slam', 'dead'].includes(this.st)) this.z = lerp(this.z, hov, .12);
    const talkFace = () => this.sayT > 0 && this.sayN < this.say.length ? 'talk' : m ? 'evil' : 'smile';
    switch (this.st) {
      case 'enter': this.z = this.t < 1.7 ? 300 : Math.max(0, 300 - Math.pow((this.t - 1.7) / .3, 2) * 300); if (this.z <= 0 && !this.n) { this.n = 1; this.crash(0); snd('boss'); } if (this.t > 2.7) { this.go('hello'); this.speak(WORDS.boss.intro[0], 1); } this.face = 'smile'; break;
      case 'hello': this.face = talkFace(); if (this.sayT <= 0 || (this.t > .4 && G.anyHit)) { if (++this.n < 3) { this.speak(WORDS.boss.intro[this.n], 1.1); this.t = 0; } else { this.say = ''; G.quiet = false; this.go('idle'); } } break;
      case 'talk': this.face = talkFace(); if (this.t > 2) this.go('idle'); break;
      case 'idle': { this.face = m ? 'evil' : 'smile'; this.mouth = 0; const tx = clamp(h.x, 90, CFG.WORLD_W - 90), ty = clamp(h.y - 44, 200, CFG.WORLD_H - 70), d = dist(this.x, this.y, tx, ty); if (d > 4) { const v = Math.min(d * 1.6, (m ? 72 : 50) * LV('speed')); this.x += (tx - this.x) / d * v * dt; this.y += (ty - this.y) / d * v * dt; }
        if (this.t > (m ? .8 : 1.3) / LV('attack')) { const seq = m ? ['dash', 'slam', 'spit', 'slam', 'think'] : ['spit', 'dash', 'slam', 'think']; this.go(seq[this.step++ % seq.length]);
          if (this.st === 'spit') { this.what = pick(['hand', 'hand', 'banana', 'steve', 'sign', 'bomb']); this.speak(pick(WORDS.boss.spit[this.what])); } else if (this.st === 'dash') this.speak(pick(WORDS.boss.dash)); else if (this.st === 'slam') this.speak(pick(WORDS.boss.slam), .8); else this.speak(pick(WORDS.boss.think), 2); } break; }
      case 'spit': { this.face = talkFace(); this.mouth = this.t > .8 ? 2 : this.t > .65 ? 1 : 0; const total = ({ sign: 2, bomb: 2, steve: 3 }[this.what] || 4) + (m && LV('crowd') >= 1 ? 2 : 0) + (G.two ? 2 : 0);
        if (this.t > .9 && this.n < total && (this.cd -= dt) <= 0) { this.cd = .13; this.n++; this.sqv = 3; if (G.slop.length < 24) { const a = rnd(-.2, Math.PI + .2), v = rnd(70, 130); G.slop.push(makeSlop(this.what, this.x, this.y + 6, { st: 'spat', z: 16, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .8 + 20, vz: rnd(150, 230), sq: .3 })); snd('pop'); FX.goo(this.x, this.y + 8, 16, 2); } }
        if (this.t > .9 + total * .13 + .5) this.go('idle'); break; }
      case 'dash': { this.face = talkFace(); this.mouth = this.t > .9 ? 1 : 0; const total = m ? 5 : 3;
        if (this.t > 1 && this.n < total && (this.cd -= dt) <= 0) { this.cd = m ? .5 : .68; this.n++; this.sqv = -3; const a = Math.atan2(h.y - this.y, h.x - this.x); for (let i = -1; i <= 1; i++) { const b = a + i * .42, v = (m ? 104 : 86) * LV('shot'); G.shots.push({ kind: 'dash', bad: true, x: this.x + Math.cos(b) * 20, y: this.y + 8 + Math.sin(b) * 8, z: 9, vx: Math.cos(b) * v, vy: Math.sin(b) * v, t: 0, life: 3.4, r: 6, rx: 14 }); } snd('dash'); }
        if (this.t > 1.2 + total * (m ? .5 : .68) + .3) this.go('idle'); break; }
      case 'slam': { this.face = 'evil'; this.mouth = 0; const T = this.t;
        if (T < .5) { this.z = 6; this.sq = -.14 * Math.min(1, T * 4); this.sqv = 0; } else if (T < .85) { if (!this.n) { this.n = 1; this.sqv = 6; snd('rise'); } this.z = lerp(6, 190, ease.out((T - .5) / .35)); } else if (T < 1.75) { this.z = 190; const k = 1 - Math.pow(.004, dt); this.x += (clamp(h.x, 70, CFG.WORLD_W - 70) - this.x) * k; this.y += (clamp(h.y + 2, 140, CFG.WORLD_H - 36) - this.y) * k; } else if (T < 2.1) this.z = 190; else if (T < 2.24) this.z = lerp(190, 0, ease.in((T - 2.1) / .14)); else { this.z = 0; if (this.n < 2) { this.n = 2; this.crash(58); } if (T > 2.9) this.go(m && this.step % 5 === 2 && rnd() < .4 ? 'slam' : 'idle'); } break; }
      case 'think': this.face = 'think'; this.mouth = 0; if (!this.n) { this.n = 1; dropPart(pick(['hand', 'legs', 'sign', 'banana']), false, this.x, this.y + 10, { vy: 60, vz: 240 }); snd('pop'); } if (this.t > (m ? 2.6 : 3.4)) this.go('idle'); break;
      case 'dead': this.die(dt); break;
    }
    if (this.canHit() || this.st === 'hello') { this.x = clamp(this.x, 70, CFG.WORLD_W - 70); for (const o of G.heroes) if (o.st === 'ground' && this.z < 30) { const dx = o.x - this.x, dy = o.y - this.y; if (Math.abs(dx) < 54 && Math.abs(dy) < 13) { if (13 - Math.abs(dy) < 54 - Math.abs(dx)) o.y = this.y + (dy >= 0 ? 13 : -13); else o.x = this.x + (dx > 0 ? 54 : -54); } } }
  }
  crash(R) { this.sq = -.3; this.sqv = 0; FX.shake(8, .5); FX.kick(0, 260); FX.freeze(8); snd('slam'); FX.dust(this.x - 40, this.y, 4); FX.dust(this.x + 40, this.y, 4); FX.ring(this.x, this.y, 'goo', 8, 30); World.crack(this.x, this.y + 4); for (let i = 0; i < 3; i++) World.stain(this.x + rnd(-50, 50), this.y + rnd(-10, 14), irnd(6));
    for (const h of G.heroes) { const d = this.gap(h.x, h.y); if (R && h.canBeHit() && d < R - 34) h.hurt(this.x, this.y - 4); else if (h.st === 'ground' && d < 60) { h.vy = 160; h.ouch = .15; } } for (const e of G.slop) if (alive(e) && this.gap(e.x, e.y) < 26) hurtSlop(e, 9, e.x - this.x, e.y - this.y + 4, 200, null, 'boss'); }
  die(dt) {
    this.z = 8 + Math.sin(this.t * 40) * 2; this.face = this.t < 1.6 ? 'glitch' : 'hurt'; this.mouth = 0; const L = WORDS.boss.end; const i = Math.min(2, Math.floor(this.t / .95)); if (this.sayI !== i) { this.sayI = i; this.speak(L[i], 2); }
    if ((this.cd -= dt) <= 0 && this.t < 3) { this.cd = .15; const a = this.x + rnd(-50, 50), z = rnd(10, 80); FX.hit(a, this.y + 6, z, rnd() < .4); FX.goo(a, this.y + 6, z, 4, 1.2); FX.shake(3, .15); snd(pick(['boom', 'pop', 'bosshit'])); this.flash = 2; }
    if (this.t > 3) { this.dead = true; this.say = ''; FX.flash = 8; FX.freeze(16); FX.shake(10, .9); snd('slam'); snd('boom'); for (let k = 0; k < 5; k++) { FX.goo(this.x + rnd(-50, 50), this.y, rnd(10, 70), 12, 1.9); FX.stars(this.x + rnd(-40, 40), this.y, rnd(20, 60), 6); } FX.ring(this.x, this.y, 'gold', 10, 24); for (const e of G.slop) if (!e.dead && e.st !== 'fly') { if (e.st === 'rise') { e.dead = true; continue; } launch(e, e.x - this.x, e.y - this.y, 200); e.vz = 380; e.high = true; e.hp = 0; } G.win(); }
  }
  shadow(cx, cy) { const s = this.z > 150 ? 'shadow_28' : 'shadow_48'; spr(s, this.x - cx, this.y - cy); spr(s, this.x - cx - (this.z > 150 ? 10 : 18), this.y - cy); spr(s, this.x - cx + (this.z > 150 ? 10 : 18), this.y - cy); if (this.z > 100 && (this.st === 'slam' && this.t > .85 || this.st === 'enter')) { const k = (G.time * 10 | 0) % 3; spr('bigmark_' + k, this.x - cx, this.y - cy); } }
  draw(cx, cy) {
    const x = this.x - cx, y = this.y - this.z - cy; if (y < -40 && this.z > 250) return; const cr = this.hp > this.max * .66 ? 0 : this.hp > this.max * .33 ? 1 : 2, jit = this.st === 'dead' ? rnd(-2, 2) : 0, low = this.st === 'think' ? -.12 + Math.sin(this.t * 5) * .02 : 0, img = this.flash > 1 ? IMG.flash : undefined;
    const up = this.st === 'spit' ? -26 : this.st === 'slam' && this.t < 2.1 ? -44 : this.st === 'think' ? 16 : this.st === 'hello' ? -18 : 0; for (const s of [-1, 1]) sprX('boss_glove_' + ((G.time * 5 | 0) % 4), x + s * 72, y - 40 + up * .8 + Math.sin(G.time * 3 + s) * 4, 24, 24, -s, 1, Math.sin(G.time * (this.st === 'hello' ? 9 : 2) + s) * .15, img);
    ctx.save(); ctx.translate(Math.round(x + jit), Math.round(y)); ctx.rotate(this.lean + (this.st === 'think' ? Math.sin(this.t * 2.5) * .05 : 0)); ctx.scale(1 - (this.sq + low) * .6, 1 + this.sq + low); spr('boss_body_' + cr + '_' + this.mouth, 0, 0, 68, 104, false, img);
    if (this.flash <= 1) { const n = { smile: 1, evil: 1, hurt: 1, talk: 4, glitch: 4, think: 8 }[this.face], f = this.face === 'think' ? 7 - ((this.t * 10 | 0) % 8) : (this.t * 11 | 0) % n; spr('boss_face_' + this.face + '_' + f, 0, 0, 50, 104 - 35); } ctx.restore();
  }
  drawSay(cx, cy) {
    if (!this.say || this.sayT <= 0 || this.z > 120) return; const L = wrap('body', this.say, 200), w = Math.max(...L.map(l => textW('body', l))) + 18, h = L.length * 15 + 13, x = clamp(Math.round(this.x - cx - w / 2), 10, W - w - 10), y = Math.max(45, Math.round(this.y - this.z - cy - 104 - h));
    box(x, y + 1, w, h - 2, INK); box(x + 1, y, w - 2, h, INK); box(x + 1, y + 1, w - 2, h - 2, '#ffffff'); box(x + 1, y + h - 3, w - 2, 2, '#c9d6ee'); const tx = clamp(this.x - cx, x + 14, x + w - 20) | 0; for (let i = 0; i < 6; i++) { box(tx - 1, y + h - 1 + i, 9 - i, 1, INK); if (i < 5) box(tx, y + h - 2 + i, 7 - i, 1, '#ffffff'); }
    let n = Math.floor(this.sayN); L.forEach((l, i) => { text('body', l.slice(0, Math.max(0, n)), x + 9, y + 7 + i * 15, '#3a1560'); n -= l.length; });
  }
}
