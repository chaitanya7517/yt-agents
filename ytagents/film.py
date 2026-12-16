"""Animated film renderer: still drawings -> talking, blinking, breathing 2D animation with its own sound. 100% local code.

    python -m ytagents.film <channel> <episode> [--only 3,4] [--stills]

Reads episodes/<ch>/<ep>/film.json:
  faces: {bansi: {mouth: [cx,cy,rx,ry], eyes: [cx,cy,rx,ry], fig: [cx,cy,rx,ry]}}   (fractions of the picture)
  lines: [{who, file, cut: [start,end], gap, text}]            gap = silence after the line
  shots: [{at: [line, offset_s], pic, face?, view: [x,y,w, x,y,w], fx: {...}}]      line is 1-based, a shot lasts until the next one
Pictures of a talking face come in four drawings of the SAME frame: <pic>_closed, _half, _open, _blink (images/*.png).
The mouth follows the loudness of that character's own line; only mouth and eyes are swapped, so the drawing never jumps.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scipy.fft import irfft, next_fast_len, rfft, rfftfreq

from .audio import _pluck
from .config import ROOT

W, H, FPS, SR = 1920, 1080, 25, 48000


# ---------- sound ----------
def read_wav(p):
    with wave.open(str(p)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            a = a.reshape(-1, w.getnchannels()).mean(1)
        sr = w.getframerate()
    n = int(len(a) * SR / sr)
    return np.interp(np.arange(n) * sr / SR, np.arange(len(a)), a).astype(np.float32)


_wav = {}


def timeline(d, ep):
    """Start/end of every line and the voice of every line."""
    t, out = d.get("lead", 0.8), []
    for ln in d["lines"]:
        a = _wav.setdefault(str(ep / "audio" / ln["file"]), None)
        if a is None:
            a = _wav[str(ep / "audio" / ln["file"])] = read_wav(ep / "audio" / ln["file"])
        s, e = (int(x * SR) for x in ln["cut"])
        seg = a[max(0, s):e].copy()
        loud = np.where(np.abs(seg) > 0.012)[0]
        seg = seg[max(0, loud[0] - 1200): loud[-1] + 4800]
        if ln.get("tempo"):                            # say a slow line a little faster, same pitch
            raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={ln['tempo']}",
                                  "-f", "f32le", "-"], input=seg.tobytes(), capture_output=True, check=True).stdout
            seg = np.frombuffer(raw, np.float32).copy()
        f = min(400, len(seg) // 4)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        seg *= 0.11 / (np.sqrt(np.mean(seg[np.abs(seg) > 0.02] ** 2)) + 1e-6) * ln.get("vol", 1.0)
        out.append({**ln, "start": t, "end": t + len(seg) / SR, "wav": seg})
        t = out[-1]["end"] + ln.get("gap", 0.4)
    return out, t + d.get("tail", 4.0)


def _lp(x, hz):
    m = next_fast_len(len(x), real=True)
    X = rfft(np.asarray(x, np.float32), m); f = rfftfreq(m, 1 / SR).astype(np.float32)
    X /= 1 + (f / hz) ** 4
    return irfft(X, m)[: len(x)].astype(np.float32)


def _band(x, lo, hi):
    return _lp(x, hi) - _lp(x, lo)


def sound(d, lines, total, shots, out):
    n = int(total * SR); rng = np.random.default_rng(14); t = np.arange(n) / SR
    voice = np.zeros(n, np.float32)
    for ln in lines:
        i = int(ln["start"] * SR); s = ln["wav"][: n - i]; voice[i:i + len(s)] += s
    # a small stone-courtyard echo on the characters, almost none on the narrator
    wet = np.zeros(n, np.float32)
    for ln in lines:
        i = int(ln["start"] * SR); k = 0.05 if ln["who"] == "narrator" else 0.17
        for dl, g in ((0.061, 1), (0.097, .7), (0.149, .5), (0.211, .3)):
            j = i + int(dl * SR); s = ln["wav"][: max(0, n - j)]; wet[j:j + len(s)] += s * g * k
    voice += _lp(wet, 2600)

    bed = np.zeros(n, np.float32); hit = np.zeros(n, np.float32)
    m60 = 61 * SR; loop = rng.standard_normal(m60).astype(np.float32); loop = _band(loop, 160, 650)
    x1 = np.linspace(0, 1, SR, dtype=np.float32); loop[:SR] = loop[:SR] * np.sqrt(x1) + loop[-SR:] * np.sqrt(1 - x1); loop = loop[:-SR]
    noise = np.resize(loop, n)
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * t / 11 + 1) * np.sin(2 * np.pi * t / 4.7)
    bed += (noise * gust * 0.035).astype(np.float32)
    drone = sum(np.sin(2 * np.pi * f * t + p) * a for f, p, a in ((55, 0, .5), (55.4, 1, .5), (82.6, 2, .25), (110.9, 0, .12)))
    rise = np.interp(t, *zip(*d.get("tension", [[0, .4], [total, 1]])))
    bed += (drone * 0.028 * rise).astype(np.float32)
    for b in d.get("beds", []):                       # crickets outside, fire near the stove, soft plucked notes
        a0, a1 = int(_at(b["at"], lines) * SR), min(n, int(_at(b["to"], lines) * SR)); m = a1 - a0
        if m < SR:
            continue
        x = np.arange(m) / SR; g = b.get("vol", 1)
        if b["kind"] == "crickets":
            z = sum(np.sin(2 * np.pi * f * x) * np.clip(np.sin(2 * np.pi * r * x + p), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * q * x + p) * 3, 0, 1)
                    for f, r, q, p in ((4310, 27, .9, 0), (4720, 31, .63, 2), (3980, 24, .41, 4))) * .0035
        elif b["kind"] == "fire":
            z = np.resize(loop, m) * .012
            for j in rng.integers(0, m - 900, int(m / SR * 8)):
                z[j:j + 900] += rng.standard_normal(900) * np.exp(-np.arange(900) / 130) * rng.uniform(.015, .07)
        else:                                          # pluck: a slow, sparse minor phrase
            z = np.zeros(m + 6 * SR, np.float32)
            for k, note in enumerate(b.get("notes", [0, 3, 7, 10, 7, 3, 2, 0])  * 40):
                j = int((k * b.get("step", 1.9) + .04 * rng.standard_normal()) * SR) + 2000
                if j >= m - SR:
                    break
                p = _pluck(b.get("sa", 146.8) * 2 ** (note / 12), 5, SR, .9975, k) ; p = p / (np.abs(p).max() + 1e-6)
                z[j:j + len(p)] += p[: len(z) - j] * .05
            z = _lp(z, 2400)[:m]
        ff = min(m // 3, int(1.5 * SR)); z = np.asarray(z, np.float32); z[:ff] *= np.linspace(0, 1, ff); z[-ff:] *= np.linspace(1, 0, ff)
        bed[a0:a1] += z * g
    quiet = np.ones(n, np.float32)
    for q in d.get("silence", []):                    # real silence before a scare
        a, b = _at(q["at"], lines), _at(q["to"], lines)
        quiet *= np.interp(t, [a - .25, a, b - .02, b + .05], [1, q.get("level", .06), q.get("level", .06), 1]).astype(np.float32)
    for s in d.get("sfx", []):
        i = int(_at(s["at"], lines) * SR); g = s.get("vol", 1)
        if s["kind"] == "boom":
            m = int(3.2 * SR); x = np.arange(m) / SR
            z = np.sin(2 * np.pi * (34 * x + 26 * (1 - np.exp(-x * 9)) / 9)) * np.exp(-x * 1.7) * .42
            z = z + _lp(rng.standard_normal(m).astype(np.float32), 240) * np.exp(-x * 7) * .5
        elif s["kind"] == "whoosh":
            m = int(1.3 * SR); x = np.arange(m) / m
            z = _band(rng.standard_normal(m).astype(np.float32), 350, 2600) * np.sin(np.pi * x ** .7) ** 2 * .32
        elif s["kind"] == "string":                   # thin, slightly sour string swell
            m = int(s.get("len", 2.5) * SR); x = np.arange(m) / SR
            vib = 2.2 * np.sin(2 * np.pi * 5.3 * x) / 5.3
            z = sum(np.sin(2 * np.pi * f * k * x + vib * k) / k for f in (587.3, 622.3, 880.6) for k in (1, 2, 3))
            z = _lp(z.astype(np.float32), 3000) * (x / x[-1]) ** 1.6 * np.minimum(1, (x[-1] - x) / .06) * .030
        elif s["kind"] == "heart":
            m = int(s.get("len", 4) * SR); x = np.arange(m) / SR; z = np.zeros(m)
            for b in np.arange(0, s.get("len", 4) - .5, .86):
                for o, a in ((0, 1), (.24, .7)):
                    y = x - b - o; z += np.where(y > 0, np.sin(2 * np.pi * 48 * y) * np.exp(-np.clip(y, 0, 9) * 17), 0) * a * .34
        elif s["kind"] == "fire":
            m = int(s.get("len", 5) * SR); z = _band(rng.standard_normal(m).astype(np.float32), 500, 4500) * .008
            for j in rng.integers(0, m - 900, int(m / SR * 9)):
                z[j:j + 900] += rng.standard_normal(900) * np.exp(-np.arange(900) / 130) * rng.uniform(.02, .10)
            z *= np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / 12000)
        elif s["kind"] == "file":                     # a recorded sound, for example a cough; far = heard through a wall
            z = read_wav(Path(s["path"])); z = z / (np.abs(z).max() + 1e-6) * .35
            if s.get("far"):
                z = _lp(z, 900) * 1.3; e = np.zeros(len(z) + SR, np.float32)
                for dl, g2 in ((0, 1), (.09, .5), (.17, .4), (.31, .25)):
                    e[int(dl * SR):int(dl * SR) + len(z)] += z * g2
                z = e
        elif s["kind"] == "steps":                    # slow bare feet on stone
            m = int(s.get("len", 4) * SR); z = np.zeros(m + SR, np.float32)
            for b in np.arange(0, s.get("len", 4), s.get("step", .95)):
                x = np.arange(int(.3 * SR)) / SR; j = int(b * SR)
                z[j:j + len(x)] += (np.sin(2 * np.pi * 70 * x) * np.exp(-x * 30) * .3 + _lp(rng.standard_normal(len(x)), 900) * np.exp(-x * 45) * .5)
        elif s["kind"] == "leaf":
            m = int(.35 * SR); x = np.arange(m) / m
            z = _band(rng.standard_normal(m).astype(np.float32), 1500, 7000) * np.exp(-x * 5) * (.5 + .5 * np.sin(x * 60)) * .12
        z = np.asarray(z, np.float32)[: max(0, n - i)] * g
        hit[i:i + len(z)] += z
    env = _lp(np.abs(voice), 4)
    duck = 1 / (1 + 9 * np.clip(env, 0, .2))
    mix = voice + bed * quiet * duck + hit * (0.55 + .45 * duck)
    fade = int(1.2 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.15) * .92
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def _at(a, lines):
    """[line, offset] -> seconds. A negative line number counts from that line's END: [-3, 0.2] = 0.2 s after line 3 ends."""
    ln = lines[abs(a[0]) - 1]
    return (ln["start"] if a[0] > 0 else ln["end"]) + a[1]


# ---------- picture ----------
def ellipse(shape, box, feather=.35):
    h, w = shape; cx, cy, rx, ry = box
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x / w - cx) / rx) ** 2 + ((y / h - cy) / ry) ** 2)
    k = np.clip((1 - r) / feather, 0, 1)
    return (k * k * (3 - 2 * k))[..., None]


def load(ep, name):
    im = cv2.imread(str(ep / "images" / (name + ".png")))
    if im is None:
        raise SystemExit(f"missing picture: {name}.png")
    return im


def wob(t, seed):
    """smooth random-looking value in -1..1"""
    return (math.sin(t * 1.31 + seed) + math.sin(t * 2.17 + seed * 2.3) * .6 + math.sin(t * .53 + seed * 4.1) * .8) / 2.4


def mouth_track(lines, who, t0, n):
    """0 closed, 1 half, 2 open for every frame, held for 2 frames like hand-drawn animation."""
    env = np.zeros(n)
    for ln in lines:
        if ln["who"] != who:
            continue
        a = np.abs(ln["wav"]); top = np.percentile(a, 97) + 1e-6
        for f in range(n):
            t = t0 + f / FPS - ln["start"] + .02
            i = int(t * SR)
            if 0 <= i < len(a):
                env[f] = a[max(0, i - 1000): i + 1000].mean() / top
    st = np.where(env > .42, 2, np.where(env > .13, 1, 0))
    for f in range(1, n, 2):
        st[f] = st[f - 1]
    return st


def render_shot(args):
    k, ep, d, lines, t0, t1, out, stills = args
    cv2.setNumThreads(1)                                # the pool already uses every core
    if d["shots"][k]["pic"] == "__title__":
        return title_card(d, Path(ep), t1 - t0, out, round(t1 * FPS) - round(t0 * FPS))
    s = d["shots"][k]; ep = Path(ep); n = max(1, round(t1 * FPS) - round(t0 * FPS)); fx = s.get("fx", {})
    face = d["faces"].get(s.get("face", "")); rng = np.random.default_rng(k + 5)
    if face:
        b = load(ep, s["pic"] + "_closed"); sh = b.shape[:2]
        mm, em = ellipse(sh, face["mouth"]), ellipse(sh, face["eyes"])
        mix = lambda o, m: (b * (1 - m) + load(ep, s["pic"] + o) * m).astype(np.uint8)
        base = {0: b, 1: mix("_half", mm), 2: mix("_open", mm)}
        blink = load(ep, s["pic"] + "_blink")
        closed = {q: (v * (1 - em) + blink * em).astype(np.uint8) for q, v in base.items()}
        st = mouth_track(lines, s["face"], t0, n)
        bl = np.zeros(n, bool); f = int(rng.uniform(.5, 1.6) * FPS)
        while f < n - 4 and not fx.get("stare"):
            bl[f:f + 3] = True; f += int(rng.uniform(2.0, 3.8) * FPS)
    else:
        b = load(ep, s["pic"]); base, closed, st, bl = {0: b}, {}, np.zeros(n, int), np.zeros(n, bool)
    ph, pw = b.shape[:2]
    v = s.get("view", [.5, .5, 1, .5, .5, .94])
    fig = s.get("fig") or (face or {}).get("fig")
    gy, gx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); gx = (gx * 4 + 1.5) / W - .5; gy = (gy * 4 + 1.5) / H - .5
    vig = 1 - .42 * np.clip((np.hypot(gx * 1.05, gy * 1.15) - .30) / .5, 0, 1) ** 1.5
    vig = cv2.resize(vig, (W, H))[..., None]
    # the fog slides sideways and wraps around, so it is blurred three tiles wide: no seam at the edge
    fog = [cv2.GaussianBlur(np.tile(rng.standard_normal((H // 8, W // 4)).astype(np.float32), 3), (0, 0), q)[:, W // 4: W // 2]
           for q in (9, 22)]
    fog = sum((x - x.min()) / (x.max() - x.min()) for x in fog) / 2
    emb = rng.random((fx.get("embers", 0), 4))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", str(out)]
    pipe = None if stills else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    todo = [n // 2] if stills else range(n)
    for f in todo:
        t = t0 + f / FPS; u = f / max(1, n - 1); u = u if fx.get("linear") else u * u * (3 - 2 * u) * .5 + u * .5
        x, y, w = (v[i] * (1 - u) + v[i + 3] * u for i in range(3))
        shake = fx.get("shake", 0) * math.exp(-f / FPS * 3.2)
        x += wob(t * 1.1, k) * .0016 + shake * math.sin(f * 2.4); y += wob(t * 1.3, k + 9) * .0022 + shake * math.cos(f * 3.1)
        x = min(max(x, w / 2), 1 - w / 2); y = min(max(y, w / 2), 1 - w / 2)
        mx, my = x + gx * w, y + gy * w
        if fig:                                          # breathing + a slight living sway of head and shoulders
            cx, cy, rx, ry = fig
            m = np.clip(1.25 - np.hypot((mx - cx) / rx, (my - cy) / ry), 0, 1); m = m * m * (3 - 2 * m)
            rate = fx.get("breath", 1.0); br = math.sin(2 * math.pi * t * .27 * rate)
            talk = .0011 if st[f] else 0
            my = my + m * (.0026 * rate * br + talk * math.sin(t * 9)); up = np.clip((cy + ry * .5 - my) / ry, 0, 1.4)
            mx = mx + m * up * (.0036 * wob(t * .9, k + 3))
        if "wind" in fx:                                 # cloth, garland: travelling ripple inside an ellipse
            cx, cy, rx, ry, a0, a1 = fx["wind"]; a = a0 + (a1 - a0) * u
            m = np.clip(1.3 - np.hypot((mx - cx) / rx, (my - cy) / ry), 0, 1)
            lo = np.clip((my - (cy - ry)) / (2 * ry), 0, 1)
            mx = mx + m * lo * a * np.sin(t * 5.2 + my * 26); my = my + m * lo * a * .4 * np.sin(t * 6.7 + mx * 30)
        X = cv2.resize((mx * pw).astype(np.float32), (W, H)); Y = cv2.resize((my * ph).astype(np.float32), (W, H))
        src = (closed if bl[f] and closed else base)[int(st[f])]
        im = cv2.remap(src, X, Y, cv2.INTER_AREA if w > .9 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        small = cv2.resize(im, (W // 8, H // 8))        # lamps and fire flicker, and light the scene a little
        warm = np.clip((small[..., 2] - small[..., 0] - 70) / 90, 0, 1) * np.clip((small[..., 2] - 150) / 80, 0, 1)
        glow = cv2.resize(cv2.GaussianBlur(warm, (0, 0), 7), (W, H))[..., None]
        fl = fx.get("flicker", 1) * (wob(t * 9, k) * .6 + wob(t * 17, k + 4) * .4)
        im *= 1 + .025 * fl
        im += glow * np.array([12, 48, 88], np.float32) * (.55 + .55 * fl)
        M = np.float32([[1, 0, -(W // 4) + (t * 11) % (W // 4)], [0, 1, 0]])    # sub-pixel slide, so it does not step
        hz = cv2.resize(cv2.warpAffine(np.tile(fog, 2), M, (W // 4, H // 8), borderMode=cv2.BORDER_WRAP), (W, H))[..., None] - .45
        im += np.clip(hz, 0, 1) * fx.get("fog", 1) * np.array([46, 34, 26], np.float32)
        for a, bb, c, e in emb:
            q = (c + t * (.10 + .12 * e)) % 1; ex = int((fx["ember_x"] + (a - .5) * .25 + .02 * math.sin(t * 2 + c * 9)) * W); ey = int((.95 - q * .8) * H)
            cv2.circle(im, (ex, ey), 2 + int(e * 2), (40 * (1 - q), 140 * (1 - q) + 30, 255 * (1 - q * .6)), -1, cv2.LINE_AA)
        if "dark" in fx:
            im *= fx["dark"][0] + (fx["dark"][1] - fx["dark"][0]) * u
        if fx.get("fadeout") and n - 1 - f < fx["fadeout"] * FPS:
            im *= (n - 1 - f) / (fx["fadeout"] * FPS)
        if f < fx.get("fadein", 0) * FPS:
            im *= f / (fx["fadein"] * FPS)
        im *= vig
        im += cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * 2.6
        im = np.clip(im, 0, 255).astype(np.uint8)
        if stills:
            cv2.imwrite(str(out).replace(".mp4", ".jpg"), im)
        else:
            pipe.stdin.write(im.tobytes())
    if pipe:
        pipe.stdin.close()
        if pipe.wait():
            raise SystemExit(f"shot {k + 1}: ffmpeg failed")
    return k


def title_card(d, ep, secs, out, n=None):
    # libass (with HarfBuzz) draws the Hindi title: PIL without raqm breaks conjuncts such as "त्त"
    work = Path(out).parent
    (work / "title.ass").write_text(
        "[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, Outline, Shadow, Alignment, Spacing\n"
        "Style: T,Noto Sans Devanagari,330,&H00FFFFFF,&H00000000,-1,0,0,5,0\n\n[Events]\n"
        "Format: Layer, Start, End, Style, Text\n"
        f"Dialogue: 0,0:00:00.00,0:00:10.00,T,{d['title']}\n", encoding="utf-8")
    rel = lambda p: Path(p).relative_to(ROOT).as_posix()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:d=1", "-vf",
                    f"ass={rel(work / 'title.ass')}:fontsdir=assets/fonts:shaping=complex", "-frames:v", "1",
                    rel(work / "title.png")], check=True, cwd=ROOT)
    a = cv2.imread(str(work / "title.png"), 0).astype(np.float32)[..., None] / 255
    g = cv2.GaussianBlur(a, (0, 0), 26)[..., None]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    n = n or round(secs * FPS)
    for f in range(n):
        t = f / FPS; k = min(1, max(0, t - .1) / .4) * min(1, (secs - t) / .9); z = 1 + .03 * t / secs
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        fr = a * np.array([60, 190, 250], np.float32) + g * np.array([8, 40, 90], np.float32) * (1 + .3 * wob(t * 9, 2))
        p.stdin.write(np.clip(cv2.warpAffine(fr, M, (W, H)) * k, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()


def build(channel, episode, only=None, stills=False):
    ep = ROOT / "episodes" / channel / episode; d = json.loads((ep / "film.json").read_text(encoding="utf-8"))
    bd, od = ep / "build", ep / "output"; bd.mkdir(exist_ok=True); od.mkdir(exist_ok=True)
    lines, total = timeline(d, ep)
    starts = [0.0] + [_at(s["at"], lines) for s in d["shots"][1:]]
    if "title_at" in d:
        title_at = _at(d["title_at"], lines); total = title_at + d.get("title_len", 4)
    else:
        title_at = total
    ends = starts[1:] + [title_at]
    for k, (a, b) in enumerate(zip(starts, ends)):
        print(f"  shot {k + 1:2d} {a:6.2f}-{b:6.2f} ({b - a:4.1f}s) {d['shots'][k]['pic']}")
        if b - a < .4:
            raise SystemExit(f"shot {k + 1} is too short or out of order")
    near = lambda k: [ln for ln in lines if ln["start"] < ends[k] + 1 and ln["start"] + len(ln["wav"]) / SR > starts[k] - 1]   # not the whole film to every worker
    jobs = [(k, str(ep), d, near(k), starts[k], ends[k], bd / f"shot{k + 1:03d}.mp4", stills)
            for k in range(len(starts)) if not only or k + 1 in only]
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(render_shot, jobs))
    if stills or (only and only != {0}):
        return print("  done, in", bd)
    if "title_at" in d:
        title_card(d, ep, total - round(title_at * FPS) / FPS, bd / "title.mp4")
    sound(d, lines, total, d["shots"], bd / "mix.wav")
    (bd / "list.txt").write_text("".join(f"file 'shot{k + 1:03d}.mp4'\n" for k in range(len(starts))) + ("file 'title.mp4'\n" if "title_at" in d else ""))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(bd / "list.txt"), "-i", str(bd / "mix.wav"),
                    "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", str(od / "film.mp4")], check=True)
    print(f"  film {total:.1f}s -> {od / 'film.mp4'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("channel"); ap.add_argument("episode")
    ap.add_argument("--only", help="render only these shots, then stop (0 = only join the finished shots and mix the sound)"); ap.add_argument("--stills", action="store_true"); a = ap.parse_args()
    build(a.channel, a.episode, {int(x) for x in a.only.split(",")} if a.only else None, a.stills)
