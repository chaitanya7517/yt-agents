"""Audio tools: timing alignment, muting bad spots, background music and the final mix."""
import re
import subprocess
import wave

import numpy as np


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def silences(path, noise_db=-35, min_len=0.28):
    """Return [(start, end)] of quiet stretches in a voice file."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          f"silencedetect=noise={noise_db}dB:d={min_len}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(starts, ends))


def speech_weight(text):
    """Expected speaking 'size' of a paragraph: letters + about 5 letters' worth for every pause mark."""
    letters = len(re.sub(r"[\s.,।?!\-]", "", text))
    pauses = len(re.findall(r"\.\.\.|[।?!,]", text))
    return max(letters + 5 * pauses, 1)


def align_paragraphs(paragraphs, voice_path, noise_db=-35):
    """Give every paragraph a start/end time from the voice file.

    Each paragraph ends at a real pause. Among all pauses we pick the set that makes every
    paragraph's length closest to what its text predicts (dynamic programming over pauses;
    errors do not pile up along the video). Check the result in the video; fix single
    values by hand in episode.json if the voice has extra sounds or edits.
    """
    total = duration(voice_path)
    sil = silences(voice_path, noise_db)
    s0 = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    s1 = sil[-1][0] if sil and sil[-1][1] > total - 0.05 else total
    gaps = [(a, b) for a, b in sil if a > s0 + 0.1 and b < s1 - 0.1]
    n = len(paragraphs)
    if n == 1:
        return [(round(s0, 2), round(s1, 2))]
    if len(gaps) < n - 1:
        raise SystemExit(f"Found only {len(gaps)} pauses for {n} paragraphs - check the voice file.")
    w = np.array([speech_weight(p) for p in paragraphs], float)
    exp = w / w.sum() * (s1 - s0 - sum(b - a for a, b in gaps) * 0.5)
    G = len(gaps)
    starts = np.array([s0] + [b for a, b in gaps])   # a paragraph may start at the end of pause j
    ends = np.array([a for a, b in gaps] + [s1])     # ... and end at the start of pause j (G = end of voice)
    INF = 1e18

    def cost(i, d):
        return np.where(d > 0.2, ((d - exp[i]) / (np.sqrt(exp[i]) + 1)) ** 2, INF)

    prev = cost(0, ends - s0)
    backs = []
    for i in range(1, n):
        cur = np.full(G + 1, INF)
        bk = np.zeros(G + 1, int)
        for j in range(1, G + 1):
            jp = np.arange(0, j)
            c = prev[jp] + cost(i, ends[j] - starts[jp + 1])
            m = int(np.argmin(c))
            cur[j], bk[j] = c[m], m
        backs.append(bk)
        prev = cur
    idx = [G]
    for i in range(n - 1, 0, -1):
        idx.append(backs[i - 1][idx[-1]])
    idx.reverse()
    out, t = [], s0
    for j in idx:
        out.append((round(float(t), 2), round(float(ends[j]), 2)))
        if j < G:
            t = starts[j + 1]
    return out


def mute(voice_in, voice_out, ranges):
    """Silence short bad spots (clicks, hums, odd sounds) found by the QA agent: ranges=[[t0,t1],...]."""
    if not ranges:
        subprocess.run(["cp", str(voice_in), str(voice_out)], check=True)
        return
    expr = "+".join(f"between(t,{a},{b})" for a, b in ranges)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(voice_in), "-af", f"volume=enable='{expr}':volume=0",
                    str(voice_out)], check=True)


# ---------------- background music ----------------

def _pluck(freq, dur, sr, decay=0.996, seed=0):
    n = int(dur * sr)
    period = int(sr / freq)
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, period)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = decay * 0.5 * (buf[i % period] + buf[(i + 1) % period])
    env = np.exp(-np.linspace(0, 3.0, n))
    return out * env


def tanpura(out_path, seconds, sa=130.81, step=1.15, sr=44100):
    """Soft drone in the tanpura pattern Pa-Sa-Sa-Sa(low), repeated. Original synthesis, no copyright issues."""
    notes = [sa * 1.5, sa * 2, sa * 2, sa]
    ring = int(step * 4 * sr)
    cycle = np.zeros(ring + int(4 * sr))
    for i, f in enumerate(notes):
        p = _pluck(f, 4.0, sr, seed=i) + 0.4 * _pluck(f * 2.003, 4.0, sr, seed=10 + i)
        s = int(i * step * sr)
        cycle[s:s + len(p)] += p
    total = int(seconds * sr)
    out = np.zeros(total + len(cycle))
    for s in range(0, total, ring):
        out[s:s + len(cycle)] += cycle
    out = out[:total]
    out /= np.max(np.abs(out)) + 1e-9
    fade = int(2 * sr)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    pcm = (out * 0.8 * 32767).astype(np.int16)
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out_path


def mix(voice, music, out_path, music_volume=0.22, loudness=-15):
    """Voice on top, music underneath and ducked while the narrator speaks, then loudness-normalised for YouTube."""
    fc = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={music_volume}[m];"
          "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][sc];"
          "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
          f"[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I={loudness}:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(voice), "-stream_loop", "-1", "-i", str(music),
                    "-filter_complex", fc, "-map", "[a]", "-ar", "48000", str(out_path)], check=True)
    return out_path


def voice_only(voice, out_path, loudness=-15):
    """Narration only (no music), loudness-normalised for YouTube."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(voice), "-af",
                    f"aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I={loudness}:TP=-1.5:LRA=11",
                    "-ar", "48000", str(out_path)], check=True)
    return out_path
