// one picture of every screen
const G = T.G; T.go(100); snap('s01title'); tap('ArrowDown'); T.go(6); snap('s02title2'); tap('Space'); T.go(40); snap('s03join'); tap('Space'); T.go(20); tap('KeyK'); T.go(30); snap('s04join2'); T.go(120); snap('s05two');
G.start(false); T.go(40); snap('s06story'); T.go(60); snap('s07story'); tap('Space'); T.go(10); tap('Space'); T.go(70); snap('s08story');
startRun(); T.go(30); snap('s09smash'); T.go(150); snap('s10guide'); T.go(60); snap('s11meet');
T.keys.Escape = true; T.go(2); T.keys.Escape = false; T.go(3); snap('s12pause');
startRun(); const h = G.heroes[0]; h.parts = []; for (const [t, g] of [['hand', 0], ['hand', 0], ['legs', 0], ['sign', 0], ['banana', 0]]) { h.take({ type: t, good: !!g, x: h.x, y: h.y, z: 0 }); } UI.reset(); T.go(50); UI.reset(); T.go(30); snap('s13ugly');
G.over_ = false; h.parts = []; G.time = 60; h.inv = 0; h.hurt(h.x + 10, h.y); T.go(12); snap('s14dead'); T.go(200); snap('s15over');
