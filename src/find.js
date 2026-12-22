'use strict';
// Where am I? Each hero has a bright line round him. It is drawn over the crowd too, so you always see him.
// On easy (or when it gets crowded) there is a small arrow over his head.
const Find = {
  S: 208, UP: 134, colors: ['#ffffff', '#9af4ff'], tips: [['#6cf03c', '#d8ffb0', '#2c9a1c'], ['#3cc8ff', '#c8f4ff', '#1a6ab8']], pics: [], arrows: [],      // green arrow = player 1, blue = player 2. Gold and red arrows show places
  // draws a hero into his own small picture, makes the line from it, and puts both on the screen
  paint(h, x, y, draw) {
    const S = this.S, P = this.pics[h.n] || (this.pics[h.n] = [mkCanvas(S, S), mkCanvas(S, S)]), [hc, hg] = P[0], [lc, lg] = P[1], g = ctx, x0 = x - S / 2, y0 = y - this.UP;
    const m = h.weapon > 2 || h.spin ? 0 : 30, n = S - 2 * m;      // the big swords need the whole picture, the rest only the middle. Less work for small computers
    hg.clearRect(0, 0, S, S); ctx = hg; ctx.save(); ctx.translate(-x0, -y0); draw(); ctx.restore(); ctx = g;
    lg.globalCompositeOperation = 'source-over'; lg.clearRect(0, 0, S, S); for (const [a, b] of this.around) lg.drawImage(hc, m, m, n, n, m + a, m + b, n, n);
    lg.globalCompositeOperation = 'source-in'; lg.fillStyle = this.colors[h.n]; lg.fillRect(0, 0, S, S); lg.globalCompositeOperation = 'destination-out'; lg.drawImage(hc, m, m, n, n, m, m, n, n);
    h.line = { x: x0, y: y0 }; return hc;
  },
  around: [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, -1], [-1, 1], [1, 1]],
  over(h) { if (h.line) ctx.drawImage(this.pics[h.n][1][0], h.line.x, h.line.y); },
  // is it hard to see him now?
  update(h, dt) {
    if (h.findT > 0) h.findT -= dt; if (LV('arrow') || G.time < 3 || h.hurtT > 0) { h.findT = .5; return; } let n = 0;
    for (const e of G.slop) if (!e.dead && Math.abs(e.x - h.x) < 58 && Math.abs(e.y - h.y) < 44) n += e.strong ? 3 : 1; if (n >= 5) h.findT = .9;
  },
  // the hero goes in front of small slop and bangs that are only a little in front of him. Things in the yard stay where they are
  lift(L, h) {
    const i = L.findIndex(o => o.d === h); if (i < 0) return; const me = L[i], before = [], after = []; let k = i + 1;
    for (; k < L.length && L[k].y < me.y + 64; k++) {
      const o = L[k], d = o.d, bang = o.f === FX.drawAnim || o.f === FX.drawBit, slop = o.f === drawSlop, near = Math.abs(d.x - h.x) < 70; if (near && (o.f === World.drawProp || d === G.boss)) break;
      (bang || slop && !d.strong && o.y < me.y + 26 ? before : after).push(o);
    }
    L.splice(i, k - i, ...before, me, ...after);
  },
  SHAPE: ['....#######....', '....#######....', '....#######....', '....#######....', '###############', '.#############.', '..###########..', '...#########...', '....#######....', '.....#####.....', '......###......', '.......#.......'],
  arrow(h, cx, cy) {
    if (!(h.findT > 0) || h.tip || !h.canPlay()) return; let c = this.arrows[h.n];
    if (!c) { const [a, g] = mkCanvas(19, 18), [col, hi, lo] = this.tips[h.n]; const put = (dx, dy, col) => { g.fillStyle = col; this.SHAPE.forEach((r, y) => [...r].forEach((q, x) => { if (q === '#') g.fillRect(x + 2 + dx, y + 2 + dy, 1, 1); })); }; for (const [x, y] of [...this.around, [-1, 0], [1, 0], [0, -1], [0, 1]]) put(x, y, INK); put(0, 1, INK); put(0, 0, lo); g.fillStyle = col; this.SHAPE.forEach((r, y) => { const n = r.replaceAll('.', '').length, x = 2 + r.indexOf('#'); if (n > 2) g.fillRect(x + 1, y + 2, n - 2, 1); }); g.fillStyle = hi; g.fillRect(6, 2, 7, 1); g.fillRect(6, 2, 1, 5); g.fillRect(3, 6, 4, 1); c = this.arrows[h.n] = a; }
    const up = 58 + h.lift + Math.min(20, h.count('sign') * 14), y = Math.max(46, Math.round(h.y - h.z - cy - up - Math.abs(Math.sin(World.t * 5)) * 4)); ctx.drawImage(c, clamp(Math.round(h.x - cx - 9), 4, W - 23), y - 10);
  }
};
