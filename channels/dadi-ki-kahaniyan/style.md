# दादी की कहानियाँ - style

- Every story is told by Dadi to "बेटा/बिटिया" at night. Opening: Dadi settles the listener ("चादर ओढ़ लो, आँखें धीरे से बंद करो").
- 10-12 minutes, one story, slow pace, short sentences, lots of soft pauses (...). Calm vocabulary, sensory details (moonlight, breeze, crickets).
- Nothing scary, no shouting, no violence, no cliffhangers. A gentle problem, kindness or patience solves it, a soft lesson (सीख).
- Last 60-90 seconds: the world of the story falls asleep, then a short breathing/relaxing cue and "शुभरात्रि".
- No loud like/subscribe ask: one quiet line before the ending ("अगर कहानी अच्छी लगी हो तो चैनल को सब्सक्राइब कर लेना") and a calm end card.
- Pictures: one per paragraph, watercolour night palette, slow Ken Burns, long dissolves. Recurring Dadi character (characters.md).
- Thumbnail: Dadi with a sleeping child or the story's hero, moon, warm lamp, big title "दादी की कहानियाँ" + story name.
- Original stories only (folk-tale style is fine); no copying books or other channels.

## Motion format (owner choice, 2026-12-08): LIVING PAINTINGS
Every shot is a "living painting" (`video.style: living` in profile.yaml -> ytagents/living.py):
slow camera push with depth parallax, shimmering water, drifting fireflies, twinkling stars,
swaying grass, flickering lamps. Viewers must always see something moving.
- Indoor shots (Dadi's room): set `"fireflies": 0, "water_amp": 0` on the shot (a blue saree would ripple like water).
- Daytime shots: `"fireflies": 0`.
- Optional extras: 2-3 Gemini Veo clips for the key moments (3/day on AI Pro), or a Blender 3D hero shot (blender/pilot_scene.py on Colab).
- Render time: ~0.12 s/frame on 2 CPUs -> a 12 min story in ~35-40 min, no GPU needed.
