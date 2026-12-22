'use strict';
// Canvas, sprites, text and small helpers.
const show = document.getElementById('c');                 // what you see
const CORE = !!window.SONG_FILES;                          // true in the RetroArch core (tools/bundle.py): it scales the picture itself
const canvas = CORE ? show : document.createElement('canvas');      // the small game picture
let ctx = canvas.getContext('2d', { alpha: false });       // let: src/find.js draws the hero into a small picture first
let W = 0, H = 0;
function setRes(w, h) { if (w === W && h === H) return; W = canvas.width = w; H = canvas.height = h; ctx.imageSmoothingEnabled = false; if (typeof View !== 'undefined') View.fit(); }
const TAU = Math.PI * 2, INK = '#140c1e';
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const irnd = n => Math.floor(Math.random() * n);
const pick = a => a[irnd(a.length)];
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const dist = (x0, y0, x1, y1) => Math.hypot(x1 - x0, y1 - y0);
const ease = { out: t => 1 - (1 - t) * (1 - t), in: t => t * t, io: t => t < .5 ? 2 * t * t : 1 - (2 - 2 * t) * (2 - 2 * t) / 2, back: t => 1 + 2.7 * Math.pow(t - 1, 3) + 1.7 * Math.pow(t - 1, 2) };
const wrapA = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };

const IMG = {};
function mkCanvas(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, w); c.height = Math.max(1, h); const g = c.getContext('2d'); g.imageSmoothingEnabled = false; return [c, g]; }

function loadAll(done) {
  const list = ['atlas', 'ground', 'title']; let n = list.length;
  for (const k of list) {
    const im = new Image(); IMG[k] = im;
    im.onload = () => { if (--n === 0) { makeFlash(); done(); } };
    im.onerror = () => { document.title = 'Missing picture: ' + k; };
    im.src = 'assets/' + k + '.png';
  }
}
// An all-white copy of the art, for hit flashes.
function makeFlash() {
  const a = IMG.atlas, [c, g] = mkCanvas(a.width, a.height);
  g.drawImage(a, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#ffffff'; g.fillRect(0, 0, a.width, a.height); IMG.flash = c;
}

// HALO is a colour while a hero draws the line round him (src/find.js): then each picture is its own shape in this colour, 2 pixels bigger. Each shape is made once and kept.
let HALO = ''; const halos = {}, AROUND = [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, -1], [-1, 1], [1, 1]];
function halo(name) {
  const k = name + HALO; if (halos[k]) return halos[k]; const s = ATLAS[name], [c, g] = mkCanvas(s[2] + 4, s[3] + 4); for (const [a, b] of AROUND) g.drawImage(IMG.atlas, s[0], s[1], s[2], s[3], 2 + a, 2 + b, s[2], s[3]);
  g.globalCompositeOperation = 'source-in'; g.fillStyle = HALO; g.fillRect(0, 0, s[2] + 4, s[3] + 4); return halos[k] = c;
}
// Draw sprite `name` with its full-canvas anchor (ax, ay in sprite pixels) at x, y.
function spr(name, x, y, ax, ay, flip, img) {
  const s = ATLAS[name]; if (!s) return;
  if (ax === undefined) { ax = s[6] / 2; ay = s[7] / 2; }
  x = Math.round(x); y = Math.round(y); if (HALO) { ctx.drawImage(halo(name), Math.round(x + s[4] - ax) - 2, Math.round(y + s[5] - ay) - 2); return; }
  if (flip) {
    ctx.save(); ctx.translate(x, y); ctx.scale(-1, 1);
    ctx.drawImage(img || IMG.atlas, s[0], s[1], s[2], s[3], Math.round(s[4] - ax), Math.round(s[5] - ay), s[2], s[3]); ctx.restore();
  } else ctx.drawImage(img || IMG.atlas, s[0], s[1], s[2], s[3], Math.round(x + s[4] - ax), Math.round(y + s[5] - ay), s[2], s[3]);
}
// The same, with squash, stretch and spin.
function sprX(name, x, y, ax, ay, sx, sy, rot, img) {
  const s = ATLAS[name]; if (!s) return;
  if (ax === undefined || ax === null) { ax = s[6] / 2; ay = s[7] / 2; }
  ctx.save(); ctx.translate(Math.round(x), Math.round(y)); if (rot) ctx.rotate(rot); ctx.scale(sx, sy); if (HALO) { ctx.drawImage(halo(name), Math.round(s[4] - ax) - 2, Math.round(s[5] - ay) - 2); ctx.restore(); return; }
  ctx.drawImage(img || IMG.atlas, s[0], s[1], s[2], s[3], Math.round(s[4] - ax), Math.round(s[5] - ay), s[2], s[3]); ctx.restore();
}

// ---- text. Each string is drawn once to its own small canvas and kept.
const textCache = new Map();
function textW(font, str, sp = 0) { let w = 0; const f = FONTS[font].adv; for (const c of str) w += (f[c] === undefined ? 8 : f[c]) + sp; return w - sp; }
function textCanvas(font, str, color = '#f4f8ff', line = null, sp = 0) {
  const key = font + '|' + color + '|' + line + '|' + sp + '|' + str; let c = textCache.get(key);
  if (c) return c;
  if (textCache.size > 500) textCache.clear();
  const F = FONTS[font], w = textW(font, str, sp) + 6, h = F.h + 8, [a, g] = mkCanvas(w, h);
  let x = 3;
  for (const ch of str) {
    const s = ATLAS['f_' + font + '_' + ch.charCodeAt(0)];
    if (s) g.drawImage(IMG.atlas, s[0], s[1], s[2], s[3], x + s[4] - 4, s[5], s[2], s[3]);
    x += (F.adv[ch] === undefined ? 8 : F.adv[ch]) + sp;
  }
  const paint = col => { const [b, q] = mkCanvas(w, h); q.drawImage(a, 0, 0); q.globalCompositeOperation = 'source-in';
    if (Array.isArray(col)) { const gr = q.createLinearGradient(0, F.asc - F.asc * .62, 0, F.asc + 4); const n = col.length; col.forEach((k, i) => { gr.addColorStop(i / n, k); gr.addColorStop((i + 1) / n - .001, k); }); q.fillStyle = gr; } else q.fillStyle = col;
    q.fillRect(0, 0, w, h); return b; };
  const [o, p] = mkCanvas(w, h); const top = paint(color);
  if (line === 'drop') { const d = paint('#05070d'); p.drawImage(d, 1, 1); p.drawImage(d, 0, 1); }
  else if (line) { const d = paint(line); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (i || j) p.drawImage(d, i, j); p.drawImage(d, 0, 2); p.drawImage(d, 1, 2); p.drawImage(d, -1, 2); }
  p.drawImage(top, 0, 0); o.tw = w - 6; textCache.set(key, o); return o;
}
// align: 0 left, .5 middle, 1 right. y is the top of the capital letters.
const CAP = { body: 10, label: 10, big: 16, title: 8 };
function text(font, str, x, y, color, align = 0, line = null, sp = 0) {
  const c = textCanvas(font, str, color, line, sp);
  ctx.drawImage(c, Math.round(x - 3 - c.tw * align), Math.round(y - CAP[font]));
}

// ---- windows, same frame as the channel overlays
const K = { abyss: '#05070d', night: '#0c1224', nightHi: '#16203c', stone: '#1b2440', steelShade: '#4f5d86', steel: '#8d9bc0', steelLight: '#c9d6ee', mist: '#7d8fbf', white: '#f4f8ff', teal: '#4fe6d4', tealLight: '#b8fff4', tealShade: '#1f8a86', tealDeep: '#0d3a40', ember: '#ff7a4a', emberLight: '#ffd6a8', gold: '#ffd742', slop: '#ff74d2' };
const box = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };
function frame(x, y, w, h, kind) {
  x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
  const hi = kind === 'teal' ? K.tealLight : kind === 'gold' ? '#ffe9a0' : kind === 'slop' ? '#ffb8f0' : K.steelLight, lo = kind === 'teal' ? K.tealShade : kind === 'gold' ? '#c07a1c' : kind === 'slop' ? '#7a2bb0' : K.steelShade;
  const fill = kind === 'teal' ? '#0c1f2a' : kind === 'slop' ? '#1c0c30' : K.night, fillHi = kind === 'teal' ? '#123040' : kind === 'slop' ? '#34165a' : K.nightHi;
  box(x, y + 1, w, h - 2, K.abyss); box(x + 1, y, w - 2, h, K.abyss);
  box(x + 1, y + 1, w - 2, h - 2, lo); box(x + 1, y + 1, w - 2, 1, hi); box(x + 1, y + 1, 1, h - 2, hi);
  box(x + 2, y + 2, w - 4, h - 4, K.abyss); box(x + 3, y + 3, w - 6, h - 6, fill); box(x + 3, y + 3, w - 6, 1, fillHi); box(x + 3, y + 3, w - 6, Math.min(5, h - 6), fillHi);
  for (const [cx, cy] of [[x + 1, y + 1], [x + w - 2, y + 1], [x + 1, y + h - 2], [x + w - 2, y + h - 2]]) {      // rivets
    box(cx - 1, cy - 2, 3, 5, K.abyss); box(cx - 2, cy - 1, 5, 3, K.abyss); box(cx - 1, cy, 3, 1, hi); box(cx, cy - 1, 1, 3, hi);
  }
}
function tab(x, y, str, kind = 'teal', align = 0) {
  const w = textW('label', str, 1) + 14; x = Math.round(x - w * align); frame(x, y, w, 19, kind);
  text('label', str, x + 7, y + 4, kind === 'teal' ? K.tealLight : kind === 'gold' ? '#ffe9a0' : kind === 'slop' ? '#ffcaf2' : K.white, 0, null, 1); return w;
}
function wrap(font, str, w) {
  const out = []; let cur = '';
  for (const word of str.split(' ')) { const t = cur ? cur + ' ' + word : word; if (textW(font, t) > w && cur) { out.push(cur); cur = word; } else cur = t; }
  if (cur) out.push(cur); return out;
}
// A ring of dots. It closes when it is time to press: on the ground when you bounce, and at the anvil.
function dotRing(x, y, rx, ry, n, c, s = 2, part = 1) { const m = Math.ceil(n * part); for (let i = 0; i < m; i++) { const a = -Math.PI / 2 + i / n * TAU, px = Math.round(x + Math.cos(a) * rx), py = Math.round(y + Math.sin(a) * ry); box(px - (s >> 1) - 1, py - (s >> 1) - 1, s + 2, s + 2, INK); } for (let i = 0; i < m; i++) { const a = -Math.PI / 2 + i / n * TAU; box(Math.round(x + Math.cos(a) * rx) - (s >> 1), Math.round(y + Math.sin(a) * ry) - (s >> 1), s, s, c); } }
