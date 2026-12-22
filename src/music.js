'use strict';
// The songs. Andrew played the tunes on his piano (music/takes); music/songs.py makes the full songs; music/pack.py puts them in music/game/*.js.
// Each song has an opening and then an exact loop. The browser decodes them while the title shows, so nothing stops during the fight.
const Music = {
  ok: { title: true, play: true, boss: true, win: true, lose: true },      // true = Andrew heard this song and said yes. Try them all: index.html?songs=all
  vol: { title: .26, play: .16, boss: .17, win: .26, lose: .22 }, buf: {}, want: null, delay: 0, now: null, out: null, lev: -1, line: null,
  init() { if (/[?&]songs=all/.test(location.search)) for (const k in this.ok) this.ok[k] = true; this.line = Object.keys(this.ok).filter(k => this.ok[k]); this.next(); },
  next() {
    const k = this.line.shift(); if (!k) return;
    if (CORE) { fetch('music/' + k + '.mp3').then(r => r.arrayBuffer()).then(b => this.decode(k, window.SONG_FILES[k], b)).catch(() => this.next()); return; }      // the RetroArch version has real files
    const s = document.createElement('script'); s.src = 'music/game/' + k + '.js'; s.onerror = () => this.next(); document.head.append(s);
  },
  got(name, loop, data) {
    fetch('data:audio/mpeg;base64,' + data).then(r => r.arrayBuffer()).then(b => this.decode(name, loop, b));
  },
  decode(name, loop, bytes) {
    const C = window.OfflineAudioContext || window.webkitOfflineAudioContext, c = C ? new C(2, 1, 32000) : AC, go = () => this.next(); if (!c) return;
    new Promise((yes, no) => c.decodeAudioData(bytes, yes, no)).then(b => { this.buf[name] = { b, loop }; }).then(go, go);
  },
  play(name, delay = 0) { if (!this.ok[name]) return false; this.fade(.12); this.want = name; this.delay = delay; return true; },
  stop(t = .6) { this.want = null; this.fade(t); },
  fade(t) { const n = this.now; this.now = null; if (!n || !AC) return; const c = AC.currentTime; n.g.gain.setValueAtTime(1, c); n.g.gain.linearRampToValueAtTime(0, c + t); try { n.s.stop(c + t + .05); } catch (e) {} },
  // every step: start the wanted song when the browser lets us, and set how loud it is
  tick(low) {
    if (!AC || AC.state !== 'running') return; const c = AC.currentTime;
    if (!this.out) { this.out = AC.createGain(); this.out.gain.value = 0; this.out.connect(AC.destination); }
    const v = this.vol[this.want] || .2, lev = !sndOn ? 0 : low ? v * .35 : v; if (lev !== this.lev) { this.lev = lev; this.out.gain.setTargetAtTime(lev, c, .06); }
    const q = this.want && this.buf[this.want]; if (!q || this.now) return;
    const s = AC.createBufferSource(), g = AC.createGain(); s.buffer = q.b; if (q.loop) { s.loop = true; s.loopStart = q.loop[0]; s.loopEnd = q.loop[1]; }
    s.connect(g); g.connect(this.out); s.start(c + this.delay); this.now = { s, g, name: this.want, t: c + this.delay };
  }
};
addEventListener('visibilitychange', () => { if (AC) document.hidden ? AC.suspend() : AC.resume(); });
