# engine/toon - cartoon videos made only with code (C++)
Our own 2D character (Chai Chacha) in a ray-traced 3D bazaar. No video generator, no credits.

- `core.hpp` maths, easing, 3D world | `chacha.hpp` the character, poses, face | `film.cpp` street, acting, camera, final picture
- `audio.py OUTDIR` voice (edge-tts, free), music and effects from code, word-by-word subtitles, mouth movement, shop sign
- `build.sh OUTFILE` compile (Windows compiler: WinLibs in `C:/winlibs`; g++ breaks when its own path has a space)
- `render.sh DIR FIRST LAST THREADS` render in pieces, continues after a stop (`FILM=` path of the program)
- Cloud: `.github/workflows/toon-render.yml` (Actions -> toon-render -> Run workflow)
- Quick look: `film DIR 12 108 540 960 0.5 8 7 24` = 5 small frames, about 4 seconds
