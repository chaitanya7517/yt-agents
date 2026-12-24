# Curiosity 3D - Learnings & Performance Log

*(Analytics agents append dated test results here after every batch of uploads.)*

---

## Baseline Study — 21 Dec 2026 (20-Channel Viral 3D Shorts Benchmark + `yt-agents` Audit)

### Why We Created This Channel
Auditing our earlier channels (`untold-narak`, `jyotish-rahasya`, `tinyverse-studio`, `old-india`) against the top 20 viral 3D explainer channels (`references.md`) revealed 5 decisive gaps:
1. **Motion vs. Stills:** Static Ken Burns slideshows lose scrollers faster and face higher scrutiny under YouTube's "inauthentic/templated content" monetization policy; true 3D motion showing physical cause-and-effect holds attention naturally.
2. **4–10s Drop-Off Trap:** Our `untold-narak` retention curves proved viewers leave at seconds 4–10 whenever narration pauses for setup/backstory. In `curiosity-3d`, second 4 MUST jump immediately into the X-ray cutaway or scale reveal.
3. **Outros Kill Looping:** Fixed "like/follow/part 2" outros crashed the final 10s of earlier Shorts. Removing outros and adding a **grammatical + visual + audio seamless loop** pushes AVD over **100%**.
4. **Universal Niche & Higher RPM:** Global English curiosity explainers (human body, crazy lifetime scale, everyday mechanics, physics, bizarre history) have massive cross-border appeal and far stronger RPM than narrow ritual or COPPA Made-for-Kids niches.
5. **Audio = Half the Retention:** Crisp beat-synced foley SFX + subtle dark ambient ticking pulse (`-22 to -26 dB`) + calm deadpan documentary narration creates the unmistakable Zack D. Films feel.

### Target KPIs (Judge First 10 Shorts Against These)
- **Stayed-to-Watch (Shorts feed):** Target `>= 72%` (breakout `>= 78%`).
- **Average % Viewed (AVD):** Target `>= 95%` (breakout `>= 110%` via seamless loop).
- **Comments / Shares:** Target `>= 1.0%` shares or active debate comments triggered by the 70% twist beat.

---

## Pilot #0 (`p00-lifetime-water-pilot`) — 21 Dec 2026 (Gemini Ultra Task Mode Proof-of-Concept)
- **Topic:** *"How much water do you drink in your entire lifetime?"* (73 words, 6 beats, 10 rapid 3D shots, 23s seamless loop).
- **Method:** Sent the complete beat-by-beat shot list, camera movement spec, foley cues, caption safe-zone spec, and seamless loop bridge into **Gemini Ultra (`gemini.google.com/u/1/app`) → Task mode**.
- **Chat URL:** `https://gemini.google.com/u/1/app/940a0f6a2fdcacaa` (**Lifetime Water Usage Animation**).
- **Result:** Gemini Task mode autonomously generated and assembled `lifetime_water_short_9x16.mp4` (`0:23`, `1080×1920`, `30 fps`, H.264/AAC) plus a separate custom documentary underscore track (`UNDER THE LENS`) in **one single Task run** with zero clarifying interruptions and zero quota errors.
- **Visual Observation (Frame 1):** Opening frame nailed the exact Zack D. Films studio look — macro translucent blue water droplet hanging on a clear glass rim with a smooth subsurface-scattered 3D human softly blurred in a clean neutral studio background.
- **Next Check:** Owner reviews full 23s playback (motion smoothness, voice cadence, foley clarity, exact loop seam, caption safe zone) and logs any prompt refinements here before launching Episodes `c001`–`c010`.


## c002 two magnets - 22 Dec 2026 (first Track A build)
- Reference measured (Zack D. "How Stitches Work", 256M): ~2.7 words/s, frame 1 already shows the problem, the process
  visibly moves on with every sentence (~2 s), crisp foley, very quiet music.
- 5 Veo clips made IN PARALLEL (one Gemini Ultra chat per clip, ~2 min total). Veo ignores "9:16" in the prompt and gives
  1280x720 with its own foley; center-crop (`cx` per shot) works because subjects sit in the middle, but it is soft (2.7x up).
- Veo's own foley (kept via `clip_audio: true`) sounds far more real than the synthesized SFX; no stray speech found.
- Gemini Task voice left 0.6-1.1 s pauses between sentences: cut every gap to ~0.2 s -> 24.8 s became 20.1 s.
- ElevenLabs workspace is out of credits (22 Dec), so voice came from Gemini.

## c003 lifetime water - 22 Dec 2026 (owner feedback on c002 applied)
- Owner did not like c002: wants EVERY shot a close-up/macro, cut to ~1-1.5 s pieces of 8-10 s clips. Prompts now say
  "shot almost entirely in extreme close-ups and macro, subject in the centre third" -> Veo gave photoreal macro water,
  bottles, scale, flooding bedroom, T-rex drip -> glass match cut. 18 cuts in 18.7 s.
- Voice: asked Gemini Task for TWO takes with different voices and directions (stress numbers, low tone on the twist,
  open last line). Take A (warm deep storyteller) came out tight (pauses <0.2 s) - no trimming needed.
- Whisper splits "73,000" into "73" + ",000": merge them in words.json before rendering captions.
- After ~10 generations + a page reload storm Google showed a "sorry/unusual traffic" page and refused uploads:
  reuse the open Gemini tabs (in-app New chat), do not open many fresh tabs at once.

## c004 plug holes - 24 Dec 2026 (pilot of the approved plan)
- Whole Short made in ~25 min: voice Orus (1 take, 25.9 s, no trimming) + 6 Veo clips in 3 parallel tabs (2 rounds of 3),
  collected in one page via BroadcastChannel and saved as ONE zip (Brave: one download per tab). No robot check with 3 tabs.
- Veo now gives true portrait 720x1280 (aspect picker set to Portrait by veo_send.js): no side crop needed.
- Veo glitches to check on the contact sheet: morphing/doubled parts in the first 2-4 s, extra objects in the background
  (asked for "ONLY one plug and one socket" -> clean). Fix = use the clean seconds or regenerate one clip (~2 min).
