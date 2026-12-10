# TinyVerse Studio - how this channel works
**Owner decision (10 Dec 2026): the owner makes and supplies every finished video. Claude only uploads and analyses.**
Do not write scripts or make images, voice or video for this channel, and do not add it to daily-run.

## Content
Tiny people, giant food, tiny factories, imaginative adventures. ASMR sound only: no narrator.

## For each video the owner sends
1. Watch it (frames + sound) and check: picture size, length, black frames, missing audio, garbled text, visible logos or watermarks.
   Report problems; never edit the video unless asked.
2. Write `episodes/tinyverse-studio/<ep>/release/meta.json`: English title, description, tags, AI disclosure on.
3. Show channel + title + privacy; the owner approves; then upload to YouTube only:
   `python -m ytagents publish-short tinyverse-studio <ep> --video <file> --only youtube`

## Analysis
Views, watch time, retention and comments go to `analytics/`; lessons and suggestions go to `learnings.md`.
