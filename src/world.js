'use strict';
// The castle yard: ground picture, stains, props that block the way, camera.
const World = {
  ground: null, g: null, cam: { x: 0, y: 0 }, props: [], t: 0,
  list: [
    // corner towers (drawn in the ground picture, so only their size is here)
    ['tower', 46, 118, [54, 36]], ['tower', 978, 118, [54, 36]], ['tower', 25, 756, [42, 38]], ['tower', 1001, 756, [42, 38]],
    // the middle: smithy and anvil
    ['smithy', 512, 358, null], ['anvil', 512, 400, [21, 7]], ['barrel', 420, 356, [11, 6]], ['crate', 440, 370, [14, 7]], ['hay', 616, 362, [23, 9]], ['lamp', 420, 424, [5, 4]], ['lamp', 604, 424, [5, 4]],
    // the gate and the north wall
    ['torch', 468, 128, [6, 4]], ['torch', 556, 128, [6, 4]], ['torch', 468, 226, [6, 4]], ['torch', 556, 226, [6, 4]], ['hedge', 136, 112, [27, 8]], ['hedge', 232, 112, [27, 8]], ['hedge', 328, 112, [27, 8]], ['hedge', 696, 112, [27, 8]], ['hedge', 792, 112, [27, 8]], ['hedge', 888, 112, [27, 8]],
    // flower garden: fountain in the middle, a seat at each side, and small trees at the way in
    ['fountain', 232, 264, [46, 17]], ['bench', 114, 252, [23, 7]], ['bench', 350, 252, [23, 7]], ['topiary', 176, 200, [10, 5]], ['topiary', 288, 200, [10, 5]], ['topiary', 194, 314, [10, 5]], ['topiary', 270, 314, [10, 5]],
    // the garden with the old hero: he stands in a ring of flowers
    ['statue', 792, 256, [26, 11]], ['tree_1', 668, 206, [10, 6]], ['tree_0', 916, 206, [10, 6]], ['tree_0', 664, 306, [10, 6]], ['tree_1', 920, 306, [10, 6]], ['bush', 730, 158, [18, 6]], ['bush_1', 856, 160, [18, 6]], ['lamp', 762, 332, [5, 4]], ['lamp', 822, 332, [5, 4]],
    // training place
    ['dummy', 160, 598, [9, 5]], ['dummy', 304, 598, [9, 5]], ['dummy', 232, 662, [9, 5]], ['rack', 232, 544, [30, 6]], ['bale', 106, 678, [23, 9]], ['bale', 358, 678, [23, 9]],
    // farm
    ['cart', 706, 622, [30, 9]], ['barrel', 938, 606, [11, 6]], ['crate', 914, 616, [14, 7]], ['bale', 872, 622, [23, 9]],
    // market and well, at the two ends of the road
    ['stall', 90, 398, [46, 13]], ['barrel', 156, 390, [11, 6]], ['crate', 56, 466, [14, 7]], ['well', 930, 414, [30, 13]], ['barrel', 976, 470, [11, 6]],
    // south
    ['topiary', 440, 704, [10, 5]], ['topiary', 584, 704, [10, 5]], ['torch', 440, 594, [6, 4]], ['torch', 584, 594, [6, 4]], ['bush_1', 432, 556, [18, 6]], ['bush', 594, 548, [18, 6]]
  ],
  reset() {
    if (!this.base) this.base = this.shadows(); const [c, g] = mkCanvas(CFG.WORLD_W, CFG.WORLD_H); g.drawImage(this.base, 0, 0); this.ground = c; this.g = g; this.t = 0; this.stains = 0; this.cracks = 0;
    this.props = this.list.map(([k, x, y, r]) => ({ k, x, y, rx: r ? r[0] : 0, ry: r ? r[1] : 0, wob: 0 }));
    this.cam.x = CFG.ANVIL.x - W / 2; this.cam.y = CFG.ANVIL.y - H / 2 + 60;
  },
  // The ground with the shadow of each thing on it. The light comes from the upper left. Made one time, so it costs nothing in the game.
  shadows() {
    const [c, g] = mkCanvas(CFG.WORLD_W, CFG.WORLD_H), [m, q] = mkCanvas(CFG.WORLD_W, CFG.WORLD_H); g.drawImage(IMG.ground, 0, 0);
    for (const [k, x, y, r] of this.list) { const s = ATLAS['prop_' + k] || ATLAS['prop_' + k + '_0']; if (!s) continue; const d = r ? r[1] : 26, top = k === 'smithy' ? 34 : 0; for (let i = 0; i <= d * 2; i += 2) { q.setTransform(1, 0, -.42, -.2, x, y - 2 - i); q.drawImage(IMG.flash, s[0], s[1] + top, s[2], s[3] - top, s[4] - s[6] / 2, s[5] + top - s[7] + 2, s[2], s[3] - top); } }
    q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = '#8f88ba'; q.fillRect(0, 0, m.width, m.height); q.globalCompositeOperation = 'destination-over'; q.fillStyle = '#ffffff'; q.fillRect(0, 0, m.width, m.height); g.globalCompositeOperation = 'multiply'; g.drawImage(m, 0, 0); return c;
  },
  stain(x, y, i) { const s = ATLAS['splat_' + i]; if (!s || y < 90 || ++this.stains > 24) return; this.g.drawImage(IMG.atlas, s[0], s[1], s[2], s[3], Math.round(x - s[2] / 2), Math.round(y - s[3] / 2), s[2], s[3]); },
  crack(x, y) { if (++this.cracks > 7) return; const g = this.g; g.fillStyle = 'rgba(40,24,48,.55)'; for (let i = 0; i < 9; i++) { let a = i / 9 * TAU + rnd(.5), px = x, py = y; const n = 5 + irnd(11); for (let k = 0; k < n; k++) { a += rnd(-.5, .5); px += Math.cos(a) * 2.4; py += Math.sin(a) * 1.5; const s = k < n * .3 ? 2 : 1; g.fillRect(Math.round(px), Math.round(py), s, Math.min(2, s)); } } },
  // Clean one strip of the yard (used when the boss is gone).
  clean(x, w) { x = Math.round(x); if (w > 0) this.g.drawImage(this.base, x, 0, w, CFG.WORLD_H, x, 0, w, CFG.WORLD_H); },
  // Keep a round thing out of walls and props.
  block(o, r) {
    const b = CFG.BOUNDS; let hit = false;
    if (o.x < b.x0) { o.x = b.x0; hit = true; } if (o.x > b.x1) { o.x = b.x1; hit = true; } if (o.y < b.y0) { o.y = b.y0; hit = true; } if (o.y > b.y1) { o.y = b.y1; hit = true; }
    for (const p of this.props) {
      if (p.k === 'smithy') {
        const x0 = p.x - 72 - r * .6, x1 = p.x + 72 + r * .6, y0 = p.y - 108, y1 = p.y + 4;
        if (o.x > x0 && o.x < x1 && o.y > y0 && o.y < y1) { const dl = o.x - x0, dr = x1 - o.x, dt = o.y - y0, db = y1 - o.y, m = Math.min(dl, dr, dt, db); if (m === db || m === dt) { o.y = m === db ? y1 : y0; if (o.speed) o.x += o.x < p.x ? -.7 : .7; } else if (m === dl) o.x = x0; else o.x = x1; hit = true; }
        continue;
      }
      if (p.k === 'tower' && (p.x < 500 ? o.x < p.x : o.x > p.x)) { const my = p.y - p.ry * .5, e = p.ry + r * .34; if (p.y < 300) { if (o.y < my + e) { o.y = my + e; hit = true; } } else if (o.y > my - e) { o.y = my - e; hit = true; } continue; }      // never behind a tower
      const rx = p.rx + r * .55, ry = p.ry + r * .34, my = p.y - p.ry * (p.k === 'fountain' ? 1 : .5), dx = (o.x - p.x) / rx, dy = (o.y - my) / ry, d = dx * dx + dy * dy;
      if (d < 1 && d > 0) { const k = 1 / Math.sqrt(d); o.x = p.x + dx * k * rx; o.y = my + dy * k * ry; hit = true; }
    }
    return hit;
  },
  update(dt, heroes) {
    this.t += dt; for (const p of this.props) p.wob *= .88;
    let x = 0, y = 0, n = 0; for (const h of heroes) if (!h.gone) { x += h.x + h.vx * .22; y += h.y + h.vy * .16 - h.z * .5; n++; }
    if (n) { x = x / n - W / 2; y = y / n - H / 2 - 10; const b = G.boss; if (b && !b.dead && b.st !== 'dead' || G.won && G.endT < 1) { x = lerp(x, b.x - W / 2, .4); y = lerp(y, b.y - 200, .5) - 20; const L = G.two ? [G.lead()] : heroes.filter(h => !h.gone); y = clamp(y, Math.max(...L.map(h => h.y)) - H + 20, Math.min(...L.map(h => h.y)) - 70); x = clamp(x, Math.max(...L.map(h => h.x)) - W + 40, Math.min(...L.map(h => h.x)) - 40); }
      else if (G.two) { const A = G.lead(), m = CFG.apart; x = clamp(x, A.x - W + m.x, A.x - m.x); y = clamp(y, A.y - H + m.bottom, A.y - m.top); }
      this.cam.x += (x - this.cam.x) * .1; this.cam.y += (y - this.cam.y) * .1; }
    this.cam.x = clamp(this.cam.x, 0, CFG.WORLD_W - W); this.cam.y = clamp(this.cam.y, 0, CFG.WORLD_H - H);
  },
  drawGround(cx, cy) { ctx.drawImage(this.ground, cx, cy, W, H, 0, 0, W, H); },
  collect(list) { for (const p of this.props) if (p.x > this.cam.x - 90 && p.x < this.cam.x + W + 90 && p.y > this.cam.y - 20 && p.y < this.cam.y + H + 130) list.push({ y: p.k === 'smithy' ? p.y - 6 : p.y, d: p, f: World.drawProp }); },
  drawProp(p, cx, cy) {
    let k = 'prop_' + p.k; const t = World.t;
    if (p.k === 'smithy') k += '_' + (Math.floor(t * 9) % 4); else if (p.k === 'torch') k += '_' + (Math.floor(t * 10 + p.x) % 4); else if (p.k === 'fountain') k += '_' + (Math.floor(t * 8) % 4); else if (p.k === 'hay') k += '_' + (Math.floor(t * 1.4) % 2); else if (p.k === 'anvil' && World.hot) k = 'prop_anvil_hot';
    const s = ATLAS[k]; if (s) { let see = false; if (s[3] > 52) for (const h of G.heroes) if (p.k !== 'smithy' && h.y < p.y && h.y > p.y - s[3] + 4 && Math.abs(h.x - p.x) < s[2] / 2 + 4) see = true; if (see) ctx.globalAlpha = .5;
      if (p.wob > .02) sprX(k, p.x - cx, p.y - cy, s[6] / 2, s[7] - 2, 1 + p.wob * .2, 1 - p.wob * .25, 0); else spr(k, p.x - cx, p.y - cy, s[6] / 2, s[7] - 2); ctx.globalAlpha = 1; }
  }
};
