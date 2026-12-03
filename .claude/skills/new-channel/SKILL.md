---
name: new-channel
description: Set up a new YouTube channel in this repo - profile, style from reference videos, voice, token - and make a 30-second pilot. Use when the owner says "new channel", "naya channel" or gives reference videos for a new topic.
---
# New channel

1. Ask for (if missing): channel topic, language, target audience, 2-3 reference video links and what they like in each, preferred voice (male/female, calm/energetic).
2. `python -m ytagents new-channel <slug>` (slug: lowercase-with-dashes).
3. Fill `channels/<slug>/references.md`, then use the **reference-style** agent to write `style.md`, `profile.yaml` (`image_style`, `video`, `music`, `default_tags`, `description_footer`) and `voice.yaml`.
4. Set `youtube.token_secret` to `YT_TOKEN_<SLUG_IN_CAPS>`. Tell the owner to run `python -m ytagents yt-login <slug>` on their laptop and add the token to `.env` and GitHub Secrets. Never ask them to paste the token in chat.
5. Pilot: a 30-60 s episode `pilot` (research -> script with `--minutes 0.75` -> make). Send the owner the video and the thumbnail. Only after "approved" is the style locked.
6. Commit the channel folder (no media, no secrets).

Each channel must have genuinely different content; never reuse another channel's video or script.
