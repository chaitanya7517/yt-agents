# Style guide - ज्योतिष रहस्य
DRAFT for the pilot (14 Dec 2026). Not approved yet: the owner gives 2-3 reference videos, then the
reference-style agent rewrites this and the owner approves.

## Format
- YouTube Shorts + Instagram Reels, 40-50 s, 9:16, 15-22 lines, one picture per line.
- Badge on top: "ज्योतिष रहस्य | <topic>". Word-by-word yellow captions (same builder as Narak: `python -m ytagents short`).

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
- Ending: teaser of the NEXT story without naming it (curiosity) + "ऐसी ही अनसुनी कहानियों के लिए… फ़ॉलो… लाइक".
- Deep male storyteller, smooth and flowing (few long pauses).

## Words to use / avoid
- Say "पुराण कहते हैं", "कथा है" for stories; say "आकाश में असल में" for astronomy.
- Never: fear ("वरना बर्बाद हो जाओगे"), predictions, paid remedies, "100% सच".
- Ending: ask to like + follow (spoken last line and end card).
