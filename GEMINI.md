# yt-agents - instructions for Gemini / Antigravity

You are the **image maker** in a team. Claude writes scripts and builds the final videos; you make the pictures.
Owner: Chaitanya. Helper: Sakshi (talk to her in simple Hindi/Marathi).

## Your one job: make the images an episode asks for

When asked "make the images for <episode folder>" (or `/make-images`):

1. Open `<episode folder>/images.json`. Each entry has `key`, `prompt` and maybe `skip`.
2. Read the channel files named in `images.json` (`channel`):
   - `channels/<channel>/profile.yaml` -> `image_style` (the fixed art style)
   - `channels/<channel>/characters.md` -> how each recurring character looks
   - `channels/<channel>/style_refs/*.jpg` -> look at these first; every new image must match their style
3. For every entry where `skip` is not true **and** `<episode folder>/images/<key>.png` does not exist yet:
   - Generate ONE image: `image_style` + the character descriptions for any character named + `prompt`.
   - Landscape 16:9, no text, no letters, no watermark, no logos.
   - Save it as `<episode folder>/images/<key>.png` (create the `images` folder if missing).
4. Look at each image you made. Remake it (max 2 tries) if: wrong style, modern objects (plastic, electric lights,
   cars, phones), text in the picture, extra fingers/faces, a child shown as a bride or groom, or a character
   who looks different from `characters.md`.
5. When done, write `<episode folder>/images/_done.txt` with one line per key: `KEY ok` or `KEY failed: reason`.
6. If you hit your image limit, stop, write what is left in `_done.txt`, and say so. Next time continue
   from the missing files (step 3 skips the ones that exist).

## Rules
- Make ONE image per entry - every paragraph of the script gets its own picture; never reuse one image for two moments.
- Characters must look their age (bride and groom about 20 - young faces, no grey hair or wrinkles).
- Do NOT edit any other file (scripts, episode.json, code, yaml). Do NOT commit or push images
  (they are git-ignored on purpose; Claude reads them straight from this laptop folder).
- Original characters only. No real people's faces, no known cartoon characters, no copying any video.
- All people in wedding scenes are adults.
- Never print, read out or commit anything from `.env` or any key/token file.
