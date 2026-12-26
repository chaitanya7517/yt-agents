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

## T01 (10 Dec 2026) - test Short "यमराज की अदालत: चप्पल चोर" (18 s, not part of the series)
- Test: verdict in the first 2 s. After 3 days compare Viewed vs swiped away, % watched and shares with S004.
- v1 (3 voices, pitched Yamraj, realistic close-ups, sheep with Bhola's face) was rejected: "not classy". v2 = usual voice + sheet cast.
- New audio: send it to the owner to hear BEFORE rendering.
- End text covers the top 14-25% of the last picture: keep that area empty.

## Check on 11 Dec 2026 (early: S004 19 h, T01 15 h old)
- YouTube: S001 1294 views/63 likes, S002 427/22, S003 149/15, S004 527/21, T01 only 1 view (public and processed, reason unknown).
- Instagram views/likes/saves/shares: S003 1592/41/3/4, S002 1097/23/1/5, S004 751/22/1/1, T01 656/12/0/0, S001 414/11/2/1.
- The joke + "bhejo" line has NOT raised shares so far. Best recent Reels are practical family rituals: पंचक 28 saves, खाट से ज़मीन 24 saves/17 shares.
  -> S005 goes back to family emotion with a caring share line. Final check of S004/T01 around 14 Dec.

## S005 - production notes
- Say "LAMBA, PATLA-DUBLA bada aadmi" for यमदूत, or Gemini draws a chubby child. Memory bubbles: keep them below the badge (top 12%).
- The Gemini voice player appears only when its tab is in front.

## 12 Dec 2026 - S005 is the best Bhola part so far
- Instagram (21 h): 13,985 views, 423 likes, 92 shares, 28 saves. YouTube: 1,282 views; subscribers 40 -> 50.
- What it had: family emotion (son's offering feeds Bhola), one true fact, a concrete action ("माँ-पापा को फ़ोन") and a clear
  person to send it to (भाई-बहन). Jokes (S004, T01) got 0-1 shares. KEEP this formula.
- S006 adds: a hidden twist near the end (mother's first roti), 16 pictures for faster cuts, a follow line with a reason,
  and the owner's idea: last picture = Bhola with folded hands, end card "आपका भोला". Compare S006 with S005.
- Gemini: the Narak chats are in the 84 account = /u/1/ now (the 55 account is /u/0/).

## S007 (12 Dec 2026) - production notes
- Gemini stretched the 55.8 s voice to 48 s (x1.16) and the hook sounded rushed (owner). v2: lines 1-2 at natural speed,
  lines 3-4 x1.08, rest x1.16 (ffmpeg atempo on the natural take) -> 50.5 s. Keep the hook at natural speed.
- Browser-pane downloads get blocked after a few quick ones; the owner has to press Allow. One download per real click works best.
- Story vs fact: the boat stopping halfway is our story; part 8 explains it with ch. II v.67-68 (own gift needed).

## D01 (12 Dec 2026) - friendship test: likes yes, shares no
- First hours on IG: 1,372 views, 49 likes, 6 saves, 2 shares (0.15%), 0 comments. S005 got 0.52% shares, best ever 1.9%.
- Why: (1) "यमदूत" is a bad label to send to a friend ("you are my Yamdoot" sounds like an insult), so nobody shares it as a tag.
  (2) Hook was a quiz in 3rd person ("सच्चा दोस्त कौन?"); our share winners talk to "आप" about a real person in the first 2 s.
  (3) The warm payoff (line 7) came at ~22 s, then a lecture plus a warning about fake friends turned the mood negative.
  (4) Ending was "follow"; there was no line the viewer could send as their own message.
- Next friendship episode: 2nd-person hook naming the friend type, say "दोस्त" not "यमदूत" in the viewer lines
  ("हर किसी की ज़िंदगी में एक ऐसा दोस्त होता है, जैसा भोला का है"), payoff by ~12 s, no fake-friend warning, last line = the message to send.

## S006 (12 Dec 2026) - low views after S005's 56k
- After about 4 h: IG 526 views, 8 shares (1.5%, a good share rate), 0 saves; YT 494 views. Too early to judge; check after 48 h.
- Likely causes: hook names no subject ("इस नदी पर…"), and S005's hook was a universal question ("मरने के बाद भी भूख…?").
  The mother twist (the share trigger) came at ~35 s, so most viewers swiped before it. "Part 6" plus a cliffhanger is weak for non-followers.
  D01 went out 3 h later on the same account, so the two posts split the first push.
- Rule: one post per day per platform; put the emotional twist in the first 10 s; each part must stand alone.

## YouTube Shorts drop-off check - 13 Dec 2026 (owner asked: why do people skip?)
- Channel: 12.6k Shorts views since Oct; 96% from the Shorts feed, 4% search. India 95%, Nepal 3%. Age 25-44 = 64%, men 56%.
- Stayed-to-watch (Studio, Shorts feed): S001 57.6, S002 61.0, S003 ~, S004 59.2, S005 67.2, S006 57.6, 247 योजन 58.0,
  कड़वी चीज़ 56.1, 5JA555 story 63.5. So ~40% swipe away in the first second -> first frame + first words are weak.
- Retention curve (audienceWatchRatio): Bhola parts hold ~1.0 to 4 s, then fall to 0.55-0.60 by 12 s (S001, S002,
  S003, S004, xUgf fact). The old winners (247 योजन, कड़वी चीज़) fall gently (1.06 at 10 s, 0.94 at 17 s).
  Relative retention: winners 0.65-0.70, Bhola parts 0.34-0.46 (below similar Shorts).
- Cause seen in the scripts: the hook asks a question (0-4 s), then at 4-8 s the Short switches to story set-up
  ("भोला पहुँचा अगले नगर…", "भोला पकड़ा गया…", "भोला पहुँचा वैतरणी के किनारे…") instead of moving toward the answer.
  The viewer's question is parked -> swipe.
- Last 10 s also drop hard (0.42 -> 0.13): "next part" outros end the watch; winners ended on the answer and looped.
- Two Shorts on the same day (12 Dec: CQWS + IPG0 = 757 vs 4 views; 10 Dec: 3 Shorts) -> the second gets almost nothing.
- Engagement: 0-1 comments per Short, ~0.5 subs per 100 views.
- RULES for next Shorts:
  1. First frame = the most striking picture of the Short (Yamdoot/soul close, big text), not a calm scene.
  2. First sentence <= 2 s, a claim about YOU ("आपके मरने के बाद…"), not a question about Bhola.
  3. 4-12 s must give the first piece of the answer (a number / object / rule). Bhola set-up max one short line, later.
  4. 30-40 s total; end on the answer or a twist line that loops to the start; no long outro.
  5. One Short per day per platform (already the rule) - never two the same day.
  6. Ask one easy comment question in the last line ("आपके घर में ये होता है? हाँ / ना") to start comments.

## Instagram drop-off / growth check - 13 Dec 2026 (49 Reels, 10 Nov - 12 Dec, API insights)
- Last 4 weeks: 133k views (99.9% Reels), +152 followers, -10 unfollows. Followers 320. Audience 25-44 (68%), men 46% /
  women 32%, cities Delhi, Mumbai, Rajkot, Pune, Ahmedabad (Gujarat strong).
- Two hits make 77% of all views: S005 "खाना कौन भेजता है" 62.8k views / 350 shares / 116 saves / 17.2 s avg watch,
  and "आँसू" fact 39.3k / 760 shares / 224 saves / 19.6 s. Both = grief for a family member + "what YOU can do for them".
  Shares are what push a Reel: hits 0.6-1.9% share rate, normal Reels 0-0.5%.
- Avg watch time on 35-50 s Reels is 8-21 s (= people leave around the 40% mark). Best watch (18-21 s): मौत पास हो तो
  क्या करें 20.7, आँसू 19.6, वैतरणी 19.1, खाट से ज़मीन 18.2. Worst (8-10 s): plain numbers (श्राद्ध गिनती 8.5,
  84 लाख 10.2, अर्थी का फल 10.5), preta/king stories 8.0, the joke Reel चप्पल 11.1 (0 shares).
- Bhola series on Instagram: S005 hit, S001 697, S002 1378, S003 1892, S004 1129, S006 वैतरणी 1047, D01 दोस्त 2137
  (36 shares - share-friendly topic). Only parts with a family-emotion core break out.
- Comments: 0-2 per Reel (mostly our own) on Instagram too. Follows per 1000 views are tiny (62k-view hit -> ~100 follows):
  people do not see a reason to follow (series is not obvious from one Reel).
- RULES for Instagram (on top of the 13 Dec YouTube rules):
  1. Core of every Short = family emotion + a practical "आप अपने के लिए क्या कर सकते हैं" answer (the two hits).
  2. Give one reason to send it ("जिसने अपना खोया है, उसे भेजो") only when the topic is grief/family - jokes did not get shares.
  3. Caption first line = the hook claim; add "Part N | भोला की यमलोक यात्रा" so people see a series and follow.
  4. Avoid pure number facts and preta stories.
  5. Skip rate is only in the Instagram app (Reel -> View insights); check it for S005 vs S006 by hand.

## Teasers stopped - 14 Dec 2026 (owner)
- The 3 L01 teaser Shorts (s008 matka, s009 zameen, s010 pind: L01 clips + hook + "link bio mein") gave a negative
  impression and looked low quality. s008 was deleted from YouTube the same day; s009/s010 removed from the queue.
- Rule: no cut-down clips of the long video as Shorts. Every Short is made fresh in the new format (S012 onwards).

## YouTube analysis - 14 Dec 2026 (API, 1 Nov - 12 Dec)
- 64 videos, ~15K views, 54 subs. 91% of views come from the Shorts feed, 7% from search, subscribers 0.2%.
- The same Short does far better on Instagram: S005 got 65.8K on IG vs 1.3K on YouTube; D01 got 2.3K on IG vs 12 on YouTube.
  So the topic is fine; YouTube stops pushing after the first test group.
- Watch time decides it: the best YouTube Shorts were 35-40 s with 90%+ viewed (247 yojan 93%, teen din 95%).
  Most new ones are 41-48 s with 50-60% viewed (about 24 s watched). 1-2 minute Shorts got 24-50%, so they died.
- Uploads were uneven and hurt us: 9 on 11 Nov, nothing from 26 Nov to 9 Dec, then 3-4 a day.
  Mixed formats (facts / "भाग 20" / comedy 😂 / friend story / teasers) - comedy got 10 views, the friend story 12.
- Audience: India (Nepal 2.5%), 25-44 makes 64%, almost all mobile, 6% TV.
- Rules from this: Shorts 20-30 s and loopable (last line flows into the first); a text claim on frame 1; one Short a day
  at a fixed time; one format only (grief/family + answer). L01 long video: 67 views on day 1, as a Shorts-only
  audience does not click long videos. Link each Short to L01 (Studio "Related video") and lean on search titles.

## S012 barahven-din-daan - first 6.5 h (14 Dec 2026, 20:30 IST) - first Short in the new 25-30 s format
- Posted 14:00 IST (YouTube Yt1cCUb6OOI, Instagram Dg7B4O7z9r7). 33.6 s, 20 pictures (~1.7 s each), "you" hook, practical answer.
- Instagram: 1,635 views, 1,299 reach, 43 likes, 33 shares, 6 saves, 1 comment. Avg watch 16.7 s = 50% of the Reel.
  Share rate 2.0% = best ever (S005 hit 0.61%, आँसू hit 1.9%, S011 0.32%, D01 1.5%, S008 0.84%).
  Watch share beats every older Short: S005 17.3/41 s = 42%, S011 18.3/48 s = 38%, S006 19.9/46 s = 43%, S008 13.3/30 s = 44%.
- YouTube: 136 views, 7 likes, 1 comment (ours) in 6.5 h. S011 had 157 in 25.5 h, S006 806 in 49 h. Retention not in the API yet
  (YouTube Analytics lags 1-2 days) - check `retention` on 16 Dec.
- Same day S008 teaser went out 47 min earlier on Instagram (1,553 views, 13 shares, 13.3 s avg) -> two Reels in one hour split
  the first push; rule "one post per day per platform" was broken by the teaser stop/start. S012 still out-shared it 2.5x.
- Lesson so far: the S012 format (short lines, picture every ~1.5 s, "what YOU can do for your own" + emotional memory twist,
  send line at the end) gives the best share rate and watch % we have measured. Keep it. Still to fix: length 33.6 s
  (aim 28-30 s: one or two fewer lines, not faster voice).
- Followers @untold.narak: 359 (320 on 12 Dec).

## Instagram research 16 Dec 2026 (owner's question: are our topics too familiar?)
- Owner's link: @tantra.gatha Dg7rv17Nb7l (14 Dec) "अर्थी को सिर्फ़ 4 कंधे क्यों? आधे रास्ते में क्यों रुकते हैं?": 4.6M views, 209K likes, 25.4K shares
  in 2 days, 66 s. Account: 35.6K followers, 52 posts since 23 Nov. Painted stills, red/white word captions, badge, question title on frame 1.
- Its 40 Reels with views read: median about 14K, 7 above 200K. So most of its Reels are ordinary too; a few topics carry the page.
  Customs people see at a death, asked as "क्यों": arthi 4.6M, tears 1.3M, bed to floor 703K, matka 280K, Ganga/tulsi 231K, kapal kriya 90K,
  no cremation at night 39K, mundan 31K. Other myths (Ravana, Kamakhya, Shankaracharya, seven worlds) mostly 3-17K.
  Exceptions: 16 cities 1M, Kalki 208K, 7 chiranjeevi 85K.
- Other accounts, same topics (likes): 16 cities @shlokrahasya 512K and @raokuldeepsingh01 268K; crying near the dying @granthkasach 219K;
  13 days at home @katha.lok.hindi 218K and @peepalkatha 104K; akal mrityu @arkaduhita 75K; 4 signs of death @the_divya_tales 62K.
- Length of the five hits measured: 58, 74, 81, 91, 95 s. Ours are 30-34 s. Not proof (only winners were looked at), so test it.
- Ours: S012 41.4K views, 748 shares (1.8%); S005 75.4K; tears 42K; S013 16.0K; S008 8.4K. S014: 996 views, 2 shares after 5.5 h (too early).
- Why S014 is likely weaker: it opened with a general claim and then listed five rites in 20 s, none explained. The 4.6M Reel uses the same two
  facts (shoulder = debt, half-way halt) but takes ONE visible custom and answers "why" slowly.
- Rules: one custom per Short; frame 1 = that custom + a "क्यों?" title; the reason, then one thing nobody told you; keep the father/son emotion.
  Do not copy their script, pictures or lines. They say "मान्यता है" for things not in the text (4 shoulders): we do the same or skip it.
- TEST S015 (16 Dec 20:39 IST, Instagram only): 54 s, one custom (lamp for 12 days), title on frame 1, reason = lamp to day 12 / soul leaves day 13.
  Compare after 24 h and 72 h with S012/S013/S014: views, shares per view, average watch seconds. Decide the length of later Reels from this.
- Owner, 16 Dec: no topics that judge or play with people's crying ("रोना सही या ग़लत" skipped).

## Where viewers leave (17 Dec 2026, YouTube retention curves of 7 Shorts + Instagram skip rate)
- YouTube: almost nobody leaves in seconds 0-3. The biggest fall is seconds 4-10 (ratio about 1.0 -> 0.65-0.75), when
  "गरुड़ पुराण कहता है…" or Bhola's set-up starts. After second 15 the curve is nearly flat until the ending, where like/follow begins.
  Small sample: 187-1,313 views per Short.
- Best curve: S012 (one new picture per 1-2 s, short lines): 0.88 at 10 s. S001/S002/S004/S006: 0.65-0.74.
- Instagram skip rate (left before 3 s): old text posts 52-63%, Bhola Reels 33-43%. Last three long Reels 34-38%.
- Longer one-custom Reels keep people longer: S015/S016/S017 average 20.9 / 22.8 / 25.4 s, S012-S014 14.7-18.4 s.
- Owner asked for "रुको, skip मत करो, end तक देखना". Test it at about 3-5 s WITH a reason, never before the hook question.
- Owner (17 Dec) heard three female voices and refused: the Puck voice stays.

## 5-day check (18 Dec 2026, 19:40 IST, Instagram)
- Followers 702 (676 on 17 Dec evening). Last 5 days: 261 follows, 7 unfollows, reach 82K accounts, 134.6K views, 573 profile visits.
- New followers per day: 70 (13 Dec), 132 (14 Dec), 59 (15 Dec); 16-17 Dec not filled in by Instagram yet.
- Big Reels bring the followers: S012 dhoop 43.7K, S016 snan 23.3K, S013 17.4K. S014/S015/S018 stayed under 2.1K.
- S018 (wide pictures, big title, "skip mat kijiye" at 3.5 s) after 21 h: 2,072 views, skip 37.9%, avg 18.6 s, 5 shares.
  Not better than S016/S017 so far; one video is not enough to judge the zoom-out. The topic matters more than the picture size.
- Share rate is the best sign of a winner: S012 1.9%, S017 1.8%, S016 0.6%, S018 0.2%.

## Viral topics check (18 Dec 2026, YouTube outliers)
- Same niche, huge hits: "मृत्यु के 24 घंटे बाद आत्मा फिरसे वापस क्यों आती है?" 49M (Kahani Box, normal 39K);
  "मृत्यु के बाद 13 दिनों तक कहाँ रहती है आत्मा?" 18.4M (DK Mythos, normal 40K); "अर्थी को कंधा देने से पहले ये जरूर जानिए" 843K.
- Nearby daily-life hits: "Which direction to eat?" 989K, "Jal Deepam - do this every Friday" 822K, "5 शुभ सपने" 94K (57x).
- Lesson: our topics are right (our S013 had the 18M topic, got 17K). Winners ask about the SOUL ("आत्मा कहाँ/क्यों") or give
  a do/don't for the viewer's own home today. Ours explain a funeral ritual, which only matters to people in mourning.

## Narak yatra AI video test (19 Dec 2026)
- N01 "नरक की सैर 1: वैतरणी" made from one Gemini (Veo) portrait clip + Puck voice. Owner: "not looking realistic, I want pure image, great quality" - PAUSED, not posted.
- Veo in the Gemini app: pick Portrait (9:16) in the bar under the prompt, or it comes 1280x720 landscape. Clip = 10 s, 720x1280, with its own sound.
- Series "अगले जन्म में क्या बनोगे?" (GP ch. V, animal rebirths only; disability lines left out) is the focus: 1/4 posted 19 Dec ~11:40, 2-4 at 17:00 / 21:00 / next morning.

## Text safe zone (23 Dec 2026, owner's reference reel)
- Instagram hides the top ~12%, the bottom ~22% (name, caption, music) and the right edge (like/share icons).
- e04-e06 put the captions (cap_margin 360) and the channel name in that bottom zone, so they were covered on phones.
- From e07, every clean-look short.json uses: "tag_margin": 250, "cap_margin": 700, "mark_margin": 630,
  plus "top_text" (the title question) for the first 2.5 s at "top_margin": 340.
- 23 Dec: owner removed the "Untold Story of Narak" name from the middle of the video (profile.yaml watermark off).

## Scorecard (autopilot, from 25 Dec 2026 - rules in autopilot.md)
date | ep | views | avg watch s | watch % | shares | saves | follows | grade
(25 Dec 2026, 09:00: first scorecard run. Median of the last 14 reels 48 h+ = 3088 views. The two Mokshada posts of 19 Dec are listed by time: posted.txt has no link, so which one is the trial is not sure.)
2026-12-16 | s017-kapde-kya-karen | 19604 | 26.1 | 52 | 425 | 85 | ? | HIT
2026-12-17 | s018-mundan-kyon | 2978 | 18.6 | 41 | 20 | 5 | ? | OK
2026-12-18 | s019-pret-sudev | 5182 | 28.5 | 28 | 47 | 26 | ? | OK
2026-12-19 | s023-agla-janam-1 | 770 | 10.4 | 33 | 6 | 2 | ? | FLOP
2026-12-19 | sharab reel (caption: शराब पीने वाले के साथ…) | 1584 | 16.1 | ? | 114 | 4 | ? | OK
2026-12-19 | e01-mokshada-ekadashi / e01t-trial (13:03 UTC post) | 37806 | 12.8 | ? | 625 | 133 | ? | HIT
2026-12-19 | e01-mokshada-ekadashi / e01t-trial (15:26 UTC post) | 2501 | 7.6 | ? | 14 | 8 | ? | OK
2026-12-20 | e02-ekadashi-chawal | 58969 | 13.1 | 29 | 729 | 73 | ? | HIT
2026-12-20 | e03-som-pradosh | 3197 | 12.0 | 24 | 22 | 15 | ? | OK
2026-12-21 | e04-mangalwar-baal | 1432 | 10.4 | 22 | 27 | 0 | ? | FLOP
2026-12-22 | e05-annapurna-jayanti | 13929 | 12.8 | 43 | 68 | 17 | ? | HIT
2026-12-22 | e06-datta-jayanti | 2976 | 8.4 | 23 | 14 | 7 | ? | OK
2026-12-23 | s027-ghar-lautti-aatma | 124807 | 17.2 | ? | 424 | 100 | ? | HIT (trial reel, 21:00-22:38 slot)
  s027 update 25 Dec 09:00 (34 h): 310042 views, avg watch 17.7 s = 53%, 762 shares, 266 saves, 175 comments - HIT, still growing.

## Experiments (max one rule change per week; judged after 7 days)
- 25 Dec 2026: NEW FORMAT starts (question hook, complete 60-90 s answer, source on screen, remedy, premium cover,
  trial SS_PERFORMANCE, 21:00 IST). Judge on 1 Jan 2027 against the Dec median (about 2,000 views).
- 25 Dec 2026, PROPOSAL (no rule change yet, Sunday review decides): watch % was under 40 in 4 of the last 5 festival reels
  (e02 29, e03 24, e04 22, e06 23; e05 43 with fast cuts). That is the hook rule (3 of 7), but all of them are the Dadaji format that
  was stopped on 23 Dec. s027 (Narak theme, "आपकी आत्मा" hook, fast cuts) has 53%. So: keep the s027 hook shape and judge the
  60-90 s answer format (s028, s030) first; note their length makes watch % lower, so compare watch seconds too.

## 25 Dec 2026 - why s027 got 3.2 lakh and s031 (panchak) 4k
- s027: 33 s, Veo clip per line + auto cuts + whoosh, emotional family angle (soul cries, son's pind), "आपकी आत्मा" first words,
  answer in the last line, 53% avg watch (17.7 s). s031: 43 s, still pictures + slow crossfades, no whoosh, rules/fear topic,
  remedy list at the end, 31% avg watch. s028 (same topic as s027, 25 lines lecture) got 703.
- 6 trial reels on 25 Dec (5 shawl + panchak) competed with each other.
- Lesson: keep the s027 recipe (30-35 s, motion every line, family emotion, payoff at the end). Test: s032 = भाग 2 with the same recipe.

## 26 Dec 2026 - hook test s034 (compare with s033, same topic, posted the same day)
- 10:00 numbers: s032 (11 h) 1.7k views, skip 33%, 49% watched, 1 share; s031 (21 h) 4.5k, skip 44%, 31% watched, 34 shares.
- s033 gives the answer in line 1 ("86,000 योजन"). s034 opens a question at 0 s and answers it at 25 s, then gives a reason for the
  comment line (ch. VIII: Yama tells his servants not to bring the one who meditates on Hari). Compare skip rate, watch % and shares after 24-48 h.
- Owner: the comment ask must follow from the story, never a bare "कमेंट में लिखिए".
