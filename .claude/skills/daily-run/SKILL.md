---
name: daily-run
description: Unattended daily production of ONE episode for ONE channel, up to a finished video waiting for the owner's approval. Used by the scheduled tasks (Narak, Mitti, Dadi); also for "aaj ka run karo" / "run today's episode".
---
# Daily run (one channel, one episode, stops before posting)

| Channel | Days | Start |
|---|---|---|
| untold-narak | every day | 07:30 make + 21:00 post (AUTOPILOT, see end) |
| jyotish-rahasya | every day from 16 Dec 2026 | 08:00, posts 13:00 and 19:00 (owner approves, see end) |
| old-india (Mitti) | Mon, Wed, Fri | 14:30 |
| dadi-ki-kahaniyan | Tue, Thu, Sat | 17:00 |
| tinyverse-studio (Bino Kids) | every day from 21 Dec 2026 | 09:30, posts 17:30 (AUTOPILOT, own steps in channels/tinyverse-studio/workflow.md) |

Work in the main folder `C:\Users\chaitanya nalawade\yt-agents`, branch `main`, with absolute paths. Nobody is watching:
do not ask questions mid-run. When blocked, stop and report what the owner must do.

## 1. Checks - stop and report if one fails
1. `git pull --ff-only`. If it fails only because local `main` has commits from earlier runs that are not on GitHub, run
   `git pull --rebase` (puts them on top of the latest code). Conflict -> `git rebase --abort`, then stop and report.
   Never reset, stash or delete.
2. Unfinished work of THIS channel elsewhere: for every other entry in `git worktree list` and every local or `origin` branch
   (not `reels`), look for commits not in `main` or uncommitted files under `episodes/<ch>/` or `channels/<ch>/`.
   Found -> do not start an episode. Report the branch and say it must be finished and merged into main first.
3. Videos waiting for approval (`output/*.mp4` exists, no `release/APPROVED`): if Narak has 2, or a long channel has 1, do not
   make more. Remind the owner to review. An unfinished episode in the main folder -> continue it, do not start a new one.
4. Free disk first: `python -m ytagents clean-posted --yes` (deletes images/audio/video of episodes already posted on
   both platforms, or posted 2+ days ago; text and json stay). Then free space on C: at least 10 GB.
5. Gemini: open the channel's chat in a NEW built-in browser tab (never touch another chat's tab). Sign-in page or image limit
   -> stop; the owner signs in. A hidden pane is fine (S003 was made that way): files stay `.tmp`, see `gemini-web`. Never enter a password.

## 2. Make the episode
1. Topic: last poll's winner (long channels), else the next part of the series, else the best idea in `learnings.md`.
   No repeats. Next episode number = highest number in main, worktrees and branches + 1.
2. `python -m ytagents inbox start <ch> <ep>`.
3. Read the channel's style.md, voice.yaml and learnings.md. Facts only from research.md. Follow `make-episode`
   (Narak: short.json, then `python -m ytagents short`). The script approval step is skipped: the owner chose to review the
   finished video instead.
4. Images and voice: `gemini-web` skill. On the laptop there is no staging: after each download `python -m ytagents inbox collect`,
   and `inbox status` until nothing is missing. Look at every image.
5. Before a render, see if another chat is rendering (a `python -m ytagents render|short|music` process that is not yours).
   Two at once make the laptop many times slower: wait for it to finish, up to 2 hours, then go on. Never stop another chat's process.
   Build, then QA until PASS. Renders in the foreground with a long timeout.
6. Write release/meta.json and the thumbnail (long videos).

## 3. Stop and hand over
- NEVER run `approve`, `publish`, `publish-short`, `publish-insta`, `poll-comment` or push to the `reels` branch.
- Commit only this episode's text/json/thumbnail files on local `main`. Do not push.
- Report in simple Hinglish: title, length, video path, thumbnail, QA result, anything doubtful, and the exact approve and
  publish commands for the owner. Send the video file or a small preview if it can be sent.
- A step failed twice -> stop, say which step and what is already done, so the next run can continue.

## Untold Narak AUTOPILOT (owner 13 Dec 2026; NEW PLAN 24 Dec 2026 - read `channels/untold-narak/autopilot.md` first)
For untold-narak the run DOES post, without asking: three reels a day (13:00, 18:00, 21:00 IST, see autopilot.md), Instagram first (trial reel,
SS_PERFORMANCE), YouTube copy as a free extra. Ask the owner only for logins.

### Make runs 07:30 / 11:30 / 15:30 (task `narak-autopilot-morning-2`)
Steps 2 (scorecard) only at 07:30. Make reels until queue.txt has 2 QA-passed reels (max 2 per run), then step 6.
1. Checks as above (pull, other work, disk: `clean-posted --yes`, Gemini). Step 1.3 does not apply.
2. **Scorecard:** `python -X utf8 -m ytagents insta-stats untold-narak`; add a line to learnings.md "Scorecard" for
   every reel 48 h or older not scored yet; grade it (HIT/OK/FLOP vs the median of the last 14). Apply the change
   rules of autopilot.md: one FLOP = no change; a weakness in 3 of the last 7 -> PROPOSE one fix under "Experiments"
   (the Sunday review decides). A HIT -> add its "भाग 2" as the next P row in calendar.md.
3. **Fixed date?** If today's date is in autopilot.md "Fixed dates" with an episode, tonight's reel is that one
   (go to step 5 with it; leave queue.txt as it is). Else: **tonight's reel already queued?** (first line of `channels/untold-narak/queue.txt` with QA PASS and
   `output/short.mp4`) -> skip to step 5.
4. **Make tonight's reel**: topic by the 70/20/10 rule of autopilot.md from `calendar.md` (tick it). Format of
   autopilot.md (question hook, complete 60-90 s answer, source, remedy, CTA, premium `release/cover.jpg`).
   research.md first, images + voice via `gemini-web`, `python -m ytagents short`, QA until PASS, then
   `release/meta.json` with `"insta_trial": "SS_PERFORMANCE"`, NO `publish_at` (the post run makes YouTube public at once), insta_caption
   (Hindi, question first line, source line, "चित्र और आवाज़ AI से बनाए गए हैं।", 5-8 hashtags), pinned_comment.
   Append the slug to queue.txt. QA fails twice -> do not queue; report.
5. **Prepare the post**: `python -m ytagents approve untold-narak <ep> --by autopilot`;
   put the mp4 and `release/cover.jpg` on the `reels` branch as `untold-narak/<ep>.mp4` and `untold-narak/<ep>_cover.jpg`.
   Commit text/json + push to main.
6. Report in 4-5 lines of simple Hinglish: the reel(s) made (title, hook line, length), yesterday's grade, anything
   the owner must do (login only). Send a small preview file.

### Post runs 13:00 / 18:00 / 21:00 (task `narak-autopilot-post-9pm`)
`python -X utf8 -m ytagents publish-short untold-narak <at 21:00 today's "Fixed dates" episode in autopilot.md, else the first line of queue.txt> --yes` (both platforms, YouTube public at once; trial + cover
come from meta.json / reels branch); comment the pinned_comment (URL replaced by "लिंक बायो में 👆") on the Reel;
when the YouTube Short is public, post the pinned_comment there. Remove that episode's line from queue.txt (only if it is in it; a fixed-date reel is not), append
`<ep> <date> Instagram TRIAL <code> + YouTube <id>` to posted.txt, commit published.json + push.
Nothing queued -> skip this slot, report "is slot ki reel nahi bani" in one line and stop. Token/login error -> report it; never enter a password.

### Sunday 10:00 weekly review (task `narak-weekly-review`)
Median, best and worst reel of the week and why (hook / ending / topic / cover); judge last week's experiment
(keep or roll back, write it); decide at most ONE new rule (learnings.md "Experiments"); refresh calendar.md
(>= 30 open rows: new viral topics of the last 30 days in the niche via the YouTube API, and viewer questions from
our comments); compare the three post slots (13:00 / 18:00 / 21:00) by median views; on 3 Jan 2027 judge 3-a-day vs the 1-a-day week (views per reel AND total) and recommend 2, 3 or 4 a day to the owner (a scheduled run can not edit tasks).
Report to the owner in 5 lines.

## Jyotish Rahasya (owner, 15 Dec 2026: "make the video every morning, like Narak")
Steps 1-3 above apply, with these changes. Posting still needs the owner's yes for each video (CLAUDE.md), so no approve/publish in the run.
- FIRST: `insta-stats jyotish-rahasya` + `stats jyotish-rahasya`; add one line per Short older than 24 h to the channel's learnings.md
  (views, avg watch % of its length, shares) and use it. On 24 Dec 2026 judge the new rules (targets are in learnings.md) and tell the owner.
- style.md "Rules from 26 Dec 2026" win over everything below: two posts a day (13:00, 19:00), close-up first picture, first line ~2.5 s, own opening per reel.
  Till 1 Jan the topics come from the table in calendar.md "YEAR-END SERIES" (today's two cells), then from NEXT. Under those: "Rules from 17 Dec".
- PARKED calendar rows do not count as waiting. Four finished videos waiting for approval -> make no more, remind the owner.
- Topic after the year-end table = first open row under NEXT in `channels/jyotish-rahasya/calendar.md`. Read style.md, voice.yaml, learnings.md, and use
  p01-rahu-ketu (short.json, prompts.json, release/meta.json) as the model.
- Graha stories only (not home-object, festival or rashi reels): thriller with the graha as a CHARACTER, hook in second 1, twist near the end, facts only from research.md. Ending max 2.5 s:
  "ऐसी और कहानियों के लिए… लाइक और फ़ॉलो कीजिए"; next calendar row only on the end card. Length: style.md rule 3. Follow style.md "Pace and punch".
- short.json keeps `"music": "none"`, `"xfade": 0.45` with per-line transitions (style.md "Transitions"), the s02 `voice_fx` (no echo), and `whoosh` on key cuts. Never add background music.
- Gemini is the 55 account (/u/0/): image chat and voice chat links are in style.md and voice.yaml. New character -> character sheet first.
  Voice needs Task mode. Pictures + voice in ONE zip through Claude in
  Chrome and a fresh tab (`gemini-web` -> "Saving files with nobody at the laptop"). Never ask the owner to click Save.
- Line times: faster-whisper words + `audio.silences`, then `times_fixed`. Check every image, the transcript, loudness and end frames.
- release/meta.json with title, description (sources + AI note), tags, insta_caption, pinned_comment, contains_synthetic_media true.
- Commit text/json and push to main. Send the owner a small phone copy and ask for a yes for each video, naming its slot: the next free 13:00 or 19:00 IST
  (owner 25 Dec: two videos a day; one video per slot).
- After his yes in that chat: publish_at = 07:30:00Z (13:00 IST) or 13:30:00Z (19:00 IST) of its slot (his yes must come 30 min before it, else the next free slot), `approve --by Chaitanya`,
  `publish-short --only youtube --yes`, mp4 on the `reels` branch, and a one-time task at the same time for the Reel + comments
  (model: scheduled task `jyotish-p01-insta-7pm`). Then tick the row and commit published.json.
