"""x2027-roshni v4 - year-end split-screen reel (2026 | 2027), the viral formula (research.md) with our own family.
Run from the repo root:  python -X utf8 episodes/untold-narak/x2027-roshni/render.py
Needs spec.clip (Gemini Veo, 720x1280) and spec.music (Gemini Create music).
Writes output/short.mp4 and release/cover.jpg.  (v1/v2 diya dada, v3 Pixar family: rejected by the owner 25 Dec.)
"""
import json
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[2]
import sys
SPEC = sys.argv[1] if len(sys.argv) > 1 else "spec.json"
spec = json.loads((EP / SPEC).read_text(encoding="utf-8"))
W, H, FPS = 1080, 1920, 30
SEAM = spec["seam_x"]                 # Veo's cold|warm edge, x in 1080 px (stays fixed in the slow push-in)
HOLD = spec["hold_end"]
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
SPEED = spec.get("speed", 1.0)          # <1 = slower (felt stop-motion hides the frame repeats)
clip_len = clip_len / SPEED
total = round(clip_len + HOLD, 2)


def ts(v):
    h, r = divmod(max(v, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Y,Mukta ExtraLight,132,&H00FFFFFF,&H00FFFFFF,&H50402020,&H70402020,0,0,0,0,100,100,10,0,1,0.9,2.5,5,20,20,0,1",
    "Style: C,Mukta Light,78,&H00FFFFFF,&H00FFFFFF,&H50402020,&H70402020,0,0,0,0,100,100,0,0,1,1.3,3,5,60,60,0,1",
    "Style: P,Mukta Light,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
    "Style: CTA,Mukta SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,1.5,5,20,20,0,1",
    "Style: SUB,Mukta Light,40,&H00F0F0F0,&H00FFFFFF,&H50402020,&H70402020,0,0,0,0,100,100,0,0,1,0.6,1.5,5,20,20,0,1",
    "Style: M,Mukta Light,40,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,6,0,1,0.8,1.5,5,40,40,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
yy = spec["year_y"]
for txt, x in (("2026", SEAM // 2), ("2027", SEAM + (W - SEAM) // 2)):
    ass.append(f"Dialogue: 1,{ts(0)},{ts(total)},Y,,0,0,0,,{{\\pos({x},{yy})\\fad(0,400)\\blur0.5}}{txt}")
cs = spec["closing_start"]
for k, ln in enumerate(spec["closing"]):
    a = cs + 0.5 * k
    ass.append(f"Dialogue: 2,{ts(a)},{ts(total)},C,,0,0,0,,{{\\pos({W//2},{spec['closing_y'] + 100*k})\\fad(450,0)\\blur0.6}}{ln}")
if spec.get("watermark", True):   # owner 25 Dec: no channel tag on the 2026|2027 reels
    ass.append(f"Dialogue: 0,{ts(0)},{ts(total)},M,,0,0,0,,{{\\pos({W//2},{spec['mark_y']})\\alpha&H50&}}Untold Story of Narak")
# on-screen comment CTA pill (the viral reels show "Comment STAR" like a button in the last seconds)
cta = spec.get("cta")
if cta:
    cw, chh, cy = cta.get("w", 700), cta.get("h", 116), cta["y"]
    x0, y0, x1, y1, r = W // 2 - cw // 2, cy - chh // 2, W // 2 + cw // 2, cy + chh // 2, chh // 2
    k = 0.5523 * r
    path = (f"m {x0+r} {y0} l {x1-r} {y0} b {x1-r+k:.0f} {y0} {x1} {y0+r-k:.0f} {x1} {y0+r} "
            f"b {x1} {y0+r+k:.0f} {x1-r+k:.0f} {y1} {x1-r} {y1} l {x0+r} {y1} b {x0+r-k:.0f} {y1} {x0} {y0+r+k:.0f} {x0} {y0+r} "
            f"b {x0} {y0+r-k:.0f} {x0+r-k:.0f} {y0} {x0+r} {y0}")
    a, b = cta["start"], total
    pop = r"\fad(250,0)\t(0,250,\fscx100\fscy100)"
    ass.append(f"Dialogue: 5,{ts(a)},{ts(b)},P,,0,0,0,,{{\\pos(0,0)\\fad(250,0)\\1c&H2A1E18&\\1a&H30&\\3c&H5FC8F0&\\bord2.5\\shad0\\p1}}{path}")
    ass.append(f"Dialogue: 6,{ts(a)},{ts(b)},CTA,,0,0,0,,{{\\pos({W//2},{cy})\\fscx85\\fscy85{pop}}}{cta['text']}")
    if cta.get("sub"):
        ass.append(f"Dialogue: 6,{ts(a+0.15)},{ts(b)},SUB,,0,0,0,,{{\\pos({W//2},{y1+38})\\fad(300,0)}}{cta['sub']}")
(build / "text.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")

fonts = (ROOT / "assets" / "fonts").relative_to(ROOT).as_posix()
assp = (build / "text.ass").relative_to(ROOT).as_posix()
n_tot = int(round(total * FPS))
n0 = int(round(clip_len * FPS))
zmax = spec["end_zoom"]
# zoom 1.0 during the clip, then 1.0 -> zmax over the held frame; x keeps the seam at the same screen x
z = f"if(lt(on,{n0}),1,1+({zmax}-1)*(on-{n0})/{max(n_tot-n0,1)})"
fc = [
    f"[0:v]setpts=PTS/{SPEED},fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration={HOLD},"
    f"zoompan=z='{z}':x='{SEAM}*(1-1/zoom)':y='(ih-ih/zoom)*0.45':d=1:s={W}x{H}:fps={FPS},"
    f"unsharp=5:5:0.4,eq=saturation=1.04[s]",
    "[s]null[ln]",   # v4: no drawn line - Veo's own clean edge, like the viral reels
    f"color=black:s={W}x{H}:d={total},format=rgba,geq=r=0:g=0:b=0:"
    f"a='0'[gr]",
    f"[ln][gr]overlay=0:0:shortest=1,ass='{assp}':fontsdir='{fonts}':shaping=complex,"
    f"fade=t=in:st=0:d=0.2,fade=t=out:st={total-0.7:.2f}:d=0.7,format=yuv420p[v]",
    f"[1:a]atrim=start={spec['music_start']},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.3,"
    f"afade=t=out:st={total-1.8:.2f}:d=1.8,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
]
out = EP / "output" / spec.get("out", "short.mp4")
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLIP), "-i", str(EP / spec["music"]),
     "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[aout]", "-r", str(FPS), "-c:v", "libx264", "-crf", "17",
     "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
     "-t", f"{total:.2f}", str(out)])
run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(spec["cover_at"]), "-i", str(out), "-frames:v", "1", "-q:v", "2",
     str(EP / "release" / spec.get("cover", "cover.jpg"))])
print(f"OK {out} {total:.2f}s")
