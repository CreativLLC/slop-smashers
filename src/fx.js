'use strict';
// The punch: freeze frames, screen kick, bits, dust, rings and pop-up words.
const FX = {
  bits: [], anims: [], pops: [], kx: 0, ky: 0, kvx: 0, kvy: 0, shakeT: 0, shakeA: 0, stop: 0, stopRest: 0, flash: 0, flashC: '#ffffff',
  clear() { this.bits.length = this.anims.length = this.pops.length = 0; this.kx = this.ky = this.kvx = this.kvy = this.shakeT = this.stop = this.flash = 0; },
  freeze(n) { if (this.stopRest > 0 && n < 6) return; this.stop = Math.max(this.stop, n); this.stopRest = n + 9; },
  kick(dx, dy) { this.kvx += dx; this.kvy += dy; },
  shake(a, t) { this.shakeA = Math.max(this.shakeT > 0 ? this.shakeA : 0, a); this.shakeT = Math.max(this.shakeT, t); },
  always(dt) {        // runs also while the world is frozen
    this.kvx += (-this.kx * 420 - this.kvx * 26) * dt; this.kvy += (-this.ky * 420 - this.kvy * 26) * dt; this.kx += this.kvx * dt; this.ky += this.kvy * dt;
    if (this.shakeT > 0) this.shakeT -= dt; if (this.flash > 0) this.flash--; if (this.stopRest > 0) this.stopRest--;
  },
  off() { const s = this.shakeT > 0 ? this.shakeA * Math.min(1, this.shakeT * 5) : 0; return [clamp(this.kx, -9, 9) + rnd(-s, s), clamp(this.ky, -9, 9) + rnd(-s, s)]; },
  update(dt) {
    let n = 0; const B = this.bits;
    for (const b of B) {
      b.t -= dt; b.vz -= b.g * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
      if (b.z < 0) { if (b.stain && Math.random() < .08) World.stain(b.x, b.y, irnd(2)); b.z = 0; b.vz *= -.4; b.vx *= .6; b.vy *= .6; if (Math.abs(b.vz) < 25) b.vz = 0; }
      if (b.t > 0) B[n++] = b;
    } B.length = n;
    n = 0; for (const a of this.anims) { a.t += dt; if (a.follow) { a.x = a.follow.x; a.y = a.follow.y; } if (a.t < a.n / a.fps) this.anims[n++] = a; } this.anims.length = n;
    n = 0; for (const p of this.pops) { p.t += dt; p.y += p.vy * dt; p.vy *= .9; if (p.t < p.life) this.pops[n++] = p; } this.pops.length = n;
  },
  bit(o) { if (this.bits.length < 190) this.bits.push(Object.assign({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, g: 420, t: .6, c: '#fff', s: 2 }, o)); },
  anim(name, n, fps, x, y, z = 0, o) { this.anims.push(Object.assign({ name, n, fps, x, y, z, t: 0, over: 0 }, o)); },
  pop(str, x, y, o) { if (this.pops.length > 14) this.pops.shift(); this.pops.push(Object.assign({ str, x: clamp(x, 40, CFG.WORLD_W - 40), y, vy: -70, t: 0, life: .75, c: '#ffffff', line: INK, font: 'label' }, o)); },
  goo(x, y, z, n, power = 1) {
    for (let i = 0; i < n; i++) { const a = rnd(TAU), v = rnd(30, 120) * power; this.bit({ x, y, z, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6, vz: rnd(60, 190) * power, t: rnd(.4, .8), spr: 'goo_' + irnd(4), stain: i === 0 }); }
  },
  sparks(x, y, z, n, cols = ['#ffffff', '#ffe27a', '#ff9a4a'], power = 1) {
    for (let i = 0; i < n; i++) { const a = rnd(TAU), v = rnd(60, 190) * power; this.bit({ x, y, z, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6, vz: rnd(40, 200) * power, t: rnd(.2, .5), c: pick(cols), s: 1 + irnd(2), g: 520 }); }
  },
  stars(x, y, z, n) { for (let i = 0; i < n; i++) { const a = i / n * TAU + rnd(.5), v = rnd(60, 120); this.bit({ x, y, z, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .6, vz: rnd(120, 220), t: rnd(.5, .8), spr: 'star_' + irnd(4) }); } },
  hit(x, y, z, big) { this.anim(big ? 'burstbig' : 'burst', 5, 26, x, y, z, { over: 30 }); },
  dust(x, y, n = 3) { for (let i = 0; i < n; i++) { const a = i / n * TAU + rnd(1); this.anim('puff', 5, 16, x + Math.cos(a) * 9, y + Math.sin(a) * 4, 2, { over: 2 }); } },
  ring(x, y, kind, n, fps = 26) { this.anim('ring_' + kind, n, fps, x, y, 0, { ground: 1 }); },
  drawGround(cx, cy) { for (const a of this.anims) if (a.ground) spr(a.name + '_' + Math.floor(a.t * a.fps), a.x - cx, a.y - cy); },
  collect(list) {
    for (const a of this.anims) if (!a.ground) list.push({ y: a.y + a.over, d: a, f: FX.drawAnim });
    for (const b of this.bits) list.push({ y: b.y, d: b, f: FX.drawBit });
  },
  drawAnim(a, cx, cy) { spr(a.name + '_' + Math.floor(a.t * a.fps), a.x - cx, a.y - a.z - cy); },
  drawBit(b, cx, cy) { if (b.spr) { if (b.t > .12 || (b.t * 60 | 0) % 2) spr(b.spr, b.x - cx, b.y - b.z - cy); } else box(Math.round(b.x - cx), Math.round(b.y - b.z - cy), b.s, b.s, b.c); },
  drawPops(cx, cy) {
    for (const p of this.pops) {
      const c = textCanvas(p.font, p.str, p.c, p.line, p.font === 'big' ? 0 : 1), k = p.t < .1 ? ease.back(p.t / .1) : 1; if (p.t > p.life - .15 && (p.t * 60 | 0) % 2) continue;
      const w = Math.round(c.width * lerp(1.5, 1, k)), h = Math.round(c.height * lerp(.4, 1, k));
      const x = clamp(Math.round(p.x - cx), 12 + c.tw / 2, W - 12 - c.tw / 2), y = clamp(Math.round(p.y - cy), 20, H - 12);
      ctx.drawImage(c, Math.round(x - w / 2), Math.round(y - h / 2), w, h);
    }
  }
};
