// the text box of every monster, and each strong one next to the hero
const G = T.G; startRun(); const h = G.heroes[0]; h.x = 512; h.y = 520; h.inv = 1e9; h.hcd = 1e9; Director.met = { hand: 1, banana: 1, steve: 1, palm: 1, sign: 1, bomb: 1, chief: 1, board: 1 }; Director.cd = Director.wave = Director.strongIn = 1e9; G.seen = { story: true };
for (const k in CFG.run.meet) { G.slop.length = 0; UI.reset(); G.slop.push(makeSlop(k, h.x + 90, h.y + 10, { st: 'walk', cd: 99, speed: .01 })); G.meet(k); T.go(110); T.render(); const c = document.createElement('canvas'); c.width = 330; c.height = 170; c.getContext('2d').drawImage(T.canvas, 75, 190, 330, 170, 0, 0, 330, 170); shots.push(['meet_' + k, c.toDataURL()]); }
log('meet ok');
