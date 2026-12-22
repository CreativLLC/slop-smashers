'use strict';
// Text boxes, HUD, and small guides.
const UI = {
  q: [], cur: null, ban: null, call: null,
  reset() { this.q.length = 0; this.cur = null; this.ban = null; this.call = null; },
  say(who, name, str, o) { this.q.push(Object.assign({ who, name, str, t: 0, n: 0, hold: 2.1, wait: false }, o)); },
  busy() { return !!this.cur || this.q.length > 0; },
  update(dt, c) {
    if (this.ban && (this.ban.t += dt) > 1.9) this.ban = null; if (this.call && (this.call.t += dt) > 3.2) this.call = null;
    if (!this.cur) { this.cur = this.q.shift() || null; if (this.cur) this.cur.lines = wrap('body', this.cur.str, 216); return; }
    const m = this.cur, len = m.str.length; m.t += dt; const o = Math.floor(m.n); if (m.t > .16) m.n = Math.min(len, m.n + dt * 40); if (Math.floor(m.n) !== o && o % 2 === 0 && m.str[o] !== ' ') snd('talk', m.who);
    if (m.wait && c && (c.aHit || c.bHit || c.startHit)) { if (m.n < len) m.n = len; else { m.done = m.done || m.t; snd('move'); } }
    if (m.n >= len && !m.done) { m.held = (m.held || 0) + dt; if (m.held > (m.wait ? 4.5 : m.hold)) m.done = m.t; } if (m.done && m.t > m.done + .12) this.cur = null;
  },
  face(who, x, y, w, h) {         // portrait
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); const cx = x + w / 2, by = y + h;
    if (who === 'p1' || who === 'p2') { box(x, y, w, h, '#1b2a52'); box(x, y + h - 14, w, 14, '#22366a'); spr(who + '_portrait', cx, by, 17, 43); }
    else if (who === 'boss') { box(x, y, w, h, '#0f1a34'); for (let i = 0; i < h; i += 2) box(x, y + i, w, 1, '#13213f'); const cy = y + h / 2, tk = UI.cur && UI.cur.n < UI.cur.str.length, o = tk ? [2, 6, 4, 8][(UI.cur.t * 11 | 0) % 4] : 0, bl = UI.cur && UI.cur.t % 2.2 > 2.1;
      for (const s of [-1, 1]) { box(cx + s * 11 - 3, cy - (bl ? 6 : 10), 7, bl ? 2 : 9, K.teal); if (!bl) box(cx + s * 11 - 3, cy - 10, 3, 4, K.tealLight); }
      if (tk) { box(cx - 8, cy + 9 - o / 2, 17, o + 2, K.teal); box(cx - 6, cy + 10 - o / 2, 13, o, '#0b5a5a'); } else { box(cx - 10, cy + 5, 3, 3, K.teal); box(cx + 8, cy + 5, 3, 3, K.teal); box(cx - 8, cy + 8, 17, 3, K.teal); } }
    else { box(x, y, w, h, '#34165a'); box(x, y + h - 14, w, 14, '#4a2470'); const s = SHAPE[who], t = UI.cur ? UI.cur.t : 0, b = Math.abs(Math.sin(t * 7)) * 2; spr(who === 'sign' ? 'sign_welcmoe_' + ((t * 6 | 0) % 6) : who + '_' + ((t * 8 | 0) % 6), cx, s.fy ? y + h / 2 + 2 - b : by - 1 - b, s.cx, s.fy || s.cy); }
    ctx.restore();
  },
  draw() {
    const m = this.cur; if (m) {
      const k = m.done ? 1 - Math.min(1, (m.t - m.done) / .12) : ease.out(Math.min(1, m.t / .16)), y = Math.round(lerp(H + 24, H - 61, k)), X = (W - 320) / 2, kind = m.who === 'p1' || m.who === 'p2' ? undefined : 'slop'; frame(X + 12, y, 50, 49, kind); this.face(m.who, X + 15, y + 3, 44, 43); frame(X + 64, y, 244, 49, kind); tab(X + 72, y - 13, m.name, kind || 'teal');
      let n = Math.floor(m.n); m.lines.forEach((l, i) => { text('body', l.slice(0, Math.max(0, n)), X + 74, y + 10 + i * 17, K.white, 0, 'drop'); n -= l.length; });
      if (m.wait && m.n >= m.str.length && (m.t * 3 | 0) % 2) for (let i = 0; i < 4; i++) box(X + 294 + i, y + 38 + i, 8 - i * 2, 1, K.teal);
    }
    if (this.ban) { const b = this.ban, k = b.t < .2 ? ease.back(b.t / .2) : b.t > 1.7 ? 1 - (b.t - 1.7) / .2 : 1, c = textCanvas('big', b.str, b.c || '#ffffff', INK); ctx.drawImage(c, Math.round(W / 2 - c.width / 2), Math.round(lerp(-40, 48, k)), c.width, c.height); }
    // two of the same part: go to the anvil
    if (this.call && !this.ban) { const b = this.call, k = b.t < .25 ? ease.back(b.t / .25) : b.t > 3 ? 1 - (b.t - 3) / .2 : 1, w = 236, x = Math.round((W - w) / 2), y = Math.round(lerp(-80, 44, k)), h0 = G.heroes[b.n] || G.heroes[0], goal = h0.weapon < 1 ? 'TO MAKE A SWORD' : WORDS.goal[b.type], s = b.t < 1.2 ? 1 + Math.abs(Math.sin(b.t * 9)) * .25 : 1; frame(x, y, w, 60, 'gold'); for (const q of [-1, 1]) sprX('part_' + b.type + '_ugly' + PICK[b.type][0], W / 2 + q * 92, y + 30, null, null, q * s, s, Math.sin(b.t * 9) * .14 * q); text('label', WORDS.anvil[b.type], W / 2, y + 8, K.gold, .5, 'drop', 1); text('label', 'GO TO THE ANVIL', W / 2, y + 24, K.white, .5, 'drop', 1); text('label', goal, W / 2, y + 40, K.tealLight, .5, 'drop', 1); }
  },
  // a button to press. dev: the hero that must press it. right: x is the right edge, not the middle
  btn(h, k, f, x, y, right) {
    const n = btnName(h, k); if (n.length < 2 && n === k.toUpperCase()) { spr('btn_' + k + '_' + f, right ? x - 11 : x, y); return; } const w = textW('label', n, 1) + 9; x = Math.round(right ? x - w : x - w / 2); y = Math.round(y - 9) + (f ? 2 : 0);
    box(x + 1, y, w - 2, 19 - (f ? 2 : 0), INK); box(x, y + 1, w, 17 - (f ? 2 : 0), INK); box(x + 1, y + 1, w - 2, 14, '#ffffff'); if (!f) box(x + 1, y + 15, w - 2, 2, '#8d9bc0'); box(x + 2, y + 2, w - 4, 12, k === 'a' ? '#8ff0a8' : '#ffa69a'); text('label', n, x + 5, y + 3, INK, 0, undefined, 1);
  },
  hud() {
    G.heroes.forEach((h, i) => {
      const r = i === 1, x = r ? W - 14 - 92 : 14, y = 12, full = h.charge >= 1, on = full && (World.t * 8 | 0) % 2; this.plate(r ? W - 114 : 6, 6, 108, h.st === 'bubble' ? 24 : h.weapon > 0 && h.parts.length ? 53 : 36); if (h.st === 'bubble') { text('label', 'STUCK!', r ? W - 14 : 14, y, '#ffcaf2', r ? 1 : 0, INK, 1); return; }
      const bx = r ? x : x + 18, bw = 74; box(bx, y + 4, bw, 9, INK); box(bx + 1, y + 5, bw - 2, 7, '#161a2e'); const w = Math.round((bw - 2) * h.charge); box(bx + 1, y + 5, w, 7, full ? on ? '#ffffff' : '#ffd742' : K.ember); box(bx + 1, y + 5, w, 2, full ? '#fff6c0' : '#ffb48c'); spr('btn_b_' + (full ? on : 0), r ? x + bw + 10 : x + 8, y + 9);
      const n = h.parts.length; for (let j = 0; j < CFG.hero.maxParts; j++) { const p = h.parts[j], px = r ? W - 14 - 11 - j * 11 : x + j * 11, py = y + 22; if (p) { const s = 1 + p.pop * .8; sprX('icon_' + p.type + '_' + (p.good ? 'good' : 'ugly'), px + 5, py + 4, null, null, s, s, 0); } else { box(px + 3, py + 3, 4, 4, INK); box(px + 4, py + 4, 2, 2, n === 0 && (World.t * 4 | 0) % 2 ? '#ff5a5f' : '#5a6a9a'); }
        const l = h.lostIcon; if (l && l.slot === j) { if ((l.t * 12 | 0) % 2 === 0) { box(px - 1, py - 2, 13, 13, '#ff5a5f'); } sprX('icon_' + l.type + '_' + (l.good ? 'good' : 'ugly'), px + 5, py + 4 + l.t * l.t * 40, null, null, 1.5, 1.5, l.t * 5); } }
      if (n === 0) text('label', 'NO PARTS! ONE HIT LEFT', r ? W - 14 : 14, y + 34, (World.t * 4 | 0) % 2 ? '#ff7258' : '#ffffff', r ? 1 : 0, INK, 0); else if (h.weapon > 0) text('label', 'SWORD ' + h.weapon, r ? W - 14 : 14, y + 34, K.tealLight, r ? 1 : 0, INK, 1);
    });
    if (!G.boss) {       // road to the boss
      const k = clamp(G.time / CFG.run.bossAt, 0, 1); if (!G.two) { const w = 78, x = W - 14 - w - 16, y = 14; this.plate(x - 6, 6, w + 30, 36); box(x, y, w, 7, INK); box(x + 1, y + 1, w - 2, 5, '#161a2e'); box(x + 1, y + 1, Math.round((w - 2) * k), 5, K.teal); box(x + 1, y + 1, Math.round((w - 2) * k), 1, K.tealLight); this.miniBoss(x + w + 7, y + 3, k > .9); text('label', String(G.stats.smashed), W - 14, 27, '#ffffff', 1, INK, 1); spr('cursor', W - 29 - textW('label', String(G.stats.smashed), 1), 33, 16, 16); }
      else { const y = 18; box(W / 2 - 38, y, 66, 5, INK); box(W / 2 - 37, y + 1, 64, 3, '#161a2e'); box(W / 2 - 37, y + 1, Math.round(64 * k), 3, K.teal); this.miniBoss(W / 2 + 36, y + 2, k > .9); text('label', String(G.stats.smashed), W / 2, 30, '#ffffff', .5, INK, 1); }
    } else if (G.boss.st !== 'enter' && !G.boss.dead) { const b = G.boss, x = G.two ? 111 : 116, w = G.two ? 98 : 190, y = 14; this.miniBoss(x - 9, y + 5, b.hp < b.max / 3); box(x, y, w, 10, INK); box(x + 1, y + 1, w - 2, 8, '#2a1440'); b.show = b.show === undefined ? 0 : lerp(b.show, b.hp / b.max, .12); const n = Math.round((w - 2) * b.hp / b.max), s = Math.round((w - 2) * b.show); if (s > n) box(x + 1, y + 1, s, 8, '#ffffff'); const m = Math.min(s, n); box(x + 1, y + 1, m, 8, '#c241da'); box(x + 1, y + 1, m, 3, '#ff74d2'); box(x + 1, y + 8, m, 1, '#7a2bb0'); }
  },
  // a dark plate, so you can read the numbers on any ground
  plate(x, y, w, h) { ctx.fillStyle = 'rgba(12,12,36,.66)'; ctx.fillRect(x + 1, y, w - 2, h); ctx.fillRect(x, y + 1, w, h - 2); },
  miniBoss(x, y, hot) { x = Math.round(x); box(x - 7, y - 6, 14, 12, INK); box(x - 6, y - 5, 12, 10, '#a8aec4'); box(x - 6, y - 5, 12, 2, '#c241da'); box(x - 5, y - 2, 10, 6, '#0f1a34'); const c = hot && (World.t * 8 | 0) % 2 ? '#ff74d2' : K.teal; box(x - 3, y - 1, 2, 2, c); box(x + 1, y - 1, 2, 2, c); box(x - 2, y + 2, 4, 1, c); },
  guides(cx, cy) {
    for (const h of G.heroes) {
      if (!h.canPlay()) continue; const x = h.x - cx, y = h.y - h.z - cy, g = h.guide;
      let near = 0; for (const e of G.slop) if (Math.abs(e.x - h.x) < 46 && Math.abs(e.y - h.y) < 40) near++; h.lost = lerp(h.lost || 0, near > 4 ? 1 : 0, .08);      // small arrow, so you find yourself in a crowd
      if (h.lost > .5) { const ax = Math.round(x), ay = Math.round(Math.max(48, y - 56 - h.lift + Math.sin(World.t * 8) * 2)), c = h.n ? '#f490d0' : '#ffd742'; for (let i = 0; i < 7; i++) box(ax - 7 + i, ay - 1 + i, 15 - i * 2, 2, INK); for (let i = 0; i < 5; i++) box(ax - 5 + i, ay + i, 11 - i * 2, 1, i ? c : '#ffffff'); }
      const f = (World.t * 2.4 | 0) % 2; let k = ''; if (h.charge >= 1 && h.slams < 2) k = 'b'; else if (g.move < .5 && !G.story) k = 'stick'; else if (!g.hop && G.ready && G.time > 2.5) k = 'a'; if (k && h.st !== 'slam' && !UI.ban) { const yy = y - 58 - Math.min(20, h.parts.filter(p => p.type === 'sign').length * 14); if (k === 'stick') spr('btn_stick_' + f, clamp(x, 14, W - 14), Math.max(54, yy)); else this.btn(h, k, f, clamp(x, 24, W - 24), Math.max(54, yy)); }
      if (h.st === 'air' && h.learned < 4 && !h.used && !h.slip && !UI.ban) { const now = h.late > 0 || h.vz < 0 && h.z < 60 && G.slop.some(e => alive(e) && dist(e.x, e.y, h.x, h.y) < 30); if (now) this.btn(h, 'a', (World.t * 8 | 0) % 2, clamp(x, 24, W - 24), Math.max(54, y - 56)); }       // first bounces: show when to press
      // arrows: gold = go here to make something, red = get your part back
      const point = (tx, ty, kind, up) => { const ax = tx - cx, ay = ty - up - cy, d = dist(x, y, ax, ay), hop = Math.sin(World.t * 9); if (ax > 20 && ax < W - 20 && ay > 46 && ay < H - 14) { spr(kind + '4', ax, ay - 24 + hop * 4); if (d < 90) return; } const a = Math.atan2(ty - h.y, tx - h.x), r = 40 + hop * 3; spr(kind + (Math.round(a / TAU * 16) & 15), x + Math.cos(a) * r, y - 14 + Math.sin(a) * r); };
      if (h.weapon < 0 && !G.story) { let b = null, bd = 1e9; for (const o of G.tools) if (!o.taken) { const d = dist(o.x, o.y, h.x, h.y); if (d < bd) { bd = d; b = o; } } if (b) point(b.x, b.y, 'arrow_', 24); }
      const lost = G.picks.find(p => p.knocked); if (lost) point(lost.x, lost.y, 'arrowR_', pickTop(lost) + 46); else if (h.pair() && h.st === 'ground') point(CFG.ANVIL.x, CFG.ANVIL.y, 'arrow_', 22);
    }
  }
};
