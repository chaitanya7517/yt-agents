# Curiosity 3D - End-to-End AI Handoff & Production Workflow

This SOP is written so **any AI agent (Claude Code, Antigravity, Gemini)** can run the entire `curiosity-3d`
channel from topic selection to published YouTube Short / Instagram Reel with zero ambiguity.

Read alongside: `profile.yaml`, `style.md`, `voice.yaml`, `sound-design.md`, `hooks-and-loops.md`, `references.md`, `reference-links.md`, `instagram-strategy.md`, `calendar.md`.

---

## Step 0: Pick Topic & Validate Demand (5 min)

1. Open `calendar.md` and take the next unproduced topic (rotate pillars: `body` → `scale` → `mechanics` → `whatif` → `history`).
2. Optional outlier check (find proven fresh curiosity spikes):
   ```powershell
   python -m ytagents outliers curiosity-3d --query "how it works 3d animation" --shorts --per 30 --min-lift 5
   ```
3. Pick ONE crisp, visually concrete question. Create episode folder `episodes/curiosity-3d/c0NN-<slug>/`.

---

## Step 1: Fact Verification (`research.md`)

- Verify every number, physics law, medical mechanism, or historical date from credible sources (medical journals, NASA/USGS, encyclopedias).
- Write `episodes/curiosity-3d/c0NN-<slug>/research.md` with:
  - Verified core numbers + math conversions (e.g., `2.5 L/day × 365 × 80 yrs ≈ 73,000 L ≈ 19,300 gal ≈ 73 metric tons ≈ 12 adult African elephants @ ~6 tons each`).
  - One surprising twist fact (for the 70% re-hook beat).
  - Never invent fake medical or scientific statistics.

---

## Step 2: Script & Shot-by-Shot Plan (`script.md` + `short.json`)

Follow `hooks-and-loops.md` strictly:
1. Write **5 hook candidates** from different formulas, score each out of 10, pick the winner (`>= 8/10`).
2. Write the **6–10 beat script** (`68–88 words`, `22–28 seconds`):
   - Beat 1 (`0–4s`): Hook + crazy visual scale / threat.
   - Beat 2 (`4–8s`): Immediate X-ray cutaway or concrete daily metric (zero setup/backstory).
   - Beats 3–4 (`8–15s`): Escalating visual comparisons (2–3 rapid shifts).
   - Beat 5 (`15–20s`): 70% Mind-blowing twist / debate trigger.
   - Beat 6 (`20–25s`): Seamless grammatical loop bridge flowing directly into word 1 of Beat 1.
3. Map **9–12 camera shots** (`1.5–2.5s` each) using the 10 moves in `style.md`, plus exact foley SFX cues from `sound-design.md`.
4. Verify the loop aloud: `[Final sentence] + [First sentence]` MUST read like one natural sentence!

---

## Step 3: Video & Audio Generation (2 Proven Production Tracks)

### Track A — Native 3D Clip-Extension + Separate Fixed Voice WAV + `build_short.py` (PRIMARY — Highest Viral Quality)
*Why this wins (proven 21 Dec 2026 comparing Pilot #0 vs Chewing Gum `15d6c5024178af18`): Native 9:16 3D video generation + clip extension delivers **90–95% Zack D. Films visual fidelity** (clean translucent X-ray cutaways, zero text glitches, real 3D physics), while keeping the voiceover in ONE separate fixed chat guarantees the **exact same recognizable documentary voice** on every episode—and `channels/curiosity-3d/tools/build_short.py` turns slow 10s AI clips into punchy 1.8–2.5s Zack D. cuts with foley SFX, ticking BGM, yellow-highlight captions, and a `<60ms` seamless loop automatically (zero CapCut needed!).*

1. **Generate 3D Video (Text-Free, 9:16 Portrait, 20–30s via 10s Clip Extension):**
   - Open `https://gemini.google.com/u/1/app` (Ultra account `/u/1/`).
   - Generate Scene 1 (10s, 9:16) with clean studio 3D lighting and **NO baked-in text/captions**, then extend to 20s and 30s (`Extend the video by 10 seconds...`), ensuring the final 3 seconds **match-cut cleanly back to Frame 1 (0:00)** for looping.
   - Download into `episodes/curiosity-3d/c0NN-<slug>/clips/raw_30s.mp4`.
2. **Generate Fixed-Voice Narrator WAV (Separate Single Take):**
   - In your dedicated `curiosity-3d` voice chat (or Task mode with `voice.yaml` prompt), generate ONE standalone `.wav` (`audio/voice.wav`) reading the exact 68–88 word seamless-loop script at ~3.25 w/s with ultra-tight pauses (`<100ms`) and zero trailing silence.
3. **Optional Custom Documentary BGM:**
   - Drop a subtle minimalist documentary pulse (e.g., Gemini `UNDER THE LENS`) into `audio/bgm.mp4` — OR set `"bgm": "auto"` in `spec.json` to let `build_short.py` synthesize a clean bar-aligned 100 BPM dark ambient pulse.
4. **Automated Fast-Cut Integration, Foley, Captions & Seamless Loop:**
   ```powershell
   python channels/curiosity-3d/tools/build_short.py words  c0NN-<slug>
   # Write spec.json mapping 10-12 punchy 1.8-2.5s fast cuts (with speed ramps 1.1x-1.45x, punch/shake zooms, and foley SFX)
   python channels/curiosity-3d/tools/build_short.py render c0NN-<slug>
   # -> output/short.mp4 (1080x1920, 30fps, -14 LUFS, <50ms loop tail, bold yellow captions) + build/sheet.png
   ```

---

### Track B — Gemini Ultra All-in-One Task Mode (Fast Draft / Backup)
*Validated in Pilot #0 (`https://gemini.google.com/u/1/app/940a0f6a2fdcacaa`): generates a complete 23s `1080×1920` MP4 in a single Task run. Great for rapid concept tests, though voice identity and cut precision are tighter in Track A.*

1. Open `https://gemini.google.com/u/1/app`, start a **New chat**, switch the prompt bar toggle to **Task** mode.
2. Submit the beat-by-beat shot list, camera moves, foley SFX, caption safe-zone spec, and seamless loop bridge.
3. Download to `episodes/curiosity-3d/c0NN-<slug>/output/raw_gemini.mp4` and run `ffmpeg` loop/loudness trim if needed.

---

## Step 4: Mandatory 10-Point QA Checklist (Before Owner Approval)

Inspect `output/short.mp4` frame-by-frame (contact sheet + full watch-through with headphones & phone-speaker check):
- [ ] **Duration:** Strictly `20–32 seconds` (`1080×1920`, `30 fps`, H.264/AAC).
- [ ] **Frame 1 Test (0.0s):** Stops the scroll on mute? Clean 3D visual, no black frame, no fade-in?
- [ ] **Cut Cadence:** Visual shift every `1.5–2.5s`? No dead static holds?
- [ ] **Zero AI Glitches:** No extra fingers, melting faces, distorted gibberish text, or broken physics?
- [ ] **Voice Tone:** Calm, flat, authoritative documentary male? No rushed hook, no skipped/mispronounced words?
- [ ] **Audio Mix:** Voice crystal clear, foley punchy, BGM subtle (`-22 to -26 dB`), integrated loudness `-14 LUFS`?
- [ ] **Seamless Loop Test:** Play in loop mode — does `end → 0:00` flow seamlessly in **grammar, visuals, AND audio** with `<60ms` gap and zero fade-out?
- [ ] **Caption Safe Zone:** All captions legible, accurate spelling, inside `y = 1150–1300` (clear of Shorts buttons & title)?
- [ ] **Advertiser-Safe:** Zero graphic gore, blood, or policy violations?
- [ ] **Zero Outro:** No "like/subscribe/part 2" dead tail?

---

## Step 5: Packaging & Publishing

1. Write `episodes/curiosity-3d/c0NN-<slug>/release/meta.json`:
   - **Title:** 4–8 plain words + curiosity gap + 1 emoji (e.g., `How Much Water Do You Drink In Your Life? 🤯`).
   - **Description:** 2-sentence curiosity summary + `description_footer` from `profile.yaml`.
   - **Pinned Comment:** One easy debate/curiosity question to spark comments while video loops.
   - **Flags:** `made_for_kids: false`, `contains_synthetic_media: true`, `category_id: "27"`.
2. **Owner Approval:** Always show final `output/short.mp4` + title to Chaitanya before posting until autopilot is explicitly authorized.
3. **Publish:**
   ```powershell
   python -m ytagents approve curiosity-3d c0NN-<slug> --by Chaitanya
   python -X utf8 -m ytagents publish-short curiosity-3d c0NN-<slug> --yes
   ```
4. **Posting Cadence:** Max **1 Short/day** at a consistent global peak slot (**16:00–18:00 UTC / 21:30–23:30 IST** hits US morning/lunch + EU evening + India night). Never post 2 Shorts on the same day.

---

## Step 6: 48-Hour Analytics Loop (`learnings.md`)

After 48 hours, run `python -m ytagents stats` and log into `learnings.md`:
- **Stayed-to-Watch (Viewed vs. Swiped Away):** Target **≥ 72%** (viral breakout ≥ 78%). If <65% → fix Frame 1 + Line 1 hook.
- **Average % Viewed (AVD):** Target **≥ 95%** (viral breakout **≥ 110%** via seamless loop). If drops at 4–10s → cut setup, move X-ray/scale reveal earlier.
- **Share & Comment Rate:** Target **≥ 1.0% shares** or high comment debate. Double down on winning pillars!
