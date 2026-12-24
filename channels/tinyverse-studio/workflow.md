# Bino Kids Studio - daily viral remake (AUTOPILOT, owner 20 Dec 2026)

Owner's motto: "whatever worked for others will also work for us." Every morning: find ONE kids reel/Short that already went
viral, make our own version with small changes, post it. No fixed character, no 30-day plan, no owner approval.
Reference the owner liked: @sweetfruitbabies26 body-parts reel (AI baby in a fruit romper, sings "this is my head... nose...
tummy... these are my feet", one moving clip per line, big yellow word-by-word captions, pastel fruit nursery, 17 s + 4 s end).

## 1. Research (15 min max)
1. Instagram (Claude in Chrome, owner is signed in): for each account in `seed_accounts.txt` open
   `instagram.com/<account>/reels/` and read the grid with JS (`a[href*="/reel/"]` -> href + view count).
   Viral = views >= 5x that account's median AND >= 200k. Add good new kids accounts you meet (suggested / tagged) to the file.
2. YouTube: `python -m ytagents outliers tinyverse-studio --query "<q>" --shorts --per 30 --min-lift 5` with 2 queries from:
   baby song shorts, toddler learning shorts, nursery rhymes shorts, learn colors kids shorts, kids songs animals shorts.
3. Pick the best candidate not in `posted.txt` (same idea may come back after 30 days). Note why it won (views, lift).
   Open it, look at 6-8 frames and listen: what is the hook, the song/sound, the look, the length, the caption style.

## 2. Our version = same idea, small changes (never a copy)
Keep: the idea/topic, the format, the length, the pacing, the caption style, the mood of the sound.
Change: our own lyrics (same pattern, new words), our own character + colors + setting, our own pictures/clips and song.
Never: download/re-upload their video, use their audio, their character, their name or their exact lyrics; no real
children's faces. (YouTube removes "reused"/copied content from monetization; Instagram mutes copied audio.)

## 3. Make (episode `k0NN-<slug>`, next number)
1. Song: Gemini (55 account, `gemini.google.com/u/1/app`) -> `+` -> **Create music** (Length ~30 s, Vocals on, kids/children genre),
   cute child singer, our lyrics. Save the track as `audio/song.mp3` (fetch the response's audio src, zip_tab way in gemini-web).
   Check the input shows the "Deselect Music" chip before sending (a stray click removes it and Gemini only writes text).
   Song arrives as an mp4 (picture + audio): `ffmpeg -i song.mp4 -vn audio/song.mp3`. Songs have a ~7 s intro: set song_start.
   "Temporary technical issue" / "encountering an error" -> retry in a NEW chat with Create music selected again; still failing -> use Veo clips' own
   sound (ask Veo for the singing line in each clip) or an instrumental from `k001-rainbow-colors/build/audio.py`.
2. Pictures: Gemini images in ONE chat (same look all through), 9:16, no text. Motion: Gemini **Create video** (Veo, Portrait 9:16)
   for the 3-5 most important lines (55 account = Ultra; attach our own picture with `file_upload` on the `image/*,video/*` input
   = same character; several Veo tabs can run at once, pass blobs to the image tab with BroadcastChannel), images with slow zoom for the rest. Files: `clips/*.mp4`, `images/*.png`.
3. `python channels/tinyverse-studio/tools/remake.py words <ep>` -> word times of the song; write `spec.json` (shots start on the
   line starts, captions "words", fix_words for whisper mistakes) -> `remake.py render <ep>` -> look at `build/sheet.png`
   and the first 3 s: hook in second 1, captions readable, nothing hidden by the Shorts buttons (keep captions y 1150-1300).
4. QA by eye: no extra fingers/odd faces, words spelled right, audio not clipped, 15-35 s.

## 4. Post (no approval needed)
1. `release/meta.json`: English title "<hook> 🎵 <topic> for Kids #shorts", description (what kids learn, "Made with AI-generated
   visuals and music."), tags, `category_id` "27", `made_for_kids` true, `contains_synthetic_media` true, `privacy` "public",
   `publish_at` = today 12:00:00Z (17:30 IST); if already past, post now (no publish_at).
2. `python -m ytagents approve tinyverse-studio <ep> --by autopilot` then
   `python -m ytagents publish-short tinyverse-studio <ep> --only youtube --yes`.
3. Append `<ep> <date> <source link> <source views>` to `posted.txt`; commit text/json (spec.json, words.json, meta, published.json,
   posted.txt, seed_accounts.txt) and push to main.
4. Report in simple Hinglish: what went viral (link + views), what we changed, our title + link.
