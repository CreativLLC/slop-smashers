// Added after the game code in the small-engine version: sounds and songs go to the engine
wakeAudio = () => {};
setSound = on => { sndOn = on; try { localStorage.setItem('ss_sound', on ? 'on' : 'off'); } catch (e) {} };
snd = (name, arg) => { if (!sndOn) return; const n = performance.now() / 1000; if (n - (sndLast[name] || -9) < (GAP[name] || .02)) return; sndLast[name] = n; NATIVE.sound(name, arg); };
Object.assign(Music, { init() {}, last: .2,
  play(name, delay = 0) { if (!this.ok[name]) return false; this.want = name; this.now = { name }; this.last = this.vol[name]; NATIVE.song(name, delay); return true; },
  stop(t = .6) { this.want = this.now = null; NATIVE.stop(t); },
  tick(low) { NATIVE.volume(sndOn ? this.last * (low ? .35 : 1) : 0, sndOn ? 1 : 0); } });
