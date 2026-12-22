// Runs the real game in a hidden browser, one exact frame at a time.
// node tools/play.mjs <scenario.js> [outdir]     The scenario runs in the page. It can call snap(name) and log(text).
import { createRequire } from 'module'; import fs from 'fs'; import http from 'http'; import path from 'path';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
let pw; for (const d of [root]) { try { pw = createRequire(d + '/x.js')('playwright'); break; } catch (e) {} }
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0] === '/' ? '/index.html' : q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'text/plain' }); r.end(d); } }); }).listen(0);
await new Promise(r => srv.on('listening', r));
const out = process.argv[3] || root + '/shots'; fs.mkdirSync(out, { recursive: true });
const cache = process.env.HOME + '/.cache/ms-playwright/'; const exe = (fs.existsSync(cache) ? fs.readdirSync(cache) : []).filter(d => d.startsWith('chromium_headless_shell')).flatMap(d => ['chrome-headless-shell-linux64/chrome-headless-shell', 'chrome-linux/headless_shell'].map(f => cache + d + '/' + f)).find(f => fs.existsSync(f)) || '/usr/bin/chromium';
const b = await pw.chromium.launch({ executablePath: exe, args: ['--mute-audio', '--disable-gpu'] }); const p = await b.newPage({ viewport: { width: 640, height: 480 } });
let bad = 0; p.on('pageerror', e => { bad++; console.log('PAGE ERROR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')); }); p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
await p.goto(`http://127.0.0.1:${srv.address().port}/?test`); await p.waitForFunction('window.READY', null, { timeout: 5000 }).catch(() => { console.log('THE GAME DID NOT START'); process.exit(1); });
const lib = `const ARG=${JSON.stringify(process.argv[4] || '')};const shots=[],logs=[];const snap=(n)=>{T.render();shots.push([n,T.canvas.toDataURL()]);};const log=(...a)=>logs.push(a.join(' '));const K=(c,on=true)=>{T.keys[c]=on;};const tap=(c)=>{T.keys[c]=true;T.go(2);T.keys[c]=false;T.go(1);};`;
const code = fs.readFileSync(root + '/tools/bot.js', 'utf8') + '\n' + fs.readFileSync(process.argv[2], 'utf8');
try { const r = await p.evaluate(`(async()=>{${lib}\n${code}\n;return {shots,logs};})()`); for (const l of r.logs) console.log(l); for (const [n, d] of r.shots) fs.writeFileSync(`${out}/${n}.png`, Buffer.from(d.split(',')[1], 'base64')); console.log(r.shots.length, 'pictures in', out); } catch (e) { console.log('SCENARIO ERROR', e.message.slice(0, 600)); bad++; }
await b.close(); srv.close(); process.exit(bad ? 1 : 0);
