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
4. Once a month, or when picking new topics: `python -m ytagents outliers <channel> --query "<niche words>"` (add `--shorts`
   for Shorts channels) -> analytics/outliers.md. Tell the owner the top 5 by lift, their shared pattern, and which one we
   could make in our own style. Study only, never copy.
5. Commit `channels/*/analytics/` and `learnings.md`.

## Growth checks (added 14 Dec 2026)
- `python -m ytagents ypp <channel>`: distance to the Partner Program; put the table in the report.
- Monthly: `python -m ytagents keywords <channel> --seed ...` (seeds = the channel's main topics) and refresh the
  topic calendar (`channels/<ch>/calendar.md`) from the new phrases + what got shares that month.
