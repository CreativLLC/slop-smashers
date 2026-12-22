#!/bin/bash
# tools/tune.sh "A B" "human kid" 8 "easy hard"     Runs robot games for each setting at the same time.
cd "$(dirname "$0")/.."; for l in ${4:-medium}; do for s in $1; do for k in $2; do timeout 100 node tools/play.mjs tools/scenes/tune.js /tmp/ss/tune "$s $k $3 $l" | grep -v pictures & done; done; done; wait
