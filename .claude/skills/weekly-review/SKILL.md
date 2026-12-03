---
name: weekly-review
description: Weekly channel health check - stats, retention, comments, lessons into learnings.md and next topics. Use for "how are videos doing", "report", or the weekly schedule.
---
# Weekly review

For each channel in `channels/` (skip `_template`) that has a token:
1. `python -m ytagents review <channel>` (also counts the poll votes "1"/"2" in the last episode's comments into series.yaml).
2. Read the new section in `learnings.md`; trim duplicates so the file stays short.
3. Message the owner (simple Hindi or English): subscribers and views this week, best and weakest video with
   average % watched, 3 changes for the next episode, 3 next topic ideas from comments, and the poll result (which option won, how many votes).
4. Commit `channels/*/analytics/` and `learnings.md`.
