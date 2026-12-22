#!/bin/bash
# Slop Smashers on Anbernic handhelds (stock system). This file and the folder "slop-smashers" go in Roms/PORTS.
D="$(cd "$(dirname "$0")" && pwd)/slop-smashers"; cd "$D" || exit 1
# the volume buttons: the menu program does this, but it is closed during a game. So the volume helper of the system runs next to the game
V=""; H=/usr/bin/volumeCtrl.dge; [ -x $H ] || H=/mnt/mod/ctrl/volumeCtrl.dge
if [ -x $H ] && ! pgrep -x volumeCtrl.dge > /dev/null; then LD_LIBRARY_PATH=/usr/lib32:/usr/lib:/mnt/vendor/lib $H > /dev/null 2>&1 & V=$!; fi
export HOME=/root; ./node run.js --save="$D/save.json" $(cat options 2>/dev/null) "$@" > "$D/log.txt" 2>&1
[ -n "$V" ] && kill $V 2>/dev/null
exit 0
