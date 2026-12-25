# FitXray 3D - daily autopilot (owner approved 24 Dec 2026: "Yes, go ahead" on marketing-plan.md)

One reel a day for the New Year campaign (26 Dec 2026 - 28 Feb 2027). Instagram Reel + YouTube Short, same master.
**Approval (until the owner explicitly confirms the posting exception):** the autopilot makes, checks and queues reels,
but posts ONLY reels that have `release/APPROVED` written by the owner (`python -m ytagents approve fitxray-3d <ep> --by owner`).
CLAUDE.md still requires a human approve for this channel; the owner said "Yes, go ahead" to the plan on 24 Dec, but the
exception line in CLAUDE.md (like Narak/Bino) is added only when he confirms it himself. Once it is in CLAUDE.md, step 7
below may use `--by autopilot`. Ask the owner only for logins, approvals and the items in marketing-plan.md section 8.

## Gate: accounts
Posting starts only when BOTH exist in `profile.yaml`: `youtube.channel_id` and `instagram.user_id`
(owner creates @fitxray3d on both; YouTube via the `connect-youtube` skill, Instagram via TinyVerse Studio ->
system user jyotish-publisher). Until then: the morning run still makes reels, but keeps at most 3 waiting in
`queue.txt` (then it makes nothing and only reminds the owner), and the 19:00 run reports "accounts missing" in 1 line.
If only one account is connected, post to that one.
**Status 25 Dec 2026: both connected** (YouTube UCFamEjrXem7an-CxTdicAUw, Instagram 17841454660231870, Creator/Education). Gate open. Instagram posts as a NORMAL reel (no insta_trial) until the account has 1000 followers - trial reels are refused below that.

## Schedule (IST)
| When | Task | What |
|---|---|---|
| 11:00 daily | `fitxray-morning` | scorecard, pick today's row from `calendar.md`, make the reel, QA, approve, queue |
| 19:00 daily | `fitxray-post-7pm` | post the first queued reel: Instagram trial (SS_PERFORMANCE) + YouTube, pinned comment |
| Sun 11:30 | `fitxray-weekly-review` | scorecard week, at most ONE rule change, refresh calendar pool, 5-line report |
(11:00 so it does not clash with Narak 07:30, Jyotish 08:00 and Bino 09:30 in the shared browser.)

Time test: 19:00 fixed until 31 Jan (no change in Quitter's week), then 07:00 IST for 1-7 Feb; keep the slot with
the higher median views. Never change time and format in the same week.

## Making a reel (the proven a002 recipe; read `profile.yaml` episode_recipe)
1. Folder `episodes/fitxray-3d/a0NN-<slug>/` (next number). `research.md` first: every number with a source link
   (PubMed / journal / WHO / ICMR-NIN for Indian food). No source -> the fact is not used.
2. `script.md`: 35-45 s, ~95-115 words. 0-2 s hook spoken + visible body part (6 hook shapes in competitors.md);
   3-18 s WHY in 3D + one myth; 18-37 s THREE steps with numbers (checklist card, `tools/checklist.py`); last 6-8 s end
   card (`tools/endcard.py`, current sponsor in profile.yaml) + "Follow for one body fact you can actually use".
   Series B episodes: badge "DAY N/30", the original character "Arjun" (keep `brand/arjun.md` with his look once made).
3. 3D clips (9:16, no baked-in text, close-up only) and the voice (Gemini "Orus") with the `gemini-web` skill;
   build with `python channels/curiosity-3d/tools/build_short.py words|render <episode-path>` and a spec.json like a002's.
   Final file: `output/short.mp4`.
4. `release/cover.jpg` 1080x1920: inside view + max 5 words, one word yellow, series badge top-left.
5. QA (the `qa` agent or the same checks): length 25-50 s, loudness about -14 LUFS, captions inside the safe zone, every
   spoken number found in research.md, no medical promise, end card readable. Fix until PASS.
6. `release/meta.json` like a002's: title with emoji + #shorts, description with the 3 steps, sources,
   "General information, not medical advice.", app link with `referrer=utm_source%3Dyoutube%26utm_campaign%3Dny2027`,
   `insta_caption` with "Comment PLAN for the free plan link" (B: PULLUP) + "link in bio", `"insta_trial": "SS_PERFORMANCE"`,
   `pinned_comment` = a question viewers can answer, `contains_synthetic_media: true`,
   `paid_promotion` true only if the sponsor pays (ask once, store the answer in profile.yaml sponsor.paid).
7. If CLAUDE.md has the FitXray exception: `python -m ytagents approve fitxray-3d <ep> --by autopilot`; otherwise
   leave it unapproved and send the owner a preview + one line "approve <ep>?". Append the ep to `queue.txt`; mark the calendar row
   `done <ep>`; push mp4 + cover to the `reels` branch (`fitxray-3d/<ep>.mp4`, `fitxray-3d/<ep>_cover.jpg`);
   commit text/json to main.

## Posting (19:00)
Take the first line of `queue.txt` that has `release/APPROVED`; none -> report "no approved reel today" (1 line) and stop.
`python -X utf8 -m ytagents publish-short fitxray-3d <ep> --yes` (YouTube + Instagram; use `--only insta` / `--only youtube`
if one is already posted or only one account exists). Pin/post the comment on both (Instagram: replace links with
"link in bio 👆"). Move the line from `queue.txt` to `posted.txt` with both links. Commit + push.
Comment keywords (PLAN / PULLUP): until a DM tool is chosen (owner: ManyChat or our own), reply publicly
"Link in bio 👆 - the free plan is there" to each keyword comment once a day in the morning run (max 30 replies).

## Scorecard (morning, reels 48 h or older)
`python -X utf8 -m ytagents insta-stats fitxray-3d` + YouTube views -> one line per reel in `learnings.md` "Scorecard":
date, ep, series, views IG/YT, avg watch s, watch %, shares, saves, follows, keyword comments, grade.
Median = median views of the last 14 scored reels. HIT >= 3x median · OK · FLOP < 0.5x.
Installs: if the owner shares Play Console numbers, add them weekly (by utm_source) in the Sunday review.

## Change rules (same as Narak)
- One FLOP = no change. Change a rule only when the same weakness shows in 3 of the last 7:
  watch % < 40 -> hook; watch OK but saves+shares < 1% -> steps/ending; reach low -> topic or cover.
- HIT -> its hook shape for the next reels + a part 2 within 7 days.
- At most ONE rule change a week (Sunday decides), written under "Experiments" with the date; judged after 7 days.
- Never relaxed: facts only from research.md, QA PASS, no fake transformations or AI before/after of real people, no
  "lose X kg in Y days" / "cures" / "guaranteed", original characters, never copy a creator's script or look.

## Failures
- Making fails twice -> post the next queued reel if any, else no post today; report.
- Login/token error -> report which login; never type a password; never click "Revoke tokens".
- Two failed days in a row -> say it at the top of the report.
