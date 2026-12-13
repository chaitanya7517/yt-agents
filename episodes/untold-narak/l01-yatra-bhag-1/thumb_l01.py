"""Bold click-style thumbnail: picture + dark side gradient + 2 huge text lines (white / gold) + red badge.

python -X utf8 thumb_l01.py <image.png> <out.jpg> <side left|right> "<line1>" "<line2>" ["<badge>"] [focus_x]
Text is drawn with ASS (ffmpeg, shaping=complex) so Devanagari conjuncts stay correct.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FONTS = (ROOT / "assets" / "fonts").as_posix().replace(":", "\\:")


def make(img, out, side, l1, l2, badge="गरुड़ पुराण | भाग 1", fx=0.5):
    W, H = 1280, 720
    left = side == "left"
    x = 50 if left else W - 50
    al = 7 if left else 9
    st = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
          "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
          "MarginL, MarginR, MarginV, Encoding")
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
{st}
Style: A,Noto Sans Devanagari,112,&H00FFFFFF,&H000000FF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,1,9,6,{al},0,0,0,1
Style: G,Noto Sans Devanagari,138,&H0000D7FF,&H000000FF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,1,11,7,{al},0,0,0,1
Style: B,Noto Sans Devanagari,40,&H00FFFFFF,&H000000FF,&H001C1CC8,&H001C1CC8,1,0,0,0,100,100,0,0,3,12,0,{al},0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,B,,0,0,0,,{{\\pos({x},{44})}}{badge}
Dialogue: 0,0:00:00.00,0:00:01.00,A,,0,0,0,,{{\\pos({x},{H-330})}}{l1}
Dialogue: 0,0:00:00.00,0:00:01.00,G,,0,0,0,,{{\\pos({x},{H-215})}}{l2}
"""
    with tempfile.TemporaryDirectory() as td:
        a = Path(td) / "t.ass"
        a.write_text(ass, encoding="utf-8")
        ap = a.as_posix().replace(":", "\\:")
        # crop to 16:9 around focus, then darken the text side with a gradient
        grad = (f"geq=lum='lum(X,Y)*(1-0.62*max(0,{'1-X/(W*0.62)' if left else '(X-W*0.38)/(W*0.62)'}))'"
                f":cb='cb(X,Y)':cr='cr(X,Y)'")
        vf = (f"crop=iw*0.93:ih*0.93:0:0,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})/2,"
              f"eq=contrast=1.12:saturation=1.25,format=yuv444p,{grad},"
              f"ass='{ap}':fontsdir='{FONTS}':shaping=complex")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(img), "-vf", vf, "-frames:v", "1", "-q:v", "2",
                        str(out)], check=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], a[4], a[5] if len(a) > 5 and a[5] else "गरुड़ पुराण | भाग 1",
         float(a[6]) if len(a) > 6 else 0.5)
