import os
"""Editor tool: turns still images + shot list + audio + subtitles into the final MP4.

Each shot = one image with slow camera motion (Ken Burns). Shots are rendered one by one,
joined in small groups with crossfades (joining 80+ inputs at once runs out of memory),
then the groups are joined and the subtitles + mixed audio are added.

Shot motion: "in", "out", "panr", "panl", or "c:x,y,zoom" (slow push-in towards point x,y; 0-1).
"""
import json
import subprocess

from .audio import duration


def shot_times(ep):
    """Absolute start time for every shot. A shot can give "t" (seconds) or "para" (+ optional "offset")."""
    paras = ep["paragraphs"]
    out = []
    for s in ep["shots"]:
        if "t" in s:
            t = s["t"]
        else:
            p = paras[s["para"]]
            t = p["t0"] + s.get("offset", 0.0)
        out.append(round(t, 3))
    if out and out[0] > 0:
        out[0] = 0.0
    if out != sorted(out):
        raise SystemExit("Shots are not in time order - fix episode.json")
    return out


def _motion(m, n):
    c, mid = "x='iw/2-(iw/zoom/2)'", "y='ih/2-(ih/zoom/2)'"
    if m == "in":
        return f"zoom='1.0+0.12*on/{n}'", c, mid
    if m == "out":
        return f"zoom='1.14-0.12*on/{n}'", c, mid
    if m == "panr":
        return "zoom='1.18'", f"x='(iw-iw/zoom)*(0.05+0.9*on/{n})'", "y='(ih-ih/zoom)*0.45'"
    if m == "panl":
        return "zoom='1.18'", f"x='(iw-iw/zoom)*(0.95-0.9*on/{n})'", "y='(ih-ih/zoom)*0.45'"
    px, py, z = map(float, m[2:].split(","))
    return (f"zoom='{z}+0.12*on/{n}'",
            f"x='max(0,min(iw-iw/zoom,iw*{px}-iw/zoom/2))'",
            f"y='max(0,min(ih-ih/zoom,ih*{py}-ih/zoom/2))'")


def run(cmd):
    subprocess.run(cmd, check=True)


def _living_job(img, out, seconds, opts):
    import cv2
    from . import living
    cv2.setNumThreads(2)
    living.render(img, out, seconds, **opts)


def render(episode, profile, audio_path, ass_path, out_path, force=False, chunk=10):
    ep = episode.load()
    vid = profile.get("video", {})
    fps, X = vid.get("fps", 25), vid.get("crossfade", 0.6)
    vignette = vid.get("vignette", True)
    total = duration(audio_path)
    times = shot_times(ep)
    shots = ep["shots"]
    build = episode.path("build")
    stamp_file = build / "clips.json"
    old = json.loads(stamp_file.read_text()) if stamp_file.exists() else {}
    new = {}
    durs, jobs = [], []
    for i, s in enumerate(shots):
        end = times[i + 1] if i + 1 < len(shots) else total
        durs.append(end - times[i])
        d = end - times[i] + (X if i + 1 < len(shots) else 0)
        n = int(round(d * fps))
        if s.get("video"):
            src = episode.path("clips", s["video"])
            if not src.exists():
                raise SystemExit(f"Missing motion clip {src.name} (shot {i}).")
            key = f"V|{s['video']}|{n}|{src.stat().st_mtime_ns}|{fps}|{vignette}"
            out = build / f"c{i:03d}.mp4"
            new[str(i)] = key
            if out.exists() and old.get(str(i)) == key and not force:
                continue
            L = duration(src)
            k = max(1.0, min(1.35, (n / fps) / max(L, 0.1)))  # gently slow down short clips, then hold last frame
            vf = (f"crop=iw*0.90:ih*0.86:iw*0.05:ih*0.07,scale=1920:1080,setsar=1,setpts={k:.4f}*PTS,fps={fps},"
                  f"tpad=stop_mode=clone:stop_duration=30," + ("vignette=PI/5," if vignette else "") + "format=yuv420p")
            run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-an", "-vf", vf, "-frames:v", str(n),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", str(out)])
            print(f"  clip {i+1}/{len(shots)} (motion)", flush=True)
            continue
        img = episode.path("images", f"{s['img']}.png")
        if not img.exists():
            if os.environ.get("YTA_PARTIAL"):        # pre-render the clips we can while images are still coming
                print(f"  skip shot {i} (no {img.name} yet)", flush=True)
                continue
            raise SystemExit(f"Missing image {img.name} (shot {i}). Run the images step first.")
        if s.get("living", vid.get("style") == "living"):
            # "living painting": depth parallax, water ripples, fireflies, twinkling stars, swaying grass
            opts = {k: s[k] for k in ("fireflies", "water_amp", "sway_amp", "push", "parallax", "energy", "embers", "focus", "keep") if k in s}
            for k in ("energy", "embers", "fireflies", "water_amp", "keep"):
                if k not in opts and f"living_{k}" in vid:
                    opts[k] = vid[f"living_{k}"]
            key = f"L|{s['img']}|{n}|{img.stat().st_mtime_ns}|{fps}|{vignette}|{sorted(opts.items())}"
            out = build / f"c{i:03d}.mp4"
            new[str(i)] = key
            if out.exists() and old.get(str(i)) == key and not force:
                continue
            jobs.append((i, str(img), str(out), n / fps, dict(seed=i + 1, fps=fps, frames=n, vignette=vignette,
                                                              preset="veryfast", crf=19, **opts)))
            continue
        key = f"{s['img']}|{s['motion']}|{n}|{img.stat().st_mtime_ns}|{fps}|{vignette}"
        out = build / f"c{i:03d}.mp4"
        new[str(i)] = key
        if out.exists() and old.get(str(i)) == key and not force:
            continue
        z, x, y = _motion(s["motion"], n)
        vf = (f"crop=iw*0.94:ih*0.94:0:0,scale=2880:1620,zoompan={z}:{x}:{y}:d={n}:s=1920x1080:fps={fps},"
              + ("vignette=PI/5," if vignette else "") + "format=yuv420p")
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img), "-vf", vf, "-frames:v", str(n),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", str(out)])
        print(f"  clip {i+1}/{len(shots)}", flush=True)
    if jobs:  # living shots are slow (7x real time each) -> several at once
        from concurrent.futures import ProcessPoolExecutor, as_completed
        workers = int(os.environ.get("YTA_JOBS", max(1, (os.cpu_count() or 2) // 2)))
        with ProcessPoolExecutor(workers) as ex:
            todo = {ex.submit(_living_job, *j[1:]): j[0] for j in jobs}
            for k, f in enumerate(as_completed(todo), 1):
                f.result()
                old[str(todo[f])] = new[str(todo[f])]
                stamp_file.write_text(json.dumps(old))   # a stopped render continues where it was
                print(f"  living clip {k}/{len(jobs)} (shot {todo[f]})", flush=True)
    stamp_file.write_text(json.dumps({**old, **new}))
    if os.environ.get("YTA_PARTIAL"):
        raise SystemExit("partial clip pass done")

    # join in groups
    groups = []
    for k in range(0, len(shots), chunk):
        idx = list(range(k, min(k + chunk, len(shots))))
        out = build / f"g{k:03d}.mp4"
        if len(idx) == 1:
            run(["cp", str(build / f"c{idx[0]:03d}.mp4"), str(out)])
        else:
            inputs = sum([["-i", str(build / f"c{i:03d}.mp4")] for i in idx], [])
            fc, prev, off = "", "[0:v]", 0.0
            for j in range(1, len(idx)):
                off += durs[idx[j - 1]]
                lab = "[out]" if j == len(idx) - 1 else f"[v{j}]"
                fc += f"{prev}[{j}:v]xfade=transition=fade:duration={X}:offset={off:.3f}{lab};"
                prev = lab
            run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc.rstrip(";"), "-map", "[out]",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)])
        groups.append((out, sum(durs[i] for i in idx)))
        print(f"  group {k//chunk + 1}/{(len(shots)+chunk-1)//chunk}", flush=True)

    # final
    inputs = sum([["-i", str(g)] for g, _ in groups], [])
    fc, prev, off = "", "[0:v]", 0.0
    for j in range(1, len(groups)):
        off += groups[j - 1][1]
        fc += f"{prev}[{j}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{j}];"
        prev = f"[v{j}]"
    ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
    fc += (f"{prev}fade=t=in:st=0:d=0.8,fade=t=out:st={total-1.2:.2f}:d=1.2,"
           f"ass='{ass}':fontsdir='{_fontsdir()}':shaping=complex[vout]")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-i", str(audio_path), "-filter_complex", fc,
         "-map", "[vout]", "-map", f"{len(groups)}:a", "-c:v", "libx264", "-preset", vid.get("preset", "medium"),
         "-crf", str(vid.get("crf", 23)), "-maxrate", "6M", "-bufsize", "12M",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out_path)])
    print(f"  final video: {out_path}")
    return out_path


def _fontsdir():
    from .config import FONTS
    return str(FONTS).replace("\\", "/").replace(":", "\\:")


def frames(video, times, out_dir, width=640):
    """Grab still frames for QA / contact sheets."""
    paths = []
    for t in times:
        p = out_dir / f"f_{t:07.2f}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
             "-vf", f"scale={width}:-2", str(p)])
        paths.append(p)
    return paths
