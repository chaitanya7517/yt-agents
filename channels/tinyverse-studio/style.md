# Bino Kids Studio (folder tinyverse-studio)
**Owner, 20 Dec 2026: Claude now makes the kids Shorts** ("create one and upload today"). k001 rainbow colors was the first.
How k001 was made (repeat this): 9 Gemini images in ONE chat (55 account, chat e174ba97a1df8c49 = Bino look), the Bino
description + style suffix in `episodes/tinyverse-studio/k001-rainbow-colors` (render.py / audio.py), word cards in the sky,
6 color dots on top, synthesized original music + sparkle/ta-da sounds, ~25 s, made_for_kids true, category 27.
Plan and topics: growth-plan.md. Owner still approves each new Short unless he says autopilot.

## Old notes (TinyVerse ASMR era)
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

## Instagram (@tinyversestudioasmr) - posted through the browser pane, no API token
The owner stays signed in to Instagram in the built-in browser. For each Reel:
1. Claude opens Create new post; the owner picks the video file (Claude cannot use the file picker) and says yes to post.
2. Claude sets the size to 9:16 (it starts as a square), adds `insta_caption` from meta.json, turns on "Add AI label", clicks Share.
   Cover: in the Edit step drag the cover handle to the frame the owner names (no end text in it); drags under ~10 px are ignored.
3. Sharing takes 1-3 minutes; check the Reels tab shows it once, then save the link in `release/published.json`.
Automatic posting needs a Meta business portfolio on the "TinyVerse Publisher" app; the owner left that for later (10 Dec 2026).

## Analysis
Views, watch time, retention and comments go to `analytics/`; lessons and suggestions go to `learnings.md`.
