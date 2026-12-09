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


def make(image, lines, out_path, side="left", accent="&H0000D7FF", badge=None, zoom=1.0, focus=(0.5, 0.5),
         banner=None, arrow=None, sizes=None):
    """lines: 1-3 short lines (2-4 words each). accent: ASS colour &H00BBGGRR (default gold-yellow).
    banner: index of the line drawn as white text on a red strip. arrow: [x1, y1, x2, y2] red arrow (tip at x2,y2).
    sizes: own font size per line (else automatic)."""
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
    own, sizes = sizes, [150, 165, 125]
    for i, line in enumerate(lines[:3]):
        col = accent if i == (0 if banner is not None else 1) else "&H00FFFFFF"
        fs = sizes[i] if len(line) <= 10 else max(90, int(sizes[i] * 10 / len(line) * 1.2))
        if own:
            fs = own[i]
        if banner is not None and i == banner:  # white words on a solid red strip ("रज़ाई नहीं थी" style)
            fs = fs if own else min(fs, 92)
            ass.append(rf"Dialogue: 1,0:00:00.00,0:00:05.00,B,,0,0,0,,{{\an{align}\pos({x},{y + 10})\fs{fs}\bord14}}{line}")
            y += int(fs * 1.5)
            continue
        ass.append(rf"Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{{\an{align}\pos({x},{y})\fs{fs}\c{col}\bord10}}{line}")
        y += int(fs * 1.22)
    if arrow:  # thick red arrow with a white rim, from (x1,y1) to the tip (x2,y2), in 1280x720 pixels
        import math
        x1, y1, x2, y2 = arrow
        L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L; nx, ny = -uy, ux
        sw, hw, hl = 13, 40, 62  # shaft half-width, head half-width, head length
        bx, by = x2 - ux * hl, y2 - uy * hl
        pts = [(x1 + nx * sw, y1 + ny * sw), (bx + nx * sw, by + ny * sw), (bx + nx * hw, by + ny * hw), (x2, y2),
               (bx - nx * hw, by - ny * hw), (bx - nx * sw, by - ny * sw), (x1 - nx * sw, y1 - ny * sw)]
        draw = "m " + " l ".join(f"{int(a)} {int(b)}" for a, b in pts)
        ass.append(r"Dialogue: 2,0:00:00.00,0:00:05.00,T,,0,0,0,,"
                   rf"{{\an7\pos(0,0)\p1\bord5\shad3\c&H001818E0&\3c&H00FFFFFF&}}{draw}{{\p0}}")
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
