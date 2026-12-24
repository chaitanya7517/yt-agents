# AYAS Health AI - 3D video marketing plan (23 Dec 2026)

> 24 Dec 2026: the videos now go out on a GENERIC fitness channel, **FitXray 3D** (`channels/fitxray-3d`, @fitxray3d).
> AYAS is its first sponsor (end card + caption link); other gyms/apps can be promoted the same way.

Goal: Zack D.-style 3D "inside your body" Shorts/Reels that people share, each ending with a soft
push to the free AYAS app (Play Store `app.gymoryx.in`, web ayas.app).

## 1. What we are selling (from the Play Store page + ayas.app)
- Free health AI: AI workouts (home / gym / outdoor, by level, equipment, time), AI diet plans with
  calories + macros + recipes, AI coach chat, trackers (water, steps, sleep, weight), progress charts, reminders.
- 380+ exercises, 6,950+ foods - **Indian foods first** (poha, paneer roti, varan bhat, sambar).
- "Free forever, no card". Web + Android. Business plan for gyms/coaches from Rs 449/month (WhatsApp sharing).
- Now: 5K+ downloads, 4.5 stars from 37 reviews, v1.0.7 (18 Sept 2026). Small base, so every install counts.
- Our edge vs big apps: free, Indian food, AI that plans for you. Every video should show one of these.

## 2. The style to learn from (zackdfilms: 11.6M followers, 4,462 posts)
Learn the formula, never copy his videos, characters or look one-to-one.
- 25-40 s, one question per video ("What happens to your body when...?").
- Hook in the first second: the shocking moment shown, not explained.
- Clean 3D look, cut-away views (skin, stomach, muscle opens up to show the inside), close-ups, ~1 s cuts.
- Calm human narrator, two lines of white captions in the middle, real foley sounds.
- Ends on a twist or a useful takeaway - that is where AYAS fits.
- Our proven taste (curiosity-3d, 22 Dec): close-up only, 1-1.5 s cuts, voice first then one clip per line,
  human voice (Gemini "Orus").

## 3. Content pillars (every video = one body fact + one app feature)
| Pillar | Example hooks (Hindi/Hinglish) | App feature at the end |
|---|---|---|
| Indian food inside you | "1 samosa vs 2 roti - pet ke andar kya hota hai?", "Chai khane ke turant baad = iron gayab?" | AI diet + food database (calories, macros) |
| Workout science | "Leg day ke agle din dard kyun? (DOMS)", "Pushup karte waqt 12 muscles", "Protein muscle kaise banata hai" | AI workout + 380 exercises |
| Daily habits | "10,000 steps pe body mein kya badalta hai", "Paani kam piya to kidney kya karti hai", "6 ghante neend vs 8" | Trackers + reminders |
| Myths busted | "Raat ko chawal = mota?", "Sirf cardio se pet kam?", "Ghee bura hai?" | AI coach answers your question |
| Transformations (character) | "Rahul ke 30 din: andar kya badla" - an original 3D character over a series | Progress charts |

Rules: facts only from a research note per video (sources listed, as in research.md); no medical claims
("cures", "lose 10 kg"); add "general info, not medical advice" in the caption, same as the app says.

## 4. Video recipe (30 s Reel)
1. 0-1 s hook clip (the shocking inside view) + headline text.
2. 1-25 s: 15-20 close-up 3D clips, one per narration line.
3. 25-30 s: takeaway + app screen ("Apna free diet plan banao - AYAS, link in bio"). No hard sell.
4. Captions in the IG safe zone, foley + light music, 9:16.

## 5. Models (what to configure in Azure "loveisnew")
| Job | Model | Status |
|---|---|---|
| Research, script, hooks, prompts, captions | gpt-6.2-astra (or gpt-6.3-astra, newer) | 6.2 works now |
| 3D key frames / consistent character | gpt-image-2.5-sunburst (or Gemini, as today) | deploy |
| Moving 3D clips with sound | sora-2 (keep Veo as the comparison) | deploy |
| Voice | Gemini Orus (owner's pick); test gpt-audio-1.5 against it | optional |
Pilot both Sora 2 and Veo on the same script; keep whichever looks better.

## 6. Marketing plan
- Where: a new Instagram page for AYAS (+ YouTube Shorts with the same video). 1 Reel a day.
- Bio: "Free Health AI - workouts + Indian diet plans" + Play Store link. Pin the 3 best Reels.
- Comment hook: "Comment DIET and get a free plan link" (reply by hand or with an auto-DM).
- Measure: Play Console installs per day vs Reel views; use a Play Store link with a UTM tag per platform
  (`&referrer=utm_source%3Dinstagram`) so installs from Reels can be counted.
- Gyms/coaches: a separate short series on the Business plan (WhatsApp sharing) for the Rs 449 plan.
- After 2 weeks: the weekly-review agent ranks topics by views + saves + installs; make more of the winners.

## 7. Open questions for the owner
1. Instagram handle for the new page (or post on an existing one?).
2. Language: Hindi, Hinglish or English?
3. Can we show real app screens (screen recording) at the end?
