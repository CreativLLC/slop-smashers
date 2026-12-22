#!/bin/bash
# Slop Smashers on Anbernic handhelds (stock system). This file and the folder "slop-smashers" go in Roms/PORTS.
D="$(cd "$(dirname "$0")" && pwd)/slop-smashers"; cd "$D" || exit 1
export HOME=/root; ./node run.js --save="$D/save.json" $(cat options 2>/dev/null) "$@" > "$D/log.txt" 2>&1
