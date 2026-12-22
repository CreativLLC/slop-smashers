'use strict';
// Sources: keyboard left side, keyboard right side, and any number of controllers.
// A player gets one or more sources. Stick or d-pad moves, two buttons do the rest.
const keys = {}, keyHit = {};
const KB = {
  k1: { l: ['KeyA'], r: ['KeyD'], u: ['KeyW'], d: ['KeyS'], a: ['Space', 'KeyF'], b: ['KeyE', 'KeyG', 'ShiftLeft'] },
  k2: { l: ['ArrowLeft'], r: ['ArrowRight'], u: ['ArrowUp'], d: ['ArrowDown'], a: ['Slash', 'KeyK', 'Numpad0', 'KeyZ'], b: ['Period', 'KeyL', 'ShiftRight', 'NumpadDecimal', 'KeyX'] }
};
addEventListener('keydown', e => {
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Slash', 'Tab'].includes(e.code)) e.preventDefault();
  if (!e.repeat) { keys[e.code] = true; keyHit[e.code] = true; } wakeAudio();
});
addEventListener('keyup', e => { keys[e.code] = false; });
addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
addEventListener('pointerdown', () => { wakeAudio(); if (show.focus) show.focus(); });

// the names on the buttons: a controller has A and B, a keyboard has keys
const KEYNAME = { k1: { a: 'SPACE', b: 'E' }, k2: { a: 'K', b: 'L' } }; let lastSrc = 'k1';
const btnName = (h, k) => { const id = h && G.two && h.srcs ? h.srcs[0] : lastSrc; return KEYNAME[id] ? KEYNAME[id][k] : k.toUpperCase(); };
const srcState = {};
const blankSrc = () => ({ x: 0, y: 0, a: false, b: false, start: false, aHit: false, bHit: false, startHit: false, up: false, down: false, left: false, right: false, any: false });
function readSrc(id, raw) {
  const p = srcState[id] || (srcState[id] = blankSrc()), was = { a: p.a, b: p.b, s: p.start, x: p.x, y: p.y };
  p.x = raw.x; p.y = raw.y; p.a = raw.a; p.b = raw.b; p.start = raw.start;
  p.aHit = raw.a && !was.a || !!raw.aTap; p.bHit = raw.b && !was.b || !!raw.bTap; p.startHit = raw.start && !was.s;
  p.up = raw.y < -.5 && was.y >= -.5; p.down = raw.y > .5 && was.y <= .5; p.left = raw.x < -.5 && was.x >= -.5; p.right = raw.x > .5 && was.x <= .5;
  p.any = p.aHit || p.bHit || p.startHit; if (p.any || Math.abs(p.x) + Math.abs(p.y) > .5) lastSrc = id;
}
function pollInput() {
  for (const id in KB) {
    const m = KB[id], on = l => l.some(k => keys[k]), hit = l => l.some(k => keyHit[k]);
    let x = (on(m.r) ? 1 : 0) - (on(m.l) ? 1 : 0), y = (on(m.d) ? 1 : 0) - (on(m.u) ? 1 : 0); if (x && y) { x *= .7071; y *= .7071; }
    readSrc(id, { x, y, a: on(m.a), b: on(m.b), start: id === 'k1' && (keys.Enter || keys.Escape || keys.KeyP), aTap: hit(m.a), bTap: hit(m.b) });
  }
  const pads = navigator.getGamepads ? navigator.getGamepads() : [];
  for (let i = 0; i < pads.length; i++) {
    const g = pads[i]; if (!g || !g.connected) { if (srcState['p' + i]) readSrc('p' + i, blankSrc()); continue; }
    let x = g.axes[0] || 0, y = g.axes[1] || 0; const b = n => !!(g.buttons[n] && g.buttons[n].pressed);
    if (Math.hypot(x, y) < .28) x = y = 0;
    if (g.mapping === 'standard') { if (b(14)) x = -1; if (b(15)) x = 1; if (b(12)) y = -1; if (b(13)) y = 1; }
    else if (g.axes.length > 9 && g.axes[9] <= 1.01) {        // hat switch on cheap pads
      const h = Math.round((g.axes[9] + 1) * 3.5); const d = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]][h]; if (d) { x = d[0]; y = d[1]; }
    }
    const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; }
    if (g.buttons.some(q => q && q.pressed) && (!AC || AC.state !== 'running')) wakeAudio();
    // even button = bounce, odd button = special, on every pad. Start is button 9.
    readSrc('p' + i, { x, y, a: b(0) || b(2) || b(4) || b(6), b: b(1) || b(3) || b(5) || b(7), start: b(9) || b(8) });
  }
  for (const k in keyHit) keyHit[k] = false;
}
// Join several sources into one set of controls (one player may use all of them).
function pad(ids) {
  const o = blankSrc();
  for (const id of ids === 'all' ? Object.keys(srcState) : ids) {
    const p = srcState[id]; if (!p) continue;
    if (Math.hypot(p.x, p.y) > Math.hypot(o.x, o.y)) { o.x = p.x; o.y = p.y; }
    for (const k of ['a', 'b', 'start', 'aHit', 'bHit', 'startHit', 'up', 'down', 'left', 'right', 'any']) o[k] = o[k] || p[k];
  }
  return o;
}
