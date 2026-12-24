# FitXray 3D - New Year 2027 campaign plan (draft for the owner, 24 Dec 2026)

Evidence: `competitors.md` (season numbers, top Shorts, hooks, funnels). Older AYAS plan: `docs/ayas-marketing-plan.md`.
Status: **DRAFT, waiting for the owner's go-ahead.** Nothing runs until he says yes.

## 0. Which app? (owner to confirm)
The repo says the channel is a *generic* 3D gym/diet channel and the end card promotes **AYAS Health AI**
(Play Store `app.gymoryx.in`, web ayas.app: free AI workouts + Indian diet plans, 5K+ downloads, 4.5★).
If the owner's own app is a different one (called "FitXray 3D"), only the name, link and screenshots on the end card change;
the plan below stays the same. If AYAS is the owner's own app, no "paid partnership" label is needed.

## 1. Positioning (one line)
**"See what your workout does inside your body in 3D, then get the plan that does it for you."**
- Channel = trust: 3D inside view + 3 save-able steps, brand-free teaching (keeps the reach).
- App = the "do it" step: a free plan built for *your* body and *your* (Indian) food.
- January angle: "You'll start the gym in January. Most people quit by 12 Jan. Here's what's happening inside you,
  so you don't."

## 2. The calendar: 4 phases, 26 Dec - 28 Feb (1 reel a day, never more)

| Phase | Dates | What people feel | What we post |
|---|---|---|---|
| 0. Warm-up | Sat 26 Dec - Thu 31 Dec | "I'll start on the 1st" | a002 leg-day (26 Dec), "Your body on day 1 of the gym", "Don't start the gym until you know this", "What 1 week off sugar does", teaser for the pull-up challenge (31 Dec) |
| 1. Start | Fri 1 Jan - Sun 10 Jan | motivated, sore, confused | **Series A "Your Body After…"** (day 1, 3, 7) + **Series B "30 Days to Your First Pull-up" ep 1 on 1 Jan** + form fixes (squat, push-up) |
| 2. Quitter's week | Mon 11 Jan - Wed 20 Jan | sore, bored, busy; **Quitter's Day = Tue 12 Jan** (older framing Fri 8 Jan) | "Why you want to quit on day 12 (and what your body is doing)", "Missed a week? Muscle memory is real", "The 10-minute workout that still counts", "Your body after 2 weeks" |
| 3. Habit | Thu 21 Jan - Sun 14 Feb | the ones still going want results | Indian plate in 3D (dal, paneer, roti vs rice), protein, sleep, steps; pull-up finale ~30 Jan; Valentine's "gym partner" reel (13 Feb) |
| 4. Proof | Mon 15 Feb - Sun 28 Feb | "is it working?" | "Your body after 6 weeks of gym" (honest timeline from research), myth-busters, best-of the challenge, viewers' own results (UGC, only real) |

Weekly rhythm (so the morning run knows what to make):
| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|
| Form fix in 3D | Your Body After… | Indian plate in 3D | 30-day pull-up ep | Myth busted | A vs B | best-performing shape of the week, part 2 |

## 3. The series

**A. "Your Body After…" (anchor series, ~10 eps)** - day 1 · day 3 (soreness) · 1 week · 2 weeks · 30 days · 6 weeks of gym;
also "after 1 week without sugar / 7 days of 8 h sleep / 10,000 steps". Only what research shows at that time point
(e.g. early strength gains are mostly the nervous system; visible muscle takes weeks). No promises of kilos or abs.

**B. "30 Days to Your First Pull-up" (challenge, 10 eps, every 3rd day, 1-30 Jan)** - an original 3D character
(working name "Arjun", our own design), each episode = the muscle in 3D + one drill (dead hang, scapular pulls,
negatives, band rows) + "Day N". CTA: "Comment PULLUP for the free 30-day plan". Finale: he does one rep,
honest: "it took 30 days for him; for you it might take 60, and that's fine."

**C. "Most people do ___ like this" (form fix)** - squat depth, push-up elbows, deadlift back, bench shoulders, rows (Nippard shape, 3D muscles).

**D. "Indian plate in 3D"** - 1 samosa vs 2 roti, how much protein is in dal, chai right after a meal, rice at night.

**E. Myth busted** - lactic acid, spot reduction, "sweat = fat loss", "carbs at night".

**F. A vs B** - slow vs fast eating, 6 h vs 8 h sleep, stretch before vs after.

## 4. Hooks and covers
- Hook in the first 1-2 s, spoken + on screen, body part visible in frame 1, no greeting. Use the 6 shapes from
  `competitors.md` (inside view, A vs B, "most people do it like this", ranked list, comeback/good news, mini story).
- Example lines:
  - "This is what happens inside your body on your first day at the gym."
  - "Most people quit the gym on January 12th. Here's what's happening inside them."
  - "Missed the gym for a week? Your muscles didn't forget. Here's the proof."
  - "Most people do push-ups like this. Look at the shoulder."
  - "This is 1 samosa inside you. This is 2 rotis."
  - "Day 1 of 30. He can't do a single pull-up. Yet."
- Cover (1080x1920, `release/cover.jpg`): the 3D inside view + max 5 words, one word in yellow
  (e.g. "LEG DAY PAIN? FIX ⬇", "DAY 12: WHY YOU QUIT"), same layout every reel; series badge top-left ("DAY 7/30").
- Length: 25-45 s (top Shorts are 13-55 s; ours teach 3 steps so ~35-45 s).

## 5. CTA path to the app (simple -> stronger)
1. **End card** (last 5-8 s, already built: `tools/endcard.py`) + "Follow for one body fact you can actually use".
2. **Caption + pinned comment**: the 3 steps in text (saves) + "free plan - link in bio".
3. **Bio link** = Play Store with a referrer tag per platform, so installs from Reels can be counted in Play Console:
   `https://play.google.com/store/apps/details?id=app.gymoryx.in&referrer=utm_source%3Dinstagram%26utm_campaign%3Dny2027`
   (YouTube: `utm_source%3Dyoutube` in the description).
4. **Comment keyword -> automatic DM** ("Comment PLAN / PULLUP"): biggest lever (more comments = more reach + a direct
   link in the DM). Two ways: (a) a ready tool like ManyChat (free tier, the owner connects the page), or (b) we build a
   small `ytagents` job on the same business token that replies privately to keyword comments every 30 min
   (needs the Instagram messaging permission added to TinyVerse Publisher). Pick one.
5. **Free 30-day plan inside the app** = the offer (no card, no paywall). If the app can make a shareable
   "30-day pull-up / beginner gym plan", that is the best January hook.
6. Later (Feb): **gym partnerships** - a local gym shares the series to its January joiners; the app's
   Rs 449/month business plan for coaches gets 1-2 reels of its own.

## 6. What runs on autopilot (like Untold Narak) - needs the owner's OK
Today CLAUDE.md says every FitXray post needs the owner's approval. If he agrees, we add a third exception:

| When (IST) | Task | What |
|---|---|---|
| 07:30 daily | `fitxray-morning` | scorecard of reels 48 h+ old, pick today's topic from `calendar.md` by the weekly rhythm, research (facts only from research.md) -> script -> Gemini 3D clips + voice Orus -> build -> QA PASS -> approve -> queue |
| 19:00 daily | `fitxray-post` | post the queued reel: Instagram Reel with trial (SS_PERFORMANCE) + YouTube Short (13:30 UTC = 08:30 US Eastern, also catches the US morning), pinned comment |
| every 30 min (optional) | `fitxray-dm` | keyword comments -> private reply with the app link |
| Sun 10:00 | `fitxray-weekly-review` | scorecard (views, watch %, saves, shares, follows + Play Console installs if available), at most ONE rule change, topic bank refresh, 5-line report to the owner |

Time test: 19:00 fixed until 31 Jan (no change during Quitter's week), then 07:00 for 7 days (1-7 Feb); keep the slot
with the higher median views. Grades as in Narak: HIT >= 3x median of the last 14, FLOP < 0.5x; change a rule only
when the same weakness shows in 3 of the last 7.
Failures: make fails twice -> no post that day, report; never type a password; login problems go to the owner.

## 7. Honest-claims rules (never relaxed)
- Facts only from the episode's research.md with sources; numbers said exactly as the study says.
- No fake transformations, no AI "before/after" of a real person, no "lose 10 kg in 30 days", no "cures"/"guaranteed".
- A character's progress is shown as a story ("for him it took 30 days; for you it may be longer").
- Caption always: "General information, not medical advice." Synthetic-media box ticked on YouTube.
- Paid partnership label + YouTube paid-promotion box whenever a client pays (not needed if it's the owner's own app).
- Original characters and our own 3D; never copy a creator's script, look or character.

## 8. What the owner must provide (short list)
1. **Which app** is the CTA: AYAS Health AI (app.gymoryx.in) or another app called FitXray 3D? Its store link (Android, iOS?).
2. **Accounts** (checked 24 Dec: none exist yet): create YouTube channel **@fitxray3d** and Instagram **@fitxray3d**
   (switch it to a Professional/Business account). Then we connect: YouTube token with the `connect-youtube` skill
   (he clicks Allow once), Instagram via business.facebook.com -> TinyVerse Studio -> Accounts -> Instagram accounts -> Add,
   then System users -> jyotish-publisher -> assign @fitxray3d (never "Revoke tokens").
3. **Screenshots or a 15-s screen recording** of the app (plan screen, diet screen) for end cards.
4. **The offer**: is the app free forever? Can it give a "30-day beginner / pull-up plan"? Any New Year code?
5. **Install numbers**: Play Console access (or a weekly screenshot) so the Sunday review can count installs per reel.
6. **Yes/no on autopilot** (section 6) and on the comment-to-DM tool (ManyChat or our own).

## 9. Ready now
- **a002 "Why Your Legs Hurt After Leg Day (+ 3 Fixes)"**: 45.6 s, 1080x1920, -14.7 LUFS, facts match research.md
  (Dupuy 2018, Morton 2018, Lamon 2021), `release/meta.json` written. Missing: the two accounts, a cover (optional for Shorts),
  and the owner's approval. Proposed slot: **Sat 26 Dec, 19:00 IST**, public.
