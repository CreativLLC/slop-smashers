#!/bin/bash
# Starts Slop Smashers. The file "options" holds the settings of this device (RetroPie on the old TV: --tv). The processor runs at full speed while the game is on.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
G=/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor; OLD=$(cat $G 2>/dev/null)
fast() { [ -n "$1" ] && echo "$1" | sudo -n tee $G > /dev/null 2>&1; }
fast performance
LD_LIBRARY_PATH=$PWD/lib ./node run.js $(cat options 2>/dev/null) "$@" > /tmp/slop-smashers.log 2>&1
fast "$OLD"
