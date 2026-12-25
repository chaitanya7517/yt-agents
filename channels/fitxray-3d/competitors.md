# FitXray 3D - competitors and market research (24 Dec 2026)

Study only: never copy their lines, characters or pictures. Numbers below are from public pages and the
YouTube Data API on 24 Dec 2026; the trade-press numbers are rough (mixed years and countries) and are marked that way.

## 1. The New Year season in numbers

| Fact | Number | Source (quality) |
|---|---|---|
| January's share of US gym sign-ups for the year | 10.6%, the biggest month (small second bump in May) | GymMaster 2025 Gym Trends Survey (good) |
| Same, older industry figure | ~12% of the year's sign-ups (IHRSA) | Glofox / ukactive (ok) |
| Planet Fitness, January | ~400K new members a month, about a quarter of its ~1.7M a year | Barchart (ok) |
| India, January gym sign-ups | +35-40% vs earlier months (Bengaluru); +40-50% business in January (Chennai chain) | Deccan Herald, DT Next (owner quotes, rough) |
| Fitness app installs in January | +61% US installs vs December (Jan 2021); +80% downloads of top apps (Jan 2020 vs 2019) | Statista (good, older) |
| 30-day retention of January fitness-app users | 3.4% to 15.8% | Apptopia (ok) |
| India drop-off | ~75% of New Year joiners stop after a month (Chennai manager); ~10% still regular after a year (2017 Mumbai/Delhi study) | DT Next, Hans India (rough) |
| India fitness market | INR 16,200 cr (2024) -> INR 37,700 cr (2030) | Deloitte x HFA, Sep 2025 (good) |
| "Quitter's Day" (when most resolutions drop) | **Tue 12 Jan 2027** (Strava x Runna 2026: second Tuesday). Older framing: second Friday = **Fri 8 Jan 2027** | Strava x Runna / endurance.biz; Deseret (ok) |

What this means for us:
- The window is **26 Dec - 10 Jan** for "start" content (people searching and installing), then **8-20 Jan** for
  "don't quit" content (the drop-off), then **Feb** for habit/consistency content (the people who stayed).
- Installs are cheap in January but most people churn within 30 days, so the app must win *week 2-4*, not day 1.
  A 30-day series that gives a reason to come back every day fits that exactly.

## 2. The million-view fitness Shorts (YouTube API, search order=viewCount, Shorts, 24 Dec 2026)

| Views | Length | Channel (subs) | Video | Hook (first spoken words, auto-captions) |
|---:|---:|---|---|---|
| 69.5M | 40 s | @factoholic (24.0M) | Why Do We Get Muscle Cramps 😱 | 3D anatomy "why" question |
| 69.4M | 18 s | @drbodyfuelstudio (58K) | Muscle Building & Fat Loss Workout | small channel, 3D muscle workout clip - proves the format can break out without subs |
| 39.6M | 31 s | @goharsguide (8.1M) | The Effects of Sugar | "what happens inside you" |
| 33.0M | 13 s | @simplihowww (791K) | How Muscles Actually Grow 😱 | "When you work out, you are actually tearing your muscles on a microscopic level. But don't worry…" |
| 23.9M | 34 s | @howyouthrive (190K) | How Muscles Actually Grow | story: "When he was 16, he could barely lift a single dumbbell. He thought he was failing…" |
| 23.7M | 47 s | @drwealz (688K) | Muscle Hypertrophy Explained | "To gain muscle through weight lifting, you must have both…" |
| 27.0M | 54 s | @jeffnippard (8.8M) | The Best Back Exercise No One Knows | "Most people do their T-bar rows like this. But…" (form correction) |
| 25.8M | 46 s | @jeffnippard | Don't Skip These 3 Biceps Exercises | "Here are my top three bicep exercises of all time. In third place…" (ranked list) |
| 21.9M | 18 s | @sciepro (2.1M) | Growth of subcutaneous fat | pure 3D medical animation, no voice needed |
| 20.2M | 16 s | @smartdoctor1 (3.9M) | Inside the Cardiac Cycle 🫀 | pure 3D inside view |
| 16.0M | 45 s | @davisdiley (2.7M) | How to Target Your Back | "If you use an overhand grip like this you'll target…" (muscle map per grip) |
| 11.9M | 58 s | @squatuniversity (7.0M) | Side Effects Of Too Many PULL-UPS! 😳 | "I think it's safe to say big lats are a side effect of many, many pull-ups. But here's the problem." |
| 11.5M | 25 s | @healthyemmie (741K) | What Happens To Your Stomach When You Eat Too Quickly | "This is your stomach when you eat slowly, and this is your stomach when you eat too quickly." (A vs B) |
| 9.9M | 27 s | @insight_fusion_official (576K) | How Do Muscles Get Bigger? | "When you lift weights regularly your muscles grow… but on a microscopic level…" |
| 9.2M | 48 s | @jeffnippard | If You Lost Muscle, Do This First (posted 26 Jan 2026) | "If you've been out of the gym for more than a few weeks… there's good news. Muscle memory is real" - a comeback hook made for January |
| 8.7M | 27 s | @creativelearning3d (1.3M) | Muscle Tear and Normal Hypertrophy Explained | "When you lift weights your muscles experience tiny micro tears…" |
| 8.9M | 23 s | @zackdfilms (30.1M YT; ~11.6M IG) | Why Do We Hiccup? 🤔 | the house style we learn from |

Raw list: `analytics/top_shorts_2026-12-24.json`; re-run with `python -m ytagents outliers fitxray-3d --query "..." --shorts`
once FitXray has its own token.

### The 6 hook shapes that win (our names)
1. **"This is what happens inside your ___ when ___"** - inside view in frame 1 (simplihow, insight_fusion, our a002).
2. **A vs B on screen** - "This is your stomach when you eat slowly, and this is when you eat fast" (healthyemmie).
3. **"Most people do ___ like this. But…"** - form correction with the muscle lit up (Jeff Nippard, Davis Diley).
4. **Ranked list** - "top 3 … in third place…" keeps people to the end (Nippard).
5. **Comeback / good news** - "If you stopped the gym, here's the good news" (Nippard, January post). Perfect for 1-20 Jan.
6. **Mini story of one person** - "When he was 16 he could barely lift…" (howyouthrive). Matches our original-character idea.

Shared by all: 13-55 s, the claim in the first 2 s, no greeting, the body part *visible* immediately, one idea per video.
Short wins: 13-30 s versions get the biggest raw numbers; 40-55 s works when it teaches steps (Nippard, Squat University).

### Instagram follower counts
zackdfilms ~11.6M (counted 23 Dec). Not counted yet for the rest (Instagram was not checked per account; do it in the first
Sunday review). Jeff Nippard, Davis Diley and Squat University all cross-post the same vertical master to Instagram,
the same plan we use.

## 3. How gyms and fitness apps sell in the New Year (what's common)
- **Gyms:** no joining fee / Rs 1 or $1 enrolment, month-to-month instead of a contract (Anytime Fitness 14 Dec-31 Jan),
  "3 months free" for retention (Retro Fitness), bring-a-friend for a week, 6-10 week "challenge" passes with
  check-ins and body scans, February partner offer around Valentine's Day, a win-back offer when visits drop.
- **Apps:** HealthifyMe ran a month-long January "FitFest" (live workouts, cooking) and framed campaigns as
  "more than a resolution, a way of life"; most apps push a free trial or a free challenge in January.
- **Creators -> app (the funnel):**
  - Link in bio (simple; vendor figure: 1.5-3% of profile visitors convert).
  - **Comment a keyword -> automatic DM with the link** (ManyChat-style; vendor-reported 12-25% for coaches, 30-60% of
    commenters trigger it). Also boosts the reel because comments rise. Needs an Instagram automation tool.
  - Free **7/21/30-day challenge** as the offer (named by funnel guides as the best-converting fitness product).
  - UGC / duets: viewers post their day-N result with a hashtag.
  - Before/after: only real, consented, dated, with "results vary" - we will not fake any.
  - Gym partnerships: a gym shares the reel / runs the challenge with its new January members.
  The conversion figures are vendor claims; we will measure our own (UTM link per platform, Play Console installs).

## 4. Our edge
- Nobody in the top list combines **3D inside view + 3 save-able steps + an Indian-food angle** in English.
- Big 3D channels (factoholic, zackdfilms, sciepro) teach curiosity, not what to do; trainers (Nippard, Diley)
  teach what to do but film in a gym. We sit between: see it inside, then do it today.

Sources: GymMaster 2025 survey https://www.gymmaster.com/blog/gym-trends-survey-2025/ ·
Glofox https://www.glofox.com/blog/6-new-years-resolution-gym-statistics-you-need-to-know/ ·
Barchart https://www.barchart.com/story/news/28996697/new-years-resolution-rally-are-gym-stocks-a-sure-fire-bet-for-q1-growth ·
Second Measure https://secondmeasure.com/?p=364 ·
Statista https://statista.com/statistics/1239806/growth-top-fitness-mobile-apps-downloads , https://statista.com/statistics/1246833/monthly-growth-in-us-fitness-app-installs ·
Apptopia https://apptopia.com/en/insights/health-fitness-app-performance-january-21-device-connected-apps-see-revenue-grow/ ·
Strava x Runna https://endurance.biz/2026/industry-news/strava-x-runna-data-pinpoints-second-tuesday-of-january-as-quitters-day/ ·
Deseret https://www.deseret.com/lifestyle/2026/12/21/new-years-resolutions-success-reframing-mental-health-habits-goals-quitters-day/ ·
Deccan Herald https://www.deccanherald.com/india/karnataka/bengaluru/fitness-mania-peaks-in-jan-792547.html ·
DT Next https://www.dtnext.in/news/chennai/new-year-resolutions-see-boom-time-in-city-gym-memberships ·
Hans India https://www.thehansindia.com/posts/index/Amaravati-Tab/2017-01-28/Why-do-people-quit-gym-within-a-month/276395 ·
Deloitte https://www.deloitte.com/in/en/about/press-room/indias-fitness-market-to-double-by-2030-per-a-deloitte-and-hfa-report ·
HealthifyMe FitFest https://techradar.com/in/news/virtual-fitness-comes-calling-this-january-courtesy-the-healthifyme-app ·
afaqs https://www.afaqs.com/news/advertising/is-the-time-ripe-for-healthifymes-maiden-ad-campaign ·
Zenoti https://www.zenoti.com/thecheckin/january-gym-marketing-ideas · Which? https://www.which.co.uk/news/article/how-to-save-money-on-a-gym-membership-azBLx1W3yjlh ·
Retro Fitness https://athletechnews.com/retro-fitness-bets-on-retention-with-3-month-free-trial/ ·
Les Mills https://www.lesmills.com/br/articles/how-your-club-can-smash-the-new-year-sales-rush ·
ManyChat https://manychat.com/blog/success-stories/golds-gym/ · CreatorFlow https://creatorflow.so/blog/instagram-funnel-fitness-coaches/ ·
ReplyRush https://www.replyrush.com/post/instagram-automation-fitness

## 7. Exercise-tutorial content on Instagram (owner question, 25 Dec 2026)

Direction: be the beginner's mentor (plan, form, food). Follower numbers are third-party estimates and differ by date.

| Account | What they post | Size (est.) | Lesson for us |
|---|---|---|---|
| Muscle & Motion (@muscleandmotion) | 3D anatomy model doing the exercise, target muscle in red, right vs wrong form; app with 1200+ exercises | 1.5M-4.2M IG (company pages) | Closest to our idea, and anatomy-exact. Ours must be just as exact but more modern, with a voice and one beginner step per reel |
| Squat University (@squat_university, Dr Aaron Horschig, physical therapist) | Real person: one fault, why it hurts, the fix/drill | ~3.6M IG, 6.8M YouTube | Gold standard for "exact": one fault + reason + fix, from a physical therapist |
| Jeff Nippard / Built With Science (Jeremy Ethier) | Studies on screen, exercise rankings, simple 3D/graphic muscle overlays | millions | Every claim backed by a study; we do the same through research.md |
| Andrew Kwong (@deltabolic) | Form breakdowns, physio | ~2.5M | Short, single-move cues |
| India: Vikram Singh Fitness, Guru Mann, Shivoham | Hindi/English, science-minded, form plus mobility | large | Hindi gap: few do exact 3D form in simple language |

What gets saved (creator-marketing blogs, not Instagram data): right-vs-wrong side by side; one exercise + one cue per reel;
follow-along routines with sets/reps on screen; 15-30 s; hook in the first 1-3 s; "3 exercises for X" carousels.

Accuracy rules for our 3D form reels:
- Each form cue must come from a source in research.md: NSCA/ACSM guidance, a physical-therapy text or a peer-reviewed paper (EMG studies for "which muscle works"). No cue from creators alone.
- Before voice, check the 3D render against the cue (knee path, bar path, spine angle). If the Veo clip shows wrong form, remake it. Never post wrong form.
- Only say "this muscle works most" when an EMG or hypertrophy study shows it; otherwise say "main muscles".
