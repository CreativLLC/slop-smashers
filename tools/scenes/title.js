// the title screen: the logo falls in, then the idle picture
Title.enter(); const at = (t, n) => { while (Title.t < t) T.step(1 / 60); snap(n); };
at(.2, 't00'); at(.28, 't01'); at(.36, 't02'); at(.68, 't03'); at(.73, 't04'); at(1, 't05'); at(1.06, 't06'); at(1.6, 't07'); at(2.45, 't08'); at(3.05, 't09'); at(3.6, 't10'); at(5.8, 't11'); at(6.15, 't12'); at(7.6, 't13');
