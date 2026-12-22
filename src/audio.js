'use strict';
// Every sound is made here, live, from simple waves. No sound files. The songs are in music.js.
const SFX_VOL = CORE ? .3 : .6;      // the hits must be louder than the song: see Music.vol
let AC = null, master = null, noiseBuf = null, sndOn = true; const sndLast = {};
try { sndOn = localStorage.getItem('ss_sound') !== 'off'; } catch (e) {}
function wakeAudio() {
  if (AC) { if (AC.state === 'suspended') AC.resume(); return; }
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  AC = new C(); master = AC.createGain(); master.gain.value = sndOn ? SFX_VOL : 0;
  if (CORE) master.connect(AC.destination);      // the RetroArch core has no compressor
  else { const comp = AC.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 6; master.connect(comp); comp.connect(AC.destination); }
  noiseBuf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = noiseBuf.getChannelData(0); let hold = 0;
  for (let i = 0; i < d.length; i++) { if (i % 3 === 0) hold = Math.random() * 2 - 1; d[i] = hold; }     // crunchy, like an old chip
}
function setSound(on) { sndOn = on; if (master) master.gain.value = on ? SFX_VOL : 0; try { localStorage.setItem('ss_sound', on ? 'on' : 'off'); } catch (e) {} }
function tone(f0, f1, t, vol, type = 'square', delay = 0, vib = 0, vibF = 0) {
  const n = AC.currentTime + delay, o = AC.createOscillator(), g = AC.createGain(); o.type = type;
  o.frequency.setValueAtTime(f0, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), n + t);
  if (vib) { const l = AC.createOscillator(), lg = AC.createGain(); l.frequency.value = vibF; lg.gain.value = vib; l.connect(lg); lg.connect(o.frequency); l.start(n); l.stop(n + t); }
  g.gain.setValueAtTime(0.0001, n); g.gain.linearRampToValueAtTime(vol, n + .004); g.gain.exponentialRampToValueAtTime(0.001, n + t);
  o.connect(g); g.connect(master); o.start(n); o.stop(n + t + .02);
}
function hiss(t, vol, f0, f1, type = 'lowpass', delay = 0, q = 1) {
  const n = AC.currentTime + delay, s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = noiseBuf; s.loop = true;
  f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, n); f.frequency.exponentialRampToValueAtTime(Math.max(30, f1), n + t);
  g.gain.setValueAtTime(vol, n); g.gain.exponentialRampToValueAtTime(0.001, n + t); s.connect(f); f.connect(g); g.connect(master); s.start(n, Math.random() * .5); s.stop(n + t + .02);
}
const PENTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24], semi = n => Math.pow(2, n / 12);
const SND = {
  swing: () => hiss(.13, .35, 500, 2600, 'bandpass', 0, 1.4),
  slash: lv => { hiss(.12, .5, 1800, 7000, 'highpass', 0, 1.2); tone(900 - lv * 70, 300, .09, .1, 'sawtooth'); },
  cut: lv => { hiss(.07, .7, 5200, 1200, 'bandpass', 0, 1.5); tone(210 - lv * 14, 60, .12, .6, 'triangle'); },
  perfect: n => { const k = semi(PENTA[Math.min(n, 10)]); tone(1047 * k, 1047 * k, .07, .16); tone(1568 * k, 1568 * k, .16, .16, 'square', .06); },
  miss: () => { tone(220, 120, .12, .3, 'triangle'); },
  bell: () => { for (const d of [0, .42]) [1, 2.4, 3.8].forEach((m, i) => tone(660 * m, 656 * m, .8 - i * .2, .26 / (i + 1), i ? 'sine' : 'triangle', d)); },
  tick: n => tone(500 + n * 120, 500 + n * 120, .04, .14),
  forge: q => { const k = semi([0, 4, 7][q - 1]); [1, 2.76, 4.1].forEach((m, i) => tone(620 * k * m, 612 * k * m, .5 - i * .1, .28 / (i * .6 + 1), i ? 'sine' : 'square')); hiss(.05, .7, 6000, 3000, 'highpass'); tone(150, 55, .12, .8, 'triangle'); },
  bonk: () => { tone(230, 48, .16, .9, 'triangle'); hiss(.07, .8, 3200, 300); tone(620, 180, .05, .22); },
  thud: () => { tone(120, 40, .14, .7, 'triangle'); hiss(.06, .4, 900, 200); },
  slap: () => { hiss(.05, .9, 7000, 1800, 'highpass'); tone(500, 160, .05, .3); },
  bigslap: () => { hiss(.09, 1, 6000, 900, 'highpass'); tone(320, 60, .16, .7, 'triangle'); },
  kick: () => { tone(190, 60, .09, .6, 'triangle'); hiss(.04, .3, 2000, 400); },
  squish: () => { tone(300, 70, .13, .35, 'sawtooth', 0, 60, 34); hiss(.1, .35, 1400, 200); },
  drop: () => { [12, 19, 24].forEach((s, i) => tone(520 * semi(s), 520 * semi(s), i === 2 ? .22 : .07, .32, 'square', i * .07)); },       // a new part lies on the ground
  float: () => { [0, 5, 9, 14].forEach((s, i) => tone(440 * semi(s), 466 * semi(s), .1, .24, 'sine', i * .09)); },       // the bubble that brings player 2 back
  pop: () => { tone(260, 900, .06, .28); hiss(.05, .2, 3000, 900); },
  boing: n => { const k = semi(PENTA[Math.min(n, 10)]); tone(150 * k, 420 * k, .11, .42, 'triangle'); tone(420 * k, 250 * k, .22, .34, 'triangle', .1, 42 * k, 21); tone(300 * k, 840 * k, .07, .12, 'square'); },
  hop: () => tone(240, 560, .1, .22, 'square'),
  land: () => { hiss(.07, .3, 700, 160); },
  word: () => { tone(880, 660, .05, .16); tone(660, 990, .06, .14, 'square', .04); },
  goodword: () => { tone(660, 1320, .07, .18); tone(1320, 1980, .08, .14, 'square', .05); },
  throw: () => { for (let i = 0; i < 3; i++) hiss(.07, .26, 900 + i * 200, 2200, 'bandpass', i * .08, 3); },
  grab: () => { [0, 4, 7, 12].forEach((s, i) => tone(520 * semi(s), 520 * semi(s), .07, .2, 'square', i * .045)); },
  partoff: () => { [12, 7, 3, 0].forEach((s, i) => tone(300 * semi(s), 280 * semi(s), .07, .26, 'square', i * .05)); },
  hurt: () => { tone(420, 110, .22, .5, 'sawtooth', 0, 50, 26); hiss(.1, .5, 2400, 300); },
  partgone: () => tone(300, 120, .25, .16, 'square'),
  die: () => { [0, -2, -4, -7, -12].forEach((s, i) => tone(440 * semi(s), 420 * semi(s), .16, .34, 'square', i * .13, 9, 12)); },
  full: () => { [0, 7, 12, 19].forEach((s, i) => tone(392 * semi(s), 392 * semi(s), .1, .2, 'square', i * .06)); },
  rise: () => { tone(110, 880, .42, .4, 'sawtooth', 0, 14, 30); hiss(.42, .3, 300, 4000, 'bandpass'); },
  slam: () => { tone(160, 28, .6, 1.2, 'triangle'); hiss(.5, 1.1, 2600, 90); tone(90, 30, .5, .6, 'square'); hiss(.9, .4, 500, 60, 'lowpass', .1); },
  clang: n => { const k = semi([0, 2, 5][n % 3]); [1, 2.76, 4.1, 5.4].forEach((m, i) => tone(620 * k * m, 612 * k * m, .5 - i * .09, .26 / (i * .6 + 1), i ? 'sine' : 'square')); hiss(.05, .6, 6000, 3000, 'highpass'); tone(150, 60, .09, .6, 'triangle'); },
  made: () => { [[0, 0], [4, .09], [7, .18], [12, .27], [11, .45], [12, .54], [16, .63]].forEach(([s, d]) => { tone(523 * semi(s), 523 * semi(s), s === 16 ? .6 : .13, .24, 'square', d, s === 16 ? 8 : 0, 6); tone(261 * semi(s), 261 * semi(s), s === 16 ? .6 : .13, .24, 'triangle', d); }); },
  move: () => tone(500, 620, .04, .16), ok: () => { tone(660, 660, .06, .2); tone(990, 990, .1, .2, 'square', .06); },
  no: () => tone(180, 140, .1, .18),
  talk: who => { const f = who === 'boss' ? 300 + irnd(5) * 60 : who === 'p1' || who === 'p2' ? 170 + irnd(4) * 18 : 520 + irnd(6) * 70; tone(f, f * 1.03, .035, .1); },
  spawn: () => tone(140, 320, .1, .1, 'sine', 0, 20, 30),
  warn: () => { tone(880, 880, .07, .15); tone(880, 880, .07, .15, 'square', .12); },
  dive: () => tone(900, 300, .3, .18, 'sawtooth'),
  shoot: () => tone(330, 200, .1, .14, 'square', 0, 30, 40),
  dash: () => { hiss(.2, .3, 1600, 500, 'bandpass', 0, 2); tone(220, 110, .16, .24, 'sawtooth'); },
  boss: () => { tone(70, 50, .7, .5, 'sawtooth', 0, 8, 18); [0, 1, 6].forEach((s, i) => tone(220 * semi(s), 220 * semi(s), .2, .2, 'square', i * .16)); },
  bosshit: () => { tone(260, 90, .1, .4, 'square'); hiss(.06, .4, 4000, 800); },
  boom: () => { tone(200, 30, .35, .8, 'triangle'); hiss(.35, .8, 3000, 120); },
  win: () => { [0, 4, 7, 12, 7, 12, 16, 19, 24].forEach((s, i) => { tone(392 * semi(s), 392 * semi(s), i === 8 ? .9 : .13, .24, 'square', i * .12, i === 8 ? 8 : 0, 6); tone(196 * semi(s), 196 * semi(s), i === 8 ? .9 : .13, .26, 'triangle', i * .12); }); },
  revive: () => { [0, 5, 9, 12, 17].forEach((s, i) => tone(392 * semi(s), 400 * semi(s), .09, .22, 'triangle', i * .06)); hiss(.08, .4, 5000, 2000, 'highpass'); }
};
const GAP = { bonk: .04, squish: .05, pop: .05, slap: .06, kick: .06, talk: .03, spawn: .12, bosshit: .05, shoot: .1, swing: .08 };
function snd(name, arg) {
  if (!AC || !sndOn || AC.state !== 'running') return;
  const n = AC.currentTime; if (n - (sndLast[name] || -9) < (GAP[name] || .02)) return; sndLast[name] = n; SND[name](arg);
}
