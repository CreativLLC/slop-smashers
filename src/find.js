'use strict';
// Where am I? Each hero has a bright line round him. It is drawn over the crowd too, so you always see him.
// On easy (or when it gets crowded) there is a small arrow over his head.
const Find = {
  S: 208, UP: 134, colors: ['#ffffff', '#9af4ff'], tips: [['#6cf03c', '#d8ffb0', '#2c9a1c'], ['#3cc8ff', '#c8f4ff', '#1a6ab8']], pics: [], arrows: [],      // green arrow = player 1, blue = player 2. Gold and red arrows show places
  // Draws a hero with the line. Most of the time: first all his shapes in the line colour, then him. That is cheap.
  // If something big stands in front of him, or he blinks: only the line, with a hole where he is, in its own small picture. It goes over everything (over)
  paint(h, x, y, draw, gone) {
    h.line = null; const col = this.colors[h.n]; if (!gone && !h.covered) { HALO = col; draw(); HALO = ''; draw(); return; }
    const S = this.S, [lc, lg] = this.pics[h.n] || (this.pics[h.n] = mkCanvas(S, S)), g = ctx, x0 = x - S / 2, y0 = y - this.UP;
    lg.clearRect(0, 0, S, S); ctx = lg; lg.save(); lg.translate(-x0, -y0); HALO = col; draw(); HALO = ''; lg.globalCompositeOperation = 'destination-out'; draw(); lg.restore(); ctx = g;
    if (!gone) draw(); h.line = { x: x0, y: y0 }; if (!h.listed) this.over(h);
  },
  over(h) { h.listed = false; if (h.line) ctx.drawImage(this.pics[h.n][0], h.line.x, h.line.y); },
  // is it hard to see him now?
  update(h, dt) {
    if (h.findT > 0) h.findT -= dt; if (LV('arrow') || G.time < 3 || h.hurtT > 0) { h.findT = .5; return; } let n = 0;
    for (const e of G.slop) if (!e.dead && Math.abs(e.x - h.x) < 58 && Math.abs(e.y - h.y) < 44) n += e.strong ? 3 : 1; if (n >= 5) h.findT = .9;
  },
  // does this thing in the yard stand over him?
  hides(p, dx, dy) { const s = ATLAS['prop_' + p.k] || ATLAS['prop_' + p.k + '_0']; return !!s && dx < s[2] / 2 + 10 && dy < s[3] - 2; },
  // the hero goes in front of small slop and bangs that are only a little in front of him. Things in the yard stay where they are
  lift(L, h) {
    const i = L.findIndex(o => o.d === h); if (i < 0) return; const me = L[i], before = [], after = []; let k = i + 1;
    for (; k < L.length && L[k].y < me.y + 64; k++) {
      const o = L[k], d = o.d, bang = o.f === FX.drawAnim || o.f === FX.drawBit, slop = o.f === drawSlop, near = Math.abs(d.x - h.x) < 70; if (near && (o.f === World.drawProp || d === G.boss)) break;
      (bang || slop && !d.strong && o.y < me.y + 26 ? before : after).push(o);
    }
    L.splice(i, k - i, ...before, me, ...after);
    h.listed = true; h.covered = false; for (k = L.indexOf(me) + 1; k < L.length; k++) { const o = L[k], d = o.d, dy = o.y - me.y, dx = Math.abs(d.x - h.x); if (dy > 160) break; if (o.f === World.drawProp ? this.hides(d, dx, dy) : d === G.boss ? dx < 120 : o.f === drawSlop && d.strong && dx < 60 && dy < 100) { h.covered = true; break; } }
  },
  SHAPE: ['....#######....', '....#######....', '....#######....', '....#######....', '###############', '.#############.', '..###########..', '...#########...', '....#######....', '.....#####.....', '......###......', '.......#.......'],
  arrow(h, cx, cy) {
    if (!(h.findT > 0) || h.tip || !h.canPlay()) return; let c = this.arrows[h.n];
    if (!c) { const [a, g] = mkCanvas(19, 18), [col, hi, lo] = this.tips[h.n]; const put = (dx, dy, col) => { g.fillStyle = col; this.SHAPE.forEach((r, y) => [...r].forEach((q, x) => { if (q === '#') g.fillRect(x + 2 + dx, y + 2 + dy, 1, 1); })); }; for (const [x, y] of [...AROUND, [-1, 0], [1, 0], [0, -1], [0, 1]]) put(x, y, INK); put(0, 1, INK); put(0, 0, lo); g.fillStyle = col; this.SHAPE.forEach((r, y) => { const n = r.replaceAll('.', '').length, x = 2 + r.indexOf('#'); if (n > 2) g.fillRect(x + 1, y + 2, n - 2, 1); }); g.fillStyle = hi; g.fillRect(6, 2, 7, 1); g.fillRect(6, 2, 1, 5); g.fillRect(3, 6, 4, 1); c = this.arrows[h.n] = a; }
    const up = 58 + h.lift + Math.min(20, h.count('sign') * 14), y = Math.max(46, Math.round(h.y - h.z - cy - up - Math.abs(Math.sin(World.t * 5)) * 4)); ctx.drawImage(c, clamp(Math.round(h.x - cx - 9), 4, W - 23), y - 10);
  }
};
