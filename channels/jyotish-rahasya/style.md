# Style guide - ज्योतिष रहस्य
DRAFT for the pilot (14 Dec 2026). Not approved yet: the owner gives 2-3 reference videos, then the
reference-style agent rewrites this and the owner approves.

## Rules from 26 Dec 2026 (owner said yes 25 Dec 22:00; reasons: learnings.md "Review of the 8 Reels of 25 Dec"). They win over everything below
1. TWO posts a day at most: 13:00 and 19:00 IST, on both apps. Never two within 3 hours, never two of the same format on one day.
2. First picture: the face or the object CLOSE and big (fills at least half of the frame), something happening. No small standing figure, no empty sky.
   Every reel gets its own first picture and its own first line; never reuse the opening of another reel.
3. First spoken line: at most ~2.5 s, and it already gives something ("पर्स फटा है? 1 जनवरी से पहले बदल दीजिए।"). No "पिछली बार", no "ये वीडियो भेजिए" at the start.
   First useful point by 3 s. The ask to save or send comes only at the end.
4. Topics: mostly home objects and habits (what people see at home and send to family) and festivals (posted the day before). Rashi reels: at most 2 a week,
   ONE rashi per reel, its name in the first second (spoken + on screen), one concrete thing for that rashi.
5. Plain words: no "दसवें भाव", "उच्च राशि" or other jargon; no promise that fits every rashi.
6. Check for each reel after 24 h: left in first 3 s (reels_skip_rate) under 45%, avg watch >= 40% of the length, shares >= 1%. Review after 10 reels, about 31 Dec.

## Main character (owner 25 Dec 2026): a MODERN man - राघव
28-30, olive shirt, jeans, white sneakers, smartwatch, trimmed beard; city settings (apartment, cafe, office, rooftop). No kurta/village look.
Sheet: the newest (modern) sheet in https://gemini.google.com/u/1/app/76ec5505ce555e35 . Voice stays Algenib (male).
- Every reel stands alone: never mention an earlier or the next episode.
- (Replaced 26 Dec: a rashi reel names its one rashi in the first second.) Show the rashi name big on screen when its part starts (short.json "big"/"end_big").
- Always positive wording. Reach the first useful point within ~3 s.

## Text on video (owner 24 Dec 2026 evening, wins over everything below): ONLY the spoken words as captions, Narak look
(short.json `"look": "clean"`, cap_size 90, cap_margin 540). No badge, no hook text, no end card, no channel name/watermark.

## Direction from 24 Dec 2026 (owner: "ज्योतिष रहस्य = har topic; log dar rahe hain, don't want this") - wins over older rules where they differ
Four parts, all on this channel (research: competitors.md):
1. 🪔 त्योहार + शुभ मुहूर्त: what to do on which day, time windows; posted 1-2 days before so people save it.
2. ♈ राशि: shubh rang, swabhav, sankalp for 12 rashis - positive and general, never fear predictions.
3. 🌙 सपने + संकेत: what the old book says, plainly called "मान्यता".
4. 🪐 ग्रह कथाएँ: Shani / Rahu-Ketu / Surya stories (the q04/p02 formula).
- Look for parts 1-3: BRIGHT and auspicious - morning gold light, diya, saffron, cream, lotus, marigold, smiling warm faces. No dark night,
  no glowing eyes, no snakes on faces, nothing that scares. Kathas may stay dramatic but never horror.
- List reels: 30-45 s, numbered big text per item ("1️⃣ ..."), one picture per item, last line "Save करें और अपनों को भेजें".
- Muhurat/panchang times only from research.md (Drik Panchang, New Delhi) + "अपने शहर का समय थोड़ा अलग हो सकता है".
- Year-end/festival image chat (character sheet मीरा 32 + दादी 70, bright 3D family look): https://gemini.google.com/u/1/app/9d834af4e736cb8a (55 account in Brave).
  Voice = same Algenib chat, prompt adds "andaaz GARAM, pyaara, bharose wala, koi thriller ya darr nahi" (y01, 44 s). Model episode: y01-saal-ant-5-cheezen (mk.py).
- Still never: fear, paid/costly remedies, selling, "100% होगा". Upay only free and simple (दीपक, जल, दान, नाम-जप) and called परंपरा/मान्यता.

## Rules from 17 Dec 2026 (owner: "check what is wrong and implement it"; reasons in learnings.md). They win over anything older below.
1. (Replaced 26 Dec: two posts a day, 13:00 and 19:00.) Never late at night. No "भाग 1 / भाग 2": each Short stands alone.
2. Best kind of topic (viral research 16 Dec): something the viewer has SEEN or DONE at home (प्याज-लहसुन, शनिवार का तेल, रात में कुत्ते का रोना) and the graha/god story behind it.
   Hook text = that thing as a question, first picture = exactly that moment. Death customs belong to Narak, not here.
   Otherwise: a "क्यों" question about a god/graha everybody knows, or a habit at home (शनि, गणेश, हनुमान, चाँद, ग्रहण, शनिवार का तेल). Known name in the title,
   in the hook text and in the first spoken line. Unknown names only later, with one word of explanation.
3. Length: as long as every 4-5 s brings something new (changed 16 Dec evening: the market does not support a fixed 30-35 s). Test: q04 at 50-60 s, p02 at 30-35 s, then alternate;
   compare avg watch seconds and shares. Never longer than 60 s until people stay past 25 s.
4. Line 1 (<= 2 s) = the shocking fact with the known name, on the strongest picture (face close-up or the action). Never people sitting still, never set-up.
   `hook_text` = 3-6 words, `hook_from` 0, `hook_to_line` 2. The text is big now: first picture needs its top 40% calm, the face in the lower part.
5. By 8 s the first part of the answer. A new fact, turn or picture every line. Twist by ~22 s.
6. One line that makes people send it or answer it ("आपके घर में भी…?"), true and never fear.
7. Sources: one short phrase inside the story ("ब्रह्मवैवर्त पुराण कहता है") + written on the end card and in the description. No spoken book list.
8. Ending: one line, <= 2.5 s: "ऐसी और कहानियों के लिए… लाइक और फ़ॉलो कीजिए।"
9. Pictures full 9:16 to the very bottom, no black empty band. Full simple sentences, clear voice, no echo.
10. Still true: no lies, no predictions, no fear, no remedies. A story that is only folk custom is called "लोककथा".

## Format
- YouTube Shorts + Instagram Reels, 35-45 s, 9:16, 15-22 lines, one picture per line.
- Badge on top: only "ज्योतिष रहस्य" (no "|", "-" or Latin: they make the box uneven, and the topic spoils the mystery). Word-by-word yellow captions (same builder as Narak: `python -m ytagents short`).

## Story (owner, 14 Dec: "thriller, character, people must stay from second 1")
- Every Short is a mini-thriller with a CHARACTER (the graha's own story), not a fact list. Hook = crime/mystery line
  in second 1, cliffhanger beats, one twist near the end, then the next graha as a tease.

## Hook (first 3 s)
- A question the viewer has heard all their life: "राहु-केतु दिखते क्यों नहीं?" - answer only at the end.

## Look
- Gemini image chat (holds the character sheet, keeps faces the same): https://gemini.google.com/u/0/app/0f6f45ee015c6768
  Prompts + suffix: episodes/jyotish-rahasya/p01-rahu-ketu/prompts.json. Cinematic 3D animated-film look, indigo night, gold light.
- Miniature painting + night sky (see `image_style` in profile.yaml). Gods drawn respectfully, never as jokes.

## Voice and music
- Owner (14 Dec): NO background music at all (short.json "music": "none"). Voice only + soft whooshes on key cuts,
  picture crossfades ("xfade": 0.35), voice_fx warmth. Voice = Gemini Algenib (voice.yaml).
- Ending (owner 15 Dec, replaces the 12 s teaser): at most ~4 s spoken, only "ऐसी ही अनसुनी कहानियों के लिए… फ़ॉलो… लाइक";
  the next story is named on the end card only ("अगली कहानी: शनि की नज़र").
- Deep male storyteller, smooth and flowing (few long pauses).

## Words to use / avoid
- Say "पुराण कहते हैं", "कथा है" for stories; say "आकाश में असल में" for astronomy.
- Never: fear ("वरना बर्बाद हो जाओगे"), predictions, paid remedies, "100% सच".
- Ending: ask to like + follow (spoken last line and end card).

## Pace and punch (p01 v5, 15 Dec - owner asked for these changes)
- First 2 s = two close-ups (an action, then eyes), never a group sitting still; do not show who it is. `hook_from: 0`, `hook_to_line: 2`.
- Action line = 2 pictures with a flash: second one `"trans": "fadewhite"`, `"push"` 0.18-0.26 and short `"xf"` 0.1-0.2. Other lines push ~0.11.
- Voice: `ytagents/tighten.py` (pauses 0.16-0.36 s, tempo 1.05) gives the new line times; check the words with whisper after it.

## Transitions (owner 15 Dec: like the reference reel in references.md; from p02 on)
short.json: `"xfade": 0.45`, then per line `"trans"` + `"xf"` (how the picture of THAT line comes in). Model: episodes p01 v5 timing.
- `"wipe"` 0.35-0.4 s: new place or time. Soft glowing edge from right to left.
- `"circle"` 0.4 s: a reveal, a birth, a face or vision opening from the centre.
- `"pillar"` 0.45 s: entering or leaving a hall/palace; at most 2 per video.
- `"fadewhite"` 0.2 s: the one strike moment. Plain short dissolve (no trans, xf 0.2) when the same moment goes on.
- Every transition has a meaning; never the same one 3 times in a row. Whoosh on wipe, circle and pillar lines.
- Pictures that follow each other in one place: ask Gemini for the same place, same camera and same light, only the people change.
- After the render look at the frames from 8 before to 8 after each cut (noise, half pictures).

## Watermark (owner, 15 Dec 2026)
- `watermark` in profile.yaml puts "Jyotish Rahasya" on every Short for its full length, right under the captions, and adds the
  same name to the end card. `ytagents short` does both by itself: do not write them in short.json. One file for YouTube and Instagram.
- It is the name, not a handle, because the handles differ (YouTube @grahonkerahasya, Instagram @jyotish__rahasya).
- QA: the name must be readable on the first, a middle and the last frame. Keep that spot free of important picture detail.

## Series "सपनों का राज़" (s01-s03, owner 15 Dec 2026: "attractive, badhiya, not scary")
- Same badge, voice, captions, transitions and watermark. hook_text "सपनों का राज़".
- Look: pearl-white moonlight, lavender blue, warm gold; calm and full of wonder. No dark, no blood, no monsters, no threats.
- Image chat (character sheet: Maya, Shuddhodana, Siddhartha, deva, white elephant): https://gemini.google.com/u/0/app/91e4ffbeac6e8797
- Voice prompt adds: "andaz garam, pyaara aur hairat bhara, darawna nahi".
- Owner, 15 Dec evening on s01 v1: "audio not audible, I could not follow it". So from s02: full simple sentences (no broken "…" pieces),
  soft clear voice, NO echo (voice_fx of s02). Model: s02-trijata-sapna (not yet confirmed by the owner's ear).
- Image chat s02 (Trijata, Sita, Rama, Lakshmana, Hanuman, rakshasi guards): https://gemini.google.com/u/1/app/4e797c3eae56e172
- The render crops the sides of a picture: what the line names must stay in the middle ~60% of the width.
- A dream from an old text told as a story. Never "if you dream X, Y will happen to you".

## Question Shorts (q01, owner 15 Dec 2026: "also tell where you took it from")
- The viewer's own question, answered from old books; say plainly what science has not proved. Book names are SPOKEN in the second-last
  line and WRITTEN (name fs86, verse numbers fs56) from that line to the end (`end_from_line` = number of lines - 2). Model: q01-punarjanm.
- Image chat (Aarav, his warrior self, Krishna, Arjuna, Dushyanta, Gautama, yogi): https://gemini.google.com/u/0/app/7fd7f15cb48af26d
- Voice: Gemini may swallow a word when asked for a fast take ("आप" was missing in line 1). Transcribe the first 2 s on its own before building.
- The two last pictures (books line + ending) need an EMPTY DARK UPPER HALF: ask "kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali",
  otherwise the book names cover a face (q02).
- Nazar (q02/q03, owner: "we don't lie"): written in the Veda, not proved by science. Never say "haan, nazar lagti hai, saabit hai". Safety line for home customs.
- Red chilli powder on a hand looks like blood: ask for whole dried chillies.
- Image chat q02/q03 (Meera, baby, Dadi, rishi, Yashoda, baby Krishna, Plutarch): https://gemini.google.com/u/1/app/c92f3d630e6aa21b
  Gemini gave "I encountered an error" again and again in the first chat after ~10 pictures: new chat + upload the sheet, then it works.
- Image chat q04 (Garuda, Vishnu, Charaka, kisaan, Dadi, seth): https://gemini.google.com/u/1/app/d56d2abb73c05f94 (55 account in Claude in Chrome).
  18 Dec: after 7 pictures it said "Is turn mein image generation tool ki limit poori ho gayi"; a resend a few minutes later worked for all the rest.
- Image chat p02 (Shani, Parvati, baal Ganesha, Vishnu, Garuda): https://gemini.google.com/u/1/app/b5c2f0653c4ecaa5 (55 account in Claude in Chrome). 24 Dec: 15 pictures in one go, no limit hit. BroadcastChannel 'voice' is shared by all gemini tabs: another session's file (c01_head.mp4) slipped into the zip; grab_zip refused it, the rest was fine.
