"""Tighten a finished narration: shorten pauses, drop parts, speed up a little (pitch kept) - and move the line times with it.

tighten(src, dst, times, keep=None, line_gap=0.24, inner_gap=0.16, gaps={line_no: seconds}, tempo=1.0) -> new times
times: [[start, end], ...] of the lines to keep, in the SOURCE file, in order. Audio outside these lines is dropped.
gaps: longer/shorter pause before that line (1-based). Needs a mono 16-bit wav.
"""
import subprocess
import wave

import numpy as np

from . import audio


def tighten(src, dst, times, line_gap=0.24, inner_gap=0.16, gaps=None, tempo=1.0, tail=0.07, head=0.04):
    gaps = gaps or {}
    with wave.open(str(src)) as w:
        sr, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        assert w.getnchannels() == 1 and w.getsampwidth() == 2
    sil = audio.silences(str(src), -38, 0.1)
    fade = int(0.008 * sr)
    out, pos, new = [], 0.0, []

    def add(a, b):
        nonlocal pos
        s = x[max(0, int(a * sr)):int(b * sr)].copy()
        n = min(fade, len(s) // 2)
        if n:
            s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
        out.append(s); pos += len(s) / sr

    def rest(t):
        nonlocal pos
        n = int(max(0, t) * sr); out.append(np.zeros(n, np.float32)); pos += n / sr

    for i, (t0, t1) in enumerate(times):
        if i:
            rest(gaps.get(i + 1, line_gap) - tail - head)
        start = pos + (head if i else 0)
        a = max(0, t0 - head) if i else t0
        for s0, s1 in sil:
            if s0 > t0 + 0.05 and s1 < t1 - 0.05 and s1 - s0 > inner_gap:
                add(a, s0 + tail); rest(inner_gap - tail - head); a = s1 - head
        add(a, t1 + tail)
        new.append([start, pos - tail])
    tmp = str(dst) + ".tmp.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(np.concatenate(out), -32768, 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={tempo}", "-ar", str(sr), "-ac", "1", str(dst)], check=True)
    import os
    os.remove(tmp)
    return [[round(a / tempo, 2), round(b / tempo, 2)] for a, b in new]
