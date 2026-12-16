# Learnings
- 16 Dec 2026: channel folder started from research (docs/research-2026-12-16-what-works.md, references.md). Nothing published yet.
- Order of work: owner picks story + name -> 60-90 s pilot (cold open) -> owner approves look and voices -> full film 1.
- 16 Dec 2026: pilot approved. Making film 1 (19.6 min, 196 lines, 318 shots) taught:
  - Gemini speaks the wrong line about 4 times in 100 (says the next line instead, drops the last word). Always ask it to cut every file by
    timings.json and check each line against the script, then take `fix_*.wav` files (film_setup.json -> "fix").
  - About 72 pictures fit in one Gemini limit window (resets after 5 h). Plan 100+ pictures as two windows.
  - A talking face carries its background: one face set per place (the clerk needed a village-house set AND a haveli set).
  - Count things in the picture when the script names a number (14 shawls).
  - film.py: give each worker only its own lines and use 6 workers, otherwise 16 GB RAM runs out. About 12 s per shot.
