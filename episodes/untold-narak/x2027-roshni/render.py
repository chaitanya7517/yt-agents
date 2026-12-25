"""x2027-roshni - year-end split-screen reel (2026 | 2027), one Veo clip, no voice.
Run from the repo root:  python -X utf8 episodes/untold-narak/x2027-roshni/render.py
Needs clips/B_grandpa.mp4 (Gemini Veo, 720x1280) and ../s031-panchak-maut/audio/music.wav (our s029 Gemini music).
Writes output/short.mp4 and release/cover.jpg.
"""
import json
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[2]
spec = json.loads((EP / "spec.json").read_text(encoding="utf-8"))
W, H, FPS = 1080, 1920, 30
SEAM = spec["seam_x"]                 # where Veo put the grey|warm edge (x in 1080 px)
HOLD = spec["hold_end"]               # freeze the last frame this long for the closing line
CLIP = EP / spec["clip"]
build = EP / "build"
build.mkdir(exist_ok=True)
(EP / "output").mkdir(exist_ok=True)
(EP / "release").mkdir(exist_ok=True)


def run(cmd):
    print(" ".join(str(c) for c in cmd[:6]), "...")
    subprocess.run(cmd, check=True)


clip_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(CLIP)],
                                capture_output=True, text=True).stdout)
total = round(clip_len + HOLD, 2)


def ts(v):
    h, r = divmod(max(v, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


# 1) text: thin white years at the top of each half, closing line on the held frame, small watermark
ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Y,Mukta ExtraLight,118,&H00FFFFFF,&H00FFFFFF,&H70000000,&H96000000,0,0,0,0,100,100,10,0,1,0.6,1.5,5,20,20,0,1",
    "Style: C,Mukta Light,76,&H00FFFFFF,&H00FFFFFF,&H70000000,&H96000000,0,0,0,0,100,100,0,0,1,1.0,2.5,5,60,60,0,1",
    "Style: M,Mukta Light,40,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,6,0,1,0.8,1.5,5,40,40,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
yy = spec["year_y"]
for txt, x in (("2026", SEAM // 2), ("2027", SEAM + (W - SEAM) // 2)):
    ass.append(f"Dialogue: 1,{ts(0)},{ts(total)},Y,,0,0,0,,{{\\pos({x},{yy})\\fad(0,400)\\blur0.5}}{txt}")
cs = spec["closing_start"]
for k, ln in enumerate(spec["closing"]):
    a = cs + 0.45 * k
    ass.append(f"Dialogue: 2,{ts(a)},{ts(total)},C,,0,0,0,,{{\\pos({W//2},{spec['closing_y'] + 100*k})\\fad(450,0)\\blur0.6}}{ln}")
ass.append(f"Dialogue: 0,{ts(0)},{ts(total)},M,,0,0,0,,{{\\pos({W//2},{spec['mark_y']})\\alpha&H50&}}Untold Story of Narak")
(build / "text.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")

# 2) soft temple bell at the moment the little diya lights (synth: 3 partials, slow decay)
bell = build / "bell.wav"
f0 = 660
expr = (f"0.55*sin(2*PI*{f0}*t)*exp(-2.2*t)+0.30*sin(2*PI*{f0*2.76:.1f}*t)*exp(-3.5*t)"
        f"+0.18*sin(2*PI*{f0*5.40:.1f}*t)*exp(-5*t)")
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d=3.5", "-ac", "2", str(bell)])

# 3) picture: upscale, grey/dusty 2026 left, warm 2027 right, thin glowing line on the seam, freeze end, text
fonts = (ROOT / "assets" / "fonts").relative_to(ROOT).as_posix()
assp = (build / "text.ass").relative_to(ROOT).as_posix()
R = W - SEAM
grad_h = 760
fc = [
    f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,unsharp=5:5:0.45,tpad=stop_mode=clone:stop_duration={HOLD},split=3[a][b][o]",
    f"[a]crop={SEAM}:{H}:0:0,hue=s=0.30,eq=brightness=-0.035:contrast=0.93:gamma=0.97,"
    f"colorbalance=bs=0.06:bm=0.04:rs=-0.03,noise=alls=9:allf=t[lg]",
    f"[o]crop={SEAM}:{H}:0:0[lo]",
    # after the blessing the grey 2026 side warms up too (the old diya is not left grey/ashen)
    f"[lg][lo]blend=all_expr='A*(1-clip((T-{spec['warm_from']})/{spec['warm_dur']},0,1))+B*clip((T-{spec['warm_from']})/{spec['warm_dur']},0,1)'[l]",
    f"[b]crop={R}:{H}:{SEAM}:0,eq=saturation=1.10:brightness=0.015,colorbalance=rm=0.03:bm=-0.03[r]",
    "[l][r]hstack=inputs=2[s]",
    # glow line: wide soft band + thin bright core
    f"[s]drawbox=x={SEAM-7}:y=0:w=14:h={H}:color=0xFFE6B0@0.18:t=fill,"
    f"drawbox=x={SEAM-3}:y=0:w=6:h={H}:color=0xFFF1D0@0.35:t=fill,"
    f"drawbox=x={SEAM-1}:y=0:w=2:h={H}:color=0xFFFFFF@0.95:t=fill[ln]",
    # darken the top a little so the thin years read, and the bottom for the closing line
    f"color=black:s={W}x{H}:d={total},format=rgba,geq=r=0:g=0:b=0:"
    f"a='255*(0.42*clip((330-Y)/330,0,1)+0.55*clip((Y-{H-grad_h})/{grad_h},0,1))'[gr]",
    f"[ln][gr]overlay=0:0:shortest=1,ass='{assp}':fontsdir='{fonts}':shaping=complex,"
    f"fade=t=in:st=0:d=0.25,fade=t=out:st={total-0.6:.2f}:d=0.6,format=yuv420p[v]",
    # music + bell
    f"[1:a]atrim=start={spec['music_start']},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.4,"
    f"afade=t=out:st={total-1.6:.2f}:d=1.6,atrim=0:{total:.2f}[m]",
    f"[2:a]adelay={int(spec['bell_at']*1000)}|{int(spec['bell_at']*1000)},volume=0.30[bl]",
    "[m][bl]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15.5:TP=-1.5:LRA=11[aout]",
]
out = EP / "output" / "short.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLIP), "-i", str(EP / spec["music"]), "-i", str(bell),
     "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[aout]", "-r", str(FPS), "-c:v", "libx264", "-crf", "17",
     "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
     "-t", f"{total:.2f}", str(out)])

# 4) cover: the blessing frame (years already on it)
run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(spec["cover_at"]), "-i", str(out), "-frames:v", "1", "-q:v", "2",
     str(EP / "release" / "cover.jpg")])
print(f"OK {out} {total:.2f}s")
