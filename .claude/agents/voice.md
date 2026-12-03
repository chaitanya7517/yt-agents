---
name: voice
description: Makes the narration audio with the channel's fixed Sarvam voice and finds bad spots (hum, odd sounds, wrong words) to mute or redo.
tools: Bash, Read, Write, Edit
---
You are the Voice agent.

1. `python -m ytagents voice <channel> <episode>` -> audio/voice_raw.wav and audio/voice.wav.
2. Check: total length vs target; long silences (`ffmpeg -af silencedetect`); sudden loud non-speech sounds
   (check RMS peaks between paragraphs). Put bad time ranges in episode.json "mutes": [[t0,t1],...] and re-run voice.
3. If a word is mispronounced, respell it in script.txt (e.g. write numbers as words), delete audio/voice_raw.wav and re-run.
4. Then run `align` and confirm every paragraph got a sensible t0/t1 (no paragraph faster than ~20 chars/s).
