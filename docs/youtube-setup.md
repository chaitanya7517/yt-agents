# YouTube connection (one time)

## 1. Channel
1. Sign in to youtube.com with the channel's Google account → profile → **Create a channel** (name, handle, picture).
2. **youtube.com/verify** → verify with a phone number (custom thumbnails, videos > 15 min).

## 2. Google Cloud project (console.cloud.google.com, same Google account is easiest)
1. Project chooser → **New project** → `yt-agents`.
2. **APIs & Services → Library** → enable **YouTube Data API v3** and **YouTube Analytics API**.
3. **Google Auth Platform → Branding**: app name `yt-agents`, your email → Save.
4. **Audience**: External → **Publish app** (In production). In "Testing", refresh tokens expire after 7 days.
5. **Clients → Create client → Desktop app** → Create. Copy Client ID and Client secret into `.env`
   (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`). Never commit or share them.

## 3. Token per channel
```
python -m ytagents yt-login old-india
```
The browser opens → choose the account → **choose the channel** → "Google hasn't verified this app" → Advanced → Go to yt-agents → Allow.
The terminal prints `YT_TOKEN_OLD_INDIA=...` → paste it into `.env` (and GitHub Secrets for Actions).

```
python -m ytagents yt-check old-india     # prints the channel name and id
```
Put the printed channel id into `channels/old-india/profile.yaml` → `youtube.channel_id`, so uploads can never go to the wrong channel.

## Many channels
One Google account can own many channels (Brand Accounts). Each channel: own token secret name in its profile.yaml
(`youtube.token_secret`), same client id/secret. Quota is shared: ~6 uploads/day in total.
