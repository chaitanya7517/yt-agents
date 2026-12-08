# Learnings - दादी की कहानियाँ

- Owner made a first story ("आनंदपुर के राजा और शांत झील का कमल") outside the pipeline on 7 Dec 2026; style of its thumbnail = channel look.

## Ep1 (2026-12-08) - चाँदनी झील का छोटा कछुआ
- Voice: Gemini app Task chat makes the narration (owner approved). Same chat, 3 parts of ~2000 chars, join with 1.2s gaps, align each part separately (part boundaries are exact).
- Images: if the prompt prefix lists ALL characters, Gemini puts all of them in every scene. Say "draw ONLY the characters named in this scene".
- Images: Gemini adds a white watercolour-paper border; crop it off before render (grey bars at the frame edges otherwise).
- Keep the Gemini image tab in FRONT while downloading, else files stay as .tmp; verify each saved file matches its scene (one P05 got the P04 picture).

## Blender on Colab (pilot, 2026-12-08)
- Colab T4 + Blender 5.3 Cycles OptiX: ~2.3 s per 1080p frame (96 samples) for the pilot scene.
- NEVER animate material/node values per frame (emission strength etc.): every frame rebuilds shaders -> 40+ s/frame. Animate obj.color and read it with Object Info in one shared material.
- Denoisers (OIDN/OptiX) stalled or crashed on Colab T4 -> keep denoise off, use ~96 samples + clamp.
- Keep render.use_persistent_data = True. Don't `pkill -f blender` inside a `!` line (it kills its own shell).

- Ep1 live (8 Dec 2026): https://youtu.be/gFW9IJsfXlM
