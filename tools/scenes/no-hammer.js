// the hero before he has the hammer: standing, walking, both sides, both players
T.G.level = 'medium'; skipStory(); T.G.start(true, [['k1'], ['k2']]); const G = T.G; G.story = null; UI.ban = null; G.heroes.forEach((h, i) => { h.x = 480 + i * 60; h.y = 470; });
const go = (x, y, n) => { setKeys('k1', x, y); setKeys('k2', x, y); T.go(n); }; go(0, 0, 40); G.tools.forEach(o => { o.x = 300; o.y = 640; }); const snap2 = (n, w) => { G.heroes.forEach(h => { h.weapon = w; h.guide = { move: 9, hop: 9, slam: 9 }; }); snap(n); };
for (const w of [-1, 0, 2]) { go(0, 0, 25); snap2('w' + (w + 1) + 'a', w); go(1, 0, 13); snap2('w' + (w + 1) + 'b', w); go(1, 0, 9); snap2('w' + (w + 1) + 'c', w); go(-1, 0, 22); snap2('w' + (w + 1) + 'd', w); }
