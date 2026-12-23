"""Premium AYAS end card (1080x1920, 30 fps) with gentle motion, made from the real app screen + icon.

python channels/ayas-health/tools/endcard.py <episode folder> [seconds] [screen.png] ["follow line"]
-> <episode>/build/endcard.mp4 (no audio). Brand files: <episode>/brand/icon.png, shot1.png (Play Store screenshots).
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FOLLOW = ""
NAVY, BLUE, CYAN, GOLD = (8, 12, 28), (60, 110, 255), (70, 210, 255), (255, 214, 120)


def font(size, bold=True):
    for name in (["seguisb.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def background():
    bg = Image.new("RGB", (W, H), NAVY)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((W / 2 - 700, 1050 - 700, W / 2 + 700, 1050 + 700), fill=(25, 45, 120))
    d.ellipse((W / 2 - 380, 380 - 260, W / 2 + 380, 380 + 260), fill=(20, 60, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    bg = Image.blend(bg, glow, 0.85)
    rings = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rings)
    for r in range(260, 1500, 120):
        d.ellipse((W / 2 - r, 1100 - r, W / 2 + r, 1100 + r), outline=(90, 140, 255, 28), width=2)
    bg.paste(rings, (0, 0), rings)
    return bg


def phone(screen_png):
    # Play Store shot1 already has a phone frame from y~590 down: crop it and round the bottom.
    s = Image.open(screen_png).convert("RGB")
    ph = s.crop((120, 585, 960, 1920)).convert("RGBA")
    mask = Image.new("L", ph.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ph.width, ph.height + 120), 110, fill=255)
    ph.putalpha(mask)
    return ph


def frame(t, dur, bg, ph, icon):
    im = bg.copy()
    # phone rises and settles, then breathes very slowly
    p = ease(t / 0.9)
    scale = 0.86 + 0.03 * ease(t / dur)
    pw, phh = int(ph.width * scale), int(ph.height * scale)
    php = ph.resize((pw, phh), Image.LANCZOS)
    y = int(H - phh * 0.93 + (1 - p) * 700)
    x = (W - pw) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x - 10, y - 10, x + pw + 10, y + phh), 120, fill=(70, 120, 255, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(60))
    im.paste(shadow, (0, 0), shadow)
    im.paste(php, (x, y), php)
    # header: icon + name + promise
    a = ease((t - 0.35) / 0.6)
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    pulse = 0.5 + 0.5 * math.sin(t * 2.4)
    isz = 190
    ic = icon.resize((isz, isz), Image.LANCZOS)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((W / 2 - 150, 250 - 150, W / 2 + 150, 250 + 150), fill=(70, 160, 255, int(90 + 60 * pulse)))
    halo = halo.filter(ImageFilter.GaussianBlur(45))
    over.alpha_composite(halo)
    icm = Image.new("L", (isz, isz), 0)
    ImageDraw.Draw(icm).rounded_rectangle((0, 0, isz, isz), 44, fill=255)
    over.paste(ic, ((W - isz) // 2, 250 - isz // 2), icm)
    f1, f2, f3 = font(92), font(46, False), font(40)
    def ctext(txt, y, f, fill):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=fill)
    ctext("AYAS Health AI", 375, f1, (255, 255, 255, 255))
    ctext("AI workouts + Indian diet plans", 490, f2, (200, 220, 255, 255))
    # gold "free" pill
    b = ease((t - 0.8) / 0.5)
    pill_w, pill_h = 560, 92
    px, py = (W - pill_w) // 2, 575
    d.rounded_rectangle((px, py, px + pill_w, py + pill_h), 46, fill=(255, 214, 120, int(255 * b)))
    w = d.textlength("FREE on Google Play", font=f3)
    d.text(((W - w) / 2, py + 22), "FREE on Google Play", font=f3, fill=(20, 22, 40, int(255 * b)))
    if FOLLOW:  # small follow line under the pill, appears last
        c = ease((t - 1.6) / 0.5)
        ff = font(40, False)
        w = d.textlength(FOLLOW, font=ff)
        d.text(((W - w) / 2, py + pill_h + 34), FOLLOW, font=ff, fill=(220, 230, 255, int(255 * c)))
    over.putalpha(over.getchannel("A").point(lambda v: int(v * a)))
    im.paste(over, (0, 0), over)
    return im


def main():
    ep = Path(sys.argv[1])
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else 4.5
    screen = Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else ep / "brand" / "shot1.png"
    global FOLLOW
    FOLLOW = sys.argv[4] if len(sys.argv) > 4 else ""
    out = ep / "build" / "endcard.mp4"
    out.parent.mkdir(exist_ok=True)
    bg, ph = background(), phone(screen)
    icon = Image.open(ep / "brand" / "icon.png").convert("RGBA")
    n = int(dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(out)],
                         stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS, dur, bg, ph, icon).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    frame(dur - 0.1, dur, bg, ph, icon).save(ep / "build" / "endcard.png")
    print("OK", out, f"{dur}s")


if __name__ == "__main__":
    main()
