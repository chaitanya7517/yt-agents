---
name: publish-episode
description: Publish an approved episode to YouTube (or schedule it). Use when the owner says post / upload / publish / schedule a finished video.
---
# Publish an episode

1. Check `release/APPROVED` exists. If not, show the owner the video and ask them to approve first.
2. `python -m ytagents yt-check <channel>` - the channel name must match.
3. Show the owner: channel, title, first lines of description, thumbnail, privacy or schedule time. Wait for a clear "yes".
   - Schedule: set `meta.publish_at` in episode.json as UTC, e.g. `2026-12-06T13:30:00Z` (= 7 pm IST), run `meta`.
4. `python -m ytagents publish <channel> <episode> --privacy public` (or private/unlisted).
5. Reply with the link, privacy YouTube shows, and whether the thumbnail was set.
   Thumbnail failed -> the channel must be phone-verified at youtube.com/verify.
6. Publishing also records the episode in `channels/<channel>/series.yaml` and posts the next-episode poll as a comment
   (`poll-comment` re-posts it). Tell the owner to PIN that comment in Studio -> Comments (the API cannot pin).
7. Commit `episode.json`, `release/published.json` and `channels/<channel>/series.yaml`.

Quota: ~6 uploads per day for ALL channels together.
