---
name: gemini-web
description: Make images or voice audio in the owner's Gemini Pro web app (built-in browser on the laptop) and bring the files into the workspace. Use for every image/voice step of any channel.
---

# Gemini web (images + voice) - the tested way

Gemini runs in the owner's logged-in **built-in browser on the laptop** (Pro account: `/u/0/` since 10 Dec 2026; the number follows sign-in order, so if the chat does not open or shows "Upgrade", try `/u/1/`), not in the cloud.
The laptop + Claude desktop app must be open. Files land in `C:\Users\chaitanya nalawade\Downloads`.

## Auto-save (laptop) - do this first for every new episode
- `python -m ytagents inbox start <ch> <ep>` -> makes it the channel's current episode and empties `inbox/<ch>/`
  (the old files stay in their episode folder). Files already downloaded: add `--since-hours 5`.
- Saving: `python -m ytagents inbox collect` (once) or the owner leaves `scripts/auto-save.bat` open (continuous).
  Downloads -> `episodes/<ch>/<ep>/images|audio` (+ the same files in `inbox/<ch>/`). Downloads is never changed.
- File names decide the episode: use the exact key from prompts.json, or start with the episode number (`ep06_`, `E6_`, `S002_`).
  If two channels are on the same number (both ep07), `ep07_part1.wav` is skipped, not guessed: add the file to the right inbox by hand.
- `python -m ytagents inbox status` lists what is missing. Shorts: the newest `S002_*.wav` also becomes `audio/voice.wav`.
- Long videos: the parts are saved separately; joining them to voice.wav is still step 5 below.

## Which chat
Use the chat listed in the channel's `voice.yaml` (voice) or `style.md` (images) - same chat = same voice / same faces.
| Channel | Voice chat | Image chat |
|---|---|---|
| untold-narak | cf7814a3e2fe4eb6 (Puck, slower) | 3a15d03fa5f3a0de (Bhola cast sheet) |
| old-india | f7dd131286bf92da (Charon) | 9fc4b29695dd5a91 |
| dadi-ki-kahaniyan | 0aea2c819ce4b1f2 | 41dbf388b05393c8 |
URL: `https://gemini.google.com/u/0/app/<id>`. New voice samples: a NEW chat in **Task** mode.

## Send one prompt (voice or a single image)
javascript tool on the Gemini tab (wait ~3 s after navigate - the editor is null while loading):
```js
const ed=document.querySelector('rich-textarea .ql-editor'); ed.focus(); document.execCommand('insertText',false,TEXT);
await new Promise(r=>setTimeout(r,800)); document.querySelector('button[aria-label="Send message"]')?.click();
```
Long text: paste it inline in the JS (page CSP blocks fetch from GitHub).
Wait with `sleep 60-110` in Bash (not many screenshots), then read only the last answer:
`[...document.querySelectorAll('model-response')].pop().innerText.slice(-400)`.

## Many images
Use `image_loop.js` (this folder): put the prompts JSON in place of `__P__`, run it once, then poll `JSON.stringify(window.__p)`
every ~2 min. It retries a lost Send, detects refusals, saves `NAME.png` to Downloads via canvas.
Prompt rules: start "Image banao:", add the channel suffix (same style + same characters + 9:16 + no text).
**Blocked downloads (seen 12 Dec):** after a few quick downloads the browser pane silently blocks the rest (only the owner sees
"Allow"). Do not save images one by one: when all are done, put every image (canvas -> PNG blob) into ONE store-only zip in the
page and download that one file, then unzip. See `channels/untold-narak/workflow.md` step 3 for the details.

## Saving files with nobody at the laptop (15 Dec 2026, tested) - USE THIS FIRST, never ask the owner for a Save click
Owner, 15 Dec: "ye dobara nahi hona chahiye, file aap hi download karoge."
- Work in **Claude in Chrome** (owner's Brave), not the built-in pane. `gemini.google.com/u/1/app` = 55 account (Ultra); check the label.
- Brave lets a page download ONE file per tab without asking, then silently blocks. So: one zip = one fresh tab. Code: `zip_tab.js`.
- The file arrives complete in Downloads as `<uuid>.tmp`; `grab_zip.py <size> <episode folder>` finds it by size, checks it and puts
  PNGs in images/, WAVs in audio/. Close the fresh tab afterwards.
- Do not reload the image tab before the zip is saved: the pictures live only in that page.

## Images without any download (15 Dec 2026, worked for r004) - only if the way above fails
Why downloads stick: the built-in browser opens a Windows Save window for every file; Claude may not click it and the app has no
setting for it. In Claude in Chrome (owner's own browser) files stayed `<uuid>.tmp` or did not arrive at all.
1. Claude in Chrome -> `gemini.google.com/u/1/app` = 55 account (Ultra). The 84 account (chai couple chat) is not signed in there; `/u/2/` is
   Sakshi's, do not use. New chat: attach a reference picture with `file_upload` on the image file input (the one whose accept has "image").
2. Run the image loop, but keep the PNG blobs in `window.__p.blobs[name]` instead of downloading.
3. Run `page_tiles.js`, then batch: `__tile(k,q)` + screenshot for q=0..3 (4 per picture). Each result names the saved jpg.
4. `python join_tiles.py out.png t0 t1 t2 t3 <box width / page width>` -> 1564x2776 picture, seams not visible.
Cost: 4 screenshots per picture, so for many pictures (more than ~6) still ask the owner for one Save click on a zip.

## Voice (narration) - step by step
1. Read the channel's `voice.yaml`: chat id + `prompt` (keeps the SAME voice, pace, style). Never switch chats.
2. Script text: for Shorts the whole script; for long videos split by `part_chars` (~2000 chars) at paragraph ends
   (`ytagents.voice.split_text`) and do one part at a time. Ask Gemini to name the file (`S002_final`, `ep06_part1`).
3. Run `voice_send.js` (fill `__PROMPT__`, `__SCRIPT__`), then `sleep 60` and run `voice_wait.js` until READY
   (Shorts ~1-2 min, a 2000-char part ~3 min). REFUSED -> reword the sensitive words, send again.
4. Download: `find` "Download track" -> click the LAST ref with a real click (browser_batch left_click). JS `.click()` does NOT download.
5. Stage `Downloads\<name>.wav` (24 kHz mono WAV) -> copy to `episodes/<ch>/<ep>/audio/voice.wav`
   (long videos: join parts with `ytagents.voice.join_wavs(..., pause=gap)`).
6. Check: ffprobe duration; Shorts should be 30-50 s. Send the owner an mp3 only for a NEW voice or a big change.
7. Line timings: `ytagents short` aligns lines to pauses; check `times` (a 1 s line = wrong split) and fix by hand in
   `short.json` -> `times_fixed` using `audio.silences(..., -38, 0.12)`.
Background sound is NOT from Gemini: Shorts get a soft generated drone in `ytagents/shorts.py`; long videos have no music.

## Bring files into the workspace (cheap)
- Stage the exact names: `device_stage_files ["...\\Downloads\\S01_X.png", ...]` - max ~4 big PNGs per call (wall-clock timeout); just call again for the rest.
- Do NOT list the whole Downloads folder (huge output). List only if a name is unknown.
- `does not exist` right after a click: wait 5-10 s and retry.
- Pane hidden -> file may stay `<uuid>.tmp`: then list Downloads once, match by size/mtime (WAV bytes ~ 48000 x seconds), stage the .tmp.
  `inbox collect` skips `.tmp`: copy them by hand in time order = order of `window.__p.log` (check the PNG/RIFF header), worked for S003.
- Check: contact sheet (ffmpeg xstack) for images; ffprobe duration for audio.

## Known failures -> fix (add a row whenever a new one is solved)
| Symptom | Cause | Fix |
|---|---|---|
| "Main ismein aapki madad nahin kar sakta" | refused word (cremation fire) | replace "jalti chita" -> "door diyon ki roshni, halka dhuan"; retry once |
| Refusal on people + weapon / crowd scene | violence or real-crowd filter | remove weapon (lathi), make crowd small/blurred, cartoon style |
| India map with borders | wrong borders risk | never ask for maps; use a symbolic landscape |
| Nothing happens after Send | first click lost | click Send again (loop does this) |
| `Cannot read properties of null (reading 'focus')` | page still loading | wait 3 s, retry |
| `Failed to fetch` from page JS | page CSP | inline the data in the script |
| Loop stopped mid-way | `preview_start`/navigate reused the Gemini tab | never open other pages in that tab while a loop runs; re-run only missing names |
| canvas `toBlob` throws (tainted) | cross-origin image | click "Download full-sized image" instead |
| Voice sounds AI/dramatic | prompt too theatrical | ask "sahaj, baatcheet jaisi, koi drama nahi"; owner judges by ear |
| Audio too long for a Short | slow voice + many "..." | ask same voice ~15% faster, or fewer "..." |

## Token savers
- Poll with short JS reads, not screenshots; screenshot only when a read is confusing.
- Reuse `image_loop.js`; do not rewrite the loop.
- One staging call per 3-4 files; never stage what you already have in `/mnt/user-data/uploads/Downloads/`.
