"""Top "step selector" HUD for form reels (RGBA 1080x1920): a glass panel with N thumbnail cards; the active card glows
in its colour, the others are dimmed grey (like a muscle/variation picker). Text line under the cards.
Made for the zoomed-out layout: the video sits lower, the HUD lives in the top ~270 px.

python channels/fitxray-3d/tools/hud_cards.py <out.png> <active> <state> "TEXT" "thumb1.png,thumb2.png,..."
  active: 1..N, 0 = none, all = every card lit
  state:  cyan | green | purple | orange | red   (colour of the active card and the text accent)
"""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
COL = {"cyan": (70, 215, 255), "green": (60, 230, 130), "purple": (175, 95, 255), "orange": (255, 150, 50),
       "red": (255, 70, 70), "gold": (255, 206, 96)}


def font(size):
    for n in ("arialbd.ttf", "seguisb.ttf"):
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    return out


def main(out, active, state, text, thumbs):
    thumbs = thumbs.split(",")
    n = len(thumbs)
    c = COL.get(state, COL["cyan"])
    S, G = 150, 22
    row_w = n * S + (n - 1) * G
    tw0 = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=font(44))
    pw = int(max(row_w + 52, tw0 + 80))
    px0, py0 = (W - pw) // 2, 28
    px1, py1 = px0 + pw, py0 + S + 100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((px0, py0 + 6, px1, py1 + 6), 34, fill=(0, 0, 0, 140))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((px0, py0, px1, py1), 34, fill=(20, 26, 38, 170), outline=(255, 255, 255, 40), width=2)
    y = py0 + 18
    for i, p in enumerate(thumbs, 1):
        x = (W - row_w) // 2 + (i - 1) * (S + G)
        t = ImageOps.fit(Image.open(p).convert("RGB"), (S, S), centering=(0.5, 0.45))
        lit = active == "all" or str(i) == active
        if not lit:
            t = ImageEnhance.Brightness(ImageOps.grayscale(t).convert("RGB")).enhance(0.55)
        card = rounded(t, 22)
        if lit:
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).rounded_rectangle((x - 6, y - 6, x + S + 6, y + S + 6), 28, outline=c + (255,), width=10)
            im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(9)))
        im.alpha_composite(card, (x, y))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((x, y, x + S, y + S), 22, outline=(c + (255,)) if lit else (255, 255, 255, 60), width=5 if lit else 2)
        # step number chip
        f = font(30)
        d.ellipse((x + 8, y + 8, x + 48, y + 48), fill=(c + (255,)) if lit else (60, 66, 80, 230))
        s = str(i)
        d.text((x + 28 - d.textlength(s, font=f) / 2, y + 11), s, font=f, fill=(12, 16, 26, 255) if lit else (200, 205, 215, 255))
    f = font(44)
    tw = d.textlength(text, font=f)
    ty = py0 + S + 40
    d.text(((W - tw) / 2 + 2, ty + 2), text, font=f, fill=(0, 0, 0, 160))
    d.text(((W - tw) / 2, ty), text, font=f, fill=c + (255,))
    im.save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(*a[:5])
