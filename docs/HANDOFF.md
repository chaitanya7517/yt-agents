# Handoff - start of a new chat (read this first)

**Step 0: `git pull --ff-only` (latest code), then read on.** If it fails, ask the owner; never reset or delete local work.

Owner: Chaitanya. Talk in Hindi/Hinglish. Repo: github.com/chaitanya7517/yt-agents (public).
Laptop: Windows, repo at `C:\Users\chaitanya nalawade\yt-agents`; owner runs commands (no shell for Claude there).
Secrets only in the laptop `.env` - never ask for, print or commit tokens. Owner approves before every post.
FitXray 3D (24 Dec 2026): generic gym/diet 3D Reels channel (`channels/fitxray-3d`, episodes a001/a002 ready, not posted).
AYAS Health AI is the first sponsor on the end card; accounts @fitxray3d still to be created by the owner.
Disk cleanup (24 Dec 2026): `python -m ytagents clean-posted [--yes]` deletes images/, audio/, build/, output/, clips/
of episodes whose release/published.json shows YouTube + Instagram (or any post 2+ days old). `publish-short` runs it
itself once both are posted; every daily run starts with it. Git-tracked files, text, brand/ and style_refs/ are never touched.
GPT (23 Dec 2026): `ytagents/gpt.py` calls gpt-6.2-astra on the owner's Azure endpoint (key `OPENAI_API_KEY`, Azure-only).
`gpt.text()` / `gpt.json_answer()` work like `llm.text()` / `llm.json_answer()`; test with `python -m ytagents gpt-check`.

## The 3 channels (state on 9 Dec 2026)
| Channel | Where | Format | Voice | Last post |
|---|---|---|---|---|
| untold-narak ("Untold Story of Narak" + IG @untold.narak) | YouTube Shorts + Instagram Reels | 45 s, 9:16, "भोला की यमलोक यात्रा" cartoon cast, word captions | Gemini Puck (slower) | S006 vaitarani-roti: youtube.com/shorts/CQWSFLXEacg , instagram.com/reel/Dg2aiC-SnqF/ |
| old-india "मिट्टी के किस्से" (@MittiKeKisseHindi) | YouTube | 5-6 min, FAST living paintings | Gemini Charon | Ep5 youtu.be/2cjzKoR2orM (poll comment: owner pins) |
| dadi-ki-kahaniyan (@DadiKiKahaniyanSleep) | YouTube | 12 min bedtime, slow living paintings | Gemini (Dadi chat) | Ep1 youtu.be/gFW9IJsfXlM |
| jyotish-rahasya "ज्योतिष रहस्य" (@grahonkerahasya, 55 account, created 14 Dec) | YouTube Shorts + Instagram Reels (@jyotish__rahasya, Meta Business system-user token, never expires; app TinyVerse Publisher in portfolio TinyVerse Studio) | ~48 s graha thriller with a character, Gemini images (chat 0f6f45ee015c6768) + smooth mode (xfade, Gemini music, whooshes, voice_fx) | Gemini Algenib (chat 6463e80b826f43c5) | p01 rahu-ketu: YouTube 6InEhFSdLTc scheduled 15 Dec 19:00 IST; Instagram by one-time task jyotish-p01-insta-7pm. No background music (owner). |

**Bino Kids Studio** (was TinyVerse Studio; folder `tinyverse-studio`, @BinoKidsStudio, renamed by owner Dec 2026; kids Shorts AUTOPILOT since 20 Dec: daily 09:30 task bino-kids-daily remakes one viral kids reel, see channels/tinyverse-studio/workflow.md; older note:
uploads and analyses. Channel created and connected 10 Dec 2026.

Plan: Untold Narak 1 Short/day; Mitti 2/week; Dadi 1-2/week. Each channel: `channels/<ch>/style.md`, `voice.yaml`, `learnings.md`.

## Daily schedule (Claude app on the laptop -> "Scheduled")
Narak every day 10:00, Mitti Mon/Wed/Fri 14:30, Dadi Tue/Thu/Sat 17:00. Each run follows `.claude/skills/daily-run` and stops at a
finished video; the owner approves and posts. A run skips its channel while older work of that channel is not merged into main.

## How a video is made
- Images + voice: Gemini Pro web app in the owner's built-in browser -> `.claude/skills/gemini-web` (scripts + failure table).
- Saving the files is automatic on the laptop: `inbox start <ch> <ep>`, then `scripts/auto-save.bat` (details: gemini-web skill).
- Shorts: `python -m ytagents short <ch> <ep>` (short.json + audio/voice.wav + images/) -> `output/short.mp4`.
  Owner: `approve ... --by Chaitanya`, then `publish-short <ch> <ep>` (YouTube + Instagram; IG link = repo `reels` branch).
- Long videos: `make-episode` skill (living paintings, render.py).

## Token rules (owner asked for these)
- Cost = context size x number of model turns. Keep both small:
  - one chat per task (new Short / new episode), read only the files needed;
  - routine work in code (in-page loops, one command), the model only for judgment (script, facts, checking);
  - come back only at the end or on a failure; poll rarely; no full folder listings; few screenshots.
- Next improvement: one program for the whole Gemini step (send all prompts, wait, download, stage) that reports only at the end.

## Open items
- Untold Narak S006 vaitarani-roti published 12 Dec 19:00: youtube.com/shorts/CQWSFLXEacg , instagram.com/reel/Dg2aiC-SnqF/ .
  D01 sachcha-dost (new series 'दोस्ती की बात', test) published 12 Dec 21:46: youtube.com/shorts/IPG0b-xgdJg , instagram.com/reel/Dg2tn-WgAgP/ .
  S007 maa-ki-roti waits for the owner's review (v2: first 2 lines at natural speed; tests open loop + reveal pauses).
  Next: S008 - why the boat stopped: ch. II v.67 (boat only for one's OWN cow gift); mother's food reached him, crossing needs his own merit.
  Gemini for Narak = 84 account at /u/1/. Owner's plan: 1 Bhola video a day, test Shorts only now and then. How we make a Narak Short now: `channels/untold-narak/workflow.md`.
  Around 14 Dec: compare S004 with S001-S003 (share line) and with T01 adalat-chappal (hook test: youtube.com/shorts/Ld_X7Le_HAI , instagram.com/reel/DgxlFryh3Gu).
- Later: move publish to GitHub Actions (phone button); maybe Gemini API for voice (~Rs 1/Short).
