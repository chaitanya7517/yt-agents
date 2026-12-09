---
name: make-episode
description: Produce a full episode for a channel end-to-end (research, script, images, voice, edit, thumbnail, QA) and hand it to the owner for approval. Use for "make a video / naya episode / next episode".
---
# Make an episode

Episode slug: `epNN-short-english-words` (look at `episodes/<channel>/` for the next number).

| Step | Agent | Command |
|---|---|---|
| 0 | — | `python -m ytagents series <ch> --count-votes` → last episode, its poll winner = usually this episode's topic |
| 0b | — | `python -m ytagents inbox start <ch> <ep>` → fresh inbox; Gemini downloads are auto-saved (see gemini-web skill) |
| 1 | research | `python -m ytagents research <ch> <ep> --topic "..."` |
| 2 | script | `python -m ytagents script <ch> <ep>` -> **owner approves titles + first paragraphs** |
| 3 | image | Gemini web app: follow `.claude/skills/gemini-web` (or `python -m ytagents images <ch> <ep>`), then look at every image |
| 4 | voice | `python -m ytagents voice <ch> <ep>` then `align` |
| 5 | editor | `music`, `subs`, `render` |
| 6 | thumbnail | `thumbnail`, `meta` |
| 7 | qa | `qa` -> fix -> re-run until PASS |
| 8 | owner | watches `output/<ep>.mp4`, then `approve --by <name>` |

`python -m ytagents status <ch> <ep>` shows progress. `make <ch> <ep> --from <step>` runs everything from a step.

Series rules (style.md): 10-15 s recap of the last episode at the start, one warm "new series - like/share/subscribe" ask mid-video,
2-option poll for the next episode at the end (poll_card on screen + series.next_poll in episode.json).

Rules: keep the channel's voice, music and art style fixed; follow `learnings.md`; long renders run in the foreground with a long timeout; never publish from this skill.
Deliver: the video, the chosen thumbnail + the alternatives, title and the QA summary.

Owner checklist (Ep2 lessons): one unique image per paragraph · 3-4 Veo motion clips · animated CTA card + end
screen (`cta`) · collage thumbnail with young characters · no background music · storybook style.
Channels with `video.style: living` (e.g. dadi-ki-kahaniyan): every image shot is rendered as a living painting automatically (ytagents/living.py) - keep that, it is the owner's chosen format.
