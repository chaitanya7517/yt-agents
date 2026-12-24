# Untold Narak - style
Step-by-step production (images, voice, timing, build, publish): see `workflow.md` in this folder.

## Theme (owner approved 2026-12-08): "भोला की यमलोक यात्रा"
- Every Short follows our own recurring character भोला (50, round, white dhoti-kurta, red gamchha, small moustache)
  and his light-blue glowing soul form; each Garuda Purana fact happens TO him.
- Recurring cast: यमदूत (blue-black, horns, red eyes, rope), यमराज (green-blue, gold crown, gada, black buffalo),
  चित्रगुप्त (turban, round glasses, red ledger, quill). Reference sheet: brand/characters_v1.jpg (Gemini chat 3a15d03fa5f3a0de).
- Look: soft 3D/painterly cartoon, night blue-black background, fire-orange light. Scary-cute, never gory.
- Inspired by viral stick/cartoon explainer Reels (simple characters, every scene moving) - our own designs only.
- Voice: Gemini Puck, slower (voice.yaml). Motion: 2-3 Veo clips for key moments + living-painting for the rest.

## Ending of every Short (owner rule, 2026-12-09): ask for LIKE and FOLLOW
- Last spoken line = next-part question + like + follow, one short breath (about 5-6 s). Pattern:
  "भोला को यमदूत कहाँ ले गए? अगले भाग में… वीडियो अच्छा लगा तो लाइक कीजिए… और Untold Narak को फ़ॉलो कीजिए।"
- End card (`end_text` in short.json), two lines, no emoji (the font has none): "Untold Narak • भाग 3 कल\NLike और Follow करें"
- Instagram caption also ends with a like + follow line. `ytagents short` warns if the like or follow is missing.

## Share line in every Short (owner rule, 2026-12-10): "ये उस दोस्त को भेजो…"
- One funny everyday twist near the end, then ONE send-it line just before the like/follow ending (line 10 of 11).
  It names one type of friend everybody has ("जो फ्रिज से सबका खाना चुराता है") and is new every time. Never a plain "share करो".
- The scripture fact stays serious and true; the joke is ours and must not sound like a verse.
- Topics of grief or death rituals: no joke, and NO "send it to someone who lost someone" line (owner, 13 Dec: it feels wrong).
  Instead point to the long video: "पूरी कहानी… भाग एक में है… लिंक नीचे और बायो में है।" (YouTube: set the L01 video as
  the Short's Related video in Studio + pinned comment; Instagram: bio link, links in comments are not clickable).
- Pinned comment: a question that is easy to answer in one word.

## Voice and cast are fixed (owner rule, 2026-12-10)
- ONE voice only in every Short: the series Puck voice. No character voices, no pitch or echo effects. Say who speaks in the text ("भोला बोला…").
- Only the cast of brand/characters_v1.jpg (भोला, यमदूत, यमराज, चित्रगुप्त), with the same soft round faces and clothes as the sheet.
  No new characters (except अम्मा below). Realistic close-ups drift away from the sheet: use medium shots and describe the sheet clothes in the prompt
  (see suffix_v3 in episodes/untold-narak/t01-adalat-chappal/prompts.json).
- Owner approved (24 Dec 2026): भोला = the viewer's own soul on screen (hook speaks to "you", as in s027, 118K views).
  Colour code: BLUE glow = suffering / waiting; GOLDEN glow = peace / mukti, only at the end.
  Expression sheet v2: brand/bhola_expressions_v2.png (8 poses: रोना, प्रणाम, डर, घर की याद, अकेला, चुप, रस्सी, मुक्ति);
  attach it with characters_v1.jpg for every Bhola image. Gemini chat 9b39efa5d31ad811 (/u/1/).
- अम्मा (brand/amma_soul_v1.png: alive, blue soul, golden) is the ONE female soul, only for mother/wife topics.

## Shorts format from S012 (owner OK 13 Dec 2026, after measuring @sochozaratv)
- Every Short is a complete story on its own: a new viewer understands it without any earlier part. Bhola and family stay
  as the cast, but no "भाग N" set-up and no "last time" recap.
- 25-30 s. A NEW picture every 1.2-1.5 s: write the narration as 18-24 short lines (4-6 words each), one image per line.
  No Veo/motion needed; the living-painting move stays.
- Core: grief/family emotion + a practical "आप अपने के लिए क्या कर सकते हैं" answer from research.md. No pure number facts,
  no preta/king fables, no jokes.
- Seconds 0-1: the claim about "you / your family" in one line. By second 4: the first piece of the answer (never Bhola set-up).
- Last 3 s: one bitter-truth or twist line people can quote, then "जिसने अपना खोया है, उसे ये भेजो" (no "भाग 1" ask in these).
- Caption first line = the hook claim; then "भोला की यमलोक यात्रा"; pinned comment = L01 link.

## Watermark (owner, 15 Dec 2026)
- `watermark` in profile.yaml puts "Untold Story of Narak" (same name on YouTube and Instagram; the handles differ) on every Short for its full length, right under the captions, and adds
  the same name to the end card. `ytagents short` does both by itself: do not write them in short.json.
- QA: the name must be readable on the first, a middle and the last frame. Keep that spot free of important picture detail.

## New format tools (s028, 24 Dec 2026 - trial, owner still to judge)
- Source on screen: per line `"src": "अध्याय 1, श्लोक 41"` in short.json (+ `"src_prefix": "गरुड़ पुराण • "`, `src_size` 66,
  `src_margin` 270) shows a small pill in the top safe box while that line runs. Our chapter numbers = Saroddhara (Wood 1911).
- Cover: `ytagents.thumbnail.reel_cover(img, pre, word, post, "release/cover.jpg")` - same layout every reel: tag at the top,
  the highlighted word/number in a gold box, the rest of the question below, all inside the 3:4 grid crop; picture = a Gemini
  "COVER" image with an empty dark top 40% and Bhola's face in the lower half. `publish-short` uses release/cover.jpg itself.
- Captions at `cap_margin` 540 (chest) when the pictures are face close-ups; 700 puts them on the mouth.
