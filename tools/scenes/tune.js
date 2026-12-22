// compare settings. ARG = "set kind n level". Prints: won/games, mean time alive when lost, hits, trips to the anvil, sword, seconds of boss fight
const [set, kind, n, level = 'medium'] = ARG.split(' '), R = CFG.run, wp = (...d) => d.forEach((v, i) => { CFG.weapon[i].damage = v; });
const late = (a, b) => { R.waves = [[0, 1, 7], [20, 1.4, 12], [45, 2.1, 19], [90, 3, 29], [140, a, b], [190, a + .6, b + 7], [215, a + .6, b + 7]]; }, H = CFG.hero;
({ X() {},                       // as it is in config.js. Add more letters here to compare
  A() { CFG.knockedLife = [6.5, 2.5]; },
  B() { H.hitSafe = [1.5, .85]; },
  C() { R.strongDrop = 5; R.drop = [14, 8]; }
})[set]();
T.G.level = level; const L = [], tr = []; let w = 0, real = 0, hits = 0, back = 0, made = 0, boss = 0, best = 0, bn = 0; for (let i = 0; i < +n; i++) { startRun(); const G = T.G, q = playRun([kind], 600); if (G.won) { w++; real += q; } else L.push((G.over_ ? '' : 'T') + Math.round(G.time)); if (G.time > R.bossAt) { boss += G.time - R.bossAt; bn++; } hits += G.stats.hits; back += G.stats.back; made += G.heroes[0].weapon; best += G.heroes[0].best; }
log(level.padEnd(6), set, kind.padEnd(11), 'won ' + (w + '/' + n).padEnd(6), 'hits', (hits / n).toFixed(0).padStart(3), ' back', (back / n).toFixed(0).padStart(3), ' sword', (made / n).toFixed(1), ' bounce', (best / n).toFixed(1), ' real s if won', w ? Math.round(real / w) : '-', ' boss s', bn ? (boss / bn).toFixed(0) : '-', ' lost at', L.sort((a, b) => parseInt(a) - parseInt(b)).join(' '));
