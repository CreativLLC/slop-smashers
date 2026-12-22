#!/bin/bash
# Builds engine.node for 64-bit ARM handhelds on this PC. Usage: build-arm64.sh <folder with ziglang> <node include folder> <out file>
# The device brings its own SDL2 and OpenGL ES. Here we only need empty stand-ins with the right names.
set -e; cd "$(dirname "$0")"; Z="env PYTHONPATH=$1 python3 -m ziglang cc -target aarch64-linux-gnu.2.27 -mcpu=cortex_a53"; T=$(mktemp -d)
mkdir $T/inc; ln -s /usr/include/SDL2 $T/inc/SDL2; [ -d /usr/include/GLES2 ] && ln -s /usr/include/GLES2 $T/inc/GLES2; [ -d /usr/include/KHR ] && ln -s /usr/include/KHR $T/inc/KHR
$Z -O2 -fPIC -I$2 -I$T/inc -c addon.c -o $T/a.o
stub() { nm -u $T/a.o | awk '{print $2}' | grep -E "$1" | sed 's/.*/void &(void) {}/' > $T/$3.c; $Z -shared -Wl,-soname,$2 $T/$3.c -o $T/lib$3.so; }
stub '^SDL_' libSDL2-2.0.so.0 SDL2; stub '^gl' libGLESv2.so.2 GLESv2
$Z -shared -s $T/a.o -L$T -lSDL2 -lGLESv2 -lm -o "$3"; rm -r $T
