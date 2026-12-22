#!/bin/bash
# Makes the Windows app: dist/windows/Slop Smashers/Slop Smashers.exe, and a zip of it. Needs /tmp/ss/el with electron + @electron/packager (npm i)
set -e; cd "$(dirname "$0")/../.."; EL=${EL:-/tmp/ss/el}; B=$(mktemp -d); mkdir -p $B/app/game/music
cp tools/app/main.js tools/app/preload.js $B/app/; cp -r index.html src assets $B/app/game/; cp -r music/game $B/app/game/music/
~/.local/share/kts-venv/bin/python -B tools/app/media.py $B/media; cp $B/media/icon.png $B/app/
echo '{"name":"slop-smashers","productName":"Slop Smashers","version":"1.0.0","main":"main.js"}' > $B/app/package.json
for p in ${1:-win32}; do "$EL/node_modules/.bin/electron-packager" $B/app "Slop Smashers" --platform=$p --arch=x64 --electron-version=45.8.2 --asar --icon=$B/media/icon.ico --out=$B/out --overwrite --quiet; done
if [ -d "$B/out/Slop Smashers-win32-x64" ]; then
  O=dist/windows; rm -rf $O; mkdir -p $O; mv "$B/out/Slop Smashers-win32-x64" "$O/Slop Smashers"; D="$O/Slop Smashers"; mkdir -p "$D/pictures for LaunchBox"; cp $B/media/logo.png "$D/pictures for LaunchBox/Clear Logo.png"; for f in title game; do [ -f tools/app/$f.png ] && cp tools/app/$f.png "$D/pictures for LaunchBox/Screenshot $f.png"; done
  find "$D/locales" -name '*.pak' ! -name 'en-US.pak' -delete; (cd $O && rm -f *.zip && zip -qr -5 "Slop Smashers for Windows.zip" "Slop Smashers"); du -sh "$D" "$O"/*.zip
else rm -rf /tmp/ss/lin; mv "$B/out/Slop Smashers-linux-x64" /tmp/ss/lin; echo linux test build in /tmp/ss/lin; fi
rm -rf $B
