---
name: connect-youtube
description: Create a YouTube channel and connect it to this repo (token, channel id, logo, banner, description) so the agents can publish. Use for "naya channel YouTube par banao", "connect channel", "token banao", or when publish/yt-check says a token is missing or wrong.
---
# Connect a YouTube channel

Goal: `python -m ytagents yt-check <channel>` prints `OK: connected to '<name>'`.
Secrets (client secret, refresh tokens) are only ever written to `.env` / GitHub Secrets by the tools - never shown, pasted or asked for in chat.

## 0. One-time per Google account (skip if `.env` already has YT_CLIENT_ID)
Google Cloud project with YouTube Data API v3 + YouTube Analytics API, OAuth consent "In production",
Desktop OAuth client -> `client_secret_*.json` in Downloads. Exact clicks: `docs/youtube-setup.md`.
With a browser tool you can do it yourself; the owner must tick the Google API data policy checkbox,
accept any terms, and click **Download JSON** (the secret is shown only once).

## 1. Create the channel (browser)
1. Signed in as the channel's Google account, open https://www.youtube.com/account -> "Create a channel".
2. Fill **Name** (from `profile.yaml` name) and **Handle** (try `@NameHindi`, `@Name1` if taken - wait for the green tick).
3. The **Create channel** button accepts YouTube's Terms -> ask the owner to click it.
4. Phone verification for custom thumbnails / long videos: owner opens https://www.youtube.com/verify.

## 2. Connect (owner's laptop, inside the repo folder)
```
python -m ytagents connect <channel>
```
One command: imports the OAuth client from Downloads if needed, names the token `YT_TOKEN_<SLUG>`,
opens Google sign-in (owner picks the account AND the channel; "unverified app" -> Advanced -> Go to yt-agents -> select all -> Continue),
saves the token to `.env`, verifies the channel and writes `channel_id` + `handle` into `profile.yaml`,
and stores the GitHub Actions secret when `gh` is logged in.
If you cannot run commands on the owner's computer, give them exactly that line and ask for the output
(tell them never to send lines containing a token).
Then: `git add channels && git commit -m "connect <channel>" && git push`.

## 3. Branding (browser, YouTube Studio -> Customisation)
- Make `channels/<channel>/brand/logo_800.jpg` (800x800, a face or symbol, no small text) and
  `banner_2560x1440.jpg` (title + one tagline inside the centre 1546x423 safe area) with ffmpeg + libass like the thumbnail tool.
- Put both files somewhere on the owner's computer; the file picker must be used by the owner (Upload -> choose file -> Done).
- Fill the description yourself (2-3 short paragraphs: what, how often, AI-image disclosure), then owner or you click **Publish**.

## Troubleshooting
| Message | Fix |
|---|---|
| `No client_secret_*.json in Downloads` | Do step 0, or `connect <ch> --client-json <path>` |
| `access_denied` / app blocked | Consent screen still "Testing": publish it, or add the account as a test user |
| `invalid_grant` later | Token revoked/expired -> `connect <ch> --force` |
| `You picked '<other channel>'` | `connect <ch> --force` and choose the right channel |
| No refresh token | Remove yt-agents at myaccount.google.com/permissions, run again |
| thumbnail not set (403) | Channel not phone-verified |
