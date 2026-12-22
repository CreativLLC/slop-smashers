// two robots together. ARG = "kind kind n"
const [a, b, n] = ARG.split(' '), L = []; let w = 0; for (let i = 0; i < +n; i++) { startRun(true); playRun([a, b], 600); if (T.G.won) w++; else L.push(Math.round(T.G.time)); } log(a, b, w + '/' + n, 'lost at', L.sort((x, y) => x - y).join(' '));
