# Learnings - Old India
The Analytics agent adds a dated section here after each review.

## Before launch (owner feedback, Nov 2026)
- Natural voice beats pitched-down voice.
- Fewer green fields; warm golden village look.
- Viewers liked 3D animated style more than storybook style (owner's choice).

## Ep2 shaadi - owner feedback (4 Dec 2026)
- Every paragraph/context needs its OWN image. Repeating the same picture for different moments looks wrong
  (only the 10-second hook teaser may reuse later scenes). Plan ~1 image per paragraph (45+ for an 8-min video).
- Add motion: 3-4 Gemini Veo clips (8-10 s) of the big moments (varat, antarpat, pangat ...) look very good.
  Check every clip frame for anachronisms - the bidai clip had an electric pole and was dropped.
- Like/share/subscribe ask must SHOW the channel: animated card with logo + like/share/subscribe buttons
  (top of screen, never over subtitles) and an end screen with logo + previous-episode thumbnail.
- Thumbnail: collage works best - big main moment + title on the left, 4-7 small labelled tiles of the
  rituals on the right. Characters must look their age: groom/bride are YOUNG (about 20), not old.
- No background music (owner, 3 Dec). Storybook style, not 3D (owner, 3 Dec).

## Ep5 raat-bina-bijli (8 Dec 2026)
- New format: Gemini voice A (Charon) + FAST living paintings; ~5.6 min, 34 short paragraphs, 36 images.
- Overlays: use the "Title" style for key words/numbers - "Small" renders tiny in the middle of the frame.
- Gemini images: don't open another page in the image tab (preview_start can reuse it and kill the loop);
  some prompts get refused (a watchman 'tapping a lathi') -> reword neutrally ("bamboo staff").
- Never use a generated map of India (borders may be wrong) - use a symbolic landscape instead.
- Thumbnail: a big human face + fire/light on the left with the collage tiles works best; check the face is not under the title.

- Ep5 live (8 Dec 2026): https://youtu.be/2cjzKoR2orM  (Ep4 deleted by owner)

## Competitor study (9 Dec 2026) - why we get no clicks
Our numbers: Ep1 129 views (avg 1:45, 22%), Ep2 171 (1:02, 12%), Ep3 78 (1:09, 17%), Ep5 39. Ep5 poll: 0 real votes.
Winners in the niche (small channels, 25-35K subs, AI visuals):
- Itihaas Ki Kahani 100 (@itihaskikahani100): "1920 की सर्दी में लोग रजाई के बिना कैसे सोते थे?" 13M in 2 weeks, 17:48.
- Story Plug Studio (@StoryPlugStudio): same topic copied, 6.5M; "1877 का महा अकाल" 2.6M; "100 साल पहले शादियाँ" 195k.
- Most of their other videos get 1-5k: the TOPIC + THUMBNAIL decide everything.
Winning formula:
- Title: "[year ~100 yrs ago] में लोग बिना [modern thing] के [daily hardship] कैसे ...?" - grandparents' era, all-India
  (UP/Bihar/Punjab/Rajasthan), seasonal (winter in Dec). Our "सन 1850 + one Maharashtra village" feels distant.
- Thumbnail: ONE big cinematic photoreal scene (family/old man, warm lantern light), a strange object in the
  middle (straw-rope "quilt"), HUGE bold text with black outline + red banner (3-4 words: "1920 की ठंड"),
  a question line ("रज़ाई नहीं थी तो क्या करते थे?") and a red arrow at the mystery object. No collage, no thin text.
- Hook (0-75 s): "1925 की बात सोचिए। दिसंबर की रात, 2 बजे, 3-4 डिग्री..." second person ("आप एक झोपड़ी में लेटे
  हैं"), today-vs-then contrast, a burst of questions, then an OPEN LOOP: "वीडियो के आख़िर तक एक ऐसी चीज़ पता
  चलेगी..." (paid off at ~4 min), subscribe ask at ~1:15, then real numbers (1921 census: 25 crore, 85-90% villages).
- Soft background music under the whole narration ([संगीत] all through the transcript), cinematic photoreal
  frames (not storybook), 15-18 min long.

## Ep6 sardi-bina-geyser (9 Dec 2026) - first episode in the new direction
- Live: https://youtu.be/HuLehdHzLhk (9:52, photoreal, music, thumbnail B). Check click rate and retention from 11 Dec
  against Ep1-Ep5 (12-22% watched) before deciding on Ep7.
- Music: 2 original instrumental tracks (~3 min each) from the Gemini app ("Create music: ..."), crossfaded to
  audio/music.wav; volume 0.22 + ducking = about 19 dB under the voice.
- Pictures: Gemini Pro gives 2720 px; describe each person in full in every prompt; render keeps 0.9 of the frame.
- Close-up points come from the episode's focus.json (the automatic guess mistakes mud walls for skin).
- Local render needs requirements.txt + opencv-python-headless; ~45 min for 10 min of video with 5-6 jobs (YTA_JOBS).
