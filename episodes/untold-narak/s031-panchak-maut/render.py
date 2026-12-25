"""S031 panchak reel (s029 renderer: same look, shorter scenes, slightly bigger text) - own renderer (thin text, slow zooms, soft crossfades, music only, no voice).
Run from the repo root:  python -X utf8 episodes/untold-narak/s031-panchak-maut/render.py
Needs images/<KEY>.png (Gemini), audio/music.wav, assets/fonts/Mukta-*.ttf.  Writes output/short.mp4.
"""
import json
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[2]
spec = json.loads((EP / "spec.json").read_text(encoding="utf-8"))
W, H, FPS, XF = 1080, 1920, 30, spec.get("xfade", 0.9)
scenes = spec["scenes"]
build = EP / "build"
build.mkdir(exist_ok=True)


def run(cmd):
    print(" ".join(str(c) for c in cmd[:6]), "...")
    subprocess.run(cmd, check=True)


# 1) one clip per picture: 2x lanczos upscale, slow zoom (in or out) + slight drift, warm grade
for i, s in enumerate(scenes):
    out = build / f"c{i:02d}.mp4"
    if out.exists() and "--redo" not in sys.argv:
        continue
    n = int(round(s["dur"] * FPS))
    z0, z1 = s.get("zoom", [1.0, 1.08])
    dx, dy = s.get("drift", [0, 0])         # fraction of the free margin, -1..1
    z = f"({z0}+({z1}-{z0})*on/{n})"
    x = f"(iw-iw/zoom)/2*(1+{dx}*(on/{n}*2-1))"
    y = f"(ih-ih/zoom)/2*(1+{dy}*(on/{n}*2-1))"
    vf = (f"scale={W*2}:{H*2}:flags=lanczos,setsar=1,"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},"
          f"eq=saturation=1.06:contrast=1.03,vignette=angle=PI/5,unsharp=5:5:0.5,format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(EP / "images" / f"{s['img']}.png"),
         "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "medium", str(out)])

# 2) times: scene i starts at sum(dur[:i]) - i*XF
starts, t = [], 0.0
for s in scenes:
    starts.append(t)
    t += s["dur"] - XF
total = starts[-1] + scenes[-1]["dur"]


# 3) ASS text: thin Mukta, white, soft glow; Latin year line with wide spacing (Devanagari keeps Spacing 0)
def ts(v):
    h, r = divmod(max(v, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: T,Mukta SemiBold,118,&H00FFFFFF,&H00FFFFFF,&H78000000,&H8C000000,0,0,0,0,100,100,0,0,1,1.4,3,5,70,70,0,1",
    "Style: S,Mukta SemiBold,74,&H00D8F0FF,&H00FFFFFF,&H78000000,&H8C000000,0,0,0,0,100,100,0,0,1,1.2,3,5,70,70,0,1",
    "Style: Y,Mukta SemiBold,140,&H00FFFFFF,&H00FFFFFF,&H50000000,&H96000000,0,0,0,0,100,100,18,0,1,1,2,5,40,40,0,1",
    "Style: H,Mukta SemiBold,205,&H00FFFFFF,&H00FFFFFF,&H90000000,&H96000000,0,0,0,0,100,100,0,0,1,2.5,6,5,20,20,0,1",
    "Style: HS,Mukta SemiBold,92,&H00FFFFFF,&H00FFFFFF,&H90000000,&H96000000,0,0,0,0,100,100,0,0,1,2,4,5,60,60,0,1",
    "Style: M,Mukta Light,40,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,6,0,1,0.8,1.5,5,40,40,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
for i, s in enumerate(scenes):
    a = starts[i] + s.get("text_in", 0.3)
    b = starts[i] + s["dur"] - (0.15 if i == len(scenes) - 1 else XF * 0.55)
    for k, ln in enumerate(s.get("text", [])):
        style, txt, dy = ln.get("style", "T"), ln["t"], ln.get("dy", 0)
        la = a + ln.get("delay", 0)
        yy = spec.get("text_y", 1290) + dy
        anim = r"\fad(300,300)"
        if style in ("H", "HS"):   # hook: on screen from the first frame, small pop
            anim = (r"\fad(0,350)" if not ln.get("delay") else r"\fad(200,350)") + r"\fscx116\fscy116\t(0,450,\fscx100\fscy100)"
        if style == "Y":   # years: letters open up slowly
            anim += r"\fsp6\t(0,2200,\fsp22)"
        ass.append(f"Dialogue: {k},{ts(la)},{ts(b)},{style},,0,0,0,,{{\\pos({W//2},{yy}){anim}\\blur0.6}}{txt}")
mark = spec.get("watermark", "Untold Story of Narak")
ass.append(f"Dialogue: 0,{ts(0)},{ts(total)},M,,0,0,0,,{{\\pos({W//2},{spec.get('mark_y', 1500)})\\alpha&H40&}}{mark}")
(build / "text.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")

# 4) join with crossfades, burn text, add music (fade in/out, loudness -14 LUFS)
ins = []
for i in range(len(scenes)):
    ins += ["-i", str(build / f"c{i:02d}.mp4")]
fc, prev = [], "[0:v]"
for i in range(1, len(scenes)):
    tr = scenes[i].get("trans", "fade")
    fc.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={XF}:offset={starts[i]:.3f}[x{i}]")
    prev = f"[x{i}]"
fonts = (ROOT / "assets" / "fonts").relative_to(ROOT).as_posix()
assp = (build / "text.ass").relative_to(ROOT).as_posix()
grad = build / "grad.png"
if not grad.exists():
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:d=1,format=rgba",
         "-vf", "geq=r=0:g=0:b=0:a='255*0.68*clip((Y-1000)/650,0,1)'", "-frames:v", "1", str(grad)])
ins += ["-loop", "1", "-i", str(grad)]
gi = len(scenes)
fc.append(f"{prev}[{gi}:v]overlay=0:0:shortest=1[g]")
prev = "[g]"
fc.append(f"{prev}ass='{assp}':fontsdir='{fonts}':shaping=complex,"
          f"fade=t=out:st={total-0.5:.2f}:d=0.5,format=yuv420p[v]")
mi = len(scenes) + 1
mstart = spec.get("music_start", 0)
fc.append(f"[{mi}:a]atrim=start={mstart},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.25,"
          f"afade=t=out:st={total-1.5:.2f}:d=1.5,atrim=0:{total:.2f},loudnorm=I=-15.5:TP=-1.5:LRA=11[a]")
out = EP / "output" / "short.mp4"
out.parent.mkdir(exist_ok=True)
run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", str(EP / spec.get("music", "audio/music.wav")),
     "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-c:v", "libx264", "-crf", "18",
     "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
     "-t", f"{total:.2f}", str(out)])
print(f"OK {out} {total:.2f}s")
