"""Vertical 9:16 Shorts/Reels builder (Untold Narak style).

episodes/<ch>/<ep>/short.json : badge, hook_text, end_text, end_from_line, lines[{img, text}]
audio/voice.wav               : narration; lines are aligned to its pauses
images/<img>.png              : one picture per line -> living painting clip (fast mode, embers)
Output: output/short.mp4 (1080x1920, 30 fps) with word-by-word captions, badge and end text.
"""
import json
import re
import subprocess
from pathlib import Path

from .config import ROOT

W, H, FPS = 1080, 1920, 30
FONT = "Noto Sans Devanagari"


# Own transitions for smooth mode (per line "trans"), besides every ffmpeg xfade name. P runs 1 -> 0.
#   wipe   = next scene comes in from the right behind a soft, slightly glowing edge (new place / time)
#   circle = next scene opens softly from the centre (reveal, birth, vision)
#   pillar = wipe hidden behind a pillar passing in front of the camera (entering / leaving a hall)
# No st()/ld() in these: xfade runs the formula in several threads that share those variables (gives coloured noise).
_E = "((1-P)*(1-P)*(1+2*P))"
_D = f"(X/W-1.15+1.3*{_E})"                       # distance from the moving edge
_K = f"clip({_D}/0.15+0.5,0,1)"
_C = f"clip(({_E}*0.95-hypot((X/W-0.5)*0.5625,Y/H-0.42))/0.18,0,1)"
CUSTOM_TRANS = {
    "wipe": f"A+(B-A)*{_K}+if(eq(PLANE,0),38*exp(-pow({_D}/0.07,2)),0)",
    "pillar": f"A+(B-A)*{_K}",
    "circle": f"A+(B-A)*{_C}",
}
PILLAR = "assets/transitions/pillar.png"


def _ts(t):
    t = max(0.0, t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _words(text):
    return [w.strip(",:“”\"") for w in re.sub(r"\.\.\.|…", " ", text).split() if w.strip("।?,.“”\"")]


def _captions(lines, times, total, maxw=3, pop=False):
    """Groups of <=maxw words; the word being spoken is yellow and a little bigger (pop = new group pops in)."""
    ev = []
    for ln, (t0, t1) in zip(lines, times):
        ws = _words(ln["text"])
        weights = [len(re.sub(r"[।?,.!]", "", w)) + 2 for w in ws]
        span = t1 - t0
        acc, starts = t0, []
        for wt in weights:
            starts.append(acc); acc += span * wt / sum(weights)
        starts.append(t1)
        # groups follow the spoken phrases ("...", comma, danda) and hold at most 3 words
        groups, cur = [], []
        phrase_end = {len(_words(x)) for x in [""]}
        cut, n = set(), 0
        for ph in re.split(r"\.\.\.|…|[,।?:!]", ln["text"]):
            n += len(_words(ph)); cut.add(n)
        for j in range(len(ws)):
            cur.append(j)
            if j + 1 in cut or len(cur) == maxw:
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        for g in groups:
            for k in g:
                txt = " ".join(
                    (r"{\c&H0000E5FF&\fscx112\fscy112}" + ws[j] + r"{\r}") if j == k else ws[j] for j in g)
                if pop and k == g[0]:
                    txt = r"{\fscx80\fscy80\t(0,90,\fscx100\fscy100)}" + txt
                ev.append((starts[k], starts[k + 1], "Cap", txt))
    return ev


def _ass(d, times, total, mark=None, look=None):
    """look: profile.yaml "short": hook_size, cap_size, hook_instant (full hook on frame 1). Empty = the Narak look."""
    look = look or {}
    hook_size, cap_size = int(look.get("hook_size", 104)), int(d.get("cap_size", look.get("cap_size", 104)))
    cap_mv = int(d.get("cap_margin", 560))       # short.json "cap_margin": captions lower (smaller) so faces stay free
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},{cap_size},&H00FFFFFF,&H000000FF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,7,3,2,60,60,{cap_mv},1
Style: Badge,{FONT},80,&H00FFFFFF,&H000000FF,&H001A2BD8,&H001A2BD8,1,0,0,0,100,100,0,0,3,16,0,8,60,60,120,1
Style: Hook,{FONT},{hook_size},&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,4,8,60,60,330,1
Style: End,{FONT},96,&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,4,8,60,60,260,1
Style: Mark,{FONT},46,&H6EFFFFFF,&H000000FF,&H8C000000,&HFF000000,1,0,0,0,100,100,0,0,1,3,0,2,60,60,{cap_mv - 90},1
Style: Step,{FONT},80,&H0000E5FF,&H000000FF,&H00000000,&H8C000000,1,0,0,0,100,100,0,0,3,12,0,8,60,60,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = [hdr]
    if d.get("no_text"):
        return hdr                               # owner test (19 Dec): plain pictures + voice, no badge/hook/captions/end card/mark
    if d.get("look") == "clean":
        # owner (22 Dec, Curiosity-3D style): only the spoken words, small, 2 at a time, no badge/hook/end card
        hdr = hdr.replace(f"Style: Cap,{FONT},{cap_size},&H00FFFFFF,&H000000FF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,7,3,2",
                          f"Style: Cap,{FONT},{cap_size},&H00FFFFFF,&H000000FF,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,5,2,2")
        if d.get("tag"):
            # small series label at the top (e.g. "दिन 1/30"), soft dark pill
            hdr = hdr.replace("\n[Events]", f"Style: Tag,{FONT},52,&H00FFFFFF,&H000000FF,&H8C000000,&H8C000000,1,0,0,0,100,100,0,0,3,14,0,8,60,60,{int(d.get('tag_margin', 150))},1\n\n[Events]")
        if d.get("top_text"):
            # optional headline in the top safe box for the first seconds (Instagram safe-zone template)
            hdr = hdr.replace("\n[Events]", f"Style: Top,{FONT},{int(d.get('top_size', 78))},&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,8,90,90,{int(d.get('top_margin', 360))},1\n\n[Events]")
        if any(ln.get("src") for ln in d["lines"]):
            # source on screen (trust): small pill "गरुड़ पुराण, अध्याय 1, श्लोक 41" in the top safe box while that line runs
            hdr = hdr.replace("\n[Events]", f"Style: Src,{FONT},{int(d.get('src_size', 46))},&H00B8E6FF,&H000000FF,&H8C000000,&H8C000000,1,0,0,0,100,100,0,0,3,12,0,8,60,60,{int(d.get('src_margin', 270))},1\n\n[Events]")
        if any(ln.get("big") for ln in d["lines"]):
            # big label (e.g. rashi name "कर्क") in the top safe box from this line until the next "big" line or end_big
            hdr = hdr.replace("\n[Events]", f"Style: Big,{FONT},{int(d.get('big_size', 150))},&H0000E5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,4,8,60,60,{int(d.get('big_margin', 300))},1\n\n[Events]")
        if d.get("mark_margin") is not None:
            hdr = re.sub(r"(Style: Mark,[^\n]*,)\d+(,1\n)", lambda m: f"{m.group(1)}{int(d['mark_margin'])}{m.group(2)}", hdr)
        out = [hdr]
        if d.get("tag"):
            out.append(f"Dialogue: 2,{_ts(0)},{_ts(total + 0.6)},Tag,,0,0,0,,{d['tag']}\n")
        if d.get("top_text"):
            out.append(f"Dialogue: 3,{_ts(0)},{_ts(float(d.get('top_to', 2.5)))},Top,,0,0,0,,{{\\q0\\fad(0,200)}}{d['top_text']}\n")
        if mark:
            out.append(f"Dialogue: 0,{_ts(0)},{_ts(total + 0.6)},Mark,,0,0,0,,{mark}\n")
        bigs = [i for i, ln in enumerate(d["lines"]) if ln.get("big")]
        for j, i in enumerate(bigs):
            stop = next((k for k in range(i + 1, len(d["lines"])) if d["lines"][k].get("big") or d["lines"][k].get("end_big")), None)
            t1 = times[stop][0] if stop is not None else total
            out.append(f"Dialogue: 3,{_ts(times[i][0])},{_ts(t1)},Big,,0,0,0,,{{\\fad(120,120)}}{d['lines'][i]['big']}\n")
        src_pre = d.get("src_prefix", "")
        for i, ln in enumerate(d["lines"]):
            if ln.get("src"):
                t1 = times[i + 1][0] if i + 1 < len(times) else total
                out.append(f"Dialogue: 2,{_ts(times[i][0])},{_ts(t1)},Src,,0,0,0,,{{\\fad(150,100)}}{src_pre}{ln['src']}\n")
        for t0, t1, st, txt in _captions(d["lines"], times, total, maxw=int(d.get("cap_words", 2)), pop=True):
            out.append(f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{st},,0,0,0,,{{\\blur0.6}}{txt}\n")
        return "".join(out)
    end_t = times[d.get("end_from_line", len(times) - 1)][0]
    out.append(f"Dialogue: 2,{_ts(0)},{_ts(end_t)},Badge,,0,0,0,,{d['badge']}\n")
    if d.get("hook_text"):
        # hook_instant: the first frame is what people see while swiping, so no fade-in and no growing
        anim = (r"{\q0\fad(0,200)}" if look.get("hook_instant") else
                r"{\fad(150,200)\t(0,250,\fscx115\fscy115)\t(250,450,\fscx100\fscy100)}")
        out.append(f"Dialogue: 3,{_ts(d.get('hook_from', 0.2))},{_ts(times[d.get('hook_to_line', 1) - 1][1])},Hook,,0,0,0,,"
                   + anim + d["hook_text"] + "\n")
    end_text = d["end_text"]
    if mark and mark.lower() not in end_text.lower():
        end_text += r"\N{\fs66\c&HFFFFFF&}" + mark       # channel name on every end card
    out.append(f"Dialogue: 3,{_ts(end_t)},{_ts(total + 0.6)},End,,0,0,0,,{{\\fad(300,0)}}{end_text}\n")
    if mark:
        # channel name for the whole video, right under the captions: cropping it off cuts the picture and the captions
        out.append(f"Dialogue: 0,{_ts(0)},{_ts(total + 0.6)},Mark,,0,0,0,,{mark}\n")
    # optional per line "step" (e.g. "स्टेप 2/4"): small label under the badge while that line runs
    for i, ln in enumerate(d["lines"]):
        if ln.get("step"):
            t1 = times[i + 1][0] if i + 1 < len(times) else total
            out.append(f"Dialogue: 2,{_ts(times[i][0])},{_ts(t1)},Step,,0,0,0,,{{\\fad(120,0)}}{ln['step']}\n")
    for t0, t1, st, txt in _captions(d["lines"], times, total):
        out.append(f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{st},,0,0,0,,{txt}\n")
    return "".join(out)


def missing_asks(d):
    """The ending must ask for like AND follow, both spoken (last line) and on the end card."""
    last, card = d["lines"][-1]["text"], d["end_text"]
    out = []
    for where, text in (("last spoken line", last), ("end_text", card)):
        for ask, pat in (("like", r"like|लाइक"), ("follow", r"follow|फ़ॉलो|फ़ॉलो|फॉलो")):
            if not re.search(pat, text, re.I):
                out.append(f"{where}: no {ask}")
    return out


def _cuts(vid, out, frames, cuts, sp=1.0):
    """Curiosity-style fast cuts: the line is split into ~1.2 s pieces taken from different moments of one clip,
    every second piece pushed in (punch). cuts = "auto" or a list of start seconds inside the clip."""
    clen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vid)],
                                capture_output=True, text=True).stdout or 8)
    n = max(1, round(frames / FPS / 1.2)) if cuts == "auto" else len(cuts)
    offs = cuts if cuts != "auto" else [round(0.2 + k * max(0.0, clen - 1.6) / max(1, n - 1), 2) for k in range(n)]
    if cuts == "auto" and n == 1:
        offs = [0.3]
    seg, parts = [frames // n + (1 if k < frames % n else 0) for k in range(n)], []
    for k, (off, nf) in enumerate(zip(offs, seg)):
        z = 1.0 if k % 2 == 0 else 1.18
        pk = out.with_name(out.stem + f"_c{k}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off}", "-i", str(vid), "-an", "-vf",
                        f"setpts=PTS/{sp},scale={W}*{z}:{H}*{z}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                        f"zoompan=z='1+0.0015*on':d=1:s={W}x{H}:fps={FPS},tpad=stop_mode=clone:stop_duration=60,format=yuv420p",
                        "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", str(pk)], check=True)
        parts.append(pk)
    lst = out.with_suffix(".txt"); lst.write_text("".join(f"file '{x.name}'\n" for x in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)


def _still_cuts(img, out, frames):
    n = max(1, round(frames / FPS / 1.1))
    seg = [frames // n + (1 if k < frames % n else 0) for k in range(n)]
    looks = [(1.00, 1.10, 0.5, 0.5), (1.32, 1.40, 0.5, 0.42), (1.15, 1.22, 0.35, 0.5), (1.40, 1.30, 0.62, 0.45)]
    parts = []
    for k, nf in enumerate(seg):
        z0, z1, cx, cy = looks[k % len(looks)]
        pk = out.with_name(out.stem + f"_s{k}.mp4")
        z = f"{z0}+({z1 - z0})*on/{max(1, nf - 1)}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(img), "-vf",
                        f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                        f"zoompan=z='{z}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps={FPS},format=yuv420p",
                        "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", str(pk)], check=True)
        parts.append(pk)
    lst = out.with_suffix(".txt"); lst.write_text("".join(f"file '{x.name}'\n" for x in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)


def build(channel, ep, energy=0.0, embers=24, redo=False, detail_zoom=1.12, detail_span=0.07, push=0.07):
    from .config import profile
    from . import audio, living   # OpenCV/numpy only needed for rendering, not for publishing
    e = ROOT / "episodes" / channel / ep
    d = json.loads((e / "short.json").read_text(encoding="utf-8"))
    prof = profile(channel)
    # wide pictures: "detail_zoom" / "push" in short.json lower the camera zoom for the whole Short
    detail_zoom, push = float(d.get("detail_zoom", detail_zoom)), float(d.get("push", push))
    for m in missing_asks(d):
        print(f"  WARNING {m} (see style.md, ending)")
    voice = e / "audio" / "voice.wav"
    total = audio.duration(voice)
    # hand-checked times in short.json win over the automatic pause alignment
    times = d.get("times_fixed") or audio.align_paragraphs([x["text"] for x in d["lines"]], voice)
    # a picture stays until the next line starts (pauses included)
    starts = [0.0] + [times[i + 1][0] for i in range(len(times) - 1)]
    ends = starts[1:] + [total + 0.6]
    # optional smooth mode (short.json "xfade": seconds): every clip is xfade longer and pictures cross-dissolve
    # around each line start; without the key the old hard-cut concat is used (Narak autopilot unchanged)
    xf = float(d.get("xfade", 0) or 0)
    clips = e / "build" / ("clips_xf" if xf else "clips"); clips.mkdir(parents=True, exist_ok=True)
    lst = []
    for i, ln in enumerate(d["lines"]):
        img = e / "images" / f"{ln['img']}.png"
        out = clips / f"{i:02d}_{ln['img']}.mp4"
        frames = max(1, round((ends[i] - starts[i] + xf) * FPS))
        vid = e / "images" / f"{ln['img']}.mp4"   # optional animated clip (e.g. Veo) instead of the still picture
        if vid.exists() and (redo or not out.exists() or out.stat().st_mtime < vid.stat().st_mtime or int(subprocess.run(
                ["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                 "stream=nb_read_packets", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout or 0) != frames):
            # fill the frame, optional "speed" (<1 = slower), hold the last frame if the clip is shorter than the line
            sp = float(ln.get("speed", 1.0))
            if ln.get("cuts"):
                _cuts(vid, out, frames, ln["cuts"], sp)
                print(f"  clip {i + 1}/{len(d['lines'])} {ln['img']} (video, cuts) {frames / FPS:.1f}s")
                lst.append(f"file '{out.as_posix()}'")
                continue
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-an", "-vf",
                            f"setpts=PTS/{sp},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                            f"tpad=stop_mode=clone:stop_duration=60,format=yuv420p", "-frames:v", str(frames),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", str(out)], check=True)
            print(f"  clip {i + 1}/{len(d['lines'])} {ln['img']} (video) {frames / FPS:.1f}s")
        elif vid.exists():
            pass
        elif ln.get("cuts"):
            # still picture, Curiosity-style: ~1.1 s pieces, each a different framing (wide push / close punch / pan)
            _still_cuts(img, out, frames)
            print(f"  clip {i + 1}/{len(d['lines'])} {ln['img']} (still, cuts) {frames / FPS:.1f}s")
        elif redo or not out.exists() or int(subprocess.run(
                ["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                 "stream=nb_read_packets", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout or 0) != frames:
            living.render(str(img), str(out), frames / FPS, seed=i + 1, size=(W, H), fps=FPS, frames=frames,
                          energy=energy, embers=embers, detail_zoom=detail_zoom, detail_span=detail_span, push=float(ln.get("push", push)), headroom=1.06, drift=(0.0, -0.015), fireflies=0, water_amp=0, sway_amp=1.5,
                          preset="veryfast", crf=15, vignette=True)
            print(f"  clip {i + 1}/{len(d['lines'])} {ln['img']} {frames / FPS:.1f}s")
        lst.append(f"file '{out.as_posix()}'")
    (e / "build" / "clips.txt").write_text("\n".join(lst), encoding="utf-8")
    (e / "build" / "short.ass").write_text(_ass(d, times, total, prof.get("watermark"), prof.get("short")), encoding="utf-8")
    d["times"] = times; d["duration"] = total
    (e / "short.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    outdir = e / "output"; outdir.mkdir(exist_ok=True)
    # relative paths (ffmpeg runs in ROOT): a Windows "C:" inside the filter breaks ffmpeg's option parser
    fonts = (ROOT / "assets" / "fonts").relative_to(ROOT).as_posix()
    ass = (e / "build" / "short.ass").relative_to(ROOT).as_posix()
    loop = bool(d.get("loop"))                   # loop ending: no tail, no fade, end flows straight into frame 1
    dur = total + (0.05 if loop else 0.6)
    music = d.get("music")                       # optional music file (relative to the episode folder)
    whoosh = d.get("whoosh")                     # optional: line numbers (1-based) that get a soft whoosh, or "all"
    if xf:
        # each clip i starts at starts[i] - xf/2 and dissolves into the next one, centred on the line start
        ins = []
        for x in lst:
            ins += ["-i", x[6:-1]]
        n = len(lst)
        vf, prev, pillars = [], "0:v", []
        for k in range(1, n):
            # optional per line: "xf" (shorter dissolve = harder cut, at most xfade) and "trans" (e.g. fadewhite = flash)
            ln = d["lines"][k]
            xk = min(xf, float(ln.get("xf", xf)))
            off = max(0.05, starts[k] - xk / 2)
            tr = ln.get("trans", "fade")
            how = f"transition=custom:expr='{CUSTOM_TRANS[tr]}'" if tr in CUSTOM_TRANS else f"transition={tr}"
            if tr == "pillar":
                pillars.append((off, xk))
            vf.append(f"[{prev}][{k}:v]xfade={how}:duration={xk}:offset={off:.3f}[x{k}]")
            prev = f"x{k}"
        if pillars:
            # one still per pass, moved with the same easing as the wipe so it always covers the edge
            for j, (off, xk) in enumerate(pillars):
                q = f"clip((t-{off:.3f})/{xk},0,1)"
                x = f"W*(1.15-1.3*({q}*{q}*(3-2*{q})))-w/2"
                vf.append(f"[{{P}}:v]format=rgba[pl{j}]" if len(pillars) == 1 else
                          (f"[{{P}}:v]format=rgba,split={len(pillars)}" + "".join(f"[pl{i}]" for i in range(len(pillars))) if j == 0 else "null"))
                vf.append(f"[{prev}][pl{j}]overlay=x='{x}':y=0:eval=frame:enable='between(t,{off:.3f},{off + xk:.3f})'[xp{j}]")
                prev = f"xp{j}"
            vf = [x for x in vf if x != "null"]
        vchain = ";".join(vf) + (";" if vf else "") + f"[{prev}]ass='{ass}':fontsdir='{fonts}':shaping=complex,format=yuv420p[v];"
        ai = n                                   # voice is the input after the clips
    else:
        ins = ["-f", "concat", "-safe", "0", "-i", str(e / "build" / "clips.txt")]
        vchain = f"[0:v]ass='{ass}':fontsdir='{fonts}':shaping=complex,format=yuv420p[v];"
        ai = 1
    ins += ["-i", str(voice)]
    if music == "none":
        # owner choice (jyotish-rahasya, 14 Dec): no background bed at all, voice (+ whooshes) only
        music = None
        bed = f"anullsrc=r=48000:cl=stereo:d={dur}[bed];"
    elif music:
        ins += ["-stream_loop", "-1", "-i", str(e / music)]
        mvol = float(d.get("music_volume", 0.30))
        # music under the voice, ducked while he speaks, gentle fades
        bed = (f"[{ai + 1}:a]aresample=48000,atrim=0:{dur},volume={mvol},afade=t=in:d=1.0,"
               f"afade=t=out:st={dur - 2.0}:d=2.0[mus];[vo0]asplit=2[vo][key];"
               f"[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[bed];")
    else:
        # soft low drone under the voice (no copyrighted music)
        bed = (f"anoisesrc=color=brown:amplitude=0.5:d={dur},lowpass=f=180,volume=0.05[n];"
               f"sine=f=55:d={dur},volume=0.025[s];"
               f"[n][s]amix=inputs=2" + ("" if loop else f",afade=t=in:d=1.5,afade=t=out:st={dur - 1.5}:d=1.5") + "[bed];")
    sfx, mix_n = "", 2
    if whoosh:
        pick = range(2, len(starts) + 1) if whoosh == "all" else [int(x) for x in whoosh]
        hits = [starts[k - 1] for k in pick if 1 < k <= len(starts)]
        if hits:
            # a soft filtered-noise swell that peaks on the cut (synthesised, no third-party sound)
            sfx = (f"anoisesrc=color=pink:amplitude=0.6:d=0.7:seed=7,highpass=f=300,lowpass=f=3500,"
                   f"afade=t=in:d=0.45:curve=exp,afade=t=out:st=0.45:d=0.25,volume=0.10,asplit={len(hits)}"
                   + "".join(f"[w{i}]" for i in range(len(hits))) + ";"
                   + "".join(f"[w{i}]adelay={max(0, int((t - 0.45) * 1000))}:all=1[wd{i}];" for i, t in enumerate(hits))
                   + "".join(f"[wd{i}]" for i in range(len(hits)))
                   + f"amix=inputs={len(hits)}:normalize=0[sfx];")
            mix_n = 3
    # optional "voice_fx": extra ffmpeg audio filters for the voice only (warmth EQ, compression, light echo)
    vfx = ("," + d["voice_fx"]) if d.get("voice_fx") else ""
    fc = (vchain + f"[{ai}:a]aresample=48000{vfx},apad=pad_dur=" + ("0.05" if loop else "0.6") + ("[vo0];" if music else "[vo];") + bed + sfx
          + "[vo][bed]" + ("[sfx]" if sfx else "")
          + f"amix=inputs={mix_n}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    if "[{P}:v]" in fc:                          # pillar picture = last input
        fc = fc.replace("[{P}:v]", f"[{ins.count('-i')}:v]")
        ins += ["-i", PILLAR]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M",
                    "-profile:v", "high", "-level", "4.1", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(outdir / "short.mp4")], check=True, cwd=ROOT)
    print(f"OK {outdir / 'short.mp4'} ({dur:.1f}s)")


def publish(channel, ep, video=None, only=None, yes=False, force=False):
    """Upload an APPROVED Short to YouTube and as a Reel to Instagram (needs `gh` logged in for the public link)."""
    import datetime as dt
    e = ROOT / "episodes" / channel / ep
    rel = e / "release"
    if not (rel / "APPROVED").exists():
        raise SystemExit("Not approved yet. Watch it, then run: python -m ytagents approve <channel> <episode> --by <name>")
    m = json.loads((rel / "meta.json").read_text(encoding="utf-8"))
    video = Path(video) if video else e / "output" / "short.mp4"
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    print(f"Channel: {channel}\nTitle:   {m['title']}\nPrivacy: {m.get('privacy')}\nVideo:   {video}")
    if m.get("publish_at"):
        print(f"YouTube: scheduled for {m['publish_at']} (UTC) - private until then")
    if not yes and input("Post this? [y/N] ").strip().lower() != "y":
        raise SystemExit("Cancelled.")
    done = json.loads((rel / "published.json").read_text()) if (rel / "published.json").exists() else {}
    if force and only == "youtube":
        done.pop("youtube", None)   # owner deleted the broken upload in Studio; upload again
    if only in (None, "youtube") and "youtube" not in done:
        from .youtube import YouTube
        from .config import profile
        yt = YouTube(profile(channel))
        vid = yt.upload(video, m)
        done["youtube"] = {"video_id": vid, "url": f"https://youtube.com/shorts/{vid}", "status": yt.privacy(vid),
                           "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        print(f"  YouTube: {done['youtube']['url']}")
        (rel / "published.json").write_text(json.dumps(done, indent=2, ensure_ascii=False), encoding="utf-8")
    if only in (None, "insta") and "instagram" not in done:
        from .instagram import publish_reel
        # public link for Instagram: the file on the repo's "reels" branch (pushed by Claude), else a gh release
        import urllib.request
        repo = "chaitanya7517/yt-agents"
        url = f"https://raw.githubusercontent.com/{repo}/reels/{channel}/{ep}.mp4"
        try:
            urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30)
        except Exception:
            import shutil
            if not shutil.which("gh"):
                raise SystemExit("No public video link yet. Ask Claude to put the file on the 'reels' branch.")
            tag, name = f"{channel}-{ep}", f"{ep}.mp4"
            tmp = video.parent / name
            if tmp != video:
                shutil.copyfile(video, tmp)
            if subprocess.run(["gh", "release", "view", tag, "-R", repo], capture_output=True).returncode != 0:
                subprocess.run(["gh", "release", "create", tag, "-R", repo, "--title", tag, "--notes",
                                "Public file for Instagram Reel upload", str(tmp)], check=True)
            else:
                subprocess.run(["gh", "release", "upload", tag, str(tmp), "--clobber", "-R", repo], check=True)
            url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
        print(f"  public video link: {url}")
        # optional cover: release/cover.jpg pushed to the reels branch as <channel>/<ep>_cover.jpg
        cover = None
        if (rel / "cover.jpg").exists():
            cu = f"https://raw.githubusercontent.com/{repo}/reels/{channel}/{ep}_cover.jpg"
            try:
                urllib.request.urlopen(urllib.request.Request(cu, method="HEAD"), timeout=30)
                cover = cu
            except Exception:
                print("  cover.jpg not on the reels branch - Instagram will pick a frame")
        trial = m.get("insta_trial")   # None, "MANUAL" or "SS_PERFORMANCE" (auto-share to followers if it does well)
        res = publish_reel(channel, url, m.get("insta_caption") or m["title"], cover_url=cover, trial=trial)
        done["instagram"] = {"media_id": res[0], "url": res[1]}
        if trial:
            done["instagram"]["trial"] = trial
        (rel / "published.json").write_text(json.dumps(done, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(done, indent=2, ensure_ascii=False))
    if "youtube" in done and "instagram" in done:
        from .cleanup import clean
        print("Both posted - deleting this episode's images/audio/video to keep the disk free:")
        clean(channel, ep, yes=True)
