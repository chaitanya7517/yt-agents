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

### Track A — Gemini Ultra Task Mode (PRIMARY — Proven 21 Dec 2026)
*Validated in Pilot #0 (`https://gemini.google.com/u/1/app/940a0f6a2fdcacaa`): generated a complete 23s `1080×1920` 30fps H.264/AAC MP4 (`lifetime_water_short_9x16.mp4`) with 10 stylized 3D shots, male documentary VO, yellow-highlight captions, foley SFX, and custom underscore (`UNDER THE LENS`) in a single run.*

1. Open `https://gemini.google.com/u/1/app` (**Ultra** account `/u/1/`, Chaitanya's `55` account).
2. Start a **New chat** and switch the prompt bar toggle from **Chat** to **Task** mode (*"Where can I step in, Chaitanya?"*).
3. Fill and submit this **Master Gemini Task Prompt**:

```text
Create a complete, ready-to-watch [DURATION]-second vertical YouTube Short (9:16 portrait, 1080x1920, 30 fps) in the exact visual and storytelling style of Zack D. Films — clean stylized 3D Blender Cycles animation (smooth plasticine/subsurface-scattering skin, minimalist clean neutral-grey/slate studio lighting, crisp rim lights, realistic water/glass/metal physics, clean X-ray cutaways, zero text watermarks or visual glitches).

TOPIC: [ONE-LINE TOPIC]

SCRIPT ([WORD_COUNT] words, ~[DURATION] seconds, calm deadpan authoritative US male documentary narrator, brisk ~3.2 words/sec, ZERO intro, ZERO outro, ZERO trailing silence under 60ms so the final word loops seamlessly back into word 1):
- Beat 1 (0.0s–[T1]s | HOOK + OPEN LOOP): "[LINE 1]"
- Beat 2 ([T1]s–[T2]s | MECHANISM / DAILY SCALE): "[LINE 2]"
- Beat 3 ([T2]s–[T3]s | ESCALATION 1): "[LINE 3]"
- Beat 4 ([T3]s–[T4]s | ESCALATION 2): "[LINE 4]"
- Beat 5 ([T4]s–[T5]s | MIND-BLOWING TWIST): "[LINE 5]"
- Beat 6 ([T5]s–[DURATION]s | SEAMLESS LOOP BRIDGE): "[LINE 6]..."
(Loop check: "[LINE 6]..." flows directly into "[LINE 1]")

CAMERA, MOVEMENT & RAPID PACING RULES:
- Rapid visual shift every 1.8 to 2.5 seconds ([9-12] distinct dynamic camera shots; never hold a static frame).
- Use punchy camera movement: whip pullbacks, macro fly-throughs, X-ray cutaways, orbital sweeps, impact micro-shakes.
- Shot-by-shot visual plan:
  1. (0.0s–[s1]s) [EXACT MACRO/HOOK SHOT — FRAME 1 ANCHOR]
  2. ...
  [N]. ([sN-1]s–[DURATION]s) [MATCH-CUT BACK TO EXACT FRAMING, LIGHTING & OBJECT OF FRAME 1 FOR 100% SEAMLESS LOOP]

AUDIO & SOUND DESIGN:
- Calm, flat, matter-of-fact male documentary voiceover (no YouTuber hype, no greeting, no subscribe outro).
- Crisp beat-synced foley SFX on every cut: [LIST EXACT SFX PER SHOT from sound-design.md].
- Subtle minimalist dark ambient ticking pulse BGM (-24 dB under voice, low-passed under 2.5 kHz, bar-aligned seamless loop, no fade-out at end).
- Clean, bold, centered pop-in captions (Montserrat ExtraBold, 2–3 words at a time, crisp white with thick black outline, active spoken word highlighted in bright yellow #FFE500, positioned safely at y=1150–1300 above YouTube Shorts UI).

DELIVERABLE:
Generate all assets (3D video clips, narrator voiceover, foley SFX, subtle underscore) and assemble the final [DURATION]-second 9:16 vertical MP4 video directly so I can play and download it right here. Do not stop to ask clarifying questions — proceed directly with this exact specification.
```

4. Wait patiently (typically 5–10 minutes) until Task status shows **Complete**.
5. Download the generated MP4 to `episodes/curiosity-3d/c0NN-<slug>/output/raw_gemini.mp4` (keep the Gemini chat URL logged in `series.yaml`).

---

### Track B — Hybrid Precision Polish / Blender Fallback (When Needed)
Use Track B if Track A has any caption overlap, soft loop seam, audio level drift, or needs hyper-accurate mechanical/anatomical animation:
1. **Individual 9:16 Clips:** Generate 2–3 clean 10s–15s Portrait (9:16) clips in Gemini **Create video (Omni)** (uploading a 3D reference anchor via `+ → Upload files` for style continuity), or render clean cutaways in Blender (`blender/pilot_scene.py` + `colab/blender_pilot.ipynb`).
2. **Tighten Loop & Loudness in `ffmpeg`:**
   - Detect exact end of final spoken word (`ytagents.audio.silences` or `faster-whisper`) and trim trailing silence to `40 ms`.
   - Normalize audio to `-14 LUFS`, `-1.0 dBTP`:
     ```powershell
     ffmpeg -i raw_gemini.mp4 -af "loudnorm=I=-14:TP=-1.0:LRA=7" -c:v copy output/short.mp4
     ```
   - Re-burn clean ASS captions via `ytagents/shorts.py` only if raw video was generated without captions.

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
