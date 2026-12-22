'use strict';
// Runs the game without a browser: node run.js   (RetroPie, Linux handhelds). It gives the game a page, a canvas, keys and controllers.
const fs = require('fs'), path = require('path'), vm = require('vm'), D = __dirname, args = process.argv.slice(2), opt = k => { const a = args.find(x => x.startsWith('--' + k)); return a ? a.split('=')[1] || '1' : null; };
const E = require('./engine.node'), { createCanvas, Image: SkImage } = require('./canvas'); const log = (...a) => console.log(...a);
const SAVE = opt('save') || path.join(process.env.HOME || D, '.slop-smashers.json'); let store = {}; try { store = JSON.parse(fs.readFileSync(SAVE, 'utf8')); } catch (e) {}
const keep = () => { try { fs.writeFileSync(SAVE, JSON.stringify(store)); } catch (e) {} };
// ---- the page
const show = createCanvas(320, 240); show.style = {}; let raf = null; const on = {}; const W = globalThis; const def = (k, v) => Object.defineProperty(W, k, { value: v, writable: true, configurable: true });
def('window', W); def('location', { search: '' }); def('addEventListener', (t, f) => { (on[t] = on[t] || []).push(f); }); def('innerWidth', 480); def('innerHeight', 360); def('devicePixelRatio', 1);
def('document', { getElementById: () => show, createElement: () => createCanvas(8, 8), hidden: false, title: '', addEventListener() {} }); def('requestAnimationFrame', f => { raf = f; return 1; });
def('localStorage', { getItem: k => k in store ? store[k] : null, setItem: (k, v) => { store[k] = String(v); keep(); }, removeItem: k => { delete store[k]; keep(); } });
def('Image', function () { const c = createCanvas(1, 1); Object.defineProperty(c, 'src', { set(s) { const i = new SkImage(); i.onload = () => { c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); setTimeout(() => c.onload && c.onload(), 0); }; i.onerror = e => { log('no picture', String(s).slice(0, 60), e); c.onerror && c.onerror(e); }; i.src = String(s).startsWith('data:') ? s : fs.readFileSync(D + '/game/' + s); } }); return c; });
// ---- controllers. The names of the buttons come from the menu system of the device (es_input.cfg), if it knows the controller
const raw = new Float32Array(512); let info = [], maps = {}, list = [];
const NAMES = { a: 0, b: 1, x: 2, y: 3, pageup: 4, pagedown: 5, leftshoulder: 4, rightshoulder: 5, lefttrigger: 6, righttrigger: 7, l2: 6, r2: 7, select: 8, start: 9, menu: 16, up: 12, down: 13, left: 14, right: 15 }, STICK = { leftanalogleft: [0, -1], leftanalogright: [0, 1], leftanalogup: [1, -1], leftanalogdown: [1, 1], joystick1left: [0, -1], joystick1up: [1, -1] };
for (const f of [process.env.HOME + '/.emulationstation/es_input.cfg', '/opt/retropie/configs/all/emulationstation/es_input.cfg', '/userdata/system/configs/emulationstation/es_input.cfg', '/storage/.config/emulationstation/es_input.cfg']) try { const t = fs.readFileSync(f, 'utf8'); for (const m of t.matchAll(/<inputConfig type="joystick"([^>]*)>([\s\S]*?)<\/inputConfig>/g)) { const g = /deviceGUID="([^"]+)"/.exec(m[1]); if (g && !maps[g[1]]) maps[g[1]] = [...m[2].matchAll(/<input\s+([^>]*)\/>/g)].map(i => { const q = k => (new RegExp(k + '="([^"]*)"').exec(i[1]) || [])[1]; return { n: q('name'), type: q('type'), id: +q('id'), v: +q('value') }; }); } } catch (e) {}
const PLAIN = [['b', 'button', 0], ['a', 'button', 1], ['y', 'button', 2], ['x', 'button', 3], ['pageup', 'button', 4], ['pagedown', 'button', 5], ['select', 'button', 8], ['start', 'button', 9], ['up', 'hat', 0, 1], ['right', 'hat', 0, 2], ['down', 'hat', 0, 4], ['left', 'hat', 0, 8]].map(([n, type, id, v]) => ({ n, type, id, v: v === undefined ? 1 : v }));
// the built-in buttons of the Anbernic handhelds (numbers from the lists on the device). Menu + Start quits, like RetroArch there
const ANBERNIC = [['a', 0], ['b', 1], ['y', 2], ['x', 3], ['pageup', 4], ['pagedown', 5], ['select', 6], ['start', 7], ['menu', 8], ['l2', 9], ['r2', 10]].map(([n, id]) => ({ n, type: 'button', id, v: 1 })).concat(PLAIN.filter(m => m.type === 'hat'));
const newPads = () => { info = E.pads(); list = info.map((p, i) => p && { id: p.name, index: i, connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: [...Array(17)].map(() => ({ pressed: false, value: 0 })), map: maps[p.guid] || (/^ANBERNIC-keys/.test(p.name) ? ANBERNIC : p.known ? null : PLAIN), how: maps[p.guid] ? 'menu system' : p.known ? 'SDL' : 'plain' }); for (const p of list) if (p) log('controller', p.index, p.id, info[p.index].guid, 'by', p.how); };
function readPads() {
  E.read(raw); for (const p of list) { if (!p) continue; const o = p.index * 64, B = p.buttons; let x = 0, y = 0;
    if (p.map) { for (const b of B) b.pressed = false; for (const m of p.map) { const v = m.type === 'button' ? raw[o + m.id] : m.type === 'hat' ? (raw[o + 40 + m.id] & m.v ? 1 : 0) : m.type === 'axis' ? Math.max(0, raw[o + 32 + m.id] * m.v) : 0; if (m.n in NAMES) { if (v > .5) B[NAMES[m.n]].pressed = true; } } x = raw[o + 32]; y = raw[o + 33]; }
    else { for (let i = 0; i < 17; i++) B[i].pressed = raw[o + 44 + i] > 0; x = raw[o + 61]; y = raw[o + 62]; }
    p.axes[0] = x; p.axes[1] = y; if ((B[8].pressed || B[16].pressed) && B[9].pressed) quit(); }      // Select + Start: back to the menu, like the emulators
}
Object.defineProperty(W, 'navigator', { value: { getGamepads: () => list }, configurable: true });
const CODE = { 40: 'Enter', 41: 'Escape', 44: 'Space', 43: 'Tab', 54: 'Comma', 55: 'Period', 56: 'Slash', 79: 'ArrowRight', 80: 'ArrowLeft', 81: 'ArrowDown', 82: 'ArrowUp', 98: 'Numpad0', 99: 'NumpadDecimal', 88: 'Enter', 225: 'ShiftLeft', 229: 'ShiftRight' }; for (let i = 0; i < 26; i++) CODE[4 + i] = 'Key' + String.fromCharCode(65 + i);
// ---- sound
const S = JSON.parse(fs.readFileSync(D + '/game/sound.json')), bank = fs.readFileSync(D + '/game/sounds.pcm'), songs = {}; for (const k in S.songs) songs[k] = fs.readFileSync(D + '/game/' + k + '.pcm');
let done = false; const quit = () => { if (done) return; done = true; }; def('QUIT', quit);
def('NATIVE', { sound(name, arg) { const L = S.sounds[name]; if (!L) return; let v = L[arg] || L.any; if (!v) { const k = Object.keys(L).filter(q => q !== 'any').map(Number).filter(q => q <= arg); v = L[k.length ? Math.max(...k) : Object.keys(L)[0]]; } const q = v[Math.floor(Math.random() * v.length)]; E.play(bank, q[0], q[1], 1); }, song(k, wait) { const l = S.songs[k] || [0, 0]; E.playSong(songs[k], l[0], l[1], wait); }, stop: t => E.stopSong(t), volume: (m, s) => E.volume(m, s) });
// ---- start
const tv = !!opt('tv'), edge = opt('edge') !== null ? +opt('edge') : -1, test = +(opt('test') || 0); let screen = 'no screen (test)'; if (!opt('dark')) { const c = createCanvas(1, 1), x = c.getContext('2d'); x.fillStyle = '#f00'; x.fillRect(0, 0, 1, 1); screen = E.open(0, +(opt('window') || 0), c.data()[0] ? 0 : 1, tv ? 1 : 0); }; if (!opt('dark')) E.setEdge(edge >= 0 ? edge / 100 : tv ? .04 : 0); log(screen); log('sound', opt('dark') ? 'off' : E.sound());
vm.runInThisContext(fs.readFileSync(D + '/game/main.js', 'utf8'), { filename: 'main.js' }); if (test) vm.runInThisContext(fs.readFileSync(opt('robot') || D + '/robot.js', 'utf8'), { filename: 'robot.js' });
let n = 0, tCalc = 0, tCopy = 0, tShow = 0, worst = 0, slow = 0, t0 = performance.now(), last = t0;
function frame() {
  const a = performance.now(); if (!opt('dark')) { for (const e of E.poll()) { if (e[0] === 'quit') quit(); else if (e[0] === 'pads') newPads(); else { const code = CODE[e[0]]; if (code) for (const f of on[e[1] ? 'keydown' : 'keyup'] || []) f({ code, key: code, repeat: false, altKey: false, preventDefault() {} }); } } readPads(); }
  const f = raf; raf = null; try { if (f) f(a); } catch (e) { log(e.stack); done = true; } const b = performance.now(), px = show.data(), c = performance.now(); if (!opt('dark')) E.present(px, show.width, show.height); const d = performance.now();
  n++; tCalc += b - a; tCopy += c - b; tShow += d - c; worst = Math.max(worst, c - a); if (d - last > 20) slow++; last = d;
  if (test && n % 300 === 0) { log(`${n}: game ${(tCalc / 300).toFixed(1)} ms, copy ${(tCopy / 300).toFixed(1)}, show ${(tShow / 300).toFixed(1)}, worst ${worst.toFixed(0)} ms, slow frames ${slow}, ${(300000 / (d - t0)).toFixed(1)} per second` + (opt('dark') ? '' : `, loudest ${E.peak().toFixed(2)}`)); tCalc = tCopy = tShow = worst = slow = 0; t0 = d; if (opt('shot')) fs.writeFileSync(opt('shot').replace('#', n), show.toBuffer('image/png')); }
  if (test && n >= test) done = true; if (done) { if (!opt('dark')) E.close(); keep(); process.exit(0); } setImmediate(frame);
}
for (const s of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(s, quit); setImmediate(frame);
