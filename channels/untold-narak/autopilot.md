# Untold Narak - daily autopilot (owner approved 24 Dec 2026, replaces the 13 Dec / 14 Dec rules)

Owner: "rozana ek reel, mera daily intervention nahi rahega." Instagram is the main platform; YouTube gets the same
video as a free extra. Posting needs NO owner approval (Narak autopilot exception in CLAUDE.md). Ask the owner only for logins.

## Schedule (IST)
| When | Task | What |
|---|---|---|
| 07:30 daily | `narak-autopilot-morning-2` | score reels, pick topic, make tonight's reel, queue it |
| 21:00 daily | `narak-autopilot-post-9pm` | post the queued reel: Instagram trial (SS_PERFORMANCE) + YouTube, comment |
| Sun 10:00 | `narak-weekly-review` | topic bank refresh, at most one rule change, 5-line report to owner |

One reel per day, never more (2-3 a day split the views in Dec). Time test: 21:00 fixed until 7 Jan 2027, then
13:30 for 7 days (8-14 Jan), keep the slot with the higher median views; never change time and format in the same week.

## Fixed dates (a reel made for one date)
A reel listed here is posted at 21:00 on that date INSTEAD of the first queue line (the queue waits one day).
Such reels are NOT put in queue.txt. The morning run of that date only prepares it (approve, YouTube, reels branch).
| date | episode | note |
|---|---|---|
| 2026-12-31 | (none - s029 posted 24 Dec) | s029-pitru-rin-2027 was moved by the owner to 24 Dec 19:00 IST (trial, one-time task post-narak-s029-trial-7pm); nothing extra on 31 Dec, the queue runs as usual |

## Reel format (see competitors.md for the evidence)
1. 0-1 s: the title question spoken + on screen, no greeting. Bhola (= the viewer's own soul) close-up. 2-3 stacked
   questions in the first 5 s, one shock word or number.
2. Complete answer, step by step, 60-90 s (up to 120 s if every line adds a fact). Garuda asks Vishnu frame is welcome.
3. Source on screen: "गरुड़ पुराण, <कल्प/अध्याय>". Say "शास्त्र कहता है", never "मैंने देखा".
4. One remedy the viewer can do for their family (only from research.md).
5. Golden mukti beat + "कमेंट में जय श्री हरि लिखें" + share line.
6. Cover `release/cover.jpg` 1080x1920: premium cinematic picture, max 5-word question, one highlighted word/number,
   same layout every reel. Push it to the `reels` branch as `untold-narak/<ep>_cover.jpg` next to the mp4.
7. `release/meta.json`: `"insta_trial": "SS_PERFORMANCE"` (Instagram shows it to non-followers first and shares it to
   followers by itself when it does well).

## Topics: 70 / 20 / 10
- 70% proven topics, our own script: topics with millions of views on YouTube (24 घंटे, 13 दिन, पहली रात, गया पिंडदान,
  बच्चों की आत्मा, नरक के प्रकार, …). Those channels are not on Instagram. Never copy their words or pictures.
- 20% Hindu calendar with a pitar/naraka/moksha angle (अमावस्या, एकादशी, पितृ पक्ष, संक्रांति), posted the evening before.
- 10% experiments (new hook style, अम्मा episode). Mark them `[exp]` in calendar.md.
- Topic bank = `calendar.md` (keep >= 30 open rows). A topic is not repeated within 30 days. A HIT gets a "भाग 2"
  with a new angle within 7 days. Viewer questions in our comments are the best new topics.

## Scorecard (every morning, reels 48 h or older)
`python -X utf8 -m ytagents insta-stats untold-narak` -> one line per reel in `learnings.md` under "Scorecard":
date, ep, views, avg watch s, watch % of length, shares, saves, follows (if available), grade.
Median = median views of the last 14 scored reels.
- HIT >= 3x median · OK · FLOP < 0.5x median.

## Change rules (judgement, not panic)
- One FLOP = no change. Write the line, move on. Good reels sometimes do not take off.
- Change a rule only when the same weakness is in 3 of the last 7 reels:
  - watch % < 40 -> hook problem (first 3 s)
  - watch OK but shares+saves < 1% of views -> ending / remedy / CTA problem
  - watch OK but reach low -> topic or cover problem
- HIT -> copy its hook shape into the next reels and plan its भाग 2.
- At most ONE rule change per week (Sunday review decides; mornings only propose). Write it in learnings.md under
  "Experiments" with the date; judge it after 7 days: keep or roll back, write the result.
- Never relaxed: facts only from research.md, QA must PASS, no copying, original characters.

## Failures
- Making fails twice -> post the next reel already in queue.txt if any; else no post today. Report.
- Login / token error -> report which login; never type a password. (Instagram uses the never-expiring business
  token of system user jyotish-publisher in TinyVerse Studio.)
- Two failed days in a row -> say it at the top of the report.
