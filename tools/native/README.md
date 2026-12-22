# Small engine (RetroPie, Linux handhelds)

Runs the real game code without a browser: Node (V8) + @napi-rs/canvas (Skia) + `addon.c` (SDL2 window, OpenGL ES 2, sound mixer, controllers).

- `sounds.mjs` records every hit sound in Chromium to `dist/sounds/`. `pack.py` runs it when `src/audio.js` is newer.
- `pack.py` makes `dist/native/` (game code + `glue.js`, pictures, songs as raw sound).
- `run.js` is the host. `--dark` = no screen, `--test=N --robot=robot.js` = speed test (`--full` = far too many monsters, `--two` = 2 players), `--shot=/tmp/a#.png`, `--edge=N` = black border in percent (default 4 on an old TV).
- `start.sh` starts the game. `menu-retropie.py` adds it to the RetroPie menu.

## Folder on the device

`/home/pi/slop-smashers`: `run.js`, `start.sh`, `game/`, `node` (Node 22.24.0 armv7l, only the program), `canvas/` (npm `@napi-rs/canvas` 1.2.1 + the `.node` file from `@napi-rs/canvas-linux-arm-gnueabihf` 1.2.1), `lib/` (libstdc++6 and libgcc-s1 for bionic armhf from the ubuntu-toolchain-r/test PPA; the Debian bullseye one needs glibc 2.29, the Pi has 2.28), `engine.node`.

## Build engine.node on the device

Copy `include/node` from the Node download into the folder, then:

    gcc -O2 -mfpu=neon-vfpv4 -shared -fPIC -Iinclude/node $(sdl2-config --cflags) addon.c -o engine.node $(sdl2-config --libs) -lGLESv2 -lm

## New game version to the Pi

    python3 -B tools/native/pack.py
    rsync -a dist/native/ pi@<address of your Pi>:/home/pi/slop-smashers/

Then build `engine.node` again on the Pi and make the file `options` there with the text `--tv`. The Pi still runs the first engine, which found the old TV by itself. `run.js` and `engine.node` must be from the same day.

## Anbernic RG SP (H700, stock system with the community mod, Ubuntu 22.04 arm64)

- Turn on SSH on the handheld with Settings > Network Settings > Restart SSH Service. It sleeps with the lid closed, then it is not on the network.
- The game is on the card: `/mnt/mmc/Roms/PORTS/Slop Smashers.sh` (= `anbernic.sh`), `slop-smashers/`, `Imgs/Slop Smashers.png` (240x180). Menu: RA Game > PORTS. `log.txt` and `save.json` are in `slop-smashers/`.
- Full copy for the card, also for other Anbernic H700 models: `dist/anbernic/`. Copy what is in it to `Roms/PORTS`.
- `build-arm64.sh` builds `engine.node` on this PC (needs `pip install --target <folder> ziglang` and `include/node` from the Node arm64 download).
- Volume buttons: the menu program does them, and it is closed during a game. So the start file runs the helper `volumeCtrl.dge` of the mod next to the game (it needs `LD_LIBRARY_PATH=/usr/lib32:/usr/lib:/mnt/vendor/lib`). `portsCtrl.dge` stops at once here. The mixer control is "lineout volume".
- Buttons: list `ANBERNIC` in `run.js`. Quit: Select + Start or Menu + Start.
- A start over SSH fails with "Can't create EGL window surface": the menu program leaves the screen in another mode. Its own start file (`/mnt/mod/ctrl/RA_launch.sh`) sets it right. So test the screen from the menu, or use `--dark`.
- Speed without the screen: about 3 ms per picture, 288 pictures per second.

## Traps

- A small picture that is drawn new in every frame and then put on the screen is slow here (the line round the hero did that: 30 instead of 48 pictures per second on a Pi 4 in a big crowd). Pictures that are made once and kept cost almost nothing (`halo` in `src/core.js`).
- Speed tests: use `--full`. Without it the robot may have no slop near it, and the number says nothing.
- A start over SSH has no access to the graphics chip (`renderD128` belongs to group `render`; only the user on the TV gets access). Then it runs on `llvmpipe`, slow. For tests: `sudo setpriv --reuid 1000 --regid 1000 --groups 1000,27,29,44,105,107 env HOME=/home/pi ./start.sh ...`
- Stop the menu first: `sudo systemctl stop getty@tty1`. Start it again: `sudo systemctl start getty@tty1`.
- Skia on ARM gives red first, on a PC maybe blue first. `run.js` measures it.
- Sound control: `amixer -c 0 sset Headphone 60%` for quiet tests, back to 100% after.
