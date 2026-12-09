"""Living paintings: turn a still storybook picture into a gently moving shot, 100% code (numpy + OpenCV).

What moves:
- camera: slow push/drift WITH depth parallax (near things slide more than far things)
- water: shimmering ripples in the reflections
- fireflies: glowing dots that drift and twinkle
- stars: twinkle
- grass/reeds near the camera: sway in the breeze
- lamps / warm lights: soft flicker

Depth: a depth map PNG (16-bit, near = bright) if given (from Depth-Anything on Colab), else a
simple painted-landscape guess (bottom = near, sky = far).
"""
from __future__ import annotations

import math
import subprocess

import cv2
import numpy as np

W0, H0, FPS = 1920, 1080, 24
W, H = W0, H0


def trim_paper(img: np.ndarray) -> np.ndarray:
    """Cut off the white watercolour-paper border Gemini paints around many pictures."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    paper = ((hsv[..., 1] < 40) & (hsv[..., 2] > 185)).astype(np.float32)
    h, w = paper.shape
    rows, cols = paper.mean(1), paper.mean(0)
    def edge(v, n):
        a = 0
        while a < n // 3 and v[a] > 0.6:
            a += 1
        b = n
        while b > n - n // 3 and v[b - 1] > 0.6:
            b -= 1
        return a, b
    y0, y1 = edge(rows, h); x0, x1 = edge(cols, w)
    if (y1 - y0) < h * 0.5 or (x1 - x0) < w * 0.5:
        return img
    py, px = int((y1 - y0) * 0.035), int((x1 - x0) * 0.035)   # a little extra: the edge is ragged
    return img[y0 + py:y1 - py, x0 + px:x1 - px]


def _guess_depth(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    d = np.clip((y - 0.35) / 0.65, 0, 1) ** 1.3 * np.ones((1, w), np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    green = ((hsv[..., 0] > 25) & (hsv[..., 0] < 90) & (hsv[..., 1] > 60)).astype(np.float32)
    edge = np.maximum(1 - np.linspace(0, 1, w, dtype=np.float32)[None, :] / 0.25, 0) + \
        np.maximum((np.linspace(0, 1, w, dtype=np.float32)[None, :] - 0.75) / 0.25, 0)
    d = np.clip(d + 0.5 * green * edge * (y > 0.15), 0, 1)
    return cv2.GaussianBlur(d, (0, 0), 25)


def load_depth(path: str | None, img: np.ndarray) -> np.ndarray:
    if path:
        d = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if d is not None:
            d = d.astype(np.float32)
            if d.ndim == 3:
                d = d[..., 0]
            d = cv2.resize(d, (img.shape[1], img.shape[0]))
            d = (d - d.min()) / (d.max() - d.min() + 1e-6)
            return cv2.GaussianBlur(d, (0, 0), 6)
    return _guess_depth(img)


def _masks(img: np.ndarray, depth: np.ndarray):
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    water = ((hue > 90) & (hue < 130) & (yy > 0.45) & (depth < 0.85)).astype(np.float32)
    water = cv2.morphologyEx(water, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    water = cv2.GaussianBlur(water, (0, 0), 6)
    green = ((hue > 25) & (hue < 95) & (sat > 50)).astype(np.float32)
    sway = cv2.GaussianBlur(green * np.clip((depth - 0.45) / 0.4, 0, 1), (0, 0), 4)
    warm = ((hue < 30) & (sat > 90) & (val > 200)).astype(np.float32)
    warm = cv2.GaussianBlur(cv2.dilate(warm, np.ones((25, 25), np.uint8)), (0, 0), 30)
    # stars: small bright points in the upper part
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    top = (yy < 0.42).astype(np.float32)
    peaks = (gray > 200) & (gray >= cv2.dilate(gray, np.ones((7, 7), np.uint8))) & (top > 0)
    big = cv2.GaussianBlur((gray > 230).astype(np.float32), (0, 0), 12) > 0.3   # exclude the moon
    ys, xs = np.nonzero(peaks & ~big)
    stars = list(zip(xs.tolist(), ys.tolist()))[:160]
    return water, sway, warm, stars


def _sprite(r: int) -> np.ndarray:
    k = 4 * r + 1
    ax = np.arange(k, dtype=np.float32) - 2 * r
    g = np.exp(-(ax[:, None] ** 2 + ax[None, :] ** 2) / (2 * (r * 0.9) ** 2))
    core = np.exp(-(ax[:, None] ** 2 + ax[None, :] ** 2) / (2 * (r * 0.25) ** 2))
    return np.clip(0.55 * g + core, 0, 1)


def render(image: str, out: str, seconds: float, depth: str | None = None, seed: int = 1,
           push: float = 0.07, drift: tuple[float, float] = (-0.02, -0.01), parallax: float = 0.018,
           fireflies: int = 26, water_amp: float = 2.2, sway_amp: float = 3.0, crf: int = 18,
           preset: str = "medium", fade: float = 0.0, fps: int = FPS, frames: int | None = None,
           vignette: bool = False, energy: float = 0.0, embers: int = 0, size: tuple[int, int] | None = None,
           detail_zoom: float = 1.35, detail_span: float = 0.18, headroom: float = 1.14,
           focus: list | None = None, keep: float = 1.0) -> None:
    """energy > 0 = fast documentary mode: the shot is cut into ~4 s segments (wide -> details), each with a quicker
    push/pan and a small punch-in "kick" at the cut. embers = sparks rising from fires/lamps."""
    W, H = size or (W0, H0)   # size=(1080, 1920) for vertical Shorts/Reels
    rng = np.random.default_rng(seed)
    # focus = [[x, y], ...] (0-1): points for the close-up cuts, instead of guessing.
    # keep = part of the picture kept from the top-left (0.9 leaves out the mark in the bottom-right corner).
    src = cv2.imread(image)
    src = src[:round(src.shape[0] * keep), :round(src.shape[1] * keep)] if keep < 1 else trim_paper(src)
    # fit the picture to 16:9 with ~12% headroom for the camera move
    sh, sw = src.shape[:2]
    scale = max(W * headroom / sw, H * headroom / sh)
    src = cv2.resize(src, (round(sw * scale), round(sh * scale)), interpolation=cv2.INTER_AREA)
    h, w = src.shape[:2]
    dep = load_depth(depth, src)
    water, sway, warm, stars = _masks(src, dep)
    srcf = src.astype(np.float32)

    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    n = frames if frames else int(round(seconds * fps))
    FPS_ = fps

    # fireflies over the darker / lower middle of the picture
    flies = []
    for _ in range(fireflies):
        flies.append(dict(x=rng.uniform(0.1, 0.9) * W, y=rng.uniform(0.35, 0.9) * H, ph=rng.uniform(0, 100),
                          sp=rng.uniform(0.5, 1.3), r=int(rng.integers(3, 6)), ax=rng.uniform(25, 70),
                          ay=rng.uniform(12, 35)))
    sprites = {r: _sprite(r) for r in range(3, 6)}
    star_ph = rng.uniform(0, 6.28, len(stars))
    star_sp = rng.uniform(1.0, 2.6, len(stars))

    # ---- fast mode: plan segments over interesting regions (detail + warm light)
    segs = None
    if energy > 0:
        gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
        det = cv2.GaussianBlur(cv2.Canny(gray, 60, 160).astype(np.float32), (0, 0), w * 0.04)
        det = det / (det.max() + 1e-6) + 0.8 * warm / (warm.max() + 1e-6)
        det[: int(h * 0.12)] *= 0.3; det[int(h * 0.9):] *= 0.5
        # people matter most: skin-tone areas (faces, hands) + prefer the upper part of the frame (heads)
        hsv_ = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
        skin = cv2.inRange(hsv_, (4, 45, 90), (22, 175, 255)).astype(np.float32) / 255
        skin = cv2.GaussianBlur(skin, (0, 0), w * 0.02)
        det = det + 1.6 * skin / (skin.max() + 1e-6)
        det *= (1.25 - np.linspace(0, 1, h, dtype=np.float32)[:, None] * 0.6)
        pts = []
        d2 = det.copy()
        for _ in range(4):
            y, x = np.unravel_index(np.argmax(d2), d2.shape)
            pts.append((x / w, max(0.2, y / h - 0.06)))   # a little above the detail: heads, not knees
            cv2.circle(d2, (int(x), int(y)), int(w * 0.22), 0, -1)
        seg_len = max(3.0, 4.6 - 1.2 * energy)
        if focus:
            pts = [(x / keep, y / keep) for x, y in focus]
        nseg = max(1, int(round(n / (seg_len * fps))))
        segs = []
        for j in range(nseg):
            a = round(j * n / nseg); b = round((j + 1) * n / nseg)
            if j == 0:
                segs.append(dict(a=a, b=b, z0=1.0, z1=1.0 + push * 2.2, u0=0.5, v0=0.5, u1=0.5 + rng.uniform(-.04, .04), v1=0.48))
            else:
                u, v = pts[(j - 1) % len(pts)]
                z = detail_zoom + (detail_zoom - 1.0) * 0.7 * rng.random()
                du, dv = rng.uniform(-0.06, 0.06), rng.uniform(-0.03, 0.03)
                inn = rng.random() < 0.5
                segs.append(dict(a=a, b=b, z0=z if inn else z + detail_span, z1=z + detail_span if inn else z,
                                 u0=u - du, v0=v - dv, u1=u + du, v1=v + dv))
    # embers rising from warm light
    emb = []
    if embers:
        ys, xs = np.nonzero(warm > 0.35 * (warm.max() + 1e-6))
        if len(xs):
            for _ in range(embers):
                k_ = int(rng.integers(0, len(xs)))
                emb.append(dict(x=xs[k_], y=ys[k_], ph=rng.uniform(0, 1), sp=rng.uniform(0.15, 0.35),
                                sw=rng.uniform(8, 25), r=int(rng.integers(3, 5))))

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
           "-i", "-", *(["-vf", "vignette=PI/5"] if vignette else []), "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS_
        k = 0.5 - 0.5 * math.cos(math.pi * i / max(1, n - 1))           # eased 0..1
        if segs:
            sg = next(x for x in segs if x["a"] <= i < x["b"]) if i < segs[-1]["b"] else segs[-1]
            q = (i - sg["a"]) / max(1, sg["b"] - sg["a"] - 1)
            q = q * q * (3 - 2 * q)
            kick = 0.07 * energy * math.exp(-(i - sg["a"]) / (0.18 * fps))        # punch-in at every cut
            zoom = sg["z0"] + (sg["z1"] - sg["z0"]) * q + kick
            vw, vh = W * (w / (W * headroom)) / zoom, H * (h / (H * headroom)) / zoom
            cx = (sg["u0"] + (sg["u1"] - sg["u0"]) * q) * w
            cy = (sg["v0"] + (sg["v1"] - sg["v0"]) * q) * h
            cx = min(max(cx, vw / 2 + 2), w - vw / 2 - 2); cy = min(max(cy, vh / 2 + 2), h - vh / 2 - 2)
            k = q
        else:
            zoom = 1.0 + push * k
            cx = w / 2 + drift[0] * w * (k - 0.5)
            cy = h / 2 + drift[1] * h * (k - 0.5)
            vw, vh = W * (w / (W * headroom)) / zoom * 1.0, H * (h / (H * headroom)) / zoom
        # map output pixel -> source pixel (camera)
        sx = cx + (gx - W / 2) * (vw / W)
        sy = cy + (gy - H / 2) * (vh / H)
        sx = sx.astype(np.float32); sy = sy.astype(np.float32)
        cx, cy, vw, vh = float(cx), float(cy), float(vw), float(vh)
        # depth parallax: near pixels move with the camera drift more than far ones
        dd = cv2.remap(dep, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        par = (k - 0.5) * parallax
        sx = sx + (dd - 0.5) * par * w
        sy = sy + (dd - 0.5) * par * h * 0.35
        # water ripples + grass sway
        wm = cv2.remap(water, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sm = cv2.remap(sway, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sx = sx + wm * water_amp * np.sin(gy * 0.21 + t * 2.4) + sm * sway_amp * np.sin(t * 1.3 + gy * 0.004 + gx * 0.002) * (1 - gy / H * 0.3)
        sy = sy + wm * water_amp * 0.35 * np.sin(gx * 0.05 + t * 1.7)
        frame = cv2.remap(srcf, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # warm light flicker
        fl = 1.0 + 0.06 * math.sin(t * 7.3) + 0.04 * math.sin(t * 13.1 + 1.3)
        wmask = cv2.remap(warm, sx, sy, cv2.INTER_LINEAR)
        frame *= (1 + (fl - 1) * wmask)[..., None]
        # water shimmer sparkle: brighten ripple crests a little
        frame += (wm * np.clip(np.sin(gy * 0.21 + t * 2.4) * np.sin(gx * 0.031 - t * 1.1), 0, 1) ** 8 * 40)[..., None]
        # stars twinkle
        for (x, y), ph, sp in zip(stars, star_ph, star_sp):
            ox = (x - cx) / (vw / W) + W / 2
            oy = (y - cy) / (vh / H) + H / 2
            if 2 <= ox < W - 3 and 2 <= oy < H - 3:
                a = 70 * max(0.0, math.sin(t * sp + ph)) ** 4
                frame[int(oy) - 1:int(oy) + 2, int(ox) - 1:int(ox) + 2] += a
        # fireflies
        for f in flies:
            x = f["x"] + f["ax"] * math.sin(t * 0.35 * f["sp"] + f["ph"]) + 18 * math.sin(t * 1.1 + f["ph"] * 2)
            y = f["y"] + f["ay"] * math.sin(t * 0.27 * f["sp"] + f["ph"] * 1.7)
            b = 0.25 + 0.75 * max(0.0, math.sin(t * f["sp"] + f["ph"])) ** 2
            spr = sprites[f["r"]]
            r2 = spr.shape[0] // 2
            x0, y0 = int(x) - r2, int(y) - r2
            if 0 <= x0 and 0 <= y0 and x0 + spr.shape[1] < W and y0 + spr.shape[0] < H:
                frame[y0:y0 + spr.shape[0], x0:x0 + spr.shape[1]] += (spr * b)[..., None] * np.array([60, 210, 255], np.float32)
        # embers / sparks rising from fires and lamps
        for e in emb:
            life = (t * e["sp"] + e["ph"]) % 1.0
            x = e["x"] + e["sw"] * math.sin(t * 2.1 + e["ph"] * 9) * life
            y = e["y"] - life * h * 0.18
            ox = (x - cx) / (vw / W) + W / 2; oy = (y - cy) / (vh / H) + H / 2
            spr = sprites[e["r"]]; r2 = spr.shape[0] // 2
            x0, y0 = int(ox) - r2, int(oy) - r2
            if 0 <= x0 and 0 <= y0 and x0 + spr.shape[1] < W and y0 + spr.shape[0] < H:
                b = (1 - life) ** 1.5
                frame[y0:y0 + spr.shape[0], x0:x0 + spr.shape[1]] += (spr * b)[..., None] * np.array([40, 140, 255], np.float32)
        if fade:
            a = min(1.0, t / fade, (seconds - t) / fade)
            frame *= max(0.0, a)
        ff.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("out"); ap.add_argument("--seconds", type=float, default=10)
    ap.add_argument("--depth"); ap.add_argument("--fireflies", type=int, default=26); ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    render(a.image, a.out, a.seconds, a.depth, a.seed, fireflies=a.fireflies)
