# yt-agents

A team of AI agents that makes and posts YouTube videos for **many channels**:
research → script → images → voice → edit → thumbnail → QA → **you approve** → publish → analytics → learnings.

First channel: **मिट्टी के किस्से** (`channels/old-india`), everyday life in old India.

```
                    ┌──────────── you (owner) ────────────┐
                    │ topic · approve script · approve video │
                    └───────────────┬───────────────────────┘
 channels/<slug>/  profile.yaml · style.md · voice.yaml · references.md · learnings.md
        │
 1 Research ─► 2 Script ─► 3 Image ─► 4 Voice ─► 5 Editor ─► 6 Thumbnail ─► 7 QA ─► ✋ approve ─► 8 Publisher
  (Gemini +     (Hindi      (Gemini    (Sarvam    (ffmpeg:     (libass     (checks +           (YouTube API)
   Search)      narration,   images,    Aditya)    Ken Burns,   Hindi text)  contact sheet)          │
                shots)       fixed style)          subs, music)                                       ▼
                                                                                   9 Analytics (weekly) ─► learnings.md
 Reference/Style agent: turns 2-3 reference videos into a channel's style (used when creating a channel)
```

| Agent | File | Tool it runs |
|---|---|---|
| Research | `.claude/agents/research.md` | `python -m ytagents research` |
| Reference / Style | `.claude/agents/reference-style.md` | writes `channels/<slug>/style.md` |
| Script | `.claude/agents/script.md` | `python -m ytagents script` |
| Image | `.claude/agents/image.md` | `python -m ytagents images` |
| Voice | `.claude/agents/voice.md` | `python -m ytagents voice`, `align` |
| Editor | `.claude/agents/editor.md` | `music`, `subs`, `render` |
| Thumbnail | `.claude/agents/thumbnail.md` | `thumbnail`, `meta` |
| QA | `.claude/agents/qa.md` | `qa` |
| Publisher | `.claude/agents/publisher.md` | `publish` (only after `approve`) |
| Analytics | `.claude/agents/analytics.md` | `stats`, `review` |

Skills (workflows for Claude): `/new-channel`, `/connect-youtube`, `/make-episode`, `/publish-episode`, `/weekly-review`.
Extra agent: `channel-setup` (creates + connects a YouTube channel).

## Setup (once, on your laptop)
1. Install **Python 3.10+**, **ffmpeg** (Windows: `winget install Gyan.FFmpeg`), **git**.
2. ```
   git clone https://github.com/chaitanya7517/yt-agents
   cd yt-agents
   pip install -r requirements.txt
   copy .env.example .env      (Mac/Linux: cp .env.example .env)
   ```
3. Fill `.env` (never commit it, never paste it in chats):
   - `GEMINI_API_KEY` from https://aistudio.google.com/apikey
   - `SARVAM_API_KEY` from https://dashboard.sarvam.ai
   - YouTube client: `python -m ytagents import-client` (reads the downloaded `client_secret_*.json` from Downloads into `.env`)
4. Per channel, one command: `python -m ytagents connect old-india` → pick the account + channel in the browser.
   It saves the token to `.env`, checks the channel, writes its id/handle into profile.yaml and (if `gh` is logged in) adds the GitHub secret.

For GitHub Actions add the same names under **Settings → Secrets and variables → Actions** (`connect` does the token one for you when the `gh` CLI is logged in). Workflows read all secrets, so a new channel needs no workflow edit.

## Make a video
```
python -m ytagents new-episode old-india ep02-shaadi-1850 --topic "सन 1850 में गाँव की शादी"
#   -> research.md, script.txt, episode.json   (read the titles + first paragraphs; edit if needed)
python -m ytagents make old-india ep02-shaadi-1850
#   -> images, voice, video, thumbnails, meta, review.md
python -m ytagents status old-india ep02-shaadi-1850
python -m ytagents approve old-india ep02-shaadi-1850 --by Chaitanya
python -m ytagents publish old-india ep02-shaadi-1850 --privacy public
```
Any step can be re-run alone (`images`, `voice`, `align`, `music`, `subs`, `render`, `thumbnail`, `meta`, `qa`),
and `make ... --from render` continues from a step. Images can also be made by hand in the Gemini app and
saved as `episodes/<ch>/<ep>/images/<KEY>.png`.

Or from GitHub: **Actions → produce-episode → Run workflow** (download the video from the run's artifacts).

## Series tracker
`channels/<slug>/series.yaml` remembers every episode: title, one-line summary, YouTube link and the
"what next?" poll with vote counts. `python -m ytagents series old-india --count-votes` shows it.
The Script agent uses it for the 10-15 s recap at the start, the mid-video "new series" ask and the end poll;
`publish` adds the episode and posts the poll as a comment (pin it in Studio); the weekly review counts the votes.

## New channel
```
python -m ytagents new-channel bhakti-katha
```
Then in Claude Code: `/new-channel` - gives 2-3 reference videos, the Reference agent writes the style, a 30 s pilot is made for your OK.
Each channel needs its own token (`YT_TOKEN_<NAME>`) and its own content - never post the same video on two channels.

## Folders
```
channels/<slug>/        profile, style, voice, references, learnings, analytics/
episodes/<ch>/<ep>/     episode.json (source of truth), script.txt, research.md, review.md,
                        images/ audio/ build/ output/  (git-ignored media)  release/ (thumbnail, meta)
ytagents/               the Python tools          prompts/   Gemini instructions per agent
.claude/agents|skills   Claude Code agents + workflows       .github/workflows   tests, weekly review, produce
```

## Limits to know
- YouTube API quota: 10,000 units/day per Google Cloud project; one upload ≈ 1,600 → about **6 uploads/day for all channels together**.
- Custom thumbnails and videos > 15 min need a **phone-verified** channel (youtube.com/verify).
- Uploads from an un-audited API project can be locked to private; check the first upload's privacy.
- Mass-produced, repetitive videos can lose monetization - keep a human review and real, different content per channel.

Font: Noto Sans Devanagari (SIL Open Font License).
