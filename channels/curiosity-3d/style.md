# Curiosity 3D - Visual Bible, Camera Grammar & Caption Spec

This document defines the exact visual, camera, lighting, and caption standards synthesized from the top 20 viral
3D explainer Shorts channels (see `references.md`). Every Short—whether built via **Gemini Ultra Task Mode**,
**Gemini Omni clips + ffmpeg**, or **Blender**—must obey these rules strictly.

---

## 1. Signature 3D Aesthetic ("Clean Studio Plasticine-Realism")

Why Zack D. Films, Jared Owen, Branch Education, and Animagraffs instantly hook viewers in 0.3 seconds:
**zero visual clutter.** The eye locks onto ONE hero object or body part immediately.

| Visual Element | Exact Rule | Avoid |
|---|---|---|
| **Rendering Style** | Stylized-realistic 3D Blender Cycles look: crisp geometry, soft **subsurface scattering (SSS)** on human skin/organs, physically plausible glass/water/metal reflections | Flat 2D clip-art, muddy dark horror lighting, messy photorealistic rooms, uncanny glossy AI faces |
| **Human Characters** | Smooth, slightly stylized neutral human figures (simple t-shirt/jeans, clean hair, mild expressive eyes — never hyper-detailed pores or celebrity likenesses) | Realistic human faces (triggers AI uncanny valley & morphing), inconsistent outfits mid-video |
| **Background / Stage** | Minimalist clean studio cyclorama: soft neutral grey (`#D8DCE2`), clinical pale slate-blue (`#C7D6E4`), or deep laboratory navy (`#0E1726`) for glowing X-ray/microscopic shots | Busy streets, cluttered bedrooms, distracting crowds, dark murky shadows |
| **Lighting** | High-key 3-point studio lighting: soft overhead key light + bright subtle rim light separating subject silhouette from background + soft grounded contact shadows | Harsh flash lighting, pitch-black corners, neon purple/pink "generic AI cyber" glow |
| **X-Ray / Cutaways** | Clean cross-section slices with glowing translucent shells (pale blue/cyan glass skin revealing clean red/blue vessels, bones, or mechanical gears inside) | Graphic gore, blood splatter (triggers YouTube age-restriction / yellow-dollar demonetization!) |
| **Scale & Physics** | Exaggerated but clean physics: piles of 150,000 identical objects, giant glowing fluid cubes, balance scales tipping, soft-body squishes, water splashes | Static slideshows or slow Ken Burns zooms on flat pictures |

---

## 2. Camera Movement & Shot-Change Grammar (CRITICAL)

Across all 20 benchmark channels, the #1 visual retention law is:
> **Visual Reset Rule: Something major MUST change every 1.5 to 2.5 seconds (8–12 distinct camera shots in a 23–30 s Short).**
> Never hold a static camera for >2.5 seconds. Even inside one 3-second shot, the camera must continuously push, orbit, tilt, or track.

### The 10 Core Camera Moves (Use in Shot Lists)
1. **Macro-to-Wide Whip Pullback** *(Best for Frame 1 Hook)*: Start tight on 1 droplet / splinter / pill (`0.0s`), whip backward fast (`0.5s–2.0s`) to reveal absurd scale (e.g., 12 elephants, a buried house).
2. **Low-Angle Scale Tilt**: Camera sits on the floor tilting steeply up a towering pile, balance scale, or giant tank to make weight/height feel massive.
3. **X-Ray Dive-Through**: Camera pushes smoothly *into* the mouth, skin pore, skull, or machine casing, fading the outer shell to translucent glass to reveal internal cause-and-effect.
4. **360° Orbital Sweep**: Smooth fast arc around a cutaway object (heart valve, McFlurry spoon, bullet, lock cylinder) so the viewer grasps 3D depth immediately.
5. **Top-Down Physics Cascade**: High overhead view looking down as thousands of objects (bottles, coins, cells, marbles) pour, stack, or collide.
6. **Impact Push-In + Micro-Shake**: Rapid zoom punch (10–15% in 4–6 frames) plus a subtle 3-frame damped camera shake right on a slam, crack, snap, or twist reveal.
7. **Macro Tracking Shot**: Camera glides at high speed beside a moving object (blood cell racing through a vein, water surging across a pool, splinter sliding out of skin).
8. **Side-by-Side Comparison Frame**: Clean split or two-subject studio staging comparing normal vs. extreme (e.g., 1 glass vs. 150,000 bottles; ancient armor vs. modern bullet).
9. **Interior / Underwater POV**: Placing the camera *inside* the container/organ/pool looking outward or upward for instant spatial surprise.
10. **Match-Cut Loop Return** *(Mandatory for Final 2–3s)*: Camera glides back into the **exact framing, focal length, lighting, and hero object position** of `0.0s` (Frame 1) so the loop cut is invisible.

### Shot Framing Rules (9:16 Vertical — `1080×1920`)
- Keep the main action strictly inside the **center safe zone**: `y = 320 px to 1120 px` (`17% to 58%` from top), `x = 110 px to 920 px`.
- **Top 16% (`y < 310`)**: Keep clean for headroom / optional floating 3D counters (`2.5 L`, `75 TONS`).
- **Right 15% (`x > 920`, lower half)**: Covered by YouTube Shorts Like / Comment / Share / Remix buttons — never put key labels there.
- **Bottom 32% (`y > 1320`)**: Covered by YouTube Shorts title, channel handle, and scrub bar — reserve `y = 1120–1300` exclusively for captions.

---

## 3. Captions & On-Screen Visual Telemetry

- **Caption Style**: Bold sans-serif (`Montserrat ExtraBold` or `Inter Black`), ALL CAPS or crisp Title Case, **2 to 3 words maximum** per screen beat.
- **Color & Contrast**: Pure white (`#FFFFFF`) text, thick black outline (`7–8 px`), soft drop shadow, with the **currently spoken word highlighted in bright yellow (`#FFE500`)** and popped to `112%` scale.
- **Placement**: Centered horizontally, `MarginV = 620` (`y ≈ 1180–1300` on 1920p height) — directly below the main visual action, safely above the Shorts title overlay.
- **Diegetic 3D Counters (Optional Boost)**: Use sleek minimal floating numbers (`2.5 L/day`, `150,000`, `75 TONS`) for 1.5–2 seconds during scale beats — never clutter the screen with paragraphs or watermarks.
- **Zero Text Baked Into Raw 3D Renders**: Never ask image/video models to draw long sentences (they misspell). Keep 3D renders text-free (except simple 2–4 char numbers if clean) and burn captions cleanly in assembly.

---

## 4. Safety, Originality & Monetization Guardrails

- **No Blood/Gore**: Medical and survival scenes use clean stylized 3D shading (smooth translucent blue/red diagrams, zero realistic blood or mutilation) to stay 100% advertiser-friendly.
- **Original Visuals Only**: Never copy a Zack D. Films script line-for-line or recreate a competitor's exact thumbnail/frame. Study the *mechanics* (hook, cutaway, pacing, loop), write fresh scripts with fresh comparisons.
- **YouTube Synthetic Media Policy**: Always set `contains_synthetic_media: true` in metadata. Because every episode has a unique researched topic, custom visual metaphors, original narration, and tight pacing, it stays compliant with YouTube's quality/originality monetization policies (never mass-produce identical templates).
