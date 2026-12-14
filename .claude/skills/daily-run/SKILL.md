---
name: daily-run
description: Unattended daily production of ONE episode for ONE channel, up to a finished video waiting for the owner's approval. Used by the scheduled tasks (Narak, Mitti, Dadi); also for "aaj ka run karo" / "run today's episode".
---
# Daily run (one channel, one episode, stops before posting)

| Channel | Days | Start |
|---|---|---|
| untold-narak | every day | 07:30 (AUTOPILOT, see end) |
| old-india (Mitti) | Mon, Wed, Fri | 14:30 |
| dadi-ki-kahaniyan | Tue, Thu, Sat | 17:00 |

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
4. Free space on C: at least 10 GB.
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

## Untold Narak AUTOPILOT (owner, 13 Dec 2026: "pura automate, mujhe interfere nahi karna")
For untold-narak only, steps 3 changes: the run DOES post, one Short per day, at 13:00 IST on YouTube and Instagram (owner 14 Dec: 1 PM instead of 7 PM).
Order of the 07:30 run:
1. Checks as above (pull, other work, space, Gemini). Step 1.3 does not apply to Narak.
2. **Today's post first** (so a failed production never leaves a day empty): take the first line of
   `channels/untold-narak/queue.txt`. Its `output/short.mp4` must exist and QA must PASS.
   - No `release/meta.json` -> write it like S011's (title with emoji + #shorts, description with the L01 link
     https://youtu.be/AJBlmiLOfBM, source line, "चित्र और आवाज़ AI से बनाए गए हैं।", insta_caption with "लिंक बायो में और कमेंट में",
     pinned_comment). `publish_at` = today 07:30:00Z (13:00 IST). If it is already past 13:00 IST, use tomorrow.
   - `python -m ytagents approve untold-narak <ep> --by autopilot`, then
     `python -m ytagents publish-short untold-narak <ep> --only youtube --yes` (YouTube holds it private until 13:00).
   - Put the mp4 on the `reels` branch as `untold-narak/<ep>.mp4` (as earlier Shorts) so Instagram can fetch it.
   - Post the pinned_comment text as a comment on the YouTube Short (API can not pin; fine).
   - Remove the line from queue.txt, append `<ep> <date>` to `channels/untold-narak/posted.txt`. Commit + push to main.
   - Queue empty -> make today's new Short first (step 3), then post it the same way.
3. **Make tomorrow's Short** (new format in style.md "Shorts format from S012"): topic = first open row of
   `channels/untold-narak/calendar.md` (tick it), its search phrase in the title and first caption line; 10 titles per
   `prompts/titles.md`, best one wins. Next number, research.md, short.json with
   18-24 short lines, images + voice via `gemini-web`, `python -m ytagents short`, QA until PASS. Append the slug to queue.txt.
   Commit text/json + push. QA fails twice -> do not queue it; report.
4. Report in simple Hinglish (the owner will read it later, do not wait): what is scheduled tonight (title, link), what was made
   for tomorrow, anything the owner must do (login only). Send the short preview file.

## 13:00 IST Instagram run (separate scheduled task)
Instagram's API can not schedule. At the 13:00 run, in the main folder:
`python -m ytagents publish-short untold-narak <today's ep from posted.txt> --only insta --yes`, then comment the
pinned_comment text (without the URL; "लिंक बायो में") on the Reel.
Also post the YouTube pinned_comment now if the morning run could not (YouTube refuses comments on a still-private
scheduled video: 'insufficient permissions'; seen 14 Dec on S008). Then commit release/published.json and push.
Token/login error -> report it and stop; never enter a password.
