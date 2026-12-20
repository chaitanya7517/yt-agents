"""Original cheerful kids music + sound effects for k001 (all synthesized, no outside audio).
Usage: python audio.py <out.wav> <cues json: {"sad":0.2,"colors":[3.0,...],"tada":18.6,"end":26.0}>"""
import json
import sys
import wave

import numpy as np

SR = 44100
out, cues = sys.argv[1], json.loads(sys.argv[2])
END = cues["end"]
mix = np.zeros(int(SR * (END + 1)))


def note(f, dur, amp=0.3, kind="marimba"):
    t = np.arange(int(SR * dur)) / SR
    if kind == "marimba":
        w = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)
        env = np.exp(-t * 6)
    elif kind == "bell":
        w = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 8)
        env = np.exp(-t * 4)
    elif kind == "bass":
        w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * t))
        env = np.minimum(1, t * 80) * np.exp(-t * 3)
    elif kind == "pad":
        w = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3))
        env = np.minimum(1, t * 4) * np.minimum(1, (dur - t) * 4)
    else:  # soft square "toy horn"
        w = np.tanh(3 * np.sin(2 * np.pi * f * t)) * 0.6
        env = np.minimum(1, t * 40) * np.exp(-t * 2.5)
    env = env * np.minimum(1, (dur - t) * 200)
    return amp * w * env


def put(sig, at):
    i = int(at * SR)
    j = min(len(mix), i + len(sig))
    if i < len(mix):
        mix[i:j] += sig[: j - i]


hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# --- 0 .. colors[0]: sad grey rainbow (music box in minor + "womp womp")
start = cues["colors"][0]
for k, m in enumerate([76, 72, 69, 64, 71, 67]):
    put(note(hz(m), 0.6, 0.12, "bell"), 0.1 + k * 0.42)
for k, m in enumerate([55, 54, 53]):
    put(note(hz(m), 0.55 if k < 2 else 0.9, 0.22, "horn"), cues["sad"] + 0.7 + k * 0.45)

# --- happy music from the first color to the end (120 bpm, I-V-vi-IV)
beat = 0.5
chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
melody = [  # one original 2-bar phrase per chord pair, in beats (8 per 2 bars)
    [76, None, 79, 76, 74, 72, 74, None], [72, None, 69, 72, 74, 76, 77, 79],
    [76, 79, 81, 79, 76, None, 74, 72], [77, 76, 74, 72, 74, None, 72, None],
]
t0, bar = start, 0
while t0 < END - 0.2:
    ch = chords[bar % 4]
    put(note(hz(ch[0] - 24), beat * 1.8, 0.28, "bass"), t0)
    put(note(hz(ch[0] - 12), beat * 1.8, 0.18, "bass"), t0 + 2 * beat)
    for b in range(4):  # chord stabs on off-beats
        for m in ch:
            put(note(hz(m), 0.25, 0.045, "marimba"), t0 + b * beat + beat / 2)
    mel = melody[(bar // 2) % 4][(bar % 2) * 4:(bar % 2) * 4 + 4]
    for b, m in enumerate(mel):
        if m:
            put(note(hz(m), 0.45, 0.16, "marimba"), t0 + b * beat)
    for e in range(8):  # shaker
        n = np.random.default_rng(bar * 8 + e).standard_normal(int(SR * 0.05))
        n = np.diff(n, prepend=0) * np.exp(-np.arange(len(n)) / SR * 90)
        put(0.025 * n, t0 + e * beat / 2)
    t0 += 4 * beat
    bar += 1

# --- sparkle chime + pop at every color
for k, at in enumerate(cues["colors"]):
    base = 84 + (k % 3) * 2
    for i, m in enumerate([base, base + 4, base + 7, base + 12]):
        put(note(hz(m), 0.5, 0.10, "bell"), at + i * 0.05)
    t = np.arange(int(SR * 0.09)) / SR
    put(0.35 * np.sin(2 * np.pi * (300 + 1800 * t / 0.09) * t) * np.exp(-t * 40), at)

# --- ta-da at the full rainbow
at = cues["tada"]
for i, m in enumerate(range(72, 97, 2)):
    put(note(hz(m), 0.2, 0.06, "bell"), at - 0.45 + i * 0.035)
for m in (60, 64, 67, 72, 76):
    put(note(hz(m), 1.6, 0.07, "pad"), at)
    put(note(hz(m + 12), 0.9, 0.08, "bell"), at)

# fade out, normalize, stereo
n_end = int(END * SR)
mix = mix[:n_end]
fade = int(0.6 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
st = np.repeat((mix * 32767).astype(np.int16)[:, None], 2, axis=1)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(st.tobytes())
print("audio", out, round(END, 2), "s")
