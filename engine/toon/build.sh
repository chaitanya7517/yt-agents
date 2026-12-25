#!/bin/bash
# build.sh OUTFILE  - compile film.cpp (Windows: compiler in C:/winlibs, because g++ breaks on a home path with a space)
cd "$(dirname "$0")" || exit 1
[ -d /c/winlibs/mingw64/bin ] && export PATH="/c/winlibs/mingw64/bin:$PATH"
g++ -std=c++20 -O3 -march=native -ffast-math film.cpp -o "$1" -static -pthread
