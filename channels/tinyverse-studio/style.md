# TinyVerse Studio - how this channel works
**Owner decision (10 Dec 2026): the owner makes and supplies every finished video. Claude only uploads and analyses.**
Do not write scripts or make images, voice or video for this channel, and do not add it to daily-run.

## Content
Tiny people, giant food, tiny factories, imaginative adventures. ASMR sound only: no narrator.

## For each video the owner sends
1. The owner verifies the video before sending it (owner rule, 10 Dec 2026): do not re-check or edit it, upload that exact file.
   Only a quick technical look (opens, vertical, has sound); mention anything odd in one line, without holding the upload.
2. Write `episodes/tinyverse-studio/<ep>/release/meta.json`: English title, description, tags, AI disclosure on.
3. Show channel + title + privacy; the owner approves; then upload to YouTube only:
   `python -m ytagents publish-short tinyverse-studio <ep> --video <file> --only youtube`

## Analysis
Views, watch time, retention and comments go to `analytics/`; lessons and suggestions go to `learnings.md`.
