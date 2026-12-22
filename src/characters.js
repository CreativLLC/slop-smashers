'use strict';
// One entry per hero. To add a hero later: draw the same layers in art/hero.py with a new prefix,
// add an entry here, and give it another starting ability ('weapon') in hero.js.
const CHARACTERS = {
  andrew: {
    name: 'ANDREW',
    skins: ['p1', 'p2'],                // player one, player two
    weapon: 'hammer',                   // the ability he starts with
    startParts: [['hand', false]],      // one ugly part, so the first hit is not the end
    speed: 1
  }
};
