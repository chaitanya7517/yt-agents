"""Animated call-to-action overlays: channel logo + like / share / subscribe buttons with a cursor
that 'clicks' them, and a full end screen. Frames are drawn with Pillow (RGBA PNG sequence) and
laid over the finished video with ffmpeg, so they work for every channel (logo + name from profile)."""
from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .config import FONTS

FPS = 30
W, H = 1920, 1080
FA = None


def _fa():
    global FA
    if FA is None:
        import glob, os
        import fontawesomefree  # pip install fontawesomefree
        root = os.path.dirname(fontawesomefree.__file__)
        FA = sorted(glob.glob(root + "/**/webfonts/fa-solid-900.ttf", recursive=True))[0]
    return FA


ICON = {"like": "", "share": "", "bell": "", "cursor": "", "check": "", "play": ""}


_SPRITES = {}


def _sprite(text, size):
    """White Devanagari text as an alpha mask, drawn by libass (same shaping engine as the subtitles)."""
    key = (text, size)
    if key not in _SPRITES:
        import tempfile
        w, h = int(len(text) * size * 1.2) + 200, size * 4
        esc = lambda q: str(q).replace("\\", "/").replace(":", "\\:")
        with tempfile.TemporaryDirectory() as td:
            ap, pp = Path(td) / "t.ass", Path(td) / "t.png"
            ap.write_text(
                f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, Bold, Spacing, BorderStyle, Outline, Shadow, Alignment, Encoding\n"
                f"Style: T,Noto Sans Devanagari,{size * 1.36:.1f},&H00FFFFFF,1,0,1,0,0,5,1\n\n[Events]\n"
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                f"Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{text}\n", encoding="utf-8")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={w}x{h}", "-vf",
                            f"ass='{esc(ap)}':fontsdir='{esc(FONTS)}':shaping=complex", "-frames:v", "1", str(pp)], check=True)
            m = Image.open(pp).convert("L")
            _SPRITES[key] = m.crop(m.getbbox())
    return _SPRITES[key]


def _htext(img, xy, text, size, fill, anchor="la"):
    """Draw Hindi text on an RGBA image. anchor "la" = left/top, "mm" = centre."""
    m = _sprite(text, size)
    x, y = (xy[0] - m.width / 2, xy[1] - m.height / 2) if anchor == "mm" else xy
    lay = Image.new("RGBA", m.size, tuple(fill[:3]) + (0,))
    lay.putalpha(m.point(lambda v: v * fill[3] // 255))
    img.alpha_composite(lay, (max(0, int(x)), max(0, int(y))))


def _font(size):
    return ImageFont.truetype(str(FONTS / "NotoSansDevanagari-Bold.ttf"), size, layout_engine=ImageFont.Layout.RAQM)


def _latin(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", str(FONTS / "NotoSansDevanagari-Bold.ttf")]:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass


def _icon(size):
    return ImageFont.truetype(_fa(), size)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _circle_logo(path, d):
    im = Image.open(path).convert("RGB")
    s = min(im.size)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d, d))
    out.paste(im, (0, 0), m)
    ring = ImageDraw.Draw(out)
    ring.ellipse((1, 1, d - 2, d - 2), outline=(255, 255, 255, 255), width=max(3, d // 40))
    return out


def _pill(draw, box, fill, r=None):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=r or (y1 - y0) // 2, fill=fill)


class Card:
    """A lower-third bar: [logo] name/handle  [like] [share] [SUBSCRIBE]"""

    def __init__(self, logo, name, handle, scale=1.0):
        self.s = scale
        self.logo = _circle_logo(logo, int(130 * scale))
        self.name, self.handle = name, handle
        self.f_name, self.f_handle, self.f_btn = int(46 * scale), _latin(int(26 * scale)), int(38 * scale)
        self.f_icon = _icon(int(46 * scale))
        self.w, self.h = int(1180 * scale), int(180 * scale)
        # button geometry (relative to card)
        s = scale
        self.like = (int(560 * s), int(45 * s), int(660 * s), int(135 * s))
        self.share = (int(680 * s), int(45 * s), int(780 * s), int(135 * s))
        self.sub = (int(805 * s), int(42 * s), int(1150 * s), int(138 * s))

    def center(self, box):
        return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

    def draw(self, liked, subscribed, shared_pulse, bell_angle, press):
        s = self.s
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sh = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((6, 10, self.w - 6, self.h - 2), radius=int(40 * s), fill=(0, 0, 0, 120))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 12), radius=int(40 * s), fill=(28, 22, 18, 235), outline=(214, 170, 92, 255), width=3)
        img.alpha_composite(self.logo, (int(22 * s), int(14 * s)))
        _htext(img, (int(175 * s), int(26 * s)), self.name, self.f_name, (255, 236, 200, 255))
        d.text((int(178 * s), int(92 * s)), self.handle, font=self.f_handle, fill=(210, 200, 185, 255))

        def btn(box, icon, on, key):
            k = 0.9 if press == key else 1.0
            cx, cy = self.center(box)
            bw, bh = (box[2] - box[0]) * k, (box[3] - box[1]) * k
            b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
            _pill(d, b, (62, 120, 230, 255) if on else (70, 62, 55, 255))
            d.text((cx, cy), ICON[icon], font=self.f_icon, fill=(255, 255, 255, 255), anchor="mm")

        btn(self.like, "like", liked, "like")
        # share with pulse ring
        if shared_pulse > 0:
            cx, cy = self.center(self.share)
            r = 50 * s + 40 * s * shared_pulse
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, int(255 * (1 - shared_pulse))), width=4)
        btn(self.share, "share", shared_pulse > 0, "share")
        k = 0.92 if press == "sub" else 1.0
        cx, cy = self.center(self.sub)
        bw, bh = (self.sub[2] - self.sub[0]) * k, (self.sub[3] - self.sub[1]) * k
        b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
        if subscribed:
            _pill(d, b, (90, 84, 78, 255))
            _htext(img, (cx - 30 * s, cy), "सब्सक्राइब्ड", self.f_btn, (235, 235, 235, 255), "mm")
            bell = Image.new("RGBA", (int(70 * s), int(70 * s)))
            ImageDraw.Draw(bell).text((35 * s, 35 * s), ICON["bell"], font=_icon(int(38 * s)), fill=(255, 210, 90, 255), anchor="mm")
            bell = bell.rotate(bell_angle, resample=Image.BICUBIC)
            img.alpha_composite(bell, (int(b[2] - 82 * s), int(cy - 35 * s)))
        else:
            _pill(d, b, (204, 0, 0, 255))
            _htext(img, (cx, cy), "सब्सक्राइब", self.f_btn, (255, 255, 255, 255), "mm")
        return img


def _cursor(size=64):
    im = Image.new("RGBA", (size + 8, size + 8))
    d = ImageDraw.Draw(im)
    f = _icon(size)
    d.text((6, 6), ICON["cursor"], font=f, fill=(0, 0, 0, 160))
    d.text((2, 2), ICON["cursor"], font=f, fill=(255, 255, 255, 255))
    return im


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def subscribe_frames(out_dir: Path, logo, name, handle, dur=10.0, y=40):
    """Lower-third card that slides in; a cursor clicks like, subscribe (bell rings) and share."""
    out_dir = Path(out_dir)
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    card = Card(logo, name, handle)
    cur = _cursor()
    x0 = (W - card.w) // 2
    n = int(dur * FPS)
    L = lambda b: (x0 + card.center(b)[0], y + card.center(b)[1])
    path = [(0.9, (W * 0.75, -60)), (1.7, L(card.like)), (2.9, L(card.sub)), (4.8, L(card.share)), (6.5, (W * 0.85, -80))]
    for i in range(n):
        t = i / FPS
        slide = _ease(t / 0.5) if t < dur - 0.5 else _ease((dur - t) / 0.5)
        cy = y - (1 - slide) * 260
        liked = t >= 1.9
        subscribed = t >= 3.1
        press = "like" if 1.8 <= t < 1.95 else "sub" if 3.0 <= t < 3.15 else "share" if 4.9 <= t < 5.05 else None
        bell = 18 * math.sin((t - 3.3) * 22) * math.exp(-(t - 3.3) * 2.2) if t >= 3.3 else 0
        pulse = ((t - 4.95) / 0.8) if 4.95 <= t < 5.75 else 0
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        frame.alpha_composite(card.draw(liked, subscribed, pulse, bell, press), (x0, int(cy)))
        # cursor
        if 0.9 <= t <= 6.5:
            for (ta, pa), (tb, pb) in zip(path, path[1:]):
                if ta <= t <= tb:
                    k = _ease((t - ta) / max(0.6, (tb - ta) * 0.6))
                    p = _lerp(pa, pb, k)
                    break
            frame.alpha_composite(cur, (int(p[0] - 8), int(p[1] - 4 + (cy - y))))
        frame.save(out_dir / f"{i:04d}.png")
    return n


def end_frames(out_dir: Path, logo, name, handle, thumb, thumb_label, dur=9.0):
    """Full end screen: big logo + name + subscribe button (auto-click) and a 'watch next' thumbnail box."""
    out_dir = Path(out_dir)
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    big = _circle_logo(logo, 300)
    th = Image.open(thumb).convert("RGB").resize((720, 405), Image.LANCZOS)
    f_name, f_small, f_btn, f_lbl, f_handle = 70, 36, 46, 40, _latin(32)
    cur = _cursor(72)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        a = _ease(t / 0.7)
        frame = Image.new("RGBA", (W, H), (12, 9, 7, int(185 * a)))
        d = ImageDraw.Draw(frame)
        # left: channel
        lx = int(170 - (1 - a) * 200)
        frame.alpha_composite(big, (lx + 120, 190))
        _htext(frame, (lx + 270, 530), name, f_name, (255, 236, 200, int(255 * a)), "mm")
        d.text((lx + 270, 600), handle, font=f_handle, fill=(210, 200, 185, int(255 * a)), anchor="mm")
        subscribed = t >= 2.6
        k = 0.92 if 2.5 <= t < 2.65 else 1.0
        bx, by, bw, bh = lx + 270, 700, 380 * k, 100 * k
        box = (bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2)
        _pill(d, box, (90, 84, 78, int(255 * a)) if subscribed else (204, 0, 0, int(255 * a)))
        _htext(frame, (bx, by), "सब्सक्राइब्ड" if subscribed else "सब्सक्राइब", f_btn, (255, 255, 255, int(255 * a)), "mm")
        _htext(frame, (lx + 270, 800), "लाइक  ·  शेयर  ·  सब्सक्राइब", f_small, (255, 210, 90, int(255 * a)), "mm")
        # right: next/previous video box
        rx = int(1000 + (1 - a) * 200)
        d.rounded_rectangle((rx - 12, 228, rx + 732, 645), radius=18, fill=(214, 170, 92, int(255 * a)))
        if a > 0.05:
            tt = th.copy()
            tt.putalpha(int(255 * a))
            frame.alpha_composite(tt, (rx, 240))
            d2 = ImageDraw.Draw(frame)
            cx, cy = rx + 360, 442
            d2.ellipse((cx - 55, cy - 55, cx + 55, cy + 55), fill=(204, 0, 0, int(230 * a)))
            d2.text((cx + 6, cy), ICON["play"], font=_icon(50), fill=(255, 255, 255, int(255 * a)), anchor="mm")
        _htext(frame, (rx + 360, 700), thumb_label, f_lbl, (255, 236, 200, int(255 * a)), "mm")
        if 1.4 <= t <= 3.4:
            p = _lerp((W * 0.55, H * 0.95), (bx, by), _ease((t - 1.4) / 1.0))
            frame.alpha_composite(cur, (int(p[0] - 8), int(p[1] - 4)))
        frame.save(out_dir / f"{i:04d}.png")
    return n


def overlay(video, out, layers, crf=21):
    """layers: list of (frames_dir, start_seconds). Re-encodes video with all overlays."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video)]
    for d, t in layers:
        cmd += ["-framerate", str(FPS), "-itsoffset", str(t), "-i", str(Path(d) / "%04d.png")]
    fc, last = [], "0:v"
    for k, (d, t) in enumerate(layers, 1):
        fc.append(f"[{last}][{k}:v]overlay=0:0:eof_action=pass[v{k}]")
        last = f"v{k}"
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "0:a", "-c:a", "copy",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-maxrate", "6M", "-bufsize", "12M",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
