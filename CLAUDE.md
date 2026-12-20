# yt-agents - instructions for Claude

This repo produces and publishes YouTube videos for several channels with a team of agents.
Owner: Chaitanya (QA/SDET engineer). Helper: Sakshi (new to laptops; talk to her in simple Hindi/Marathi).

- **New chat / new session: get the latest code before any other work.** Run `git pull --ff-only` on `main`, then start.
  If it fails (local changes or different commits), do not reset, stash or delete anything: tell the owner what is different and ask.
  In a chat that was left open for long, pull again before starting a new episode.
- Then read `docs/HANDOFF.md` (channels, state, token rules).

## How work is organised
- `channels/<slug>/` - one folder per channel: profile.yaml, style.md, voice.yaml, references.md, learnings.md, analytics/.
- `episodes/<channel>/<episode>/episode.json` - single source of truth for one video (paragraphs with timings, chapters, overlays, images, shots, thumbnail, meta).
- `ytagents/` - Python tools; `python -m ytagents --help` lists every step.
- `.claude/agents/` - the agents (research, reference-style, script, image, voice, editor, thumbnail, qa, publisher, analytics).
- `.claude/skills/` - workflows: new-channel, make-episode, publish-episode, weekly-review.
- `prompts/` - instructions used by the Gemini-powered steps (same rules as the agents).

## Rules
- Secrets live only in `.env` (local) or GitHub Secrets. Never print, commit or ask for them in chat.
- A human must run `approve` before `publish`. Always confirm channel + title + privacy before uploading.
  Exception (owner, 13 Dec 2026): untold-narak Shorts run on autopilot - the 07:30 daily run approves and schedules them
  itself after QA PASS (see `daily-run`). Long videos and every other channel still need the owner.
  Exception 2 (owner, 20 Dec 2026): Bino Kids Studio (`tinyverse-studio`) Shorts also run on autopilot - the 09:30 task
  `bino-kids-daily` remakes one viral kids reel and posts it itself (see `channels/tinyverse-studio/workflow.md`).
- Each channel's voice, music and art style stay fixed unless the owner changes style.md.
- Media (images, audio, builds, mp4) are git-ignored; commit only text/json, thumbnails and release metadata.
- Facts only from research.md; original characters only; no copying reference videos.
- Long ffmpeg renders: run in the foreground with a long timeout (background jobs can be killed).
- Devanagari subtitles: keep ASS Spacing = 0 and render with shaping=complex.

## Images via Antigravity (Gemini)
- Claude writes `episodes/<ch>/<ep>/images.json` (key + prompt) and pushes. On the laptop, Antigravity (`GEMINI.md`,
  `/make-images`) creates the missing PNGs in `episodes/<ch>/<ep>/images/` and writes `_done.txt`.
- Claude reads those PNGs from the laptop folder (device bridge), checks them, then does voice + video.
