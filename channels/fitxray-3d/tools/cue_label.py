"""Compact top "cue pill" labels for form reels (RGBA 1080x1920 PNG), so the 3D body stays uncovered.

python channels/fitxray-3d/tools/cue_label.py <out.png> <badge> <kind> "MAIN TEXT" ["small second line"]
  badge: a number like 1..9, or x (wrong) / ok (right)
  kind:  red | green | gold | white   (badge colour)
Overlay with ffmpeg at 0,0 using enable=between(t,a,b).
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
COL = {"red": (255, 72, 72), "green": (60, 220, 130), "gold": (255, 206, 96), "white": (240, 244, 255)}


def font(size, bold=True):
    names = ("arialbd.ttf", "seguisb.ttf") if bold else ("segoeui.ttf", "arial.ttf")
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main(out, badge, kind, text, sub=None):
    c = COL.get(kind, COL["gold"])
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f1, f2 = font(54), font(34, bold=False)
    d0 = ImageDraw.Draw(im)
    tw = d0.textlength(text, font=f1)
    sw = d0.textlength(sub, font=f2) if sub else 0
    bh = 150 if sub else 112
    pw = int(max(tw, sw) + 112 + 70)
    x0 = (W - pw) // 2
    y0 = 100
    x1, y1 = x0 + pw, y0 + bh
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 8, x1, y1 + 8), 40, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(12, 18, 30, 215), outline=c + (255,), width=4)
    # badge
    r = 38
    cx, cy = x0 + 28 + r, y0 + bh // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (255,))
    ink = (12, 18, 30, 255)
    if badge == "x":
        k = 16
        d.line((cx - k, cy - k, cx + k, cy + k), fill=ink, width=9)
        d.line((cx - k, cy + k, cx + k, cy - k), fill=ink, width=9)
    elif badge == "ok":
        d.line((cx - 17, cy + 1, cx - 5, cy + 14, cx + 18, cy - 14), fill=ink, width=9, joint="curve")
    else:
        fb = font(48)
        bw = d.textlength(badge, font=fb)
        d.text((cx - bw / 2, cy - 30), badge, font=fb, fill=ink)
    tx = x0 + 28 + 2 * r + 30
    if sub:
        d.text((tx, y0 + 22), text, font=f1, fill=(255, 255, 255, 255))
        d.text((tx, y0 + 92), sub, font=f2, fill=(200, 210, 230, 255))
    else:
        d.text((tx, y0 + 26), text, font=f1, fill=(255, 255, 255, 255))
    im.save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else None)
