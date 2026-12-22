'use strict';
// Fixed 60 steps a second, whole-number scaling, and the test hooks.
const View = {
  tv: null, big: false, k: 1, g: null,
  fit() {
    if (CORE) return;
    const r = window.devicePixelRatio || 1, w = innerWidth * r, h = innerHeight * r; let cw, ch;
    if (this.tv === true || (this.tv === null && h <= 600 && w / h > 1.2 && w / h < 1.6)) { cw = w; ch = h; }      // old TV: fill the whole picture
    else { let s = Math.min(w / CFG.W, h / CFG.H); if (Math.floor(s) / s > .88 && !this.big) s = Math.floor(s); cw = CFG.W * s; ch = CFG.H * s; }
    // whole-number size: hard pixels. Other sizes: first make it bigger with hard pixels, then let the browser shrink it softly
    const q = cw / W, whole = Math.abs(q - Math.round(q)) < .01 && Math.abs(ch / H - q) < .01; this.k = whole ? 1 : clamp(Math.ceil(q), 2, 5);
    show.width = W * this.k; show.height = H * this.k; show.style.width = cw / r + 'px'; show.style.height = ch / r + 'px'; show.style.imageRendering = whole ? 'pixelated' : 'auto'; this.g = show.getContext('2d', { alpha: false }); this.g.imageSmoothingEnabled = false;
  },
  put() { if (!CORE) this.g.drawImage(canvas, 0, 0, W * this.k, H * this.k); }
};
addEventListener('resize', () => View.fit());
addEventListener('keydown', e => {
  if (e.code === 'KeyT' && !e.repeat) { View.tv = View.tv === true ? null : true; View.fit(); }          // T: fill the screen (old TV)
  if (e.code === 'KeyB' && !e.repeat) { View.big = !View.big; View.fit(); }                              // B: as big as possible, 4:3
  if (e.code === 'F11' || (e.code === 'Enter' && e.altKey)) { e.preventDefault(); document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
});
function step(dt) {
  Music.tick(G.paused && G.scene === 'play'); pollInput(); const any = pad('all'); FX.always(dt); Curtain.update(dt); const busy = Curtain.fn && !Curtain.half;
  if (G.scene === 'title') Title.update(dt, busy ? blankSrc() : any);
  else if (G.scene === 'join') Join.update(dt);
  else if (G.scene === 'play') {
    if (G.paused) { Pause.update(any); return; } if (any.startHit && !G.craft && !G.loss && !G.got && !G.over_ && !G.won && !G.story && !busy) { G.paused = true; Pause.sel = 0; snd('ok'); return; }
    if (G.endReady() && !busy) { if (any.aHit || any.startHit) { snd('ok'); const t = G.two, s = G.srcs; Curtain.go(() => G.start(t, s)); } else if (any.bHit) { snd('ok'); Curtain.go(() => Title.enter()); } } G.update(dt, any);
  }
}
function render() { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; if (G.scene === 'title') Title.draw(); else if (G.scene === 'join') Join.draw(); else { G.draw(); if (G.paused) Pause.draw(); } Curtain.draw(); View.put(); }
let acc = 0, last = 0; const DT = 1 / 60; const TEST = /[?&]test/.test(location.search);
function loop(now) { requestAnimationFrame(loop); let d = (now - last) / 1000; last = now; if (d > .1) d = .1; acc += d; if (acc < DT * .98) return; let n = 0; while (acc >= DT * .98 && n++ < 4) { step(DT); acc -= DT; } if (acc < 0 || n >= 4) acc = 0; render(); }
addEventListener('visibilitychange', () => { if (document.hidden && G.scene === 'play' && !G.over_ && !G.won && !TEST) G.paused = true; });
loadAll(() => { setRes(CFG.TITLE_W, CFG.TITLE_H); View.fit(); World.reset(); Title.enter(); if (show.focus) show.focus(); if (!TEST) wakeAudio(); if (!TEST || /songs/.test(location.search)) Music.init(); if (TEST) { window.T = { step, render, G, Title, Join, World, FX, UI, Director, CFG, keys, srcState, makeSlop, makePart, dropPart, Boss, Hero, Curtain, canvas, go(n) { for (let i = 0; i < n; i++) step(DT); render(); } }; render(); window.READY = true; } else requestAnimationFrame(t => { last = t; loop(t); }); });
