# Slop Smashers

A small arcade game. You are a little blacksmith. The bad guys are AI slop. 1 or 2 players.

Made for the Keep the Sword video "I Made 2 Games With AI. Only One Is Slop." Andrew had the ideas, played it, said what was wrong, and played the music on his piano. Claude (Opus 5.6) wrote the code and drew the pictures with code. Is it slop? Play it and decide.

## Play

Play it in your browser: https://creativllc.github.io/slop-smashers/

Or download it and open `index.html`. There is nothing to install.

The lazy game from the same video (one prompt, 11 words) is here: [Slop Survivors](https://github.com/CreativLLC/slop-survivors).

## Keys

| | Move | Bounce (A) | Big hammer (B) |
|---|---|---|---|
| 1 player | WASD or arrows | Space, F, Z or K | E, G, Shift, X or L |
| 2 players, first keyboard side | WASD | Space or F | E, G or Shift |
| 2 players, second keyboard side | arrows | Z, K or / | X, L or . |
| Controller | stick or cross | A or X (even buttons) | B or Y (odd buttons) |

Enter, Esc or P: pause. T: fill the whole screen (for the old TV). B: biggest size. F11: full screen.

## Rules

- Pick a level: easy, medium or hard. Easy is for small kids: less slop, slower slop, and much more time to get a lost part back. The game keeps a best score for each level.
- You are the one with the bright line around you. Player 1 has a white line and a green arrow. Player 2 has a blue line and a blue arrow. The arrow comes when it gets crowded or when you are hit. On easy it is always there.
- First, pick up your hammer. Then the slop comes. The hammer swings by itself.
- Bounce: jump on slop and press jump again just before you touch it. Good timing = higher. Too soon or too late = you land. You get one press each time you come down.
- You can win without jumping.
- Pick up ugly parts. Each part is also one life. When you are hit, a part flies far away. A red light, a line and a countdown show where it is. Run and take it back before the slop gets it.
- A red spot on the ground means: go away from here, now.
- The strong ones have a life bar. They take many hits, but the next part comes sooner when you beat one.
- Hit the brown banana away from you. It blows up in the crowd.
- 2 of the same ugly part: go to the anvil. Press when the ring closes, three times.
- The first trip to the anvil makes your sword. Each later trip makes one good part, and the sword grows (5 levels). The sword never falls off.
- The boss comes after 3 minutes 20 seconds. A full game takes about 6 minutes.
- A new part has a gold light and a gold arrow. Go and grab it. Red means: you lost this one, take it back.
- 2 players: the screen follows player 1. If player 2 gets too far away, a blue bubble brings them back.
- 2 players: if your friend is stuck in a pink bubble, smash 10 slop to free them.

## Fonts

Jersey 10, DotGothic16 and Jacquard 24. All use the SIL Open Font License. The license files are in `art/fonts/`.

## Music

Andrew played the tunes on his piano. The full songs are made in Super Nintendo style from his takes (`music/`). The browser plays sound only after the first key or click. On a RetroPie the game runs without a browser: see `tools/native/README.md`.

## Put it on your own machine

- **PC, Mac or phone:** open `index.html` in a browser. A controller works too.
- **RetroPie and Linux handhelds (Anbernic):** see `tools/native/README.md`.

## License

MIT (see `LICENSE`): do whatever you want with it, the music too. Fonts: SIL Open Font License (`art/fonts/`). The instrument sounds in `music/bank.npz` come from FluidR3 by Frank Wen (MIT, `music/bank-LICENSE.txt`).
