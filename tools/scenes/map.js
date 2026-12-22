// the whole yard in one picture, without heroes
startRun(1); G.slop.length = 0; const W0 = 1024, H0 = 768; setRes(W0, H0); World.cam.x = World.cam.y = 0; ctx.drawImage(World.ground, 0, 0); const L = []; World.collect(L); L.sort((a, b) => a.y - b.y); const hs = G.heroes; G.heroes = []; for (const o of L) o.f(o.d, 0, 0); shots.push(['map', T.canvas.toDataURL()]); G.heroes = hs;
