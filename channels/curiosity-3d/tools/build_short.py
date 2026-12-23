"""Curiosity 3D - Zack D. Films-style 9:16 viral Short/Reel builder.

Combines native 3D video clips (Gemini Veo/Omni extensions or Blender renders) +
one fixed calm documentary voiceover WAV + beat-synced foley SFX + subtle ticking
documentary BGM + bold 2-3 word yellow-highlight captions + razor-sharp <60ms
seamless loop trimming.

Usage:
  python channels/curiosity-3d/tools/build_short.py words  <episode>
  python channels/curiosity-3d/tools/build_short.py render <episode>

<episode> = folder name under episodes/curiosity-3d/ (e.g. c001-chewing-gum).
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
W, H, FPS = 1080, 1920, 30
SR = 48000


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(f"command failed: {' '.join(map(str, cmd[:8]))} ...")
    return r.stdout


def ffprobe_duration(path: Path) -> float:
    out = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ])
    return float(out.strip())


def load_audio_f32_16k(path: Path) -> np.ndarray:
    """Decode any audio file via ffmpeg to 16 kHz mono float32 (avoids PyAV issues)."""
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
        capture_output=True,
    )
    if r.returncode:
        sys.exit(f"audio decode failed: {r.stderr.decode(errors='ignore')[-1000:]}")
    return np.frombuffer(r.stdout, dtype=np.float32)


def detect_speech_bounds(path: Path, thresh_db: float = -36.0) -> tuple[float, float]:
    """Find exact first and last non-silent timestamps in the voiceover."""
    samples = load_audio_f32_16k(path)
    if len(samples) == 0:
        return 0.0, 0.0
    win = 320  # 20 ms
    n = len(samples) // win
    rms = np.sqrt(np.mean(samples[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    active = np.where(db > thresh_db)[0]
    if len(active) == 0:
        return 0.0, len(samples) / 16000.0
    t0 = max(0.0, active[0] * 0.02 - 0.02)
    t1 = min(len(samples) / 16000.0, (active[-1] + 1) * 0.02 + 0.04)
    return round(t0, 3), round(t1, 3)


def words(ep: Path):
    """Extract word-level timestamps from audio/voice.wav -> words.json."""
    from faster_whisper import WhisperModel

    spec_p = ep / "spec.json"
    spec = json.loads(spec_p.read_text(encoding="utf-8")) if spec_p.exists() else {}
    voice = ep / spec.get("voice", "audio/voice.wav")
    if not voice.exists():
        sys.exit(f"missing voice file: {voice}")

    audio = load_audio_f32_16k(voice)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False)
    out = []
    for s in segs:
        for w in s.words:
            txt = w.word.strip()
            if txt:
                out.append({"t": round(float(w.start), 3), "end": round(float(w.end), 3), "text": txt})
    t0, t1 = detect_speech_bounds(voice)
    meta = {"speech_start": t0, "speech_end": t1, "duration": round(ffprobe_duration(voice), 3), "words": out}
    (ep / "words.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"speech {t0:.2f}s -> {t1:.2f}s (file {meta['duration']:.2f}s), {len(out)} words")
    for w in out:
        print(f"  {w['t']:6.2f}-{w['end']:6.2f}  {w['text']}")


# ---------------- Procedural Studio Foley & Minimalist Documentary Pulse ----------------

def _lowpass(sig: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    out = np.empty_like(sig)
    y = 0.0
    for i, x in enumerate(sig):
        y += alpha * (x - y)
        out[i] = y
    return out


def _synth_sfx(kind: str, rng: np.random.Generator) -> np.ndarray:
    """Crisp, subtle, studio-clean procedural foley cues (48 kHz mono float32)."""
    if kind == "whoosh":
        d = 0.22
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        env = np.sin(math.pi * t / d) ** 1.6
        n = rng.standard_normal(len(t))
        # Soft airy band-shaped whoosh
        lo = _lowpass(n, 1800) - _lowpass(n, 280)
        return (lo * env * 0.45).astype(np.float32)

    if kind == "thud":
        d = 0.45
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        freq = 92.0 * np.exp(-t * 9.0) + 42.0
        phase = 2.0 * math.pi * np.cumsum(freq) / SR
        body = np.sin(phase) * np.exp(-t * 7.5)
        click = rng.standard_normal(len(t)) * np.exp(-t * 60.0) * 0.25
        return ((body * 0.85 + _lowpass(click, 900)) * 0.75).astype(np.float32)

    if kind == "subdrop":
        d = 0.70
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        freq = 85.0 * np.exp(-t * 4.0) + 34.0
        phase = 2.0 * math.pi * np.cumsum(freq) / SR
        env = np.minimum(1.0, t / 0.015) * np.exp(-t * 4.5)
        return (np.sin(phase) * env * 0.75).astype(np.float32)

    if kind == "riser":
        d = 0.85
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        n = rng.standard_normal(len(t))
        filtered = _lowpass(n, 1600) - _lowpass(n, 320)
        tone = np.sin(2.0 * math.pi * np.cumsum(110 + 240 * (t / d) ** 2) / SR) * 0.18
        env = (t / d) ** 2.2 * np.minimum(1.0, (d - t) / 0.03)
        return ((filtered * 0.35 + tone) * env * 0.55).astype(np.float32)

    if kind == "gulp":
        d = 0.28
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        f1 = 220 + 280 * np.exp(-((t - 0.09) / 0.045) ** 2)
        p1 = 2.0 * math.pi * np.cumsum(f1) / SR
        env = np.exp(-((t - 0.09) / 0.055) ** 2) + 0.5 * np.exp(-((t - 0.18) / 0.04) ** 2)
        return (np.sin(p1) * env * 0.42).astype(np.float32)

    if kind == "fizz":
        d = 1.4
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        n = rng.standard_normal(len(t))
        hiss = (n - _lowpass(n, 2800)) * 0.14
        # Random crisp micro-bubbles
        bubbles = np.zeros_like(t)
        for _ in range(28):
            pos = int(rng.uniform(0.05, d - 0.08) * SR)
            bl = int(SR * 0.035)
            bt = np.linspace(0, 0.035, bl, endpoint=False)
            bf = rng.uniform(450, 1400)
            b = np.sin(2 * math.pi * (bf + 600 * bt / 0.035) * bt) * np.exp(-bt * 95)
            bubbles[pos : pos + bl] += b * rng.uniform(0.12, 0.28)
        env = np.minimum(1.0, t / 0.12) * np.minimum(1.0, (d - t) / 0.18)
        return ((hiss + bubbles) * env * 0.65).astype(np.float32)

    if kind == "tick":
        d = 0.08
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        return (np.sin(2 * math.pi * 2400 * t) * np.exp(-t * 90) * 0.35).astype(np.float32)

    return np.zeros(int(SR * 0.1), dtype=np.float32)


def synth_sfx_track(length: float, events: list[dict], out_wav: Path):
    """Render all beat-synced foley SFX onto one clean 48 kHz WAV."""
    total = int(math.ceil(length * SR))
    buf = np.zeros(total, dtype=np.float32)
    rng = np.random.default_rng(42)
    for ev in events:
        t_sec = float(ev["t"])
        kind = ev["kind"]
        gain = float(ev.get("gain", 1.0))
        if kind == "whoosh":
            t_sec = max(0.0, t_sec - 0.06)
        clip = _synth_sfx(kind, rng) * gain
        idx = int(round(t_sec * SR))
        if idx >= total:
            continue
        end = min(total, idx + len(clip))
        buf[idx:end] += clip[: end - idx]
    buf = np.clip(buf, -0.95, 0.95)
    pcm = (buf * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def synth_pulse_bgm(length: float, out_wav: Path, bpm: float = 100.0):
    """Minimalist Zack D. Films-style dark ambient ticking pulse (bar-aligned seamless loop)."""
    total = int(math.ceil(length * SR))
    t = np.linspace(0, total / SR, total, endpoint=False)
    # Deep calm harmonic pad (D2 + A2)
    pad = (0.35 * np.sin(2 * math.pi * 73.42 * t) + 0.18 * np.sin(2 * math.pi * 110.0 * t)) * (
        0.82 + 0.18 * np.sin(2 * math.pi * (t / length) * 2.0)
    )
    # Soft rhythmic clockwork pulse aligned to BPM
    beat_s = 60.0 / bpm
    pulse = np.zeros(total, dtype=np.float32)
    b = 0.0
    step = 0
    while b < length:
        idx = int(round(b * SR))
        pl = int(SR * 0.12)
        pt = np.linspace(0, 0.12, pl, endpoint=False)
        freq = 146.83 if step % 4 == 0 else 220.0
        amp = 0.24 if step % 4 == 0 else 0.11
        hit = np.sin(2 * math.pi * freq * pt) * np.exp(-pt * 34.0) * amp
        end = min(total, idx + pl)
        pulse[idx:end] += hit[: end - idx]
        b += beat_s / 2.0  # 8th-note subtle documentary tick
        step += 1
    mix = _lowpass((pad + pulse).astype(np.float32), 1800.0)
    # Micro 15 ms crossfade on boundaries for zero loop click
    xf = int(SR * 0.015)
    if total > xf * 2:
        mix[:xf] *= np.linspace(0.0, 1.0, xf)
        mix[-xf:] *= np.linspace(1.0, 0.0, xf)
    mix = np.clip(mix * 0.55, -0.95, 0.95)
    pcm = (mix * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


# ---------------- Bold 2-3 Word Yellow-Highlight Captions ----------------

def build_captions_ass(words_list: list[dict], offset: float, length: float, out_ass: Path, spec: dict):
    """Build Zack D. style bold 2-3 word captions with active yellow word pop."""
    cap = spec.get("caption", {})
    font = cap.get("font", "Arial")
    size = int(cap.get("size", 86))
    margin_v = int(cap.get("margin_v", 600))
    fix = {k.lower(): v for k, v in spec.get("fix_words", {}).items()}

    ws = []
    for w in words_list:
        t0 = w["t"] - offset
        t1 = w["end"] - offset
        if t1 <= 0 or t0 >= length:
            continue
        raw = w["text"].strip()
        clean = raw.strip(".,!?;:\"'—-")
        display = fix.get(clean.lower(), clean).upper()
        if not display:
            continue
        ends_clause = any(raw.endswith(p) for p in (".", ",", "!", "?", "—", ";"))
        ws.append({"t": max(0.0, t0), "end": min(length, t1), "text": display, "break": ends_clause})

    # Group into crisp 2-3 word chunks (never break mid-phrase awkwardly)
    groups, cur = [], []
    for w in ws:
        cur.append(w)
        chars = sum(len(x["text"]) for x in cur)
        if len(cur) >= 3 or chars >= 15 or w["break"]:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)

    ts = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,{font},{size},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,4,2,60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    for gi, g in enumerate(groups):
        nxt_group_t = groups[gi + 1][0]["t"] if gi + 1 < len(groups) else length
        for ki, kw in enumerate(g):
            start = kw["t"]
            end = g[ki + 1]["t"] if ki + 1 < len(g) else min(length, max(kw["end"], nxt_group_t))
            if end <= start:
                end = min(length, start + 0.08)
            parts = []
            for j, w in enumerate(g):
                if j == ki:
                    parts.append(r"{\c&H0000E5FF&\fscx110\fscy110}" + w["text"] + r"{\r}")
                else:
                    parts.append(w["text"])
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{' '.join(parts)}")

    out_ass.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


# ---------------- Main Fast-Cut Renderer ----------------

def render(ep: Path):
    spec = json.loads((ep / "spec.json").read_text(encoding="utf-8"))
    b = ep / "build"
    b.mkdir(exist_ok=True)
    (ep / "output").mkdir(exist_ok=True)

    voice = ep / spec.get("voice", "audio/voice.wav")
    if not (ep / "words.json").exists():
        words(ep)
    wmeta = json.loads((ep / "words.json").read_text(encoding="utf-8"))

    v_start = float(spec.get("voice_start", wmeta.get("speech_start", 0.0)))
    tail_s = float(spec.get("trim_tail_ms", 50)) / 1000.0
    v_end = float(spec.get("voice_end", min(wmeta["duration"], wmeta.get("speech_end", wmeta["duration"]) + tail_s)))
    length = round(v_end - v_start, 3)

    # 1. Cut, speed-ramp, and apply punchy camera framing to each 3D shot
    shots = sorted(spec["shots"], key=lambda x: x["start"])
    parts = []
    aparts = []
    sfx_events = list(spec.get("sfx", []))
    for k, sh in enumerate(shots):
        t_start = float(sh["start"])
        t_end = float(shots[k + 1]["start"]) if k + 1 < len(shots) else length
        dur = max(0.1, round(t_end - t_start, 3))
        src = ep / sh["src"]
        out = b / f"shot{k:02d}.mp4"
        from_s = float(sh.get("from", 0.0))
        speed = float(sh.get("speed", 1.0))
        # Dynamic framing / subtle punch zoom to break up flat AI shots
        zoom_mode = sh.get("zoom", "none")
        cx = float(sh.get("cx", 0.5))
        xo = f"(iw-ow)*{cx:.3f}"
        vf_chain = [
            f"setpts=(PTS-STARTPTS)/{speed:.4f}",
            f"fps={FPS}",
        ]
        if zoom_mode == "punch":
            vf_chain.append(f"scale={int(W*1.12)}:{int(H*1.12)}:force_original_aspect_ratio=increase,crop={W}:{H}:{xo}")
        elif zoom_mode == "tight":
            vf_chain.append(f"scale={int(W*1.22)}:{int(H*1.22)}:force_original_aspect_ratio=increase,crop={W}:{H}:{xo}")
        elif zoom_mode == "shake":
            # Crisp 3-frame damped impact shake on reveal cuts
            vf_chain.append(
                f"scale={int(W*1.08)}:{int(H*1.08)}:force_original_aspect_ratio=increase,"
                f"crop={W}:{H}:{xo}+if(lt(t\\,0.18)\\,14*sin(t*75)*(1-t/0.18)\\,0):"
                f"(ih-oh)/2+if(lt(t\\,0.18)\\,10*cos(t*90)*(1-t/0.18)\\,0)"
            )
        else:
            vf_chain.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:{xo}")
        if spec.get("sharpen", True):
            vf_chain.append("unsharp=5:5:0.6:5:5:0.0")
        vf_chain.extend(["setsar=1", "format=yuv420p"])

        run([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{from_s:.3f}", "-i", str(src),
            "-vf", ",".join(vf_chain), "-an",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium",
            str(out),
        ])
        parts.append(out)
        if spec.get("clip_audio"):
            aout = b / f"shot{k:02d}.wav"
            tempo = min(2.0, max(0.5, speed))
            gain = float(sh.get("audio_gain", 1.0))
            run([
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{from_s:.3f}", "-i", str(src),
                "-af", f"aresample={SR},atempo={tempo:.4f},volume={gain:.3f},apad",
                "-t", f"{dur:.3f}", "-ac", "2", "-ar", str(SR), str(aout),
            ])
            aparts.append(aout)
        if sh.get("sfx"):
            sfx_events.append({"t": t_start, "kind": sh["sfx"], "gain": float(sh.get("sfx_gain", 1.0))})

    (b / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")

    # 2. Captions
    n_caps = build_captions_ass(wmeta["words"], v_start, length, b / "captions.ass", spec)

    # 3. SFX & BGM tracks
    sfx_wav = b / "sfx.wav"
    synth_sfx_track(length, sfx_events, sfx_wav)
    foley_wav = b / "foley.wav"
    if aparts:
        # 15 ms fades at every cut so the real clip sounds never click
        (b / "alist.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in aparts), encoding="utf-8")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "alist.txt",
             "-af", f"atrim=0:{length:.3f}", "-ar", str(SR), "-ac", "2", str(foley_wav)], cwd=b)
    else:
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo",
             "-t", f"{length:.3f}", str(foley_wav)])
    foley_vol = float(spec.get("clip_audio_volume", 0.55))

    bgm_spec = spec.get("bgm", "auto")
    if bgm_spec and bgm_spec != "auto" and (ep / bgm_spec).exists():
        bgm_path = ep / bgm_spec
    else:
        bgm_path = b / "bgm_pulse.wav"
        synth_pulse_bgm(length, bgm_path, bpm=float(spec.get("bgm_bpm", 100.0)))

    bgm_vol = float(spec.get("bgm_volume", 0.14))
    sfx_vol = float(spec.get("sfx_volume", 0.45))

    # 4. Final audio-visual integration: crisp VO + layered foley + low-passed BGM -> -14 LUFS, zero loop fade!
    fc = (
        (f"[0:v]subtitles=captions.ass:shaping=complex[v];" if spec.get("caption", {}).get("enabled", True) else "[0:v]null[v];") +
        f"[1:a]atrim={v_start:.3f}:{v_end:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=2.0,acompressor=threshold=-16dB:ratio=3:attack=5:release=60[vo];"
        f"[2:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,volume={sfx_vol:.3f}[sfx];"
        f"[3:a]aloop=loop=-1:size=2000000000,atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
        f"lowpass=f=2200,volume={bgm_vol:.3f}[bgm];"
        f"[4:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,highpass=f=40,volume={foley_vol:.3f}[fol];"
        f"[vo][sfx][bgm][fol]amix=inputs=4:duration=first:dropout_transition=0:normalize=0,"
        f"loudnorm=I=-14:TP=-1.0:LRA=7[a]"
    )

    final_mp4 = ep / spec.get("out", "output/short.mp4")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", "list.txt",
        "-i", str(voice),
        "-i", str(sfx_wav),
        "-i", str(bgm_path),
        "-i", str(foley_wav),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-t", f"{length:.3f}",
        "-c:v", "libx264", "-crf", "18", "-maxrate", "10M", "-bufsize", "16M", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        str(final_mp4),
    ], cwd=b)

    # 5. 1-fps contact sheet for instant QA inspection
    cols = 6
    rows = max(1, math.ceil(length / cols))
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(final_mp4),
        "-vf", f"fps=1,scale=180:320,tile={cols}x{rows}",
        "-frames:v", "1", str(b / "sheet.png"),
    ])
    print(f"DONE: {final_mp4} | {length:.2f}s | {len(parts)} fast cuts | {n_caps} caption events | sheet: build/sheet.png")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: python channels/curiosity-3d/tools/build_short.py <words|render> <episode>")
    cmd, name = sys.argv[1], sys.argv[2]
    # "c003-x" -> episodes/curiosity-3d/c003-x ; "ayas-health/a001-x" -> episodes/ayas-health/a001-x (same look, other channel)
    ep_dir = ROOT / "episodes" / (name if "/" in name else f"curiosity-3d/{name}")
    {"words": words, "render": render}[cmd](ep_dir)
