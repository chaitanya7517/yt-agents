"""Voice (edge-tts, free) + music and sound effects made in code -> audio.wav, mouth.txt, subs.ass, sign.pgm
usage: python audio.py OUTDIR"""
import asyncio, subprocess, sys, wave
from pathlib import Path
import edge_tts
import numpy as np

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[1] / "assets" / "fonts"
SR, FPS, DUR = 48000, 24, 5.0
CUTS = [(0.80, 1.15), (2.92, 3.67)]  # silent gaps removed from the voice (seconds)
LINE = "अरे रुको! ये पूरी दुनिया नकली है। सिर्फ कोड से बनी है!"


async def voice(mp3):
    words = []
    c = edge_tts.Communicate(LINE, "hi-IN-MadhurNeural", rate="+18%", pitch="+6Hz", boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]))
    return words


def ts(t):
    return f"0:00:{t:05.2f}"


def ass(style, events, w=1080, h=1920):
    return (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,"
            "SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
            f"Alignment,MarginL,MarginR,MarginV,Encoding\n{style}\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(events) + "\n")


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    words = asyncio.run(voice(out / "voice.mp3"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out / "voice.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32)
    for c0, c1 in reversed(CUTS):
        v = np.concatenate([v[:int(c0 * SR)], v[int(c1 * SR):]])
    words = [(s - sum(c1 - c0 for c0, c1 in CUTS if s > c0), d, w) for s, d, w in words]
    lead = .12; n = int(SR * DUR); vo = np.zeros(n); a = int(lead * SR); m = min(len(v), n - a); vo[a:a + m] = v[:m]
    vo *= .85 / max(np.abs(vo).max(), 1e-6)
    words = [(s + lead, d, w) for s, d, w in words]
    for w in words: print(f"{w[0]:.2f} {w[0]+w[1]:.2f} {w[2]}")
    # mouth opening per frame from loudness
    hop = SR // FPS; env = np.array([np.sqrt(np.mean(vo[i * hop:(i + 1) * hop] ** 2)) for i in range(int(DUR * FPS))]); env = np.clip(env / (np.percentile(env[env > .01], 85)), 0, 1)
    (out / "mouth.txt").write_text("\n".join(f"{x:.3f}" for x in env))
    # music: dholak-like beat + plucked santoor notes
    t = np.arange(n) / SR; mu = np.zeros(n); rng = np.random.default_rng(7)
    def put(sig, at, g):
        i = int(at * SR); k = min(len(sig), n - i)
        if k > 0: mu[i:i + k] += sig[:k] * g
    beat = 60 / 112 / 2
    def drum(f0, f1, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-x * 38)) / SR) * np.exp(-x * 5 / d)
    def pluck(f, d=.5): x = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (6 + 4 * h)) / h for h in (1, 2, 3, 5))
    scale = [293.66, 311.13, 369.99, 392.0, 440.0, 466.16, 554.37, 587.33]; tune = [0, 2, 3, 4, 3, 2, 1, 0, 4, 5, 7, 5, 4, 3, 2, 1, 0, 2, 4, 7]
    for i in range(int(DUR / beat)):
        if i % 4 in (0, 3): put(drum(150, 62, .28), i * beat, .55)
        if i % 4 in (1, 2): put(drum(420, 300, .10), i * beat, .22)
        put(pluck(scale[tune[i % len(tune)]]), i * beat, .13)
    # effects: pop on "ruko", whoosh for the wave on "code"
    code = next(s for s, d, w in words if "कोड" in w)
    fx = np.zeros(n)
    def pfx(sig, at, g):
        i = max(0, int(at * SR)); k = min(len(sig), n - i); fx[i:i + k] += sig[:k] * g
    x = np.arange(int(.11 * SR)) / SR; pfx(np.sin(2 * np.pi * (380 * x + 3200 * x * x)) * np.exp(-x * 30), words[1][0] - .03, .35)
    x = np.arange(int(.9 * SR)) / SR; ns = rng.standard_normal(len(x)); ker = np.hanning(41); ns = np.convolve(ns, ker / ker.sum(), "same"); pfx(ns * np.sin(np.pi * x / .9) ** 2, code - .25, 1.1)
    for j, f in enumerate((880, 1174.7, 1760)): pfx(pluck(f, .8), code + .1 + j * .07, .16)
    duck = np.convolve(np.abs(vo), np.ones(4800) / 4800, "same"); mu *= .75 / (1 + 7 * duck)
    mix = np.tanh((vo + mu * .8 + fx) * 1.05); mix *= np.clip((DUR - t) / .25, 0, 1)
    with wave.open(str(out / "audio.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
    # word-by-word subtitle, one word at a time, pops in
    st = "Style: W,Noto Sans Devanagari,150,&H00F4FBFF,&H0,&H0018122B,&H78000000,-1,0,0,0,100,100,0,0,1,11,5,2,40,40,430,1"
    ev = []
    for i, (s, d, w) in enumerate(words):
        e = words[i + 1][0] if i + 1 < len(words) else min(s + d + .5, DUR); col = "{\\c&H2AC5FF&}" if any(k in w for k in ("रुको", "नकली", "कोड")) else ""
        ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},W,,0,0,0,,{{\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{col}{w}")
    (out / "subs.ass").write_text(ass(st, ev), encoding="utf-8")
    # shop sign texture
    st = "Style: W,Noto Sans Devanagari,120,&H00FFFFFF,&H0,&H00FFFFFF,&H0,-1,0,0,0,100,100,0,0,1,1,0,5,0,0,0,1"
    (out / "sign.ass").write_text(ass(st, ["Dialogue: 0,0:00:00.00,0:00:09.00,W,,0,0,0,,गरम चाय"], 512, 160), encoding="utf-8")
    fd = str(FONTS).replace("\\", "/").replace(":", "\\:")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=512x160", "-vf", f"subtitles=sign.ass:fontsdir='{fd}'", "-frames:v", "1", "-pix_fmt", "gray", "sign.pgm"], cwd=out, check=True)


main(sys.argv[1])
