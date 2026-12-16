"""Turns a film script (script.txt) into film.json for ytagents.film.

    python -m ytagents.filmscript <channel> <episode>

script.txt: who|pictures|text|gap      pictures "a>b:t" = cut from a to b (tight) during the line; B, C, T ... = that role's talking face
"= scene name | pause" starts a scene, "@ B=bansi_home" sets the talking drawing of a role, "S|pic|seconds" is a silent picture.
film_setup.json beside it: roles {B: {"files": [...]}}, focus {pic: [x, y]}, scenes {name: {beds, tension}}, sfx [[line text start, kind, {...}]],
opening (an already approved film.json that comes first), title.
Every wav holds one role's lines in order, with more than 1.2 s of silence between lines.
"""
import json
import math
import sys

import cv2
import numpy as np

from .audio import duration, silences
from .config import ROOT
from .film import timeline

LEVEL = {"": 0, "w": 0, "t": 1, "x": 2}
FACE = [(.86, .78), (.66, .59), (.50, .44)]
SCENE = [(1.0, .88), (.74, .64), (.54, .46)]


def cuts(wav):
    """[start, end] of every line in a wav: lines are separated by more than 1.2 s of silence."""
    sil = [(a, b) for a, b in silences(wav, -45, .3) if b - a > 1.2]; t, out = 0.0, []
    for a, b in sil:
        if a - t > .15:
            out.append([round(max(0, t - .1), 2), round(a + .25, 2)])
        t = b
    if duration(wav) - t > .4:
        out.append([round(max(0, t - .1), 2), round(duration(wav), 2)])
    return out


def face_boxes(ep, name):
    """Where the mouth and eyes are: the areas that differ between the closed / open / blink drawings."""
    g = {v: cv2.resize(cv2.imread(str(ep / "images" / f"{name}_{v}.png")), (960, 540)).astype(np.float32) for v in ("closed", "half", "open", "blink")}
    shift = max(np.hypot(*cv2.phaseCorrelate(cv2.cvtColor(g["closed"], 6), cv2.cvtColor(g[v], 6))[0]) for v in ("half", "open", "blink"))

    def box(v):
        d = cv2.GaussianBlur(np.abs(g["closed"] - g[v]).mean(2), (0, 0), 2.2); m = (d > max(22, d.max() * .42)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); _, _, st, _ = cv2.connectedComponentsWithStats(m)
        st = sorted(st[1:].tolist(), key=lambda r: -r[4]); return st, d.mean()
    e, _ = box("blink"); e = e[:2]
    ex0, ex1 = min(r[0] for r in e), max(r[0] + r[2] for r in e); ey = np.mean([r[1] + r[3] / 2 for r in e]); mo, spread = box("open"); mo = mo[0]
    mx, my = mo[0] + mo[2] / 2, mo[1] + mo[3] / 2; half = (ex1 - ex0) / 2; gap = my - ey
    eyes = [(ex0 + ex1) / 2 / 960, ey / 540, half * 1.35 / 960, gap * .40 / 540]
    top = ey + gap * .30; bot = my + gap * 1.05
    return {"mouth": [round(v, 4) for v in (mx / 960, (top + bot) / 2 / 540, half * 1.8 / 960, (bot - top) / 2 / 540)],
            "eyes": [round(v, 4) for v in eyes], "fig": [round(mx / 960, 3), .65, .29, .62]}, round(float(shift), 2), round(float(spread), 2)


def main(channel, episode):
    ep = ROOT / "episodes" / channel / episode; cfg = json.loads((ep / "film_setup.json").read_text(encoding="utf-8"))
    parts = {r: [(f, c) for f in v["files"] for c in cuts(ep / "audio" / f)] for r, v in cfg["roles"].items()}
    used = dict.fromkeys(parts, 0); lines, shots, faces = [], [], {}
    op = cfg.get("opening")
    if op:
        o = json.loads((ROOT / op).read_text(encoding="utf-8")); lines, shots, faces = o["lines"], o["shots"], dict(o["faces"])
        lines[-1]["gap"] = cfg["title"]["after"] + cfg["title"]["len"]
        shots.append({"at": [-len(lines), cfg["title"]["after"]], "pic": "__title__"})
    base = len(lines); roles, marks, scene_at, last, flip, newscene = {}, [], [], (None, -1), 0, 0.0
    src = [x.rstrip("\n") for x in (ep / "script.txt").read_text(encoding="utf-8").splitlines() if x.strip() and x[0] != "#"]
    for raw in src:
        if raw[0] == "=":
            n, p = raw[1:].split("|"); scene_at.append((n.strip(), len(lines) + 1)); lines[-1]["gap"] += float(p); newscene = float(p); continue
        if raw[0] == "@":
            roles.update(x.split("=") for x in raw[1:].split()); continue
        who, pics, text, *gap = raw.split("|")
        if who == "S":                                  # silent picture: lives in the gap of the line before
            g0 = lines[-1]["gap"]; lines[-1]["gap"] += float(text); marks.append((-len(lines), g0, pics, dict(roles), 0)); continue
        f, c = parts[who][used[who]] if used[who] < len(parts[who]) else sys.exit(f"{who}: the wav files hold only {len(parts[who])} lines, stuck at: {text}")
        used[who] += 1
        fix = cfg.get("fix", {}).get(f"{who}{used[who]}", {})   # e.g. {"N36": {"file": "n17.wav", "cut": [0, 4]}, "H2": {"tempo": 1.2}}
        f, c = fix.get("file", f), fix.get("cut", c)
        role = roles.get(who, {"N": "narrator"}.get(who, who)); lines.append({"who": role, "file": f, "cut": c, "gap": float(gap[0]), "text": text, **({"tempo": fix["tempo"]} if "tempo" in fix else {})})
        marks.append((len(lines), -.22 if not newscene else -.22 - newscene * .55, pics, dict(roles), newscene)); newscene = 0.0
    for w, n in used.items():
        if n != len(parts[w]):
            sys.exit(f"{w}: {len(parts[w])} lines in the wav files but {n} in the script")
    T, _ = timeline({"lines": lines, "lead": .5}, ep); abs_t = [(T[abs(l) - 1]["start"] if l > 0 else T[abs(l) - 1]["end"]) + o for l, o, *_ in marks]
    abs_t.append(T[-1]["end"] + lines[-1]["gap"])
    focus = cfg.get("focus", {})
    for k, (ln, off, pics, cast, fresh) in enumerate(marks):
        dur = abs_t[k + 1] - abs_t[k]; ps = []
        for p in pics.split(">"):
            n, _, lv = p.partition(":"); ps.append([cast.get(n, n) if len(n) == 1 else n, LEVEL[lv]])
        if len(ps) == 1 and dur > 5.4:                  # never hold one framing too long: cut closer (or wider) on the same drawing
            ps.append([ps[0][0], ps[0][1] + 1 if ps[0][1] < 2 else 1])
        while len(ps) and dur / len(ps) > 5.6:
            i = len(ps) - 1; ps.append([ps[i][0], (ps[i][1] + 1) % 3])
        wt = np.array([1.0] * len(ps)); t = 0.0
        for i, (n, lv) in enumerate(ps):
            if (n, lv) == last:
                lv = (lv + 1) % 3
            last = (n, lv); is_face = all((ep / "images" / f"{n}_{v}.png").exists() for v in ("closed", "half", "open", "blink")); flip ^= 1
            if is_face and n not in faces:
                by_hand = cfg.get("faces", {}).get(n); faces[n], sh, sp = (by_hand, 0, 0) if by_hand else face_boxes(ep, n); print(f"  face {n}: shift {sh}px, change {sp}", "  <-- CHECK" if sh > .6 or sp > 9 else "")
            fx = {}
            if is_face:
                ey = faces[n]["eyes"]; x, y = ey[0], ey[1] + .07; a, b = FACE[lv]; v = [x * .7 + .15 if lv == 0 else x, y, a, x * .7 + .15 if lv == 0 else x, y, b]
            else:
                x, y = focus.get(n, [.5, .5]); a, b = SCENE[lv]; a, b = (a, b) if flip or lv else (b, a); dx = .03 if flip else -.03
                v = [.5 if a > .9 else x - dx, .5 if a > .9 else y, a, .5 if b > .9 else x + dx, .5 if b > .9 else y, b]
            fx.update(cfg.get("fx", {}).get(n, {}))
            if i == 0 and fresh:
                fx["fadein"] = .5
            at = [ln, round(off + t, 2)] if ln > 0 else [ln, round(off + t, 2)]
            shots.append({"at": at, "pic": n, **({"face": n} if is_face else {}), "view": [round(q, 3) for q in v], **({"fx": fx} if fx else {})})
            t += dur * wt[i] / wt.sum()
    shots[-1].setdefault("fx", {})["fadeout"] = 2.2
    d = {"title": cfg["title"]["text"], "lead": .5, "tail": 0.0, "faces": faces, "lines": lines, "shots": shots, "tension": [], "beds": [],
         "silence": list(o.get("silence", [])) if op else [], "sfx": list(o["sfx"]) if op else []}
    tot = T[-1]["end"] + lines[-1]["gap"]; d["tail"] = 0.0
    if op:
        d["tension"] = [[a, b] for a, b in o["tension"] if a < T[base - 1]["end"]] + [[T[base - 1]["end"] + cfg["title"]["after"] + 2, .3]]
    for i, (n, l0) in enumerate(scene_at):
        sc = cfg["scenes"].get(n, {}); l1 = scene_at[i + 1][1] - 1 if i + 1 < len(scene_at) else len(lines)
        for b in sc.get("beds", []):
            d["beds"].append({"at": [l0, -.8], "to": [-l1, min(1.0, lines[l1 - 1]["gap"])], **b})
        a, b = sc.get("tension", [.5, .8]); d["tension"] += [[T[l0 - 1]["start"], a], [T[l1 - 1]["end"], b]]
    d["tension"] = [[round(a, 1), b] for a, b in d["tension"]]
    for key, kind, at, opt in cfg.get("sfx", []):
        nth = opt.pop("nth", 1); hits = [i + 1 for i, x in enumerate(lines) if i >= base and x["text"].startswith(key)]
        if len(hits) < nth:
            sys.exit(f"sound: no line starts with {key!r}")
        l = hits[nth - 1]; a = [l, at] if at != "end" else [-l, opt.pop("off", .1)]
        if kind == "silence":
            d["silence"].append({"at": a, "to": [l + 1, 0], "level": opt.get("level", .15)})
        else:
            if "path" in opt:
                opt["path"] = str((ep / opt["path"]).relative_to(ROOT).as_posix())
            d["sfx"].append({"kind": kind, "at": a, **opt})
    (ep / "film.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    t = [(T[abs(s["at"][0]) - 1]["start"] if s["at"][0] > 0 else T[abs(s["at"][0]) - 1]["end"]) + s["at"][1] for s in shots[1:]] + [tot]
    g = np.diff([0] + t); print(f"  {len(lines)} lines, {len(shots)} shots, {tot / 60:.1f} min; shot {g.mean():.1f}s on average, longest {g.max():.1f}s, shortest {g.min():.1f}s")
    missing = sorted({s["pic"] for s in shots if s["pic"] != "__title__" and not any((ep / "images" / (s["pic"] + e)).exists() for e in (".png", "_closed.png"))})
    if missing:
        print("  missing pictures:", missing)
    for n, l0 in scene_at:
        m, s = divmod(int(T[l0 - 1]["start"]), 60); print(f"  {m:02d}:{s:02d} {n}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
