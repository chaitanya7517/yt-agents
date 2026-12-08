"""Vertical 9:16 Shorts/Reels builder (Untold Narak style).

episodes/<ch>/<ep>/short.json : badge, hook_text, end_text, end_from_line, lines[{img, text}]
audio/voice.wav               : narration; lines are aligned to its pauses
images/<img>.png              : one picture per line -> living painting clip (fast mode, embers)
Output: output/short.mp4 (1080x1920, 30 fps) with word-by-word captions, badge and end text.
"""
import json
import re
import subprocess
from pathlib import Path

from . import audio, living
from .config import ROOT

W, H, FPS = 1080, 1920, 30
FONT = "Noto Sans Devanagari"


def _ts(t):
    t = max(0.0, t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _words(text):
    return [w.strip(",") for w in re.sub(r"\.\.\.", " ", text).split() if w.strip("।?,.")]


def _captions(lines, times, total):
    """Groups of <=3 words; the word being spoken is yellow and a little bigger."""
    ev = []
    for ln, (t0, t1) in zip(lines, times):
        ws = _words(ln["text"])
        weights = [len(re.sub(r"[।?,.!]", "", w)) + 2 for w in ws]
        span = t1 - t0
        acc, starts = t0, []
        for wt in weights:
            starts.append(acc); acc += span * wt / sum(weights)
        starts.append(t1)
        # groups follow the spoken phrases ("...", comma, danda) and hold at most 3 words
        groups, cur = [], []
        phrase_end = {len(_words(x)) for x in [""]}
        cut, n = set(), 0
        for ph in re.split(r"\.\.\.|[,।?]", ln["text"]):
            n += len(_words(ph)); cut.add(n)
        for j in range(len(ws)):
            cur.append(j)
            if j + 1 in cut or len(cur) == 3:
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        for g in groups:
            for k in g:
                txt = " ".join(
                    (r"{\c&H0000E5FF&\fscx112\fscy112}" + ws[j] + r"{\r}") if j == k else ws[j] for j in g)
                ev.append((starts[k], starts[k + 1], "Cap", txt))
    return ev


def _ass(d, times, total):
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},104,&H00FFFFFF,&H000000FF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
Style: Badge,{FONT},80,&H00FFFFFF,&H000000FF,&H001A2BD8,&H001A2BD8,1,0,0,0,100,100,0,0,3,16,0,8,60,60,120,1
Style: Hook,{FONT},104,&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,4,8,60,60,330,1
Style: End,{FONT},96,&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,4,8,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = [hdr]
    end_t = times[d.get("end_from_line", len(times) - 1)][0]
    out.append(f"Dialogue: 2,{_ts(0)},{_ts(end_t)},Badge,,0,0,0,,{d['badge']}\n")
    if d.get("hook_text"):
        out.append(f"Dialogue: 3,{_ts(0.2)},{_ts(times[0][1])},Hook,,0,0,0,,"
                   r"{\fad(150,200)\t(0,250,\fscx115\fscy115)\t(250,450,\fscx100\fscy100)}" + d["hook_text"] + "\n")
    out.append(f"Dialogue: 3,{_ts(end_t)},{_ts(total)},End,,0,0,0,,{{\\fad(300,0)}}{d['end_text']}\n")
    for t0, t1, st, txt in _captions(d["lines"], times, total):
        out.append(f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{st},,0,0,0,,{txt}\n")
    return "".join(out)


def build(channel, ep, energy=1.3, embers=24, redo=False):
    e = ROOT / "episodes" / channel / ep
    d = json.loads((e / "short.json").read_text(encoding="utf-8"))
    voice = e / "audio" / "voice.wav"
    total = audio.duration(voice)
    # hand-checked times in short.json win over the automatic pause alignment
    times = d.get("times_fixed") or audio.align_paragraphs([x["text"] for x in d["lines"]], voice)
    # a picture stays until the next line starts (pauses included)
    starts = [0.0] + [times[i + 1][0] for i in range(len(times) - 1)]
    ends = starts[1:] + [total + 0.6]
    clips = e / "build" / "clips"; clips.mkdir(parents=True, exist_ok=True)
    lst = []
    for i, ln in enumerate(d["lines"]):
        img = e / "images" / f"{ln['img']}.png"
        out = clips / f"{i:02d}_{ln['img']}.mp4"
        frames = max(1, round((ends[i] - starts[i]) * FPS))
        if redo or not out.exists() or int(subprocess.run(
                ["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                 "stream=nb_read_packets", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout or 0) != frames:
            living.render(str(img), str(out), frames / FPS, seed=i + 1, size=(W, H), fps=FPS, frames=frames,
                          energy=energy, embers=embers, fireflies=0, water_amp=0, sway_amp=1.5,
                          preset="veryfast", crf=19, vignette=True)
            print(f"  clip {i + 1}/{len(d['lines'])} {ln['img']} {frames / FPS:.1f}s")
        lst.append(f"file '{out.as_posix()}'")
    (e / "build" / "clips.txt").write_text("\n".join(lst), encoding="utf-8")
    (e / "build" / "short.ass").write_text(_ass(d, times, total), encoding="utf-8")
    d["times"] = times; d["duration"] = total
    (e / "short.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    outdir = e / "output"; outdir.mkdir(exist_ok=True)
    fonts = (ROOT / "assets" / "fonts").as_posix()
    ass = (e / "build" / "short.ass").as_posix()
    dur = total + 0.6
    # soft low drone under the voice (no copyrighted music), voice to -14 LUFS
    fc = (f"[0:v]ass='{ass}':fontsdir='{fonts}':shaping=complex,format=yuv420p[v];"
          f"[1:a]aresample=48000,apad=pad_dur=0.6[vo];"
          f"anoisesrc=color=brown:amplitude=0.5:d={dur},lowpass=f=180,volume=0.05[n];"
          f"sine=f=55:d={dur},volume=0.025[s];"
          f"[n][s]amix=inputs=2,afade=t=in:d=1.5,afade=t=out:st={dur - 1.5}:d=1.5[bed];"
          f"[vo][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(e / "build" / "clips.txt"),
                    "-i", str(voice), "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(outdir / "short.mp4")], check=True)
    print(f"OK {outdir / 'short.mp4'} ({dur:.1f}s)")
