// one full robot game, a picture every 12 seconds
startRun(0); let i = 0; const s = playRun([ARG || 'human'], 400, n => { if (n % 720 === 300) snap(String(i++).padStart(2, '0')); }); log('seconds', s, 'won', T.G.won, 'hits', T.G.stats.hits, 'smashed', T.G.stats.smashed, 'sword', T.G.heroes[0].weapon);
