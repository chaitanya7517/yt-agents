"""Bino Kids Studio - build a 9:16 kids Short from a Gemini song + Veo clips / Gemini images + word-by-word captions.

  python channels/tinyverse-studio/tools/remake.py words  <episode>   # song -> words.json (faster-whisper word times)
  python channels/tinyverse-studio/tools/remake.py render <episode>   # spec.json -> output/short.mp4 + build/sheet.png

<episode> = folder name under episodes/tinyverse-studio. spec.json (in the episode folder):
{
  "song": "audio/song.mp3",            # Gemini "Create music" track (its own singing = the only audio)
  "song_start": 0.0, "end": 18.5,      # part of the song to use (seconds); the video length = end - song_start
  "shots": [                           # each shot runs until the next one starts (times on the video timeline)
    {"src": "clips/c01.mp4", "start": 0.0},          # Veo clip: scaled/cropped to fill, looped if too short
    {"src": "images/i02.png", "start": 3.1, "move": "in"}   # still picture: slow zoom "in" / "out"
  ],
  "captions": "words",                 # "words" = words.json (shift by song_start), [] = none, or [{"t","end","text"}]
  "caption": {"color": "#FFE600", "y": 1250, "size": 150},
  "fix_words": {"tommy": "tummy"}      # optional spelling fixes for whisper
}
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
W, H, FPS = 1080, 1920, 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(f"failed: {' '.join(map(str, cmd[:6]))} ...")
    return r.stdout


def words(ep: Path):
    from faster_whisper import WhisperModel
    spec = json.loads((ep / "spec.json").read_text(encoding="utf-8")) if (ep / "spec.json").exists() else {}
    song = ep / spec.get("song", "audio/song.mp3")
    import numpy as np  # decode with ffmpeg: the installed PyAV is too new for faster_whisper's own decoder (24 Dec 2026)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(song), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    audio = np.frombuffer(raw, np.float32)
    try:
        model = WhisperModel("small", device="cpu", compute_type="int8")
    except MemoryError:  # low RAM on the laptop: "base" is enough for clear sung words
        model = WhisperModel("base", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False,
                               initial_prompt=spec.get("lyrics"))
    out = [{"t": round(w.start, 2), "end": round(w.end, 2), "text": w.word.strip()} for s in segs for w in s.words]
    (ep / "words.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for w in out:
        print(f"{w['t']:6.2f}-{w['end']:6.2f} {w['text']}")


def ass_color(hexrgb):
    h = hexrgb.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def captions_ass(spec, ep: Path, length: float, path: Path):
    cap = spec.get("caption", {})
    col, y, size = cap.get("color", "#FFE600"), cap.get("y", 1250), cap.get("size", 150)
    c = spec.get("captions", "words")
    if c == "words":
        off, fix = spec.get("song_start", 0.0), spec.get("fix_words", {})
        ws = json.loads((ep / "words.json").read_text(encoding="utf-8"))
        c = [{"t": w["t"] - off, "end": w["end"] - off, "text": fix.get(w["text"].strip(",.!?").lower(), w["text"].strip(",.!?"))}
             for w in ws if 0 <= w["t"] - off < length]
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: W,Comic Sans MS,{size},{ass_color(col)},&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,4,5,40,40,40,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ts = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    lines = []
    for i, w in enumerate(c):
        if not w["text"]:
            continue
        nxt = c[i + 1]["t"] if i + 1 < len(c) else w["end"] + 0.6
        end = max(w["end"], min(nxt, w["t"] + 1.2))
        lines.append(f"Dialogue: 0,{ts(max(0, w['t']))},{ts(min(end, length))},W,,0,0,0,,"
                     f"{{\\an5\\pos(540,{y})\\fscx70\\fscy70\\t(0,110,\\fscx112\\fscy112)\\t(110,200,\\fscx100\\fscy100)}}{w['text']}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def render(ep: Path):
    spec = json.loads((ep / "spec.json").read_text(encoding="utf-8"))
    b = ep / "build"
    b.mkdir(exist_ok=True)
    (ep / "output").mkdir(exist_ok=True)
    s0, length = spec.get("song_start", 0.0), spec["end"] - spec.get("song_start", 0.0)
    shots = sorted(spec["shots"], key=lambda x: x["start"])
    parts = []
    for k, sh in enumerate(shots):
        dur = (shots[k + 1]["start"] if k + 1 < len(shots) else length) - sh["start"]
        src, out = ep / sh["src"], b / f"shot{k:02d}.mp4"
        fill = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}"
        if src.suffix.lower() in (".mp4", ".mov", ".webm"):
            cmd = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", str(sh.get("from", 0)), "-i", str(src),
                   "-vf", fill + ",format=yuv420p", "-an"]
        else:
            n = int(round(dur * FPS)) + 1
            z = "1+0.0010*on" if sh.get("move", "in") == "in" else "1.10-0.0010*on"
            cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(src), "-vf",
                   f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                   f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p"]
        run(cmd + ["-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", str(out)])
        parts.append(out)
    (b / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    n = captions_ass(spec, ep, length, b / "captions.ass") if spec.get("captions", "words") != [] else 0
    vf = "subtitles=captions.ass:shaping=complex" if n else "null"
    song = ep / spec["song"]
    fade = max(0.0, length - 0.8)
    # subtitles filter wants a relative path: run inside build/
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-ss", str(s0), "-i", str(song),
                        "-filter_complex", f"[0:v]{vf}[v];[1:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
                        f"afade=t=out:st={fade:.3f}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                        "-map", "[v]", "-map", "[a]", "-t", f"{length:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart",
                        str(ep / "output" / "short.mp4")], cwd=b, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit("final render failed")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(ep / "output" / "short.mp4"), "-vf",
         "fps=1,scale=180:320,tile=8x3", "-frames:v", "1", str(b / "sheet.png")])
    print(f"short.mp4 {length:.1f} s, {len(parts)} shots, {n} caption words; contact sheet build/sheet.png")


if __name__ == "__main__":
    what, name = sys.argv[1], sys.argv[2]
    ep = ROOT / "episodes" / "tinyverse-studio" / name
    {"words": words, "render": render}[what](ep)
