// draws every sound as numbers (nothing plays): how loud, how long, any error
const out = []; for (const name of Object.keys(SND)) { const o = new OfflineAudioContext(1, 44100 * 2, 44100); AC = o; master = o.createGain(); master.gain.value = .34; master.connect(o.destination); noiseBuf = o.createBuffer(1, 44100, 44100); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  try { SND[name](1); const b = (await o.startRendering()).getChannelData(0); let pk = 0, end = 0; for (let i = 0; i < b.length; i++) { const v = Math.abs(b[i]); if (v > pk) pk = v; if (v > .01) end = i; } out.push([name, +pk.toFixed(2), +(end / 44100).toFixed(2)]); } catch (e) { out.push([name, 'ERROR ' + e.message, 0]); } }
AC = null; log(out.map(o => o.join(' ')).join(' | '));
const used = new Set(); log('sounds', out.length);
