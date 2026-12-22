'use strict';
// Every number you may want to change is here. Distances are pixels, times are seconds.
const CFG = {
  W: 480, H: 360,                       // the game picture, old TV shape, 4:3. Bigger numbers = everything looks smaller
  TITLE_W: 320, TITLE_H: 240,           // the title picture
  WORLD_W: 1024, WORLD_H: 768,
  // 2 players: the screen follows player 1. wait = seconds player 2 can push against the edge before the bubble comes. x, y = how close player 1 may get to the edge
  apart: { wait: .9, x: 150, top: 130, bottom: 90 },
  BOUNDS: { x0: 30, y0: 98, x1: 994, y1: 740 },
  ANVIL: { x: 512, y: 400, r: 34 },

  hero: {
    speed: 94, accel: 0.34, radius: 6, radiusPerPart: 0.6,
    maxParts: 8,
    hitSafe: [1.5, 1.0],                // time you cannot be hit after a hit [first minute, end of the run]
    dropFar: [150, 205],                // how far a lost part flies [first minute, end of the run]
    swingSpeed: 1, landSpeed: 1,        // walking speed while he swings, and just after he lands. 1 = no slow-down
    gravity: 620,
    hop: 204, bounce: 212, bounceUp: 13, bounceMax: 9,   // speed up: first hop, then each bounce adds bounceUp
    airSpeed: 1.18, magnet: 24, landRadius: 17,
    landPause: 0.10,                    // after a hop he cannot jump for this time. You can be hit here
    hopWait: 0.9,                      // after a jump without a bounce, wait this long for the next jump
    bounceWait: 0.5,                    // the same after a run of bounces
    slipSafe: 0.25                      // missed the press: time you cannot be hit
  },
  // Bounce: press the button again when you come down on slop.
  timing: {
    early: 0.19,                        // a press this long before you touch still counts
    late: 0.10,                         // a press this long after you touch still counts
    perfect: 0.075,                     // this close = PERFECT: higher, and a bigger ring
    perfectUp: 34,
    strongDamage: 7,                    // a bounce on a strong one: this much, + 1 for each bounce in the row
    ring: [16, 4, 10], ringDamage: 2    // blast ring of a bounce: size + size per bounce, + extra for PERFECT
  },
  // 0 is the hammer from the start. 1 to 5 are the sword: each trip to the anvil makes it one better.
  weapon: [
    { name: 'HAMMER',             every: 0.62, range: 56, reach: 26, radius: 32, damage: 3 },
    { name: 'THE SWORD',          every: 0.50, range: 54, reach: 46, arc: 1.35, damage: 4, slash: 0 },
    { name: 'A BIGGER SWORD',     every: 0.47, range: 60, reach: 53, arc: 1.4, damage: 4, slash: 0 },
    { name: 'A LOT OF SWORD',     every: 0.45, range: 68, reach: 61, arc: 1.45, damage: 5, slash: 1 },
    { name: 'TOO MUCH SWORD',     every: 0.43, range: 78, reach: 71, arc: 1.5, damage: 5, slash: 1 },
    { name: 'KEEP THIS SWORD',    every: 0.40, range: 92, reach: 84, arc: 1.6, damage: 6, slash: 2, wave: 6 }
  ],
  manualEvery: 0.36,
  special: { smashesToFill: 26, moreEachTime: 7, radius: 140, damage: 30 },

  // ugly part, good part
  part: {
    hand:   { every: [1.6, 1.3], range: [54, 70], damage: [2, 5], splash: [0, 16] },
    legs:   { every: [1.3, 1.05], range: [24, 32], damage: [2, 5], speed: [0.06, 0.11], bounce: [8, 16] },
    sign:   { every: [2.0, 1.7], range: [130, 165], damage: [3, 6], pierce: [1, 3], speed: [140, 200] },
    banana: { every: [2.4, 2.1], range: [84, 112], damage: [2, 5], size: [12, 18] }
  },
  pickupLife: 16,                       // seconds a dropped part stays on the ground
  knockedLife: [6.5, 2.5],                  // seconds to grab back a part you lost [first minute, end of the run]
  guard: 120,                           // slop this close to a lost part goes and stands round it
  lossTime: [1.0, 0.75, 0.45],          // how long the game stops when you lose a part [the first two times, later, again within 9 seconds]

  // hp = life. tough = how much of tougherBy (below) it gets later in the run. The hammer takes 3 life, the swords 4 to 6
  slop: {
    // small ones
    hand:   { hp: 2, tough: 0,   speed: 29, r: 11, h: 26 },                                   // the crowd. Always one hit
    banana: { hp: 2, tough: 0.7, speed: 40, r: 9,  h: 26 },
    steve:  { hp: 3, tough: 0.9, speed: 34, r: 11, h: 28, run: 168, runTime: 1.25 },          // run: speed of the charge
    sign:   { hp: 4, tough: 0.8, speed: 24, r: 12, h: 26, bits: 3 },                          // bits: damage of the letters that fall out
    bomb:   { hp: 2, tough: 0,   speed: 45, r: 11, h: 28, fuse: 1.05, mark: [46, 28], blast: 54, damage: 9 },
    // strong ones: few, and they take many hits
    palm:   { strong: true, hp: 32, tough: 6, speed: 21, r: 19, h: 60, mark: [36, 20], chase: 74 },
    chief:  { strong: true, hp: 24, tough: 4, speed: 34, r: 16, h: 60 },
    board:  { strong: true, hp: 36, tough: 7, speed: 19, r: 21, h: 60 }
  },

  run: {
    bossAt: 200,                        // seconds until the boss
    // time: [slop per second, most slop at the same time]
    waves: [[0, 1, 7], [20, 1.4, 12], [45, 2.1, 19], [90, 3, 29], [140, 4.6, 40], [190, 5.2, 48], [215, 5.2, 48]],
    // when each monster starts to show up
    meet: { hand: 0, banana: 16, steve: 34, palm: 54, sign: 74, bomb: 94, chief: 114, board: 136 },
    mix: { hand: 6, banana: 2.6, steve: 1.7, sign: 1.4, bomb: 1.2 },      // how often each small one comes
    strongEvery: [23, 10],              // seconds between strong ones [first minute, end of the run]
    strongDrop: 9,                      // a beaten strong one makes the next part come this many seconds sooner
    strongMax: [[0, 1], [112, 2], [150, 3], [180, 4]],   // time, how many strong ones at the same time
    tougher: [85, 125, 165],            // at these times all slop needs more damage
    tougherBy: 1.7,
    wordsAt: 150,                       // from here signs shoot whole words, not one letter
    faster: 1.2,                        // how much faster slop walks at the end
    drop: [13, 7],                       // seconds between part drops: first number + second number x parts you wear
    rescue: [2, 5],                     // with no parts left, the next part comes after this time [first minute, end of the run]
    hardFrom: 60, hardTo: 190,          // the two numbers in [ , ] above blend between these times
    luckyUntil: 75,                     // before this time a hit with no parts does not end the game
    twoPlayerMore: 1.75
  },
  // The three levels. Each number is "times the number above". Medium is the game as it is.
  levels: {
    //        slop per second | most at the same time | walking speed | how often they attack | speed of shots and charges | warning time before an attack | life of strong ones
    easy:   { name: 'EASY',   about: ['LESS SLOP,', 'MORE LUCK.'],   color: '#4fe6d4', slop: 0.6,  crowd: 0.5,  speed: 0.75, attack: 0.6,  shot: 0.75, warn: 1.45, tough: 0.5,
              strongWait: 1.5, strongMore: -1, drop: 0.8, safe: 1.7, lostFar: 0.65, lostLife: 2.2, luckyTime: 1, luck: 3, press: 1.7, mash: true, special: 0.7, boss: 0.5, arrow: true },
    medium: { name: 'MEDIUM', about: ['THE REAL', 'JOB.'],           color: '#ffd742', slop: 1,    crowd: 1,    speed: 1,    attack: 1,    shot: 1,    warn: 1,    tough: 1,
              strongWait: 1, strongMore: 0, drop: 1, safe: 1, lostFar: 1, lostLife: 1, luckyTime: 1, luck: 0, press: 1, mash: false, special: 1, boss: 1, arrow: false },
    hard:   { name: 'HARD',   about: ['MORE SLOP,', 'LESS MERCY.'],  color: '#ff7a4a', slop: 1.12, crowd: 1.12, speed: 1.05, attack: 1.12, shot: 1.07, warn: 0.92, tough: 1.12,
              strongWait: 0.9, strongMore: 0, drop: 1, safe: 0.94, lostFar: 1, lostLife: 0.94, luckyTime: 0.7, luck: 0, press: 1, mash: false, special: 1, boss: 1.15, arrow: false }
    // strongWait: time between strong ones. strongMore: how many more at the same time. drop: time between parts. safe: time you cannot be hit. lostFar, lostLife: a lost part
    // luckyTime, luck: hits with no parts that do not end the game. press: time to press for a bounce. mash: pressing many times also works. special: smashes for the giant hammer
    // arrow: always an arrow over the hero (on the other levels only in a crowd)
  },
  boss: { hp: 1900, hpTwo: 2900 },
  reviveSmashes: 10
};
const LEVELS = ['easy', 'medium', 'hard'], LV = k => CFG.levels[G.level][k];
