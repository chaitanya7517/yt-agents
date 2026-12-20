"""k001 Bino's Rainbow Colors - word cards (PIL) + Ken Burns + pop-in words + xfade + synth audio -> final mp4.
Run from anywhere: python render.py"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EP = Path(__file__).resolve().parent.parent
IMG, B = EP / "images", EP / "build"
W, H, FPS, T = 1080, 1920, 30, 0.3
FONT = "C:/Windows/Fonts/comicbd.ttf"
DOTS = ["#FF2D2D", "#FF8C1A", "#FFD60A", "#2DC84D", "#1E90FF", "#9B4DFF"]
# key, seconds, word, word color, how many dots are filled
SEG = [
    ("b01_grey", 3.0, "Oh no!", "#9AA0A6", 0),
    ("b02_red", 2.6, "RED", DOTS[0], 1),
    ("b03_orange", 2.6, "ORANGE", DOTS[1], 2),
    ("b04_yellow", 2.6, "YELLOW", DOTS[2], 3),
    ("b05_green", 2.6, "GREEN", DOTS[3], 4),
    ("b06_blue", 2.6, "BLUE", DOTS[4], 5),
    ("b07_purple", 2.6, "PURPLE", DOTS[5], 6),
    ("b08_rainbow", 4.2, "RAINBOW!", "multi", 6),
    ("b09_wave", 2.6, "", "", 6),
]
XF = ["circleopen", "wipeleft", "slideup", "circleopen", "wiperight", "slidedown", "radial", "circleopen"]


def font(size):
    return ImageFont.truetype(FONT, size)


def dots_png(n, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r, gap = 34, 108
    x0 = (W - gap * 5) // 2
    for i, c in enumerate(DOTS):
        x, y = x0 + i * gap, 270
        d.ellipse([x - r - 7, y - r - 7, x + r + 7, y + r + 7], fill="white")
        d.ellipse([x - r, y - r, x + r, y + r], fill=c if i < n else "#C9CDD2")
    im.save(path)


def word_png(text, color, path):
    f = font(190 if len(text) <= 6 else 135)
    tmp = Image.new("RGBA", (10, 10))
    bb = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=f, stroke_width=16)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = 20 - bb[0], 20 - bb[1]
    d.text((ox + 8, oy + 10), text, font=f, fill=(0, 0, 0, 110), stroke_width=16, stroke_fill=(0, 0, 0, 110))
    if color == "multi":
        x = ox
        for k, ch in enumerate(text):
            d.text((x, oy), ch, font=f, fill=DOTS[k % 6], stroke_width=16, stroke_fill="white")
            x += d.textlength(ch, font=f)
    else:
        d.text((ox, oy), text, font=f, fill=color, stroke_width=16, stroke_fill="white")
    im.save(path)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(1)


starts, t = [], 0.0
for s in SEG:
    starts.append(t)
    t += s[1]
END = t
clips = []
for k, (key, dur, word, color, n) in enumerate(SEG):
    L = dur + (T if k < len(SEG) - 1 else 0)
    frames = int(round(L * FPS))
    dots_png(n, B / f"dots{k}.png")
    zoom = "1+0.0011*on" if k % 2 == 0 else "1.09-0.0011*on"
    vf = (f"[0:v]scale={W * 2}:{H * 2},zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
          f"setsar=1[bg];[bg][1:v]overlay=0:0[b1]")
    inputs = ["-loop", "1", "-i", str(IMG / f"{key}.png"), "-loop", "1", "-i", str(B / f"dots{k}.png")]
    if word:
        word_png(word, color, B / f"word{k}.png")
        st = 0.35
        s = (f"if(lt(t,{st}),0.01,if(lt(t,{st + 0.18}),(t-{st})/0.18*1.18,"
             f"1+0.18*exp(-9*(t-{st + 0.18}))*cos(18*(t-{st + 0.18}))))")
        inputs += ["-loop", "1", "-i", str(B / f"word{k}.png")]
        y = 520
        vf += (f";[2:v]scale=w='max(2,iw*{s})':h='max(2,ih*{s})':eval=frame[w];"
               f"[b1][w]overlay=x='(W-w)/2':y='{y}-h/2':eval=frame[b2];[b2]format=yuv420p[v]")
    else:
        vf += ";[b1]format=yuv420p[v]"
    out = B / f"seg{k}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", vf, "-map", "[v]", "-t", f"{L:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "medium", str(out)])
    clips.append(out)
    print("seg", k, key, round(L, 2))

# join with xfade; transition into clip k+1 starts exactly at starts[k+1]
inp, fc, prev = [], [], "[0:v]"
for c in clips:
    inp += ["-i", str(c)]
for k in range(1, len(clips)):
    lab = f"[x{k}]"
    fc.append(f"{prev}[{k}:v]xfade=transition={XF[(k - 1) % len(XF)]}:duration={T}:offset={starts[k]:.3f}{lab}")
    prev = lab
cues = {"sad": 0.2, "colors": [round(starts[k] + 0.35, 3) for k in range(1, 8)], "tada": round(starts[7] + 0.35, 3), "end": END}
cues["colors"] = cues["colors"][:6]
run([sys.executable, str(B / "audio.py"), str(B / "audio.wav"), json.dumps(cues)])
final = EP / "build" / "k001_final.mp4"
run(["ffmpeg", "-y", "-v", "error", *inp, "-i", str(B / "audio.wav"), "-filter_complex",
     ";".join(fc) + f";[{len(clips)}:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", prev, "-map", "[a]",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-ar", "44100", "-t", f"{END:.3f}", "-movflags", "+faststart", str(final)])
print("final", final, round(END, 2), "s", cues)
