// Opens the real page from the file (like a double-click), in real time, at some sizes, with keys and with a fake controller.
// node tools/check.mjs [out dir]
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), out = process.argv[2] || root + '/shots'; fs.mkdirSync(out, { recursive: true });
let pw; for (const d of [root]) { try { pw = createRequire(d + '/x.js')('playwright'); break; } catch (e) {} }
const cache = process.env.HOME + '/.cache/ms-playwright/'; const exe = fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell')).flatMap(d => ['chrome-headless-shell-linux64/chrome-headless-shell', 'chrome-linux/headless_shell'].map(f => cache + d + '/' + f)).find(f => fs.existsSync(f)) || '/usr/bin/chromium';
const b = await pw.chromium.launch({ executablePath: exe, args: ['--mute-audio', '--disable-gpu'] }); let bad = 0;
const run = async (name, w, h, dpr, pad) => {
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr }), p = await c.newPage(); p.on('pageerror', e => { bad++; console.log(name, 'PAGE ERROR', e.message); });
  if (pad) await p.addInitScript(() => { const g = { id: 'fake', connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: [...Array(17)].map(() => ({ pressed: false })) }; window.PAD = g; navigator.getGamepads = () => [g]; });
  const press = async (k, i) => { if (pad) { await p.evaluate(n => { PAD.buttons[n].pressed = true; }, i); await p.waitForTimeout(90); await p.evaluate(n => { PAD.buttons[n].pressed = false; }, i); } else await p.keyboard.press(k, { delay: 90 }); };
  const walk = async (ms) => { if (pad) { await p.evaluate(() => { PAD.axes[0] = 1; PAD.axes[1] = -.35; }); await p.waitForTimeout(ms); await p.evaluate(() => { PAD.axes[0] = PAD.axes[1] = 0; }); } else { await p.keyboard.down('KeyD'); await p.waitForTimeout(ms * .4); await p.keyboard.down('KeyW'); await p.waitForTimeout(ms * .5); await p.keyboard.up('KeyW'); await p.keyboard.up('KeyD'); } };
  await p.goto('file://' + root + '/index.html'); await p.waitForTimeout(1700); await p.screenshot({ path: `${out}/${name}-1title.png` }); await press('Space', 0); await p.waitForTimeout(300); await press('Space', 0); await p.waitForTimeout(1300); for (let i = 0; i < 3; i++) { await press('Space', 0); await p.waitForTimeout(250); await press('Space', 0); await p.waitForTimeout(350); }
  await p.waitForTimeout(500); await p.screenshot({ path: `${out}/${name}-2find.png` }); await walk(1000); await p.waitForTimeout(500); await p.screenshot({ path: `${out}/${name}-3got.png` }); await p.waitForTimeout(3500); await press('Space', 0); await p.waitForTimeout(200); await p.screenshot({ path: `${out}/${name}-4play.png` });
  console.log(name, await p.evaluate(() => JSON.stringify({ scene: G.scene, weapon: G.heroes && G.heroes[0].weapon, time: +G.time.toFixed(1), canvas: show.width + 'x' + show.height }))); await c.close();
};
await Promise.all([run('tv', 640, 480, 1), run('hd', 1920, 1080, 1, true), run('pane', 700, 900, 2), run('small', 800, 600, 1.25)]); await b.close(); process.exit(bad ? 1 : 0);
