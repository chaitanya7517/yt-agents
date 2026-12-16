"""Puts the real Hindi names into the two pictures where the story says something is written (Gemini cannot write Hindi)."""
import subprocess, cv2, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; E = Path(__file__).resolve().parent; I, B = E / "images", E / "build"
rel = lambda p: Path(p).relative_to(ROOT).as_posix()


def text(lines, w, h, size, y0, dy):
    """white Hindi text on black, 0..1"""
    ev = "".join(f"Dialogue: 0,0:00:00.00,0:00:10.00,T,{{\\an5\\pos({w // 2},{y0 + dy * i})\\fs{size}}}{t}\n" for i, t in enumerate(lines))
    (B / "w.ass").write_text(f"[Script Info]\nPlayResX: {w}\nPlayResY: {h}\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, Bold, Outline, Shadow, Alignment, Spacing\n"
                             "Style: T,Noto Sans Devanagari,100,&H00FFFFFF,-1,0,0,5,0\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n" + ev, encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={w}x{h}:d=1", "-vf",
                    f"ass={rel(B / 'w.ass')}:fontsdir=assets/fonts:shaping=complex", "-frames:v", "1", rel(B / "w.png")], check=True, cwd=ROOT)
    return cv2.imread(str(B / "w.png"), 0).astype(np.float32) / 255


def keep(name):
    o = B / f"{name}_orig.png"
    if not o.exists():
        o.write_bytes((I / f"{name}.png").read_bytes())
    return cv2.imread(str(o)).astype(np.float32)


# 1. brass pot: the name is engraved, the father's name after it is scratched away
im = keep("pots"); h, w = im.shape[:2]; m = text(["रुद्रप्रताप"], w, h, 380, int(h * .30), 0)
y, x = np.mgrid[0:h, 0:w].astype(np.float32); cx = w * .42
X = x + w * .5 - cx; Y = y + ((x - w * .60) / w) ** 2 * 420 - 25                    # shifted left and bent around the belly of the pot
m = cv2.remap(m, X, Y, cv2.INTER_LINEAR)
lo = cv2.warpAffine(m, np.float32([[1, 0, 4], [0, 1, 5]]), (w, h)); cut = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]; edge = np.clip(cv2.GaussianBlur(lo, (0, 0), 1.6)[..., None] - cut, 0, 1)
out = im * (1 - .6 * cut) + edge * np.array([60, 120, 165], np.float32) * .8
cv2.imwrite(str(I / "pots.png"), np.clip(out, 0, 255).astype(np.uint8))

# 2. close-up of the paper under the photo
im = cv2.imread(str(I / "photo_full.png")); h, w = im.shape[:2]; a, b, s = int(w * .3125), int(h * .36), .375
c = cv2.resize(im[b:b + int(h * s), a:a + int(w * s)], (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
cw, ch = 1180, 640; x0, y0 = (w - cw) // 2 - 10, int(h * .50)
rng = np.random.default_rng(3); n = cv2.GaussianBlur(rng.standard_normal((ch, cw)).astype(np.float32), (0, 0), 30); n /= abs(n).max()
t = text(["बंसीलाल", "पिता  रामआसरे", "गाँव  महुआपुर", "स्वर्गवास  १३ नवंबर"], cw, ch, 200, 100, 147)[..., None]
gy = np.linspace(1.0, .80, ch)[:, None, None]; card = np.array([150, 196, 214], np.float32) * gy * (1 + .07 * n[..., None]) * (1 - t * .86)
sh = np.zeros((h, w), np.float32); sh[y0 + 18:y0 + ch + 26, x0 + 14:x0 + cw + 24] = 1; c *= 1 - .55 * cv2.GaussianBlur(sh, (0, 0), 16)[..., None]
c[y0:y0 + ch, x0:x0 + cw] = card; cv2.rectangle(c, (x0, y0), (x0 + cw, y0 + ch), (24, 30, 38), 6, cv2.LINE_AA)
cv2.imwrite(str(I / "photo_name.png"), np.clip(c, 0, 255).astype(np.uint8))
