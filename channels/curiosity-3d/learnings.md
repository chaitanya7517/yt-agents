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
