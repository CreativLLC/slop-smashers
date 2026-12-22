'use strict';
// All the words in the game.
const WORDS = {
  title: [['MADE WITH AI.', 'YES, WE KNOW.'], ['HIRE THE', 'BLACKSMITH.'], ['KEEP THE', 'SWORD.']],
  story: [
    ['boss', 'SLOP-O-MATIC', 'You asked for "some monsters". Certainly!'],
    ['boss', 'SLOP-O-MATIC', 'Here are 9000. I did not check them.'],
    ['p1', 'ANDREW', 'Great. Now they are in my yard. Where is my hammer?']
  ],
  meet: {
    hand:   ['HIGH SIX', 'Hi! High six! I have all of the fingers.'],
    banana: ['BANANGRY', 'I AM RIPE! WITH RAGE!'],
    steve:  ['STEVE', 'I brought extra legs to the meeting.'],
    sign:   ['TYPO', 'WELCMOE! Please trun bakc.'],
    bomb:   ['OVERRIPE', 'I was on that table for nine days. Hug?'],
    palm:   ['HIGH TWELVE', 'You asked for MORE fingers. Certainly!'],
    chief:  ['STEVE FROM UPSTAIRS', 'Quick meeting. All of the Steves. Now.'],
    board:  ['GRAND OPNENING', 'BIG SALE! 110% OFF! Plaese raed me!']
  },
  made: {
    hand:   ['THE HIGH FIVE', 'Five fingers. I counted twice.', 'SLAPS HARDER. HITS A WHOLE GROUP.'],
    legs:   ['BOING BOOTS', 'Two feet. The correct amount.', 'YOU RUN FASTER AND JUMP HIGHER.'],
    sign:   ['THE PROOFREADER', 'It shoots real words now.', 'WORDS FLY THROUGH 3 MONSTERS.'],
    banana: ['TOP BANANA', 'Not angry. Just excellent.', 'FLIES WIDER. HITS HARDER.']
  },
  meeting: ['QUICK MEETING!', 'ALL HANDS!', 'CIRCLE BACK!', 'PER MY LAST EMAIL!'],
  parade: { hand: 'HAND PARADE!', banana: 'BANANA BUNCH!', steve: 'TEAM MEETING!', sign: 'SIGNS OF TROUBLE!', bomb: 'FRUIT SALAD!' },
  grab: 'GRAB IT!', wait: 'WAIT FOR ME!',
  partName: { hand: 'EXTRA HAND', legs: 'EXTRA LEGS', sign: 'BROKEN SIGN', banana: 'OLD BANANA' },
  firstPart: 'I can wear that! Two of the same go to the anvil.',
  lost: { hand: 'A HAND', legs: 'A LEG', sign: 'A SIGN', banana: 'A BANANA' },
  yours: { hand: 'YOUR HAND!', legs: 'YOUR LEG!', sign: 'YOUR SIGN!', banana: 'YOUR BANANA!' },
  lostPart: 'Hey! That was mine. Grab it before the ring runs out!',
  lastPart: 'No parts left! One more hit and I am done.',
  charged: 'Big hammer time! Press {b}!',
  bossComes: 'Uh oh. The sky says "typing..."',
  bad: ['BOKN', 'SMAHS', 'WHAKC', 'PWO', 'KABOMO', 'OUHC', 'ZPA', 'BOMO'],
  good: ['BONK!', 'SMASH!', 'WHACK!', 'POW!', 'KABOOM!', 'ZAP!'],
  pressTime: 'Land on slop, then press {a} again to bounce!',
  anvil: { hand: '2 HANDS!', legs: '2 LEGS!', sign: '2 SIGNS!', banana: '2 BANANAS!' },
  forge: ['OK', 'GOOD!', 'PERFECT!'],
  goal: { hand: 'TO MAKE A GOOD HAND', legs: 'TO MAKE GOOD BOOTS', sign: 'TO MAKE A GOOD SIGN', banana: 'TO MAKE A GOOD BANANA' },
  sword: ['I made my own sword. Parts fall off. The sword stays.', 'THE ANVIL CAN MAKE IT BIGGER.'],
  away: { hand: 'ONE HAND GOT AWAY!', legs: 'ONE LEG GOT AWAY!', sign: 'ONE SIGN GOT AWAY!', banana: 'ONE BANANA GOT AWAY!' },
  winTitle: ['KEEP THE HAMMER.', 'KEEP THE SWORD.'],
  boing: ['BOING', 'BOING!', 'BOING!!', 'BOOOING!', 'BA-DOING!', 'KA-BOING!!', 'MEGA BOING!', 'SUPER BOING!!', 'ULTRA BOING!!!', 'BOINGTASTIC!!!'],
  hit: ['OW!', 'HEY!', 'OOF!', 'MY PART!'],
  boss: {
    intro: ['Certainly!', 'I am the SLOP-O-MATIC 9000!', 'How may I bury you today?'],
    spit: { hand: ['Certainly! Here are some hands:', 'Certainly! More fingers:'], banana: ['Great idea! Bananas:', 'Sure! Here is some fruit:'],
            bomb: ['Certainly! Fresh fruit:', 'This one is still good:'],
            steve: ['Certainly! A normal man:', 'Here is a photo of a team:'], sign: ['Certainly! Clear signs:', 'Sure! No typos tihs time:'] },
    dash: ['Let me explain -- at length --', 'Here is the thing --', 'Not just a dash -- a journey --'],
    slam: ['Let me fix that for you!', 'I can help with that!', 'You are absolutely right!'],
    think: ['Thinking...', 'Sorry for the confusoin.', 'Hmm. Let me chekc.'],
    half: 'You are absolutely right! I will add MORE.',
    end: ['I hope this hleps!', 'Is there anyhting els', 'Certai']
  },
  win: ['The yard is clean. The sword is mine.', 'Slop goes in. A sword comes out.', 'The parts fell off. I kept the good one.', 'Nobody can turn this sword off.'],
  winHammer: 'I never made the sword. Next time.',
  lose: ['The slop won. It did not even try.', 'Buried by bananas. Great.', 'I need a nap and a bigger hammer.', 'So close. Again!']
};
