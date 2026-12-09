"""The agents' steps. Each step reads/writes files in the episode folder, so any step can be
re-run alone, skipped, or done by hand (e.g. images made in the Gemini app and dropped in images/).

Order:  research -> script -> images -> voice -> align -> music -> subs -> render -> thumbnail -> meta -> qa
        -> (human) approve -> publish -> (later) stats
"""
import datetime as dt
import json
import subprocess
from pathlib import Path

from . import audio, render as rnd, subtitles, thumbnail as th
from .config import ROOT, Episode, channel_dir

PROMPTS = ROOT / "prompts"


def prompt(name):
    return (PROMPTS / f"{name}.md").read_text(encoding="utf-8")


def channel_brief(p):
    keep = {k: v for k, v in p.items() if k not in ("style_text", "voice", "youtube")}
    learn = channel_dir(p["slug"]) / "learnings.md"
    return ("CHANNEL PROFILE:\n" + json.dumps(keep, ensure_ascii=False, indent=1)
            + "\n\nSTYLE GUIDE:\n" + p.get("style_text", "")
            + ("\n\nLEARNINGS FROM PAST VIDEOS:\n" + learn.read_text(encoding="utf-8") if learn.exists() else ""))


# ---------------- content ----------------

def research(e: Episode, topic):
    from . import llm
    p = e.profile()
    out = llm.text(prompt("research"), f"{channel_brief(p)}\n\nEPISODE TOPIC: {topic}", search=True)
    e.path("research.md").write_text(out, encoding="utf-8")
    d = e.load()
    d["topic"] = topic
    e.save(d)
    print(f"  research saved: {e.path('research.md')}")


def script(e: Episode, minutes=None):
    from . import llm
    p = e.profile()
    minutes = minutes or p.get("video", {}).get("minutes", 8)
    res = e.path("research.md").read_text(encoding="utf-8") if e.path("research.md").exists() else ""
    d = e.load()
    from . import series
    ans = llm.json_answer(prompt("script"), f"{channel_brief(p)}\n\n{series.brief(e.channel, e.slug)}\n\n"
                          f"TARGET LENGTH: {minutes} minutes "
                          f"(~{int(minutes*120)} spoken Hindi words)\nTOPIC: {d.get('topic','')}\n\nRESEARCH NOTES:\n{res}")
    d.update({k: ans[k] for k in ("title_ideas", "chapters", "overlays", "images", "shots", "thumbnail",
                                  "subscribe_badge", "end_card", "poll_card", "series") if k in ans})
    series.upsert(e.channel, e.slug, title=(ans.get("title_ideas") or [None])[0],
                  summary=(ans.get("series") or {}).get("summary"),
                  next_poll=(ans.get("series") or {}).get("next_poll"))
    d["paragraphs"] = [{"text": t} for t in ans["paragraphs"]]
    e.save(d)
    e.path("script.txt").write_text("\n\n".join(ans["paragraphs"]), encoding="utf-8")
    print(f"  script: {len(ans['paragraphs'])} paragraphs, {len(d.get('images', {}))} images, {len(d.get('shots', []))} shots")


def images(e: Episode, only=None, redo=False):
    from . import llm
    p = e.profile()
    d = e.load()
    prefix = p.get("image_style", "")
    keys = list(d["images"])
    anchor = None
    for k in keys:
        out = e.path("images", f"{k}.png")
        if only and k not in only:
            continue
        if out.exists() and not redo:
            anchor = anchor or out
            continue
        print(f"  image {k} ...", flush=True)
        refs = [anchor] if anchor and p.get("use_style_anchor", True) else []
        llm.image(f"{prefix} Scene: {d['images'][k]}", out, refs=refs)
        anchor = anchor or out
    print("  images ready")


def voice(e: Episode):
    from . import voice as v
    p = e.profile()
    raw = e.path("audio", "voice_raw.wav")
    if not raw.exists():
        v.make_voice(e.path("script.txt").read_text(encoding="utf-8"), p.get("voice", {}), raw)
    d = e.load()
    audio.mute(raw, e.path("audio", "voice.wav"), d.get("mutes", []))
    print("  voice ready (listen to audio/voice.wav; add bad spots to 'mutes' in episode.json and re-run voice)")


def align(e: Episode):
    d = e.load()
    times = audio.align_paragraphs([x["text"] for x in d["paragraphs"]], e.path("audio", "voice.wav"))
    for x, (t0, t1) in zip(d["paragraphs"], times):
        x["t0"], x["t1"] = t0, t1
    # chapters given by paragraph index get real times
    for c in d.get("chapters", []):
        if "para" in c:
            c["t"] = d["paragraphs"][c["para"]]["t0"]
    for o in d.get("overlays", []):
        if "para" in o:
            o["t"] = d["paragraphs"][o["para"]]["t0"] + o.get("offset", 0)
    total = audio.duration(e.path("audio", "voice.wav"))
    d.setdefault("end_card", {"text": "लाइक · शेयर · सब्सक्राइब"})
    d["end_card"].setdefault("t", round(total - 8, 2))
    for key in ("subscribe_badge", "poll_card"):
        b = d.get(key)
        if b and "para" in b:
            b["t"] = d["paragraphs"][b["para"]]["t0"]
    if d.get("subscribe_badge") and "t" not in d["subscribe_badge"]:
        d["subscribe_badge"]["t"] = round(total * 0.55, 2)
    d["duration"] = total
    e.save(d)
    print(f"  aligned {len(times)} paragraphs over {total:.1f}s")


def music(e: Episode):
    p = e.profile()
    m = p.get("music", {})
    voice_wav = e.path("audio", "voice.wav")
    track = e.path("audio", "music.wav")
    if m.get("enabled") is False:  # owner choice: narration only, no background music
        audio.voice_only(voice_wav, e.path("audio", "mix.wav"), m.get("loudness", -15))
        print("  audio ready (voice only, no music)")
        return
    if m.get("file"):
        track = ROOT / m["file"]
    elif not track.exists() and not m.get("tanpura", True):
        raise SystemExit(f"No music file: put a track at {track} (tanpura is off for this channel)")
    elif not track.exists():
        audio.tanpura(track, audio.duration(voice_wav) + 3, sa=m.get("sa", 130.81), step=m.get("step", 1.15))
    audio.mix(voice_wav, track, e.path("audio", "mix.wav"), m.get("volume", 0.22), m.get("loudness", -15))
    print("  mixed audio ready")


def subs(e: Episode):
    p = e.profile()
    e.path("build", "subs.ass").write_text(subtitles.build(e.load(), p.get("subtitles")), encoding="utf-8")
    print("  subtitles ready")


def render(e: Episode, force=False):
    p = e.profile()
    out = e.path("output", f"{e.slug}.mp4")
    d = e.load()
    cta = d.get("cta")
    base = e.path("build", "base.mp4") if cta else out
    rnd.render(e, p, e.path("audio", "mix.wav"), e.path("build", "subs.ass"), base, force=force)
    if cta:
        from . import cta as ctamod
        brand = e.profile().get("brand", {})
        logo = channel_dir(e.channel) / brand.get("logo", "brand/logo_800.jpg")
        name = p.get("name", e.channel)
        handle = p.get("youtube", {}).get("handle", "")
        layers = []
        if cta.get("subscribe_t") is not None:
            ctamod.subscribe_frames(e.path("build", "cta_sub"), logo, name, handle, dur=cta.get("subscribe_dur", 10))
            layers.append((e.path("build", "cta_sub"), cta["subscribe_t"]))
        if cta.get("end_t") is not None:
            ctamod.end_frames(e.path("build", "cta_end"), logo, name, handle, ROOT / cta["end_thumb"],
                              cta.get("end_label", "पिछला एपिसोड देखिए"), dur=cta.get("end_dur", 9))
            layers.append((e.path("build", "cta_end"), cta["end_t"]))
        ctamod.overlay(base, out, layers, crf=p.get("video", {}).get("crf", 23))
        print(f"  call-to-action overlays added: {out}")


def thumbnail(e: Episode):
    d = e.load()
    t = d.get("thumbnail")
    if not t:
        raise SystemExit("Add a 'thumbnail' block to episode.json (image, lines, side) - the Thumbnail agent writes it.")
    variants = t if isinstance(t, list) else [t]
    outs = []
    for i, v in enumerate(variants):
        out = e.path("release", f"thumbnail_{chr(65+i)}.jpg")
        if v.get("tiles"):  # collage style
            from . import collage
            collage.make(e.path("images"), v["image"], tuple(v.get("focus", (0.5, 0.4))),
                         [(t[0], t[1], tuple(t[2]) if len(t) > 2 else (0.5, 0.5)) for t in v["tiles"]],
                         v["lines"][0], v["lines"][1] if len(v["lines"]) > 1 else "", str(out), badge=v.get("badge", ""))
            outs.append(out)
            continue
        th.make(e.path("images", f"{v['image']}.png"), v["lines"], out, side=v.get("side", "left"),
                badge=v.get("badge"), zoom=v.get("zoom", 1.0), focus=tuple(v.get("focus", (0.5, 0.5))),
                banner=v.get("banner"), arrow=v.get("arrow"), sizes=v.get("sizes"))
        outs.append(out)
    chosen = d.get("thumbnail_choice", "A")
    subprocess.run(["cp", str(e.path("release", f"thumbnail_{chosen}.jpg")), str(e.path("release", "thumbnail.jpg"))], check=True)
    print(f"  thumbnails: {', '.join(o.name for o in outs)} (using {chosen})")


def _mmss(t):
    t = int(t)
    return f"{t//60}:{t%60:02d}"


def meta(e: Episode):
    p = e.profile()
    d = e.load()
    m = d.get("meta", {})
    chap = sorted(d.get("chapters", []), key=lambda c: c["t"])
    if chap and chap[0]["t"] > 0:
        chap = [{"t": 0, "title": p.get("intro_chapter", "शुरुआत")}] + chap
    lines = [f"{_mmss(c['t'])} {c['title']}" for c in chap]
    desc = m.get("description", "").strip()
    if len(lines) >= 3:
        desc += "\n\n⏱️ अध्याय\n" + "\n".join(lines)
    poll = (d.get("series") or {}).get("next_poll")
    if poll and poll.get("options"):
        from .series import poll_text
        desc += "\n\n🗳️ " + poll_text(poll)
    footer = p.get("description_footer", "").strip()
    if footer:
        desc += "\n\n" + footer
    tags = list(dict.fromkeys(m.get("tags", []) + p.get("default_tags", [])))
    while len(",".join(tags)) > 480:
        tags.pop()
    out = {"title": m.get("title") or (d.get("title_ideas") or [e.slug])[0],
           "description": desc, "tags": tags,
           "category_id": p.get("youtube", {}).get("category_id", 27),
           "language": p.get("language", "hi"),
           "made_for_kids": p.get("made_for_kids", False),
           "contains_synthetic_media": m.get("contains_synthetic_media", p.get("contains_synthetic_media", False)),
           "privacy": m.get("privacy", "private"),
           "publish_at": m.get("publish_at")}
    (e.path("release", "meta.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  meta ready: {out['title']}")
    return out


# ---------------- quality ----------------

def qa(e: Episode):
    d = e.load()
    video = e.path("output", f"{e.slug}.mp4")
    problems, notes = [], []
    if not video.exists():
        raise SystemExit("No video yet - run render first.")
    vd = audio.duration(video)
    ad = audio.duration(e.path("audio", "mix.wav"))
    notes.append(f"video {vd:.1f}s, audio {ad:.1f}s")
    if abs(vd - ad) > 1.0:
        problems.append(f"video and audio length differ ({vd:.1f}s vs {ad:.1f}s)")
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    try:
        lufs = float(err.rsplit("I:", 1)[1].split("LUFS")[0])
        notes.append(f"loudness {lufs:.1f} LUFS (YouTube target about -14)")
        if not -17.5 <= lufs <= -12:
            problems.append(f"loudness {lufs:.1f} LUFS is outside -17.5..-12")
    except (IndexError, ValueError):
        problems.append("could not measure loudness")
    bl = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "blackdetect=d=1.5:pix_th=0.08",
                         "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = [l for l in bl.splitlines() if "black_start" in l]
    if blacks:
        problems.append(f"{len(blacks)} black stretch(es) longer than 1.5s")
    for i, x in enumerate(d.get("paragraphs", [])):
        if "t0" in x and x["t1"] - x["t0"] > 0 and len(x["text"]) / max(x["t1"] - x["t0"], 0.1) > 25:
            problems.append(f"paragraph {i} subtitles very fast - check its timing")
    used = {s["img"] for s in d.get("shots", [])}
    unused = set(d.get("images", {})) - used
    if unused:
        notes.append("images not used: " + ", ".join(sorted(unused)))
    # contact sheet for a human / vision-model look
    fdir = e.path("build", "qa")
    fdir.mkdir(exist_ok=True)
    times = [vd * (i + 0.5) / 16 for i in range(16)]
    for k, f in enumerate(rnd.frames(video, times, fdir, 480)):  # numbered names: Windows ffmpeg has no glob input
        f.replace(fdir / f"q_{k:02d}.jpg")
    sheet = e.path("build", "qa_sheet.jpg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(fdir / "q_%02d.jpg"),
                    "-vf", "tile=4x4:padding=6", "-frames:v", "1", str(sheet)], check=True)
    rep = [f"# QA report - {e.slug}", f"_{dt.datetime.now():%Y-%m-%d %H:%M}_", "",
           "## Problems" if problems else "## Problems\nNone found by the automatic checks.",
           *[f"- {x}" for x in problems], "", "## Notes", *[f"- {x}" for x in notes], "",
           f"Contact sheet: build/qa_sheet.jpg - open it and look at every frame before approving.", "",
           "## Human checklist before `approve`",
           "- [ ] Watched the first 30 seconds and 3 random minutes", "- [ ] No wrong facts / names",
           "- [ ] Voice has no glitches", "- [ ] Thumbnail text readable on a phone", "- [ ] Title is honest (no clickbait lies)"]
    e.path("review.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[:8 + len(problems) + len(notes)]))
    return not problems


def approve(e: Episode, who):
    e.path("release", "APPROVED").write_text(f"approved by {who} at {dt.datetime.now().isoformat(timespec='minutes')}\n")
    print("  approved - publish is now allowed")


# ---------------- publish & analytics ----------------

def poll_comment(e: Episode):
    """Post the next-episode poll as a comment (pin it by hand in Studio - the API cannot pin)."""
    from .series import poll_text
    from .youtube import YouTube
    d = e.load()
    poll = (d.get("series") or {}).get("next_poll")
    vid = (d.get("youtube") or {}).get("video_id")
    if not poll or not vid:
        raise SystemExit("Need series.next_poll in episode.json and a published video.")
    cid = YouTube(e.profile()).post_comment(vid, "🗳️ " + poll_text(poll))
    print(f"  poll comment posted ({cid}). Pin it: YouTube Studio -> Comments -> ⋮ -> Pin")


def publish(e: Episode, privacy=None, video=None, with_poll=True):
    from .youtube import YouTube
    if not e.path("release", "APPROVED").exists():
        raise SystemExit("Not approved yet. A human must watch it, then run: python -m ytagents approve <channel> <episode> --by <name>")
    m = json.loads(e.path("release", "meta.json").read_text(encoding="utf-8"))
    if privacy:
        m["privacy"] = privacy
    yt = YouTube(e.profile())
    video = Path(video) if video else e.path("output", f"{e.slug}.mp4")
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    vid = yt.upload(video, m)
    thumb = e.path("release", "thumbnail.jpg")
    if thumb.exists():
        yt.set_thumbnail(vid, thumb)
    st = yt.privacy(vid)
    info = {"video_id": vid, "url": f"https://youtu.be/{vid}", "status": st,
            "published_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    e.path("release", "published.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    d = e.load()
    d["youtube"] = info
    e.save(d)
    from .series import record_publish
    record_publish(e, info, m)
    if with_poll and (d.get("series") or {}).get("next_poll"):
        try:
            poll_comment(e)
        except SystemExit as err:
            print(f"  poll comment skipped: {err}")
    print(f"  {info['url']}  privacy={st and st.get('privacyStatus')}")
    if m.get("privacy") == "public" and st and st.get("privacyStatus") != "public" and not m.get("publish_at"):
        print("  WARNING: asked for public but YouTube shows private - your API project may be unaudited.")
    return info


def stats(channel):
    from .youtube import YouTube
    from .config import profile
    p = profile(channel)
    yt = YouTube(p)
    ch = yt.me()
    items = yt.uploads()
    ids = [i["contentDetails"]["videoId"] for i in items]
    vids = yt.video_stats(ids) if ids else []
    adir = channel_dir(channel) / "analytics"
    adir.mkdir(exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    rows = []
    for v in vids:
        s = v["statistics"]
        r = {"time_utc": now, "video_id": v["id"], "title": v["snippet"]["title"],
             "published": v["snippet"]["publishedAt"][:10], "views": int(s.get("viewCount", 0)),
             "likes": int(s.get("likeCount", 0)), "comments": int(s.get("commentCount", 0))}
        r.update({k: v2 for k, v2 in yt.retention(v["id"]).items() if k != "views"})
        rows.append(r)
    import csv
    path = adir / "video_stats.csv"
    new = not path.exists()
    fields = ["time_utc", "video_id", "title", "published", "views", "likes", "comments",
              "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage", "subscribersGained"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerows(rows)
    comments = {v["id"]: yt.comments(v["id"], 50) for v in vids[:10]}
    (adir / "latest_comments.json").write_text(json.dumps(comments, ensure_ascii=False, indent=1), encoding="utf-8")
    st = ch["statistics"]
    summary = (f"{ch['snippet']['title']} - {now} UTC\nsubscribers {st.get('subscriberCount')} | views {st.get('viewCount')} "
               f"| videos {st.get('videoCount')}\n" + "\n".join(
                   f"  {r['views']:>7} views {r['likes']:>5} likes {r['comments']:>4} comments "
                   f"{r.get('averageViewPercentage', '-')}% watched  {r['title'][:60]}" for r in rows))
    (adir / "latest_summary.txt").write_text(summary, encoding="utf-8")
    print(summary)
    return rows, comments, summary


def review_channel(channel):
    """Analytics agent: read stats + comments and write concrete lessons into learnings.md."""
    from . import llm
    from .config import profile
    rows, comments, summary = stats(channel)
    from .series import update_votes
    from .youtube import YouTube
    p = profile(channel)
    prev = update_votes(channel, YouTube(p))
    if prev:
        summary += f"\nPOLL from Ep {prev['number']}: {prev['next_poll']['options']} votes {prev['next_poll'].get('votes')}"
    ans = llm.text(prompt("analytics"), f"{channel_brief(p)}\n\nSTATS:\n{summary}\n\nCOMMENTS:\n"
                   + json.dumps(comments, ensure_ascii=False)[:30000])
    path = channel_dir(channel) / "learnings.md"
    old = path.read_text(encoding="utf-8") if path.exists() else "# Learnings\n"
    path.write_text(old.rstrip() + f"\n\n## Review {dt.date.today()}\n{ans.strip()}\n", encoding="utf-8")
    print(f"  learnings updated: {path}")
