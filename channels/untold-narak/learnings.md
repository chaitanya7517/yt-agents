# Untold Narak - learnings
(The analytics agent adds dated notes here.)

## Instagram review - 8 Dec 2026 (last 30 Reels, 17 Nov - 3 Dec)
- One hit: 25 Nov "आपके आँसू उसे क्या करते हैं?" - 1160 likes, 208 saves, 667 shares. Every other Reel: 3-49 likes.
- What it had: speaks to YOU ("आप जिस अपने के लिए रो रहे हैं"), grief everyone has felt, a surprising answer, made to be sent to someone.
- Next best (saves/shares): practical "what to do" rituals - मौत पास हो तो क्या करें (22 saves/52 shares), खाट से ज़मीन पर (24/17), पंचक में मृत्यु (28/8).
- Weak: preta/king stories (Babhruvahan, 5-9 likes), the animation teaser (7 likes), plain number facts (48 श्राद्ध, 5 likes).
- Comments are always 1 (our own) - no conversation yet.
- Posting: 2 Reels/day at ~12:45 and ~18:45 IST.

## YouTube Shorts review - 8 Dec 2026 (53 Shorts, 10,181 views, 29 subs)
- Top: 247 योजन (1191 views, 93% watched), श्मशान से लौटते कड़वी चीज़ (1133, 73%), दान रास्ते में (1112), मरते पिता की दौलत - fact version (964), आँसू (820), होंठों पर सोना (525), यमराज का गुप्त आदेश (477).
- The morning "🔥 गरुड़ पुराण तथ्य:" fact Shorts win clearly; the evening story/preta Shorts get 40-370. KEEP the fact format (correction to the Instagram note).
- Winning fact = one surprising concrete detail (a number, a food, gold on lips, a secret order) + a short Short, so people watch to the end.
- Same topic as a story flopped (मरते पिता की दौलत: fact 964 views vs story 130).
- 0 comments, only 29 subs from 10k views - needs a subscribe/follow line and a reason to come back (series).

## S001 (9 Dec 2026) - first Bhola Short
- Posted: YouTube https://youtube.com/shorts/0QCrAdGhPHA , Instagram https://www.instagram.com/reel/Dgsr2TEqEyi/
- Owner: video "so good", but characters looked too zoomed -> from S002: no detail punch-ins, only a gentle 7% push,
  headroom 1.06 (whole character in frame). Encode raised to ~10 Mbps (Instagram looked soft at 4.5 Mbps).
- Gemini refused a prompt with a burning pyre ("chita") - use "diyon ki roshni / dhuan" instead.
- Instagram public link: file pushed to the repo's `reels` branch (owner's laptop has no `gh`).
- S001 YouTube upload got stuck in "processing" (the first publish run crashed mid-upload; the half-uploaded video was
  then found by title and reused). Fix: delete it in Studio, `publish-short ... --only youtube --force`. Lesson: if a
  publish run crashes during the YouTube upload, delete that video before running again.

## S003 (10 Dec 2026) - production notes
- Voice: the normal pace gave 62 s; ask for "S002_fast wali raftaar" and keep the script near 680 characters -> 43 s.
- Blue sky and Bhola's blue soul got dashed light lines: the water shimmer ran even with water_amp=0. Fixed in living.py.
- `ytagents short` now also renders on the Windows laptop (ffmpeg broke on the "C:" in the subtitle path).
- Check the automatic line times: lines 9/10 were split wrong, fixed with times_fixed.
- Next part: Sauripura, ruled by king Jangama who looks like Death (research.md, fact 8).

## S004 (10 Dec 2026) - first Short with a joke + "ये उस दोस्त को भेजो" line
- Test: compare SHARES (Instagram) and comments with S001-S003 after 3-4 days; keep the share line only if shares go up.
- Wrong automatic line times again (5, 6, 10, 11): faster-whisper word times fixed them (feed it a numpy array; new PyAV breaks its file reader).
- The video trims about 5% on each side and the caption sits at 68% height: keep the joke detail (tail) and faces away from both.
- Voice Send by JS click did nothing in the second tab; one real click sent it. A second click opens "Cancel response?" -> No.
- Next part: what did Bhola steal? (laddoo behind his back); after Sauripura, see ch. II.

## T01 (10 Dec 2026) - test Short "यमराज की अदालत: चप्पल चोर" (22 s, 3 voices, not part of the series)
- Test: verdict shouted in the first 2 s. After 3 days compare Viewed vs swiped away, % watched and shares with S004.
- Images: ask for "CLOSE-UP, kirdar frame ka zyadatar hissa bhare"; asking for an empty lower third gave tiny characters.
- End text covers the top 14-25% of the last picture: keep that area empty. No hook text over a crown/face.
- Court skit voices: new Gemini Task chat 3abf2b2df60ab934; Yamraj pitched down (rubberband 0.82) + light echo.
