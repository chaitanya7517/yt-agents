# Untold Narak - daily autopilot (owner approved 24 Dec 2026, replaces the 13 Dec / 14 Dec rules)

Owner: "rozana ek reel, mera daily intervention nahi rahega." Instagram is the main platform; YouTube gets the same
video as a free extra. Posting needs NO owner approval (Narak autopilot exception in CLAUDE.md). Ask the owner only for logins.

## ON HOLD (owner, 25 Dec 2026 09:30 IST) - read this first
Owner: the trial reels get few views, the fast-cut transitions are not good; he wants short reels in the s029 theme (silent soft
crossfades, thin written text, no whoosh) and wants to SEE A SAMPLE first.
Correction (owner, 25 Dec ~11:00): NOT the silent music version - a regular reel with Puck VOICE, NO background music, soft crossfades
(short.json `music: none`, `xfade: 0.45`, no `cuts`, no `whoosh`), topic researched first. v2 of s031 is that sample. Until he says yes to the sample `s031-panchak-maut`:
- make runs: make and queue NOTHING (the 07:30 scorecard still runs). Post runs: queue is empty, skip the slot.
- `s030-maut-ka-dard` and `s026-agla-janam-4` (old fast-cut style) are finished but held; do not put them back without the owner.
After his yes: remove this block and write the new format below.

## Schedule (IST) - 3 reels a day from 25 Dec 2026 (owner 24 Dec: "continuous rakho, limit nahi")
| When | Task | What |
|---|---|---|
| 07:30, 11:30, 15:30 | `narak-autopilot-morning-2` | make reels until 2 QA-passed reels wait in queue.txt (max 2 per run); the 07:30 run also does the scorecard |
| 13:00, 18:00, 21:00 | `narak-autopilot-post-9pm` | post the first queue line: Instagram trial (SS_PERFORMANCE) + YouTube public, comments |
| Sun 10:00 | `narak-weekly-review` | topic bank refresh, at most one rule change, 5-line report to owner |

Why 3 is fine now: every reel is a TRIAL reel, shown to non-followers first, so followers' feeds are not flooded
(in Dec, 2-3 normal posts a day split the views; trials change that). Limits: Instagram API 100 posts / 24 h (we use 3);
the real limit is making quality reels in Gemini web (images, voice, Veo) - if Gemini blocks or slows, post fewer,
never lower the quality. Test for 7 days (25-31 Dec): compare views per reel and total views with the 1-a-day week;
the Sunday review of 3 Jan decides 3, 2 or 4 a day. Empty queue at a post slot = skip that slot (no rushed reel).
The Sunday review also compares the three slots (13:00 / 18:00 / 21:00) instead of the old 13:30 time test.
Backlog: none (`s026-agla-janam-4` fixed, QA PASS and queued on 25 Dec).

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
