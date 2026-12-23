"""Glass "save this" checklist cards (RGBA 1080x1920 PNGs) that build up one step at a time.

python channels/ayas-health/tools/checklist.py <episode folder> "TITLE" "step 1" "step 2" "step 3"
-> <episode>/build/check_1.png ... check_N.png (step k shows steps 1..k; the newest one is gold).
Overlay them with ffmpeg (enable=between(t,a,b)) at the top of the frame, above the captions.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GOLD, WHITE, DIM = (255, 214, 120), (255, 255, 255), (205, 215, 235)


def font(size):
    for name in ("seguisb.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def card(title, steps, k):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1 = 70, 170, W - 70
    row = 112
    y1 = y0 + 110 + row * len(steps) + 20
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 44, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 44, fill=(10, 16, 36, 205), outline=(110, 150, 255, 150), width=3)
    ft, fs, fn = font(44), font(50), font(54)
    d.text((x0 + 48, y0 + 34), title, font=ft, fill=GOLD)
    for i, s in enumerate(steps):
        y = y0 + 110 + i * row
        if i >= k:  # not yet revealed: faint placeholder line
            d.rounded_rectangle((x0 + 48, y + 30, x0 + 48 + 420, y + 50), 10, fill=(255, 255, 255, 30))
            continue
        new = i == k - 1
        cx, cy = x0 + 82, y + 40
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=GOLD if new else (60, 80, 140, 255))
        n = str(i + 1)
        d.text((cx - d.textlength(n, font=fn) / 2, cy - 33), n, font=fn, fill=(15, 18, 35) if new else WHITE)
        d.text((x0 + 140, y + 10), s, font=fs, fill=WHITE if new else DIM)
    return im


def main():
    ep, title, steps = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
    (ep / "build").mkdir(exist_ok=True)
    for k in range(1, len(steps) + 1):
        card(title, steps, k).save(ep / "build" / f"check_{k}.png")
    print("OK", len(steps), "cards")


if __name__ == "__main__":
    main()
