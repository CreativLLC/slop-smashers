#!/bin/bash
# Slop Smashers on Anbernic handhelds (stock system). This file and the folder "slop-smashers" go in Roms/PORTS.
D="$(cd "$(dirname "$0")" && pwd)/slop-smashers"; cd "$D" || exit 1
# the volume buttons: the system has a small helper for games that do not do this themselves
V=""; if ! pgrep -f 'portsCtrl.dge|volumeCtrl.dge' > /dev/null; then for f in /mnt/vendor/bin/portsCtrl.dge /usr/bin/volumeCtrl.dge; do [ -x "$f" ] && { "$f" > /dev/null 2>&1 & V=$!; break; }; done; fi
export HOME=/root; ./node run.js --save="$D/save.json" $(cat options 2>/dev/null) "$@" > "$D/log.txt" 2>&1
[ -n "$V" ] && kill $V 2>/dev/null
exit 0
