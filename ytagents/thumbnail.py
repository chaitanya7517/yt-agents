"""Thumbnail agent tool: 1280x720 JPG from a scene image + big Hindi text.

Text is drawn with libass (same engine as subtitles) so Devanagari letters join correctly
on every computer. Layout: image fills the frame, a dark gradient on the text side,
2 short lines of text (line 2 in the accent colour), optional small badge.
"""
import subprocess
import tempfile
from pathlib import Path

from .config import FONTS


def _esc(p):
    return str(p).replace("\\", "/").replace(":", "\\:")


def make(image, lines, out_path, side="left", accent="&H0000D7FF", badge=None, zoom=1.0, focus=(0.5, 0.5)):
    """lines: 1-3 short lines (2-4 words each). accent: ASS colour &H00BBGGRR (default gold-yellow)."""
    w, h = 1280, 720
    align = 7 if side == "left" else 9
    x = 60 if side == "left" else w - 60
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: T,Noto Sans Devanagari,118,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,8,4,7,0,0,0,1",
           "Style: B,Noto Sans Devanagari,50,&H00FFFFFF,&H000000FF,&H002020D0,&H002020D0,1,0,0,0,100,100,0,0,3,12,0,7,0,0,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    y = 70 if badge else 60
    if badge:
        ass.append(rf"Dialogue: 1,0:00:00.00,0:00:05.00,B,,0,0,0,,{{\an{align}\pos({x},{y - 25})}}{badge}")
        y += 70
    sizes = [150, 165, 125]
    for i, line in enumerate(lines[:3]):
        col = accent if i == 1 else "&H00FFFFFF"
        fs = sizes[i] if len(line) <= 10 else max(90, int(sizes[i] * 10 / len(line) * 1.2))
        ass.append(rf"Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{{\an{align}\pos({x},{y})\fs{fs}\c{col}}}{line}")
        y += int(fs * 1.22)
    with tempfile.TemporaryDirectory() as td:
        ap = Path(td) / "t.ass"
        ap.write_text("\n".join(ass) + "\n", encoding="utf-8")
        fx, fy = focus
        # darken the text side so white text always reads
        grad = ("geq=lum='lum(X,Y)*(0.35+0.65*min(1,max(0,(X/W-0.05)/0.55)))':cb='cb(X,Y)':cr='cr(X,Y)'"
                if side == "left" else
                "geq=lum='lum(X,Y)*(0.35+0.65*min(1,max(0,((1-X/W)-0.05)/0.55)))':cb='cb(X,Y)':cr='cr(X,Y)'")
        vf = ("crop=iw*0.88:ih*0.88:iw*0.02:ih*0.02,"  # drop the corner watermark area of generated images
              f"scale={int(w*zoom)}:{int(h*zoom)}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h}:(iw-{w})*{fx}:(ih-{h})*{fy},eq=saturation=1.25:contrast=1.08,format=yuv444p,{grad},"
              f"ass='{_esc(ap)}':fontsdir='{_esc(FONTS)}':shaping=complex")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(image), "-vf", vf, "-frames:v", "1",
                        "-q:v", "2", str(out_path)], check=True)
    size = Path(out_path).stat().st_size
    if size > 2_000_000:  # YouTube limit is 2 MB
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_path), "-q:v", "5", str(out_path)], check=True)
    return out_path


def reel_cover(image, pre, word, post, out_path, tag="गरुड़ पुराण • Untold Narak", name=None, focus_y=0.5):
    """Narak reel cover (owner format 24 Dec 2026), 1080x1920, same layout every reel so the grid reads as one series:
    picture fills the frame, dark top gradient, the question (max 5 words) in 2 lines at ~22-40% height
    (inside the Instagram grid crop 1080x1440 and the profile-grid centre), ONE highlighted word/number in a gold box,
    small source tag above it and the channel name at the bottom of the crop.
    pre / word / post: e.g. "", "24 घंटे", "बाद आत्मा\\Nघर क्यों?" -> line 1 = pre + [word], line 2+ = post."""
    w, h = 1080, 1920
    st = ("Style: Q,Noto Sans Devanagari,{fs},&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,9,5,8,40,40,0,1")
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           st.format(fs=168),
           "Style: H,Noto Sans Devanagari,170,&H00101010,&H000000FF,&H0000C8FF,&H0000C8FF,1,0,0,0,100,100,0,0,3,18,0,8,40,40,0,1",
           "Style: S,Noto Sans Devanagari,64,&H00B8E6FF,&H000000FF,&H8C000000,&H8C000000,1,0,0,0,100,100,0,0,3,12,0,8,40,40,0,1",
           "Style: N,Noto Sans Devanagari,50,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,2,40,40,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    t = "0:00:00.00,0:00:05.00"
    ass.append(rf"Dialogue: 2,{t},S,,0,0,0,,{{\an8\pos(540,300)}}{tag}")
    y = 430
    if pre:
        ass.append(rf"Dialogue: 1,{t},Q,,0,0,0,,{{\an8\pos(540,{y})}}{pre}")
        y += 190
    ass.append(rf"Dialogue: 1,{t},H,,0,0,0,,{{\an8\pos(540,{y})}}{word}")
    y += 240
    ass.append(rf"Dialogue: 1,{t},Q,,0,0,0,,{{\an8\pos(540,{y})}}{post}")
    if name:
        ass.append(rf"Dialogue: 1,{t},N,,0,0,0,,{{\an2\pos(540,1640)}}{name}")
    with tempfile.TemporaryDirectory() as td:
        ap = Path(td) / "c.ass"
        ap.write_text("\n".join(ass) + "\n", encoding="utf-8")
        grad = "geq=lum='lum(X,Y)*(0.30+0.70*min(1,max(0,(Y/H-0.30)/0.30)))':cb='cb(X,Y)':cr='cr(X,Y)'"
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*{focus_y},"
              f"eq=saturation=1.2:contrast=1.08,format=yuv444p,{grad},"
              f"ass='{_esc(ap)}':fontsdir='{_esc(FONTS)}':shaping=complex")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(image), "-vf", vf, "-frames:v", "1", "-q:v", "2",
                        str(out_path)], check=True)
    return out_path
