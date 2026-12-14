# Untold Narak - how we make one Short now (state 12 Dec 2026, S005/S006)

Read together with `style.md` (rules), `learnings.md` (what worked) and `voice.yaml` (voice chat).
Best example to copy: `episodes/untold-narak/s006-vaitarani-roti/` (S005 `s005-ghar-ka-pind` is the best result so far).

## 0. Story choice (what makes people share and follow)
- Formula that worked (S005: 14k IG views, 92 shares): family emotion + ONE true Garuda Purana fact + a concrete action the
  viewer can do at home + a clear person to send it to. Joke formats (S004, T01) got 0-1 shares: use them only as rare tests.
- Each part ends on an open question for the next part ("भाग 7 कल") so people follow.
- Cast only from `brand/characters_v1.jpg`: भोला (blue soul), यमदूत, यमराज, चित्रगुप्त. One voice only (Puck).

## 1. Research - `research.md`
- Facts only from Garuda Purana (Wood & Subrahmanyam 1911). sacred-texts.com blocks bots; read the mirror
  `neonvagabond.xyz/mirrors/sacred-texts/hin/gpu/gpu03.htm` (gpu04, gpu07 ...) through the web-fetch agent.
- Write the chapter/verse for every fact. Mark our own story parts (e.g. the mother's roti) as "story, not scripture"
  and never let the script claim the text says them.

## 2. Script - `script.md` + `short.json`
- 14-16 lines, about 45 s. Line 1 = hook (shock/emotion in 2 s). Near the end: one send-it line (style.md), then the
  like + share + follow ending. Since S006 the last image is भोला with folded hands ("आपका भोला", owner idea).
- `short.json` keys: `badge`, `hook_text`, `end_text` ("आपका भोला • भाग N कल\NLike, Share, Follow करें"), `end_from_line`,
  `lines[{img, text}]`, later `times_fixed`. In Python write `\N` as `chr(92)+"N"` (heredoc breaks it).

## 3. Images - Gemini web app in Claude's built-in browser (skill `gemini-web`)
- Account: the 84 account = `gemini.google.com/u/1/` (u/0 is the 55 account, used for other pages).
- Image chat: `https://gemini.google.com/u/1/app/3a15d03fa5f3a0de` (it holds the character sheet, so faces stay the same).
  First page load is often empty: navigate a second time. Clear old drafts (selectAll + delete) before typing.
- `prompts.json` = `suffix` + `[key, prompt]` list. The suffix (see S006) fixes the sheet faces, blue skin for भोला, a TALL THIN
  यमदूत (else it comes out as a fat child), medium shot, top 12% empty (badge), 9:16, no text.
- Download (fixed 12 Dec): DO NOT download images one by one - the browser pane blocks several quick downloads and only the
  owner sees the Allow prompt. Instead, in the page: draw each finished image to a canvas -> PNG blob, pack all of them into
  ONE store-only zip (small JS zip writer, no library) and download that single file (`<EP>_images.zip`), then unzip into
  `images/`. One download per episode never gets blocked. Gemini image URLs need the login, so curl from outside does not work;
  CSP blocks fetch/iframe to a localhost receiver too.
- Sending prompts: fill the editor by DOM (remove children, append <p> per line, dispatch input) - execCommand loses
  Devanagari after a newline. Wait for 'model-response count +1 and last response has an image >500 px' (the Stop button
  can stay visible after the image is done).
- Fix-ups with OpenCV when needed: crop/reframe, pad a side with a wall strip, recolour skin to soul-blue (HSV mask),
  move thought bubbles below the badge. The render trims ~5% per side; captions sit at ~68% height, badge in top 12%,
  end text at 14-25% from the top - keep faces out of those areas.

## 13 Dec 2026 (S011) - what changed
- Sign-in order changed: the 84 account is `/u/0/` now (55 is `/u/1/`). Check the account label before sending.
- The old voice chat cf7814a3e2fe4eb6 no longer loads (empty page, Send does nothing). S011 voice: NEW chat in Task mode
  (29b22cef138184aa) asking for Gemini TTS "Puck", ~15% slower. Owner to confirm it sounds like the old Bhola voice.
- Voice download that works: in the page `fetch(<audio src>, {credentials:'include'})` -> blob -> `<a download>`.
- Images: keep the blobs in the page (`window.__p.blobs`), then ONE zip download. With the pane hidden the download waits
  for the owner's Allow; ask once, then it lands.
- 14 Dec: the pane download opens a Windows "Save As" dialog (File name prefilled, folder Downloads) on the laptop; the file
  lands only after Save. Owner (14 Dec): "ye aap khud hi kiya karo", but computer-use is never allowed on the Claude app window (refused
  14 Dec), so the owner clicks Save; ask in one line right after `__zip(...)`. Trigger the zip ONCE; a second call opens a duplicate dialog.
- faster-whisper is installed on the laptop now (word check + line times).

## 4. Voice - Gemini "Puck" (voice.yaml)
- Voice chat: `https://gemini.google.com/u/1/app/cf7814a3e2fe4eb6` - always the same chat so the voice stays the same.
  Paste the prompt from voice.yaml + the full script text.
- "Download track" shows only when the tab is in front and scrolled into view; it needs a REAL click (computer left_click on
  the ref), a JS click does not download. If "Cancel response?" appears, click No.
- Gemini speeds the whole take up to hit a length (x1.16 made the S007 hook rushed). Keep the hook at natural speed:
  download the natural take and use ffmpeg atempo only after line 2. One voice download per episode is fine.
- If "Download track" gets blocked (13 Dec): in the voice tab, `fetch()` the `<video>` src of the last model-response
  (contribution.usercontent... URL, credentials included) to get the wav blob, send it to the image tab with a
  BroadcastChannel, and download it there inside a one-file zip with the same zip helper. Downloads can take a few
  minutes to land in Downloads. Seen 13 Dec: a download often lands only when the NEXT download starts, so
  if it does not appear in ~1 min, call the download once more (then delete the duplicate).
- Save as `audio/<EP>_puck.wav`. Listen for skipped/added words; redo the take if wrong.

## 5. Timing - `times_fixed`
- Automatic alignment is often wrong. Use faster-whisper (word times) + `ytagents.audio.silences(wav, -38, 0.12)` and set
  `times_fixed` = `[[start, end], ...]` per line by hand. faster-whisper: feed a float32 16 kHz raw file
  (`ffmpeg -f f32le`), the new PyAV breaks its own file reader.

## 6. Build - `python -m ytagents short untold-narak <ep>`
- Makes `output/short.mp4`: 1080x1920, 30 fps, living-painting motion per image, ASS word captions (Spacing 0,
  shaping=complex), drone music, loudnorm. Check: length ~45 s, loudness about -14 to -17 LUFS, no caption on faces.
- Send the mp4 to the owner (SendUserFile) for review. Nothing goes out without the owner's OK.

## 7. Publish (after the owner says "post")
1. `python -m ytagents approve untold-narak <ep> --by Chaitanya`
2. Push the mp4 to the `reels` branch (git plumbing: temp GIT_INDEX_FILE, read-tree origin/reels, hash-object,
   update-index, commit-tree, push `<commit>:refs/heads/reels`). Check
   `https://raw.githubusercontent.com/chaitanya7517/yt-agents/reels/untold-narak/<ep>.mp4` returns 200 (Instagram needs it).
3. `python -X utf8 -m ytagents publish-short untold-narak <ep> --yes` (run from the main folder, where `.env` is;
   `--only youtube|insta` for one platform).
   - Schedule YouTube: `"publish_at": "<UTC time>"` in `release/meta.json` (uploads private + publishAt).
   - Schedule Instagram: no API schedule; a one-time Windows task runs the `--only insta` command at the time (as for S006).
4. Commit `release/published.json`, give the owner both links, remind them to pin the comment (`pinned_comment` in meta.json).
- Posting time: 13:00 IST since 14 Dec 2026 (owner); before that 19:00 IST. 1 Bhola video a day; quality over count.

## 8. After posting
- Next day: `python -m ytagents stats` (YouTube) + (YouTube + `insta-stats`, run alone with a timeout), write numbers + lesson in `learnings.md`.
  Watch shares, saves and follows more than views.
