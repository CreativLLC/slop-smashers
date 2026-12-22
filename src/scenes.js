'use strict';
// The game itself (G) and every screen around it.
const G = {
  level: 'medium', scene: 'title', heroes: [], slop: [], shots: [], picks: [], peels: [], boss: null, time: 0, stats: null, two: false, quiet: false, slow: 1, anyHit: false, seen: {}, craft: null, loss: null, got: null, tools: [], endT: 0, paused: false,
  hint(key) { if (this.seen[key]) return; this.seen[key] = true; const h = arguments[1]; UI.say(h ? h.skin : 'p1', h && h.n ? 'PLAYER 2' : 'ANDREW', WORDS[key].replace('{a}', btnName(h, 'a')).replace('{b}', btnName(h, 'b')), { hold: 1.9 }); },
  meet(type) { if (this.seen['meet_' + type]) return; this.seen['meet_' + type] = true; UI.say(type, WORDS.meet[type][0], WORDS.meet[type][1], { hold: 1.8 }); },
  banner(str, c) { UI.ban = { str, t: 0, c }; },
  start(two, srcs) {
    this.lastLoss = -99;
    this.scene = 'play'; Music.play('play'); setRes(CFG.W, CFG.H); this.two = two; this.srcs = srcs; this.slop = []; this.shots = []; this.picks = []; this.peels = []; this.boss = null; this.time = 0; this.slow = 1; this.craft = this.loss = this.got = null; this.endT = 0; this.over_ = false; this.won = false; this.paused = false; this.stats = { grabs: 0, smashed: 0, by: { hand: 0, steve: 0, banana: 0, sign: 0 }, strong: 0, made: 0, hits: 0, back: 0, how: {} };
    World.reset(); World.hot = false; FX.clear(); UI.reset(); Director.reset(); this.heroes = two ? [new Hero(0, 'andrew', srcs[0]), new Hero(1, 'andrew', srcs[1])] : [new Hero(0, 'andrew', 'all')];
    World.update(1, this.heroes); World.cam.y = clamp(CFG.ANVIL.y + 40 - H / 2, 0, CFG.WORLD_H - H); World.cam.x = CFG.ANVIL.x - W / 2;
    // the hammer lies on the ground. Nothing starts before you have it
    this.quiet = true; this.ready = false; this.tools = this.heroes.map((h, i) => ({ x: CFG.ANVIL.x + (two ? (i ? 62 : -62) : 58), y: CFG.ANVIL.y + 46, n: i }));
    this.story = !this.seen.story; if (this.story) { this.seen.story = true; for (const [w, n, str] of WORDS.story) UI.say(w, n, str, { wait: true }); }
  },
  begin() { this.quiet = false; this.ready = true; this.banner('SMASH!', K.gold); snd('full'); },
  update(dt, any) {
    this.anyHit = any.aHit || any.bHit; UI.update(dt, any); if (this.story && !UI.busy()) this.story = false;
    if (this.craft) { this.updateCraft(dt, any); return; }
    if (this.loss) { this.updateLoss(dt); return; }
    if (this.got) { this.updateGot(dt); return; }
    if (FX.stop > 0) { FX.stop--; for (const h of this.heroes) if (h.srcs) h.listen(pad(h.srcs)); return; }
    dt *= this.slow; this.slow = 1; if (this.ready && !this.over_ && !this.won && !(this.boss && this.quiet)) this.time += dt;
    for (const h of this.heroes) { h.update(dt); Find.update(h, dt); } if (this.craft || this.loss) return;
    if (!this.ready) for (const o of this.tools) if (!o.taken && !this.story) for (const h of this.heroes) if (h.weapon < 0 && dist(h.x, h.y, o.x, o.y) < 20 && h.z < 20) { o.taken = true; h.weapon = 0; h.hcd = .7; this.got = { h, t: 0 }; h.st = 'ground'; h.z = 0; h.vx = h.vy = 0; h.sqv = 8; snd('grab'); return; }
    updateSlop(dt); updatePeels(dt); updateShots(dt); updatePicks(dt); if (this.boss && !this.boss.dead) this.boss.update(dt); if (this.ready && !this.over_ && !this.won) Director.update(dt);
    if (this.ready && this.time > 2.6 && !this.seen.meet_hand) this.meet('hand');
    FX.update(dt); World.update(dt, this.heroes); for (const h of this.heroes) if (h.lostIcon && (h.lostIcon.t += dt) > 1.4) h.lostIcon = null;
    if (this.over_ || this.won) { this.endT += dt; if (this.won) this.afterWin(dt); }
  },
  lead() { return this.heroes.find(h => h.st !== 'bubble' && h.st !== 'ride' && h.st !== 'out') || this.heroes[0]; },      // 2 players: the screen follows this one
  callBoss() { this.quiet = true; Music.play('boss'); UI.q.length = 0; UI.cur = null; UI.say('p1', 'ANDREW', WORDS.bossComes, { hold: 1.4 }); snd('warn'); const h = this.heroes.find(o => o.canPlay()) || this.heroes[0]; for (const s of this.shots) if (s.bad) s.t = 99; for (const e of this.slop) if (alive(e)) { launch(e, e.x - h.x, e.y - h.y, 160); e.hp = 0; e.high = true; } this.boss = new Boss(clamp(h.x, 100, CFG.WORLD_W - 100), clamp(h.y - 66 < CFG.ANVIL.y - 24 && Math.abs(h.x - CFG.ANVIL.x) < 130 ? h.y + 70 : h.y - 66, 170, CFG.WORLD_H - 60)); },
  over() { this.over_ = true; this.endT = 0; Music.stop(.5); Music.play('lose', .9); this.line = pick(WORDS.lose); this.save(); },
  win() { this.won = true; this.endT = 0; if (!Music.play('win')) Music.stop(1.6); this.quiet = true; this.swX = 0; this.dropped = false; for (const o of this.heroes) if (o.st === 'bubble') o.revive(); else if (o.st === 'ride') o.arrive(); this.line = Math.max(...this.heroes.map(h => h.weapon)) > 0 ? pick(WORDS.win) : WORDS.winHammer; for (const p of this.picks) p.life = 0; this.save(true); },
  save(won) { try { const all = Title.bests(), b = all[this.level]; this.newBest = this.stats.smashed > (b.smashed || 0); b.smashed = Math.max(b.smashed || 0, this.stats.smashed); if (won) b.wins = (b.wins || 0) + 1; localStorage.setItem('ss_best', JSON.stringify(all)); } catch (e) {} },
  // the end: the yard gets clean, the silly parts fall off, and the sword stays. The win song starts with the last bang; the sword goes up (4.25 s + the short freeze) on its big chord
  afterWin(dt) {
    const t = this.endT; if (t > 1.4 && this.swX < CFG.WORLD_W) { const w = 560 * dt, x = this.swX; World.clean(Math.floor(x), Math.ceil(w) + 1); this.swX += w; for (const p of this.peels) if (p.x < this.swX) p.t = 99; for (let i = 0; i < 2; i++) { const y = rnd(90, CFG.WORLD_H - 20); if (y > World.cam.y && y < World.cam.y + H) FX.anim('twinkle' + pick(['', 'T']), 4, 9, this.swX + rnd(-14, 6), y, 0, { over: 99 }); } if ((t * 14 | 0) % 2 === 0) snd('move'); }
    if (t > 3.3 && !this.dropped) { this.dropped = true; snd('partoff'); for (const h of this.heroes) { h.st = 'ground'; h.z = 0; h.sqv = 9; h.parts.forEach((p, i) => { const a = i / h.parts.length * TAU + .3; dropPart(p.type, p.good, h.x, h.y, { z: 20, vx: Math.cos(a) * 95, vy: Math.sin(a) * 70, vz: 210 + rnd(60), life: 999, lock: 999 }); }); h.parts = []; } }
    if (t > 4.25) for (const h of this.heroes) { if (!h.pose) { h.sqv = 8; if (h === this.heroes[0]) { if (!Music.ok.win) snd('win'); FX.flash = 2; FX.shake(3, .2); } } h.pose = -1.57; h.joy = 9; h.face = 1; if (rnd() < .3) FX.anim(pick(['twinkle', 'twinkleT']), 4, 12, h.x + rnd(-20, 14), h.y + 3, 26 + rnd(0, 50), { over: 60 }); }
  },

  // ---- you found your hammer
  updateGot(dt) { const g = this.got, h = g.h; g.t += dt; World.t += dt; h.t += dt; h.sqv += (-h.sq * 300 - h.sqv * 17) * dt; h.sq = clamp(h.sq + h.sqv * dt, -.45, .45); h.pose = -1.57; h.joy = .3; h.face = 1; FX.update(dt); World.update(dt, this.heroes); if (rnd() < .25) FX.anim('twinkle', 4, 12, h.x + rnd(-22, 16), h.y + 4, 30 + rnd(0, 30), { over: 60 }); if (g.t > 1.1 || g.t > .35 && this.anyHit) { h.pose = 0; this.got = null; if (this.heroes.every(o => o.weapon >= 0)) this.begin(); } },

  // ---- you lost a part: everything stops, and you see it fly away
  updateLoss(dt) {
    const l = this.loss, h = l.h; l.t += dt; World.t += dt; h.t += dt; h.sqv += (-h.sq * 300 - h.sqv * 17) * dt; h.sq = clamp(h.sq + h.sqv * dt, -.45, .45); for (const o of this.heroes) if (o.srcs) o.listen(pad(o.srcs));
    if (l.t < l.dur) return; this.loss = null; h.ouch = .1; h.hurtT = .4; h.vx *= .5; h.vy *= .5; const p = dropPart(l.p.type, l.p.good, l.x1, l.y1, { z: 0, vx: 0, vy: 0, vz: 70, knocked: true, owner: h, life: hardness(CFG.knockedLife) * LV('lostLife'), lock: .1 }); FX.dust(p.x, p.y, 3); snd('land');
    if (l.last) this.hint('lastPart', h); else this.hint('lostPart', h);
  },
  drawLoss(cx, cy) {
    const l = this.loss, h = l.h, k = clamp((l.t - .12) / (l.dur - .2), 0, 1), x = lerp(l.x0, l.x1, k) - cx, y = lerp(l.y0 - 26, l.y1 - 14, k) - cy - Math.sin(k * Math.PI) * 54, q = 'part_' + l.p.type + '_' + (l.p.good ? 'good' : 'ugly'); ctx.fillStyle = l.t < .05 ? 'rgba(255,240,240,.6)' : 'rgba(70,6,40,.62)'; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 9; i++) { const u = k - i * .035; if (u > 0) box(Math.round(lerp(l.x0, l.x1, u) - cx) - 1, Math.round(lerp(l.y0 - 26, l.y1 - 14, u) - cy - Math.sin(u * Math.PI) * 54) - 1, 3, 3, i < 4 ? '#ffffff' : '#ff9ab8'); }
    this.drawHero(h, cx, cy); if (l.t < .3) spr('burstbig_' + Math.min(4, l.t * 16 | 0), h.x - cx, h.y - 20 - cy); dotRing(l.x1 - cx, l.y1 - cy, 22, 12, 18, '#ffffff', 2, k);
    const s = lerp(2, 1.35, k), turn = ['hand', 'banana'].includes(l.p.type) ? '_' + (Math.floor(l.t * 22) & 15) : l.p.type === 'sign' ? '_4' : '_' + (Math.floor(l.t * 16) % 6), a = ATLAS[q + turn]; if (a) sprX(q + turn, x, y, a[4] + a[2] / 2, a[5] + a[3] / 2, s, s, l.p.type === 'hand' || l.p.type === 'banana' ? 0 : l.t * 14);
    const str = 'YOU LOST ' + WORDS.lost[l.p.type] + '!', c = textCanvas('big', str, l.last ? '#ff7258' : '#ffffff', INK), yy = clamp(h.y - cy - 104, 56, H - 90); ctx.drawImage(c, Math.round(clamp(h.x - cx - c.width / 2, 8, W - c.width - 8)), Math.round(yy - 14 - (l.t < .1 ? 8 : 0)));
    if (l.t > l.dur * .4) text('label', l.last ? 'NO PARTS LEFT! GET IT BACK!' : 'GET IT BACK!', clamp(h.x - cx, 80, W - 80), Math.round(yy + 25), '#ffd742', .5, INK, 1);
  },

  // ---- two of the same: a bell, a big box, and a light at the anvil. The first trip makes the sword. Each later trip makes a good part, and the sword grows
  callAnvil(h, type) { snd('bell'); UI.call = { type, t: 0, n: h.n }; },

  // ---- the anvil. in: jump to it. hit: three times, press when the ring closes. part: the new part. sword: the sword grows
  startCraft(h, type) { h.vx = h.vy = 0; h.sw = null; h.st = 'craft'; h.craftA = -2.2; h.showSword = h.weapon > 0; const two = h.parts.filter(p => p.type === type && !p.good).slice(0, 2); h.parts = h.parts.filter(p => !two.includes(p)); const first = !this.seen['made_' + type]; this.seen['made_' + type] = true; this.craft = { h, type, ph: 'in', t: 0, all: 0, n: 0, score: 0, first, x0: h.x, y0: h.y, lv: h.weapon, sword: h.weapon < 1, up: h.weapon > 0 && h.weapon < CFG.weapon.length - 1 }; UI.cur = null; UI.q.length = 0; UI.ban = UI.call = null; snd('hop'); },
  phase(p) { this.craft.ph = p; this.craft.t = 0; },
  ringTime() { return this.craft.first && this.stats.made < 1 ? .95 : .72; },
  updateCraft(dt, any) {
    const c = this.craft, h = c.h, A = CFG.ANVIL; c.t += dt; c.all += dt; World.t += dt; h.t += dt; h.sqv += (-h.sq * 300 - h.sqv * 17) * dt; h.sq = clamp(h.sq + h.sqv * dt, -.45, .45); if (FX.stop > 0) FX.stop--; FX.update(dt); if (h.joy > 0) h.joy -= dt; h.lift *= .9;
    World.cam.x += (clamp(A.x - W / 2, 0, CFG.WORLD_W - W) - World.cam.x) * .12; World.cam.y += (clamp(A.y - 190, 0, CFG.WORLD_H - H) - World.cam.y) * .12; const press = any.aHit || any.bHit;
    if (c.ph === 'in') {
      const k = Math.min(1, c.t / .36); h.x = lerp(c.x0, A.x - 24, ease.io(k)); h.y = lerp(c.y0, A.y + 1, ease.io(k)); h.z = Math.sin(k * Math.PI) * 26; h.face = 1; if (c.t > .3) { h.showSword = false; World.hot = true; } if (c.t > .62) this.phase('hit');
    } else if (c.ph === 'hit') {
      const T_ = this.ringTime(); if (c.done === undefined) {
        const u = clamp(c.t / T_, 0, 1); h.craftA = lerp(h.craftA, lerp(-1.6, -2.75, u), .3); const m = Math.floor(u * 3); if (m !== c.m) { c.m = m; if (m < 3) snd('tick', m); }
        if (press && c.t > .12 || c.t > T_ + .2) { const e = Math.abs(c.t - T_), q = !press || c.t > T_ + .19 ? 1 : e < .075 ? 3 : e < .18 ? 2 : 1; c.q = q; c.score += q; c.done = 0; h.craftA = -.42; h.sq = -.08; snd('forge', q); FX.kick(0, 70 + q * 60); FX.shake(1 + q, .14); FX.hit(A.x, A.y + 2, 17, q > 1); FX.sparks(A.x, A.y + 4, 19, 6 + q * 9, undefined, .9 + q * .25); if (q === 3) FX.stars(A.x, A.y + 3, 21, 8); World.props.find(p => p.k === 'anvil').wob = q * .16; c.n++; c.pop = c.all; }
      } else if ((c.done += dt) > .3) { c.done = undefined; c.m = undefined; if (c.n >= 3) { this.phase(c.sword ? 'sword' : 'part'); if (c.sword) { h.weapon = 1; snd('full'); } h.showSword = h.weapon > 0; World.hot = false; FX.flash = 4; snd('made'); h.joy = 9; h.sqv = 9; this.stats.made++; h.made++; FX.stars(A.x, A.y + 2, 40, 12); FX.sparks(A.x, A.y + 2, 40, 20, ['#ffd742', '#ffffff', '#b8fff4'], 1.3); } else c.t = 0; }
    } else {
      h.craftA = lerp(h.craftA, c.ph === 'sword' ? -1.57 : -1.75, .2); if (rnd() < .2) FX.anim(pick(['twinkle', 'twinkleT']), 4, 12, A.x + rnd(-40, 40), A.y + 4, 50 + rnd(-30, 40), { over: 60 });
      const growAt = c.first ? 1.5 : .7; if (c.up && !c.grown && c.t > growAt) { c.grown = c.t; h.weapon++; h.sqv = 9; snd('perfect', 2 + c.lv); FX.stars(h.x, h.y, 44, 9); }
      const long = c.sword ? 4 : c.first ? 3.8 : c.up ? 2 : 1.3; if (c.t > long || c.t > .6 && press) { if (c.up && !c.grown) c.t = Math.max(c.t, growAt); else this.endCraft(); }
    }
  },
  endCraft() {
    const c = this.craft, h = c.h, A = CFG.ANVIL, R = 80 + c.score * 15; this.craft = null; World.hot = false; h.st = 'ground'; h.z = 0; h.y = A.y + 14; h.inv = 1.8; h.joy = .8; h.showSword = false; const p = makePart(c.type, !c.sword); if (c.sword) { FX.pop(WORDS.away[c.type], A.x, A.y - 58, { c: '#ffcaf2', life: 1.8 }); snd('boing', 2); } p.x = A.x; p.y = A.y; p.z = 50; if (c.type === 'hand') { p.st = 'back'; p.sx = A.x; p.sy = A.y; p.sz = 50; } h.parts.push(p); h.sqv = 8; snd('grab'); snd('boom'); FX.ring(h.x, h.y, 'gold', clamp(Math.round(R / 20), 6, 10)); FX.shake(3 + c.score * .4, .25);
    for (const e of this.slop) if (alive(e) && dist(e.x, e.y, h.x, h.y) < R) hurtSlop(e, 2 + c.score, e.x - h.x, e.y - h.y, 230, h, 'special'); if (h.pair()) { h.inv = 2.5; this.callAnvil(h, h.pair()); }
  },
  drawCraft(cx, cy) {
    const c = this.craft, A = CFG.ANVIL, x = A.x - cx, y = A.y - cy, big = 2; if (c.ph === 'in' || c.ph === 'hit') {
      const k = c.ph === 'in' ? clamp((c.t - .15) / .36, 0, 1) : 1, u = ease.io(k), a = 'part_' + c.type + '_ugly' + PICK[c.type][0], hot = c.pop && c.all - c.pop < .12, sq = hot ? .55 : 1; for (const s of [-1, 1]) sprX(a, lerp(c.x0 - cx, x + s * (7 - c.n * 2.4) + 2, u), lerp(c.y0 - cy - 26, y - 22 - Math.sin(k * Math.PI) * 26, u) + (1 - sq) * 8, null, null, s * (1 + (1 - sq) * .6), sq, s * u * .3, c.n && c.all - c.pop < .07 ? IMG.flash : undefined);
      if (c.ph === 'hit') { const T_ = this.ringTime(), px = x + 2, py = y - 20; if (c.done === undefined) { const u2 = clamp(c.t / T_, 0, 1), r = lerp(64, 17, u2), now = Math.abs(c.t - T_) < .1; dotRing(px, py, 17, 17, 16, now ? K.gold : '#8d9bc0', 2); dotRing(px, py, r, r, 28, now ? K.gold : '#ffffff', now ? 4 : 3); UI.btn(c.h, 'a', now ? 1 : 0, px, py - 58); }
        else { const q = c.q, tc = textCanvas('big', WORDS.forge[q - 1], ['#c9d6ee', '#b8fff4', ['#fff6c0', '#ffd742', '#ff8a30']][q - 1], INK); ctx.drawImage(tc, Math.round(px - tc.width / 2), Math.round(py - 74 - c.done * 26)); }
        for (let i = 0; i < 3; i++) { const bx = px - 21 + i * 21; box(bx - 6, y + 14, 13, 9, INK); box(bx - 5, y + 15, 11, 7, i < c.n ? K.gold : '#2a3560'); if (i < c.n) box(bx - 5, y + 15, 11, 2, '#fff6c0'); } }
      return;
    }
    const t = c.t, k = ease.back(Math.min(1, t / .3)), yy = y - 74 + Math.sin(t * 3) * 2; if (c.ph === 'part') { const g = 'part_' + c.type + '_good' + PICKG[c.type][0], s = ATLAS[g]; sprX(g, x + 4, lerp(y - 22, yy, k), s[4] + s[2] / 2, s[5] + s[3] / 2, k * big, k * big, 0, t < .08 ? IMG.flash : undefined); return; }
    const g = 'sword_1_24', s = ATLAS[g], sc = 2 * k; sprX(g, x + 4, y - 38 + Math.sin(t * 3) * 2, s[6] / 2, s[7] / 2 + s[7] / 2 * .32, sc, sc, 0, t < .1 ? IMG.flash : undefined);
  },
  // at the top, all the time: what goes in, and what comes out
  drawRecipe() {
    const c = this.craft, k = ease.back(clamp((c.all - .2) / .3, 0, 1)), w = 172, x = Math.round((W - w) / 2), y = Math.round(lerp(-60, 10, k)), u = 'part_' + c.type + '_ugly' + PICK[c.type][0], open = c.ph === 'part' || c.ph === 'sword', cy = y + 24;
    const mid = (n, px, s) => { const a = ATLAS[n]; sprX(n, px, cy, a[4] + a[2] / 2, a[5] + a[3] / 2, s, s, 0); }, big = (str, px, col) => { const t = textCanvas('big', str, col, INK); ctx.drawImage(t, Math.round(px - t.width / 2), Math.round(cy - t.height / 2)); };
    frame(x, y, w, 48, 'gold'); mid(u, x + 28, 1); big('+', x + 53, '#c9d6ee'); mid(u, x + 78, 1); big('=', x + 104, '#c9d6ee'); const p = open ? 1 + Math.max(0, .5 - c.t * 2) : 1;
    if (!open) big('?', x + 138, (World.t * 4 | 0) % 2 ? '#fff6c0' : '#ffd742'); else if (c.sword) mid('sword_1_28', x + 138, p); else { const g = 'part_' + c.type + '_good' + PICKG[c.type][0]; mid(g, x + 138, p * Math.min(1, 40 / ATLAS[g][3])); }
  },
  drawCraftBox() {
    this.drawRecipe(); const c = this.craft; if (c.ph === 'hit' && this.stats.made < 1) { const q = 'Press ' + btnName(c.h, 'a') + ' when the ring closes!', w = textW('body', q) + 24; frame(Math.round((W - w) / 2), H - 70, w, 30, 'gold'); text('body', q, W / 2 - textW('body', q) / 2, H - 60, K.white, 0, 'drop'); return; }
    if (c.ph !== 'part' && c.ph !== 'sword') return; const sw = c.ph === 'sword', t = c.t, k = ease.out(Math.min(1, t / .2)), [name, line, does] = sw ? [CFG.weapon[1].name, ...WORDS.sword] : WORDS.made[c.type], full = sw || c.first, grow = c.up ? 'YOUR SWORD GROWS TOO: LEVEL ' + (c.lv + 1) : '', y = Math.round(lerp(H + 20, full ? H - (grow ? 100 : 84) : H - 62, k));
    if (full) { const L = wrap('body', line, 270), w = 306; frame((W - w) / 2, y, w, 30 + L.length * 16 + (grow ? 31 : 15), 'gold'); tab(W / 2, y - 12, name, 'gold', .5); if (t > .7) text('label', does, W / 2, y + 17 + L.length * 16, K.tealLight, .5, 'drop', 1); if (grow && c.grown) text('label', grow, W / 2, y + 33 + L.length * 16, (t - c.grown) % .2 < .1 && t - c.grown < .6 ? '#ffffff' : K.gold, .5, 'drop', 1); let n = Math.floor(t * 40 - 6); L.forEach((l, i) => { text('body', l.slice(0, Math.max(0, n)), W / 2 - textW('body', l) / 2, y + 13 + i * 16, K.white, 0, 'drop'); n -= l.length; }); } else { tab(W / 2, y, name, 'gold', .5); if (grow && c.grown) text('label', grow, W / 2, y + 28, K.gold, .5, INK, 1); }
  },

  draw() {
    const [ox, oy] = FX.off(), cx = clamp(Math.round(World.cam.x + ox), 0, CFG.WORLD_W - W), cy = clamp(Math.round(World.cam.y + oy), 0, CFG.WORLD_H - H), c = this.craft; World.drawGround(cx, cy); FX.drawGround(cx, cy);
    for (const p of this.peels) drawPeel(p, cx, cy); for (const e of this.slop) if (e.x > cx - 90 && e.x < cx + W + 90 && e.y > cy - 40 && e.y < cy + H + 60) slopShadow(e, cx, cy); for (const p of this.picks) pickRing(p, cx, cy);
    if (!c && this.heroes.some(h => h.canPlay() && h.pair())) this.beam(cx, cy);
    for (const h of this.heroes) { spr('foot_' + h.n, h.x - cx, h.y - cy); spr(h.z > 30 ? 'shadow_9' : 'shadow_11', h.x - cx, h.y - cy); if (h.st === 'air' && h.z > 14) this.landRing(h, cx, cy); } if (this.boss && !this.boss.dead) this.boss.shadow(cx, cy);
    const L = []; World.collect(L); FX.collect(L); for (const e of this.slop) if (e.x > cx - 90 && e.x < cx + W + 90 && e.y > cy - 40 && e.y < cy + H + 90 + e.z) L.push({ y: e.y, d: e, f: drawSlop }); for (const p of this.picks) L.push({ y: p.y, d: p, f: drawPick }); for (const s of this.shots) L.push({ y: s.y, d: s, f: drawShot });
    for (const o of this.tools) if (!o.taken) L.push({ y: o.y, d: o, f: (q, x, y) => { spr('shadow_13', q.x - x, q.y - y); spr('hammer_29', q.x - x - 8, q.y - y - 3 - Math.abs(Math.sin(World.t * 3)) * 4); if ((World.t * 5 | 0) % 3 === 0) spr('twinkle_' + ((World.t * 12 | 0) % 4), q.x - x + 6, q.y - y - 14); } });
    if (this.boss && !this.boss.dead) L.push({ y: this.boss.y, d: this.boss, f: (b, x, y) => b.draw(x, y) });
    if (c) { const n = L.filter(o => o.y !== undefined); n.sort((a, b) => a.y - b.y); for (const o of n) if (!(o.d.k === 'anvil')) o.f(o.d, cx, cy); for (const h of this.heroes) if (h !== c.h) this.drawHero(h, cx, cy); ctx.fillStyle = 'rgba(10,12,40,' + (Math.round(clamp(c.all * 3, 0, 1) * 5) / 5 * .66) + ')'; ctx.fillRect(0, 0, W, H); if (c.ph === 'part' || c.ph === 'sword') { ctx.globalAlpha = .55; spr('rays_' + ((c.t * 9 | 0) % 6), CFG.ANVIL.x - cx + 4, CFG.ANVIL.y - 74 - cy); ctx.globalAlpha = 1; } World.drawProp(World.props.find(p => p.k === 'anvil'), cx, cy); this.drawHero(c.h, cx, cy); this.drawCraft(cx, cy); for (const a of FX.anims) if (!a.ground) FX.drawAnim(a, cx, cy); for (const b of FX.bits) FX.drawBit(b, cx, cy); }
    else { for (const h of this.heroes) { L.push({ y: h.y + (h.z > 20 ? 6 : 0), d: h, f: (q, x, y) => q.draw(x, y) }); for (const p of h.parts) if (isFree(p) && h.st !== 'bubble' && h.st !== 'ride' && h.st !== 'out') L.push({ y: p.st ? p.y + 3 : p.y, d: p, f: drawFree }); } L.sort((a, b) => a.y - b.y); for (const h of this.heroes) Find.lift(L, h); for (const o of L) o.f(o.d, cx, cy); for (const h of this.heroes) Find.over(h); }
    for (const p of this.picks) pickCount(p, cx, cy); if (this.loss) this.drawLoss(cx, cy);
    if (this.got) { const h = this.got.h; ctx.globalAlpha = .5; spr('rays_' + ((this.got.t * 9 | 0) % 6), h.x - cx, h.y - cy - 34); ctx.globalAlpha = 1; h.draw(cx, cy); }
    if (this.won && this.endT > 4.25) for (const h of this.heroes) { ctx.globalAlpha = .45; spr('rays_' + ((this.endT * 8 | 0) % 6), h.x - cx, h.y - cy - 40); ctx.globalAlpha = 1; h.draw(cx, cy); }
    FX.drawPops(cx, cy); if (this.boss) this.boss.drawSay(cx, cy); if (FX.flash > 0) { ctx.fillStyle = FX.flash > 3 ? '#ffffff' : 'rgba(255,250,230,.5)'; ctx.fillRect(0, 0, W, H); }
    if (c) { this.drawCraftBox(); return; } if (this.over_ || this.won) { this.drawEnd(cx, cy); return; } if (!this.loss && !this.got) { UI.guides(cx, cy); if (this.ready) for (const h of this.heroes) Find.arrow(h, cx, cy); } if (this.ready) UI.hud(); UI.draw(); if (this.two) this.nameTags(cx, cy);
  },
  // a light over the anvil
  beam(cx, cy) { const x = Math.round(CFG.ANVIL.x - cx), y = Math.round(CFG.ANVIL.y - cy - 4), p = Math.sin(World.t * 5) * 3; for (const [w, a] of [[34 + p, .16], [22 + p, .2], [10, .3]]) { ctx.fillStyle = 'rgba(255,226,122,' + a + ')'; ctx.fillRect(Math.round(x - w / 2), 0, Math.round(w), Math.max(0, y)); } dotRing(x, y + 6, 30 + p, 14 + p * .5, 22, K.gold, 2); },
  // the ring closes under you. Press when it is small and gold
  landRing(h, cx, cy) { const x = h.x - cx, y = h.y - cy; if (h.slip) return; const g = CFG.hero.gravity, tt = h.late > 0 ? 0 : (h.vz + Math.sqrt(Math.max(0, h.vz * h.vz + 2 * g * Math.max(0, h.z - 12)))) / g, k = clamp(tt / .62, 0, 1), now = tt < CFG.timing.early * .75 * LV('press'); dotRing(x, y, 11, 6, 10, now ? K.gold : '#c9d6ee', 2); if (k < 1 && !now) dotRing(x, y, lerp(11, 40, k), lerp(6, 22, k), 18, '#ffffff', 2); },
  drawHero(h, cx, cy) { for (const p of h.parts) if (isFree(p) && p.y < h.y) drawFree(p, cx, cy); h.draw(cx, cy); for (const p of h.parts) if (isFree(p) && p.y >= h.y) drawFree(p, cx, cy); },
  nameTags(cx, cy) { if (this.time < 4) this.heroes.forEach(h => { text('label', h.n ? 'P2' : 'P1', h.x - cx, h.y - cy + 4, h.n ? '#f490d0' : '#ffe27a', .5, INK, 1); }); },
  drawEnd(cx, cy) {
    const t = this.endT, w = this.won, t0 = w ? 6.6 : 1.5; if (w && t < t0) { const say = (str, cols, a, b, y) => { if (t < a || t > b) return; const c = textCanvas('big', str, cols, '#4a1c10'); ctx.drawImage(c, Math.round(W / 2 - c.width / 2), Math.round(lerp(-50, y, ease.back(clamp((t - a) / .25, 0, 1))))); }; say('YARD CLEANED!', ['#fff6c0', '#ffd742', '#ff8a30'], .5, 3.2, 22); const h = this.heroes[0]; say(WORDS.winTitle[Math.max(...this.heroes.map(o => o.weapon)) > 0 ? 1 : 0], ['#ffffff', '#b8fff4', '#4fe6d4'], 4.4, 99, clamp(h.y - cy + 24, 60, H - 60)); return; } if (t < t0) return;
    const k = clamp((t - t0) / .3, 0, 1); ctx.fillStyle = 'rgba(10,12,40,' + (Math.round(k * 4) / 4 * .62) + ')'; ctx.fillRect(0, 0, W, H); const X = (W - 320) / 2, y = Math.round(lerp(-190, 76, ease.back(k))), s = this.stats; frame(X + 26, y + 8, 268, 156, w ? 'gold' : 'slop'); tab(W / 2, y - 4, w ? 'SLOP SMASHED!' : 'SLOPPED!', w ? 'gold' : 'slop', .5);
    // the hero. If he won, he holds up what he made
    const bx = X + 84, by = y + 106; ctx.save(); ctx.beginPath(); ctx.rect(X + 33, y + 20, 102, 98); ctx.clip(); box(X + 33, y + 20, 102, 98, w ? '#3a2a4a' : '#24123c'); if (w) { ctx.globalAlpha = .4; spr('rays_' + ((World.t * 7 | 0) % 6), bx, by - 36); ctx.globalAlpha = 1; } box(X + 33, y + 106, 102, 12, w ? '#5a3a4a' : '#34165a');
    const n = this.heroes.length; this.heroes.forEach((h, i) => { ctx.save(); const hx = bx + (n > 1 ? (i ? 24 : -24) : 4); h.lift = 0; ctx.translate(hx, by); if (w) { ctx.translate(0, -Math.abs(Math.sin(World.t * 5 + i)) * 3); h.body(h.skin + '_', 'happy', 'idle', -1.57 + Math.sin(World.t * 4) * .1, 0, 0, 0, true); } else { ctx.translate(16, -6); ctx.rotate(-Math.PI / 2); h.body(h.skin + '_', 'out', 'slam', -2.2); } ctx.restore(); }); ctx.restore(); text('label', LV('name'), X + 84, y + 107, LV('color'), .5, INK, 1);
    const row = (i, name, val, c = K.white) => { if (t < t0 + .35 + i * .16) return; text('label', name, X + 146, y + 24 + i * 17, K.mist, 0, 'drop', 1); text('label', String(val), X + 282, y + 24 + i * 17, c, 1, 'drop', 1); }; const best = Math.max(...this.heroes.map(h => h.best)), tm = Math.floor(this.time), lv = Math.max(0, ...this.heroes.map(h => h.weapon)); row(0, 'SMASHED', s.smashed, K.gold); row(1, 'TIME', Math.floor(tm / 60) + ':' + String(tm % 60).padStart(2, '0')); row(2, 'BEST BOUNCE', best, K.teal); row(3, 'SWORD', lv ? lv + ' OF 5' : 'NONE', K.ember);
    if (t > t0 + 1) { const q = [['hand', s.by.hand], ['steve', s.by.steve], ['banana', s.by.banana], ['sign', s.by.sign]]; q.forEach(([m, v], i) => { const ic = { hand: 'hand', steve: 'legs', banana: 'banana', sign: 'sign' }[m]; spr('icon_' + ic + '_ugly', X + 151 + i * 34, y + 104); text('label', String(v), X + 160 + i * 34, y + 98, '#c9d6ee', 0, 'drop'); }); }
    if (t > t0 + 1.1) wrap('body', this.line, 244).forEach((l, i) => text('body', l.slice(0, Math.max(0, Math.floor((t - t0 - 1.1) * 40) - i * 30)), X + 38, y + 125 + i * 16, K.emberLight, 0, 'drop'));
    if (t > t0 + .7) { const on = (World.t * 2.4 | 0) % 2; UI.btn(null, 'a', on, X + 84, y + 184, 1); text('label', 'AGAIN', X + 88, y + 180, K.white, 0, INK, 1); UI.btn(null, 'b', on, X + 202, y + 184, 1); text('label', 'TITLE', X + 206, y + 180, K.white, 0, INK, 1); }
  },
  endReady() { return (this.over_ && this.endT > 2.2) || (this.won && this.endT > 7.4); }
};

// ---- title, join screen, pause, and the round curtain between them
const Title = {
  t: 0, sel: 0, best: null, hero: null, last: 0, menu: '', two: false,      // menu 'level': you pick how hard it is
  READY: 1.25,                                             // the logo is complete: slop, then the sword, then the hammer word
  enter() { G.scene = 'title'; Music.play('title'); setRes(CFG.TITLE_W, CFG.TITLE_H); this.t = this.last = 0; this.thump = 0; this.clang = -9; FX.clear(); this.menu = ''; this.best = this.bests(); try { const l = localStorage.getItem('ss_level'); if (LEVELS.includes(l)) G.level = l; } catch (e) {} this.hero = new Hero(0, 'andrew', []); this.hero.parts = []; },
  // best score and wins of each level. A score from before the levels counts as medium
  bests() { let b = {}; try { b = JSON.parse(localStorage.getItem('ss_best') || '{}'); } catch (e) {} if (b.smashed !== undefined) b = { medium: { smashed: b.smashed, wins: b.wins } }; for (const l of LEVELS) b[l] = b[l] || {}; return b; },
  items() { return this.menu ? LEVELS.map(l => CFG.levels[l].name) : ['1 PLAYER', '2 PLAYERS', 'SOUND: ' + (sndOn ? 'ON' : 'OFF'), ...(window.QUIT ? ['QUIT'] : [])]; },      // QUIT only in the app versions (LaunchBox, RetroPie), not on a web page
  update(dt, c) {
    this.t += dt; World.t += dt; const h = this.hero, t = this.t; h.sqv += (-h.sq * 300 - h.sqv * 17) * dt; h.sq = clamp(h.sq + h.sqv * dt, -.4, .4); FX.update(dt); const p = t % 1.5;
    if (t > this.READY && p < this.last) { h.sq = -.07; FX.sparks(176, 226, 18, 20, undefined, 1.1); this.clang = t; } this.last = p;
    [[.24, 'land'], [.7, 'forge'], [1.02, 'slam']].forEach(([at, s], i) => { if (t > at && this.thump === i) { this.thump++; snd(s, 3); FX.shake(i ? 2 : 1, .12); } });
    if (t > 2 && rnd() < .012) FX.anim('twinkle', 4, 12, 138 + rnd(-3, 3), pick([rnd(34, 56), rnd(120, 140)]), 0, { over: 99 });
    if (t < this.READY) { if (t > .15 && (c.aHit || c.startHit)) { this.t = this.READY; this.thump = 3; } return; }
    if (this.menu) { this.pickLevel(c); return; } const N = this.items().length; if (c.up) { this.sel = (this.sel + N - 1) % N; snd('move'); } if (c.down) { this.sel = (this.sel + 1) % N; snd('move'); }
    if (c.aHit || c.startHit) { if (this.sel === 3) { snd('ok'); window.QUIT(); } else if (this.sel === 2) { setSound(!sndOn); snd('ok'); } else { snd('ok'); this.two = this.sel === 1; this.menu = 'level'; } }
  },
  pickLevel(c) {
    let i = LEVELS.indexOf(G.level); if (c.up || c.down) { G.level = LEVELS[(i + (c.up ? 2 : 1)) % 3]; snd('move'); } if (c.bHit) { this.menu = ''; snd('no'); return; }
    if (c.aHit || c.startHit) { snd('ok'); try { localStorage.setItem('ss_level', G.level); } catch (e) {} if (this.two) Curtain.go(() => Join.enter()); else Curtain.go(() => G.start(false)); }
  },
  draw() {
    const t = this.t, hit = t - this.clang, S = (k, x, y) => { const s = ATLAS[k]; if (s) spr(k, x, y, s[6] / 2, s[7] - 2); }; ctx.drawImage(IMG.title, 0, 0);
    // video 2: the cloud is gone
    spr('title_nocloud', 31, 50); if ((t * 1.2 | 0) % 3) text('label', 'GONE', 31, 48, '#c4d0ff', .5);
    // somebody is peeking over the hedge, and does not like the hammer
    const u = (t % 9) / 9, scared = hit < .5, up = u > .25 && u < .8 ? Math.min(1, (u - .25) * 12, (.8 - u) * 12) : 0; if (up > 0) { ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, 177); ctx.clip(); spr(scared ? 'hand_hurt' : 'hand_' + ((t * 6 | 0) % 6), 134 + (scared ? (t * 40 | 0) % 2 : 0), 177 + 40 - up * 29, 18, 40); ctx.restore(); }
    // the forge: green screen on the bench, and the speaker that always listens (it lights up when it hears the hammer)
    S('title_smithy_' + ((t * 9 | 0) % 4), 246, 216); S('title_tube_' + ((t * 2 | 0) % 2), 219, 190); S('title_speaker_' + (hit < .7 ? 1 : 0), 273, 158); S('title_staff', 171, 220); S('title_shield', 241, 218); S('title_arcade_' + ((t * 3 | 0) % 4), 299, 233); const smoke = t * .6; for (let i = 0; i < 4; i++) { const k = (smoke + i / 4) % 1; box(Math.round(286 + Math.sin(k * 5 + i) * 5), Math.round(78 - k * 30), 3 + (k * 4 | 0), 3 + (k * 3 | 0), k < .5 ? '#6a76b8' : '#4a5698'); }
    // the six AIs of video 4 watch from the roof, and jump a little at each hit
    for (let i = 0; i < 6; i++) { const jump = hit < .3 ? Math.round(Math.sin(clamp(hit * 4.4 - i * .08, 0, 1) * Math.PI) * 3) : 0; spr('title_ai_' + i + '_' + ((t * 1.7 + i * .37) % 1 < .5 ? 0 : 1), 183 + i * 21, 139 - jump); }
    // hammering. The hammer stops on the blade
    const p = t % 1.5, h = this.hero, down = -.42, a = p < .16 ? down : p < .5 ? lerp(down, -2.3, ease.io((p - .16) / .34)) : p < 1.4 ? -2.3 - Math.sin((p - .5) * 3) * .2 : lerp(-2.4, down, ease.in((p - 1.4) / .1)); spr('shadow_11', 148, 228); S('title_anvil', 176, 230); spr('title_blade_' + (hit < .16 ? 1 : 0), 176, 210); S('title_book', 226, 234); S('title_handheld_' + ((t * 2.4 | 0) % 2), 258, 236);
    ctx.save(); ctx.translate(148, 229); ctx.scale(1 - h.sq * .7, 1 + h.sq); h.body('p1_', p > 1.38 || p < .2 ? 'yell' : (t % 4 < .14 ? 'blink' : 'idle'), 'idle', a, 0); ctx.restore(); for (const q of FX.anims) if (q.over < 90) FX.drawAnim(q, 0, 0); for (const b of FX.bits) FX.drawBit(b, 0, 0);
    this.logo(t, hit);
    if (t > this.READY) { const L = this.items(), y0 = L.length > 3 ? 152 : 158; frame(10, y0, 110, 13 + L.length * 15); const lev = this.menu ? CFG.levels[G.level] : null, sel = lev ? LEVELS.indexOf(G.level) : this.sel, best = lev ? this.best[G.level].smashed : Math.max(...LEVELS.map(l => this.best[l].smashed || 0)); L.forEach((s, i) => { const on = i === sel, y = y0 + 9 + i * 15; text('label', s, 40, y, on ? (lev ? lev.color : K.white) : K.mist, 0, 'drop', 0); if (lev && this.best[LEVELS[i]].wins) { box(103, y - 1, 5, 9, INK); box(101, y + 6, 9, 3, INK); box(104, y + 8, 3, 4, INK); box(105, y, 1, 7, '#ffffff'); box(104, y + 1, 1, 6, '#b8fff4'); box(102, y + 7, 7, 1, K.gold); box(105, y + 8, 1, 3, '#c07a1c'); } if (on) spr('cursor', 22 + Math.sin(t * 7) * 1.5, y + 5, 16, 16); }); if (best) text('label', 'BEST ' + best, 16, L.length > 3 ? 227 : 221, '#ffe27a', 0, INK, 1); const [l1, l2] = lev ? lev.about : WORDS.title[(t / 3.6 | 0) % WORDS.title.length]; text('label', l1, 10, 126, '#c9d6ee', 0, INK, 0); text('label', l2, 10, 139, '#c9d6ee', 0, INK, 0); }
  },
  // Slop falls down. The sword goes through it. Then the hammer word lands on both. No stretched pictures: each shape is its own drawing
  logo(t, hit) {
    const y1 = Math.round(lerp(-96, 0, ease.in(clamp(t / .24, 0, 1)))), wob = d => d < 0 ? -1 : d < .07 ? 1 : d < .14 ? 2 : d < .21 ? 3 : 0, f = Math.max(0, wob(t - .24)) || Math.max(0, wob(t - .7)) || Math.max(0, wob(t - 1.02)); spr('title_slop_' + f, 160, y1, 114, 0);
    if (y1 > -20) { const e = t % 6.2, k = t < 1.1 && t > .6 ? 3 : e < .13 || e > 3 && e < 3.1 ? 4 : hit < .55 ? 1 : e > 3.4 && e < 5 ? 2 : 0; spr('title_eyes_' + k, 180, y1 + 37 + (f === 1 ? 8 : f === 2 ? -3 : f === 3 ? 3 : 0)); }
    const d = (t * .45) % 1; if (t > 2 && d < .4) { const y = Math.round(46 + ease.in(d / .4) * 20); box(243, y - 1, 4, 5, INK); box(244, y, 2, 3, '#e05cf0'); }
    if (t > .6) spr('title_sword', 138, Math.round(lerp(-160, 0, ease.in(clamp((t - .6) / .1, 0, 1)))) + (t > .7 && t < .76 ? 2 : 0), 20, 0); for (const q of FX.anims) if (q.over >= 90) FX.drawAnim(q, 0, 0);
    if (t > .9) spr('title_smashers', 160, Math.round(lerp(-60, 64, ease.in(clamp((t - .9) / .12, 0, 1)))) + (t > 1.02 && t < 1.08 ? 2 : 0), ATLAS.title_smashers[6] / 2, 0);
  }
};
const Join = {
  t: 0, got: [null, null], enter() { G.scene = 'join'; this.t = 0; this.got = [null, null]; this.go = 0; },
  name(id) { return id === 'k1' ? 'WASD, SPACE, E' : id === 'k2' ? 'ARROWS, K, L' : 'CONTROLLER ' + (+id.slice(1) + 1); },
  update(dt) {
    this.t += dt; World.t += dt; if (this.go) { if ((this.go += dt) > 1.1) { this.go = -99; Curtain.go(() => G.start(true, [[this.got[0]], [this.got[1]]])); } return; } if (this.t < .3) return;
    for (const id in srcState) { const p = srcState[id], i = this.got.indexOf(id); if (i < 0 && p.aHit) { const j = this.got.indexOf(null); if (j >= 0) { this.got[j] = id; snd('grab'); } } else if (p.bHit) { if (i >= 0) { this.got[i] = null; snd('no'); } else if (!this.got[0] && !this.got[1]) { snd('no'); Curtain.go(() => Title.enter()); } } } if (this.got[0] && this.got[1]) this.go = .01;
  },
  draw() {
    ctx.drawImage(IMG.title, 0, 0); ctx.fillStyle = 'rgba(10,12,40,.55)'; ctx.fillRect(0, 0, W, H); const c = textCanvas('big', 'WHO SMASHES?', K.gold, '#4a1c10'); ctx.drawImage(c, Math.round(W / 2 - c.width / 2), 18);
    for (let i = 0; i < 2; i++) { const x = 18 + i * 146, id = this.got[i], y = 74; frame(x, y, 138, 120, id ? 'teal' : undefined); tab(x + 69, y - 12, 'PLAYER ' + (i + 1), id ? 'teal' : 'steel', .5); const s = i ? 'p2_' : 'p1_'; spr('shadow_16', x + 69, y + 78); const h = Title.hero; h.parts = []; ctx.save(); ctx.translate(x + 69, y + 78 - (id ? Math.abs(Math.sin(this.t * 7)) * 8 : 0)); if (!id) ctx.globalAlpha = .45; h.body(s, id ? 'happy' : 'idle', 'idle', id ? -1.75 + Math.sin(this.t * 9) * .2 : -2.2); ctx.restore(); if (id) text('label', this.name(id), x + 69, y + 96, K.tealLight, .5, 'drop'); else if ((this.t * 2 | 0) % 3) { spr('btn_a_' + ((this.t * 2.4 | 0) % 2), x + 46, y + 100); text('label', 'PRESS', x + 60, y + 96, K.white, 0, 'drop', 1); } }
    text('label', 'KEYS: SPACE OR K. PADS: ANY LOW BUTTON.', W / 2, 208, '#a9b4da', .5, INK, 0);
  }
};
const Curtain = {
  t: 0, fn: null, half: false, go(fn) { if (this.fn) return; this.fn = fn; this.t = 0; this.half = false; },
  update(dt) { if (!this.fn && !this.half) return; this.t += dt; if (!this.half && this.t > .42) { this.half = true; this.fn(); this.t = .42; } if (this.half && this.t > .9) { this.fn = null; this.half = false; } },
  draw() { if (!this.fn) return; const k = this.half ? clamp((this.t - .46) / .42, 0, 1) : 1 - clamp(this.t / .4, 0, 1), r = k * Math.hypot(W, H) * .51; ctx.fillStyle = '#05070d'; for (let y = 0; y < H; y += 2) { const d = y - H / 2, q = r * r - d * d, w = q > 0 ? Math.round(Math.sqrt(q)) : 0; if (w < W / 2) { ctx.fillRect(0, y, W / 2 - w, 2); ctx.fillRect(W / 2 + w, y, W / 2 - w, 2); } } }
};
const Pause = {
  sel: 0, update(c) { if (c.up) { this.sel = (this.sel + 2) % 3; snd('move'); } if (c.down) { this.sel = (this.sel + 1) % 3; snd('move'); } if (c.startHit) { G.paused = false; snd('ok'); return; } if (c.aHit) { snd('ok'); if (this.sel === 0) G.paused = false; else if (this.sel === 1) setSound(!sndOn); else { G.paused = false; Curtain.go(() => Title.enter()); } } },
  draw() { ctx.fillStyle = 'rgba(10,12,40,.6)'; ctx.fillRect(0, 0, W, H); const X = W / 2 - 160, Y = H / 2 - 120; frame(X + 82, Y + 78, 156, 84); tab(W / 2, Y + 66, 'TEA BREAK', 'teal', .5); ['KEEP SMASHING', 'SOUND: ' + (sndOn ? 'ON' : 'OFF'), 'QUIT'].forEach((s, i) => { const on = i === this.sel, y = Y + 96 + i * 20; text('label', s, X + 118, y, on ? K.white : K.mist, 0, 'drop', 0); if (on) spr('cursor', X + 100, y + 5, 16, 16); }); }
};
