#!/bin/bash
# tools/sheet.sh out.png columns scale file...   Puts game pictures on one sheet.
o=$1; c=$2; s=$3; shift 3; magick montage "$@" -filter point -resize "$s%" -tile "${c}x" -geometry +4+4 -background '#111' "$o"
