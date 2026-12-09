# Style guide - Old India (मिट्टी के किस्से)

## NEW DIRECTION from Ep6 (owner, 9 Dec 2026) - overrides older rules below where they clash
Based on the competitor study in learnings.md (Itihaas Ki Kahani 100 / Story Plug Studio, 6-13M views).
- Topic frame: "100 साल पहले (1920s) लोग बिना [आज की चीज़] के [रोज़ की मुश्किल] कैसे ...?" - all-India
  village life (UP, Bihar, Punjab, Rajasthan, Maharashtra), seasonal when possible. Not "सन 1850, one village".
- Length: 10-12 minutes (~1 image per 6-8 s, FAST living paintings stay).
- Look: PHOTOREAL CINEMATIC (realistic people, film lighting, warm lantern/fire glow, mist, depth) - replaces storybook.
- Music: soft cinematic background music under the whole narration (about -20 dB under voice, follows the mood,
  royalty-free, no short repeating loop - the old tanpura loop is still banned).
- Hook (first 75 s): "1925 की बात सोचिए..." second person, exact sensory detail (time, temperature), today-vs-then
  contrast, a burst of questions, then an open loop ("वीडियो के आख़िर तक ... पता चलेगा") paid off later;
  subscribe ask ~1:15; real numbers from research (census etc.).
- Thumbnail: ONE big photoreal scene with a strange/mystery object, 3-4 HUGE words with black outline + red
  banner ("1920 की ठंड"), one question line, red arrow at the object. No collage. Readable on a phone.
- Title: question with year + "बिना X के", e.g. "100 साल पहले सर्दी में लोग बिना गीज़र के कैसे नहाते थे?"

## Format
- 7-9 minutes, one theme per episode ("a day in a village, 1850", "a wedding in 1850", "games of old India").
- Structure: hook (0-30 s) -> title card "सन ____" -> chapter preview montage -> 6-9 chapters -> warm ending + question for comments.
- Chapter cards "अध्याय N · title" (gold, top). Subscribe badge once, mid-video. End card "लाइक · शेयर · सब्सक्राइब".

## Series flow (owner's rule, 3 Dec 2026)
- Start: 10-15 s recap of the previous episode ("पिछले एपिसोड में हमने देखा...") - from channels/old-india/series.yaml.
  If viewers voted for today's topic, thank them.
- Middle (~half way): one warm, emotional ask - "ये सीरीज़ अभी-अभी शुरू हुई है... अच्छा लगे तो लाइक, परिवार के साथ शेयर और सब्सक्राइब ताकि अगला भाग न छूटे।"
- End: memory question for comments + 2-option poll for the next episode ("कमेंट में 1 या 2 लिखिए") + poll card on screen + one-line tease.
- After publishing: the poll is posted as a comment (pin it in Studio); votes are counted in the weekly review and decide the next topic.

## Hook (first 30 s)
- Start with a contrast with today ("अगर आज आपसे बिजली, मोबाइल... छीन लिया जाए").
- 2-3 quick "न ... था, फिर भी ..." lines, then one big word on screen ("कैसे?").

## Look
- Hand-drawn storybook look (ink lines + warm watercolour), same as Ep1 - owner chose it again on 3 Dec 2026
  after seeing 3D. Reference pictures: channels/old-india/style_refs/. Characters: channels/old-india/characters.md.
- Original characters only - no known cartoon characters, no real people's faces.
- Slow Ken Burns motion, new shot every 4-8 s, crossfades, soft vignette.

## Voice and music
- Sarvam "Aditya", calm, 0.9 speed, natural pitch (deeper pitch sounded unnatural).
- NO background music (owner, 3 Dec 2026: the repeating tanpura sound was distracting). Narration only.

## Words to use / avoid
- Use: simple Hindi, local words with meaning (भाकरी, ठेचा, पाटील, बलुतेदारी).
- Avoid: heavy Sanskrit/Urdu words, English, exaggerated or unverified claims.

## Video rules (from Ep2 review)
- One unique image per paragraph; never show the same picture for two different moments (hook teaser excepted).
- 3-4 motion clips per episode from Gemini Veo (shot field `"video": "NAME.mp4"`, files in `<episode>/clips/`).
  Inspect frames for modern objects (poles, wires, plastic) before using; mute their audio (render does).
- Mid-video ask + end screen use the animated CTA (`cta` block in episode.json -> ytagents/cta.py):
  card at the TOP of the frame, end screen with logo + previous episode thumbnail.
- Thumbnail = collage (`thumbnail[].tiles`, ytagents/collage.py); every person must look their real age.

## Motion format (owner, 2026-12-08): FAST living paintings
Viewers must stay glued: every shot is a living painting in FAST mode (profile `living_energy: 1.0`):
each picture is cut into ~3.5 s segments (wide -> faces/details), quick push/pan, a small punch-in at every cut,
sparks rising from fires and lamps, flickering lamps, swaying fields, depth parallax.
Add on-screen key numbers/words (overlays) for facts, and 2-3 Veo clips for the biggest moments when possible.
Narration: Gemini voice A (see voice.yaml). Short paragraphs (~110-140 chars) -> one picture each.
