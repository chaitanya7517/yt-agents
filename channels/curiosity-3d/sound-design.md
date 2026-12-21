# Curiosity 3D - Sound Design, Foley SFX & Background Music Blueprint

Across the top 20 viral 3D Shorts channels (especially Zack D. Films, NYK Entertain, Branch Education, and Kurzgesagt),
**sound design carries ~40–50% of viewer retention**. Clean, tactile foley tricks the viewer's brain into *physically
feeling* the 3D animation — turning passive viewing into visceral engagement.

---

## 1. The 3-Layer Audio Stack (Exact Mixing Targets)

Every Short has exactly **3 audio layers**, mastered to **-14.0 LUFS integrated** (`-1.0 dBTP` peak):

| Layer | Role | Target Level (Relative to VO) | Frequency Rule |
|---|---|---|---|
| **Layer 1: Narrator VO** | Primary anchor — calm, flat, clinical male voice (`voice.yaml`) | **0 dB reference** (peaks `-3` to `-1 dBFS`) | Crisp mid/presence (`80 Hz` HPF, `+2 dB @ 3.5 kHz`), centered mono |
| **Layer 2: Beat-Synced Foley SFX** | Visceral tactile realism on every visual event & camera cut | **-6 to -12 dB** (sharp transients briefly touch `-4 dB` on impact beats) | Full stereo width; crisp highs for clicks/squishes, clean punchy sub for slams |
| **Layer 3: Background Music (BGM)** | Subtle "ticking clock" forward tension + seamless loop glue | **-22 to -26 dB** (barely conscious, *felt* more than heard) | Low-pass filtered `< 2.5 kHz` + slight dip at `1–3 kHz` so it NEVER muddies the voice |

> **Golden Rule:** Never use loud epic orchestral music, trendy TikTok pop songs, or goofy cartoon boings.
> If a viewer notices the music before the voice, the music is **too loud**.

---

## 2. Background Music (BGM) Specification

What top viral 3D explainers actually use underneath their narration:
- **Genre / Feel**: Minimalist dark ambient / clean scientific pulse / subtle plucky marimba-or-synth clockwork ("curiosity tension").
- **Tempo**: `92–112 BPM` — steady rhythmic forward pulse that subconsciously pulls the viewer to the next beat.
- **Instrumentation**: Muted analog synth bass pulse, soft felt-piano or pizzicato ticks, faint airy pad. **Zero vocals, zero heavy drums/cymbals, zero dramatic brass swells.**
- **Seamless Loop Requirement**: Choose or trim the BGM to an exact bar boundary (e.g., 8 or 16 bars matching 22–28s) with a **20–40 ms crossfade at the loop seam** so the beat never stumbles when the Short replays at `0:00`.
- **Verified Pilot Reference**: In Pilot #0 (`https://gemini.google.com/u/1/app/940a0f6a2fdcacaa`), Gemini generated a custom minimalist underscore track titled **`UNDER THE LENS`** — use that exact mood/tempo as our channel's signature BGM archetype.

---

## 3. Beat-Synced Foley & SFX Matrix (Clip-by-Clip Usage)

Every visual shift (`every 1.5–2.5s`) gets **1–2 crisp, clean foley sounds**. Over-layering creates mud; precision creates ASMR-like realism.

| Visual Event / Shot Type | Exact SFX to Use | Timing Offset | Reference Channels |
|---|---|---|---|
| **Whip Pan / Rapid Push-In / Pullback** | Tight airy camera whoosh (short `180–250 ms`, no sci-fi laser) | Start `-60 ms` before cut; peak on cut | Zack D. Films, Curio, NYK Entertain |
| **Giant Scale Reveal / Slam / Weight Drop** | Deep sub-bass thud (`45–65 Hz`) + heavy metal/stone creak | Exact `0 ms` on impact frame | Zack D. Films, Infographics Show |
| **Water / Liquid / Blood Flow** | Hyper-clean macro water droplet plink, liquid pour, muffled underwater rush | Synced to droplet release & splash frames | Zack D. Films, Nucleus Medical |
| **Anatomical / Skin / X-Ray Cutaway** | Soft glassy shimmer on X-ray fade + subtle heartbeat thump or soft wet tissue squish (ASMR-clean, never gross) | Shimmer on cutaway wipe; pulse underneath | Zack D. Films, Hybrid Medical |
| **Swallowing / Internal Body Action** | Clean dry gulp + soft hollow fluid travel sound | Exact `0 ms` on swallow animation | Zack D. Films, AsapSCIENCE |
| **Thousands of Objects Cascading** | Rapid layered clatter (plastic bottles tumbling, coins rattling, domino wave) | Builds continuously across the 2–3s shot | Zack D. Films, Kurzgesagt |
| **Mechanical / Everyday Object Motion** | Sharp tactile click, gear ratcheting, spring tension, metallic slide | Frame-accurate to mechanical movement | Jared Owen, Branch Education, Animagraffs |
| **Floating Counter / Stat Pop (`2.5L`, `150,000`)** | Subtle soft UI tick or digital blip (`-12 dB`) | Exact `0 ms` on number tick | Branch Education, Veritasium |
| **Mind-Blowing Twist Beat (15–20s)** | Low subtle riser (`0.8 s`) cutting abruptly to a single clean sub-drop or silence right before the twist word | Riser ends `-50 ms` before twist word | Zack D. Films, Professor Of How, Curio |
| **Loop Return Match-Cut (Final 1–2s)** | Identical subtle sound motif as `0.0s` (e.g., same single glass clink or droplet resonance) | Bridges cleanly across `end → 0.0s` | Zack D. Films |

---

## 4. Seamless Audio Loop Engineering (Non-Negotiable)

How viral Shorts achieve **105%–140% Average View Duration** through audio alone:
1. **No Breath Fade-Out**: Do NOT fade the audio to silence at the end of the Short. A fade-out signals *"video over — swipe now!"* to the viewer's subconscious.
2. **Trim Trailing Silence to `< 60 ms`**: Measure the exact end of the final spoken consonant (e.g., *"...picture what happens"*), cut `30–60 ms` after it, so the player jumps immediately into word 1 (*"If you saved..."*) with natural conversational rhythm.
3. **Matching Audio Floor**: Ensure the BGM volume and ambient room tone at `t = duration` match `t = 0.0s` (use a tiny `15 ms` micro-crossfade only to prevent digital click/pop, never a dip).
4. **First-Frame Transient Hook**: Place a crisp, arresting sound (glass droplet plink, sharp snap, camera whoosh) within the first **0.0–0.3 seconds** alongside word 1 to arrest scrollers who have sound on.
