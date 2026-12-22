'use strict';
// Decides what comes, when, and how much. Starts easy and builds up.
// a pair [easy, hard]: gives the number for this moment of the run
const hardness = p => lerp(p[0], p[1], clamp((G.time - CFG.run.hardFrom) / (CFG.run.hardTo - CFG.run.hardFrom), 0, 1));
const inSmithy = (x, y) => Math.abs(x - CFG.ANVIL.x) < 84 && y > CFG.ANVIL.y - 156 && y < CFG.ANVIL.y - 32;
const Director = {
  reset() { this.partIn = 6; this.cd = 1.2; this.wave = 24; this.strongIn = 20; this.lastStrong = ''; this.met = {}; this.called = false; this.last = ''; },
  rate(t) { const w = CFG.run.waves; let i = 0; while (i < w.length - 1 && w[i + 1][0] <= t) i++; const a = w[i], b = w[Math.min(i + 1, w.length - 1)], k = b[0] > a[0] ? (t - a[0]) / (b[0] - a[0]) : 0, m = G.two ? CFG.run.twoPlayerMore : 1; return [lerp(a[1], b[1], k) * m * LV('slop'), lerp(a[2], b[2], k) * m * LV('crowd')]; },
  types(t) { return Object.entries(CFG.run.mix).filter(([k]) => t >= CFG.run.meet[k]); },
  choose(t) { const o = this.types(t); let s = 0; for (const x of o) s += x[1]; let r = rnd(s); for (const x of o) if ((r -= x[1]) <= 0) return x[0]; return 'hand'; },
  spot(near = 135, far = 235) {
    const L = G.heroes.filter(h => h.canPlay()), h = L.length ? pick(L) : G.heroes[0], b = CFG.BOUNDS; let x, y;
    for (let i = 0; i < 12; i++) { const a = rnd(TAU), d = rnd(near, far); x = h.x + Math.cos(a) * d; y = h.y + Math.sin(a) * d * .8; if (x > b.x0 && x < b.x1 && y > b.y0 && y < b.y1 && !inSmithy(x, y) && G.heroes.every(o => dist(o.x, o.y, x, y) > near * .8)) return [x, y]; }
    return [clamp(x, b.x0, b.x1), clamp(y, b.y0, b.y1)];
  },
  put(type, x, y, o) { const b = CFG.BOUNDS; x = clamp(x, b.x0 + 6, b.x1 - 6); y = clamp(y, b.y0 + 4, b.y1 - 4); if (inSmithy(x, y)) y = CFG.ANVIL.y - 24; G.slop.push(makeSlop(type, x, y, o)); },
  update(dt) {
    const t = G.time, boss = G.boss; if (G.quiet) return; this.partIn -= dt;
    for (const k in CFG.run.meet) if (!this.met[k] && t >= CFG.run.meet[k] + .4 && !boss) { this.met[k] = true; if (k !== 'hand') { const [x, y] = this.spot(100, 130); for (let i = 0; i < ({ banana: 3, steve: 2, bomb: 2 }[k] || 1); i++) this.put(k, x + rnd(-24, 24), y + rnd(-14, 14), k === 'sign' ? { look: 'welcmoe' } : 0); if (STRONG.includes(k)) { snd('boss'); this.lastStrong = k; this.strongIn = hardness(CFG.run.strongEvery); } } G.meet(k); }
    if (!boss) this.strong(dt, t);
    const [rate, max] = this.rate(t), room = (boss ? 12 : max) - G.slop.length; this.cd -= dt * (boss ? .45 : 1);
    if (this.cd <= 0 && room > 0) { this.cd = 1 / rate * rnd(.6, 1.4); const [x, y] = this.spot(); this.put(this.choose(t), x, y); }
    if (!boss) { this.wave -= dt; if (this.wave <= 0 && t < CFG.run.bossAt - 10) { this.wave = rnd(19, 25); this.parade(t); } if (t >= CFG.run.bossAt && !this.called) { this.called = true; G.callBoss(); } }
  },
  // the strong ones have their own clock: few, but there is nearly always one to deal with
  strong(dt, t) {
    const L = STRONG.filter(k => this.met[k]); if (!L.length) return; let n = 0; for (const e of G.slop) if (e.strong && !e.dead) n++;
    let max = 0; for (const [a, m] of CFG.run.strongMax) if (t >= a) max = m; if (G.two) max++; max = Math.max(1, max + LV('strongMore')); this.strongIn -= dt * (G.two ? 1.4 : 1) * (n ? 1 : 1.5); if (this.strongIn > 0 || n >= max) return;
    this.strongIn = hardness(CFG.run.strongEvery) * rnd(.85, 1.15) * LV('strongWait'); const k = pick(L.length > 1 ? L.filter(q => q !== this.lastStrong) : L); this.lastStrong = k; const [x, y] = this.spot(140, 200); this.put(k, x, y); snd('boss'); FX.pop(WORDS.meet[k][0] + '!', x, y - 40, { c: '#ff7258', line: '#ffffff', life: 1.3 });
  },
  parade(t) {       // a small event: many of one kind at once, good for bouncing
    const type = this.choose(t), h = pick(G.heroes.filter(o => o.canPlay())); if (!h) return; const n = Math.min({ sign: 4, bomb: 4, steve: 6 }[type] || 10, Math.max(3, Math.round((5 + t / 30) * LV('crowd')))), mode = pick(['line', 'ring', 'clump'].filter(m => m !== this.last)); this.last = mode;
    G.banner(WORDS.parade[type]);
    if (mode === 'ring') for (let i = 0; i < n; i++) { const a = i / n * TAU; this.put(type, h.x + Math.cos(a) * 130, h.y + Math.sin(a) * 100); }
    else if (mode === 'line') { const s = rnd() < .5 ? -1 : 1, v = h.y > CFG.WORLD_H / 2 ? -1 : 1; for (let i = 0; i < n; i++) this.put(type, h.x + s * (95 + i * 6), h.y + v * (-60 + i * 26)); }
    else { const [x, y] = this.spot(130, 160); for (let i = 0; i < n; i++) { const a = i * 2.4, r = 9 * Math.sqrt(i); this.put(type, x + Math.cos(a) * r * 1.5, y + Math.sin(a) * r); } }
  },
  maybeDrop(e, hero) {
    if (G.boss && G.boss.st === 'dead') return; const L = G.heroes.filter(h => h.canPlay()); if (!L.length) return; const least = Math.min(...L.map(h => h.parts.length)); if (least === 0) this.partIn = Math.min(this.partIn, hardness(CFG.run.rescue));
    if (e.strong) this.partIn -= CFG.run.strongDrop; if (this.partIn > 0) return; const ty = PART_OF[kindOf[e.type]], want = L.some(h => h.count(ty, false) % 2 === 1 || !h.count(ty)), lots = L.every(h => h.count(ty, true) >= 2); if (!want && !e.strong && this.partIn > (lots ? -7 : -2.5)) return;
    const total = L.reduce((s, h) => s + h.parts.length, 0) / L.length; this.partIn = (CFG.run.drop[0] + total * CFG.run.drop[1]) / (G.two ? 1.6 : 1) * LV('drop'); dropPart(ty, false, e.x, e.y, { vx: rnd(-40, 40) }); snd('pop');
  }
};
const PART_OF = { hand: 'hand', steve: 'legs', banana: 'banana', sign: 'sign' };
