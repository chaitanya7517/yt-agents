# Curiosity 3D - plan proposal for the owner (24 Dec 2026, waiting for OK)

Evidence: `competitors.md`. Owner taste (22 Dec): close-ups only, ~1 s cuts, Gemini voice Orus, one Veo clip per line.

## 1. Format
- 24-30 s, 65-80 words, voice Orus (~2.7 words/s), no greeting, no outro, last line flows into the first (loop).
- Hook = one of the 3 proven shapes: "When you ...", "If you ...", "Most people think ... but".
  Frame 1 = the object/body part already in action, extreme close-up.
- Look: photoreal macro close-ups from Veo (subject in the centre third), cut to 1-1.5 s -> ~20 cuts; Veo's own foley kept;
  very quiet music; yellow word captions in the safe band.
- Title: 3-7 words + 1 emoji ("How An Inhaler Works 🤔"). Cover: sharpest close-up frame + small red arrow, max 3 words.

## 2. 15 proven topics (each had 50M+ views on another channel; our script + research.md per episode)
| # | Pillar | Topic | Hook shape |
|---|---|---|---|
| 1 | body | What happens inside your gut after you eat a banana | When you |
| 2 | objects | Why soda can tabs have a hole (not for straws) | Most people think |
| 3 | body | Why cotton swabs can hurt your ears | Most people think |
| 4 | objects | How an electrical outlet works inside | When you |
| 5 | whatif | Can a fly dodge a bullet? (how fly eyes see slow motion) | If you |
| 6 | body | How an inhaler gets medicine into your lungs | When you |
| 7 | objects | How a car starter motor works | When you |
| 8 | body | How to get water out of your ear (and why it gets stuck) | When you |
| 9 | animals | How cookiecutter sharks bite whales | If you |
| 10 | whatif | How to survive a falling elevator (myth vs fact) | Most people think |
| 11 | body | What happens inside your body after you swallow a pill | When you |
| 12 | engineering | How bridge pillars are built underwater | If you |
| 13 | objects | How a bulletproof vest stops a bullet | When you |
| 14 | body | Can welding light make you blind? | If you |
| 15 | animals | How fish breathe underwater | If you |

## 3. Posting time
21:30 IST daily (= 16:00 UTC = 11:00 New York, 08:00 California, 16:00 London) - US morning + India night.
Narak posts 21:00, so 30 min apart. After 2 weeks test 18:30 IST (= 08:00 New York) for 7 days, keep the better one.

## 4. Cost per day (no new money)
- Veo clips + voice Orus: Gemini Ultra web app (account /u/1/) through the `gemini-web` skill - included in the plan we pay.
  6-8 Veo clips per Short; open max 3-4 tabs at once (Google robot check came after ~10 fast tabs on 22 Dec).
- Assembly: `channels/curiosity-3d/tools/build_short.py` (ffmpeg) - free. Whisper captions - free, local.
- ElevenLabs not needed (Orus is free in Gemini).

## 5. Autopilot (same as Narak, after the pilot is approved)
| When (IST) | Task | What |
|---|---|---|
| 08:30 daily | curiosity-morning | score reels 48 h+, pick next topic, research -> script -> voice -> Veo -> build -> QA, queue it |
| 21:30 daily | curiosity-post | YouTube Short + Instagram trial reel (SS_PERFORMANCE) + cover + pinned comment |
| Sun 11:00 | curiosity-weekly | scorecard, topic bank refresh, max ONE rule change |
Rules copied from Narak: one reel/day; HIT >= 3x median, FLOP < 0.5x; one flop = no change; change a rule only when
the same weakness shows in 3 of the last 7; QA must PASS; facts only from research.md.

## Needs the owner (one time)
1. Instagram page: create `@curiosity3dshorts` (Professional -> Creator/Business), then add it in TinyVerse Studio
   business settings so system user jyotish-publisher can post. Claude then saves the token + user id.
2. YouTube is already connected (token OK, 24 Dec).
