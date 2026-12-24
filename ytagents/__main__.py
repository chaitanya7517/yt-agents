"""Command line for the agents.  Run:  python -m ytagents --help

Typical episode:
  python -m ytagents new-episode old-india ep02-shaadi-1850 --topic "1850 में गाँव की शादी कैसे होती थी"
  python -m ytagents make old-india ep02-shaadi-1850          # images -> voice -> ... -> qa
  python -m ytagents approve old-india ep02-shaadi-1850 --by Chaitanya
  python -m ytagents publish old-india ep02-shaadi-1850 --privacy public
"""
import argparse
import shutil
import sys

from . import pipeline as P
from .config import CHANNELS, Episode, profile, secret


def set_env(path, values):
    """Add or replace KEY=VALUE lines in .env without printing secrets."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    for k, v in values.items():
        lines = [l for l in lines if not l.startswith(k + "=")] + [f"{k}={v}"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def status(e):
    marks = [("research.md", "research"), ("script.txt", "script"), ("audio/voice.wav", "voice"),
             ("audio/mix.wav", "music+mix"), ("build/subs.ass", "subtitles"), (f"output/{e.slug}.mp4", "video"),
             ("release/thumbnail.jpg", "thumbnail"), ("release/meta.json", "meta"), ("review.md", "qa"),
             ("release/APPROVED", "approved"), ("release/published.json", "published")]
    d = e.load()
    imgs = d.get("images", {})
    have = sum(e.path("images", f"{k}.png").exists() for k in imgs)
    print(f"{e.channel}/{e.slug}")
    for f, name in marks:
        print(f"  [{'x' if e.path(f).exists() else ' '}] {name}")
        if name == "script":
            print(f"  [{'x' if imgs and have == len(imgs) else ' '}] images {have}/{len(imgs)}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ytagents", description="YouTube video agents")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def ep_cmd(name, help_):
        s = sub.add_parser(name, help=help_)
        s.add_argument("channel")
        s.add_argument("episode")
        return s

    s = sub.add_parser("new-channel", help="copy the channel template to channels/<slug>")
    s.add_argument("channel")
    s = ep_cmd("new-episode", "Research + Script agents for a new topic")
    s.add_argument("--topic", required=True)
    s.add_argument("--minutes", type=float)
    s = ep_cmd("research", "Research agent (Gemini + Google Search)")
    s.add_argument("--topic", required=True)
    s = ep_cmd("script", "Script agent")
    s.add_argument("--minutes", type=float)
    s = ep_cmd("images", "Image agent (Gemini image API); skips images that exist")
    s.add_argument("--only", nargs="*")
    s.add_argument("--redo", action="store_true")
    ep_cmd("voice", "Voice agent (Sarvam TTS) + mutes")
    ep_cmd("align", "time every paragraph from the voice")
    ep_cmd("music", "background music + final audio mix")
    ep_cmd("subs", "subtitles / title / chapter cards")
    s = ep_cmd("render", "Editor agent: final MP4")
    s.add_argument("--force", action="store_true")
    ep_cmd("thumbnail", "Thumbnail agent: make thumbnail variants")
    ep_cmd("meta", "title / description with chapters / tags")
    ep_cmd("qa", "QA agent: automatic checks + contact sheet + review.md")
    s = ep_cmd("make", "run images -> voice -> align -> music -> subs -> render -> thumbnail -> meta -> qa")
    s.add_argument("--from", dest="start", default="images")
    s = ep_cmd("approve", "human approval (required before publish)")
    s.add_argument("--by", required=True)
    s = ep_cmd("publish", "Publisher agent: upload to YouTube")
    s.add_argument("--privacy", choices=["private", "unlisted", "public"])
    s.add_argument("--video", help="mp4 to upload if it is not in output/ (e.g. a copy in Downloads)")
    ep_cmd("status", "show which steps are done")
    s = sub.add_parser("yt-login", help="one-time: get a YouTube refresh token for a channel")
    s.add_argument("channel")
    s = sub.add_parser("import-client", help="copy client id/secret from the downloaded client_secret_*.json into .env")
    s.add_argument("json_path", nargs="?", help="default: newest client_secret_*.json in your Downloads folder")
    s = sub.add_parser("connect", help="ONE command to connect a channel to YouTube (client + login + check + save ids)")
    s.add_argument("channel")
    s.add_argument("--force", action="store_true", help="sign in again even if a token works")
    s.add_argument("--client-json", help="path of client_secret_*.json (default: newest in Downloads)")
    s = sub.add_parser("insta-connect", help="ONE command to connect a channel's Instagram (paste token once, hidden)")
    s.add_argument("channel")
    s = sub.add_parser("insta-check", help="check the Instagram token works for a channel")
    s.add_argument("channel")
    s = sub.add_parser("short", help="build a vertical 9:16 Short/Reel from short.json + voice + images")
    s.add_argument("channel"); s.add_argument("episode"); s.add_argument("--redo", action="store_true")
    s = sub.add_parser("publish-short", help="post an APPROVED Short to YouTube + Instagram Reel")
    s.add_argument("channel"); s.add_argument("episode"); s.add_argument("--video"); s.add_argument("--only", choices=["youtube", "insta"])
    s.add_argument("--yes", action="store_true", help="no question (for a scheduled run the owner set up)")
    s.add_argument("--force", action="store_true", help="with --only youtube: upload again after deleting the old one")
    s = sub.add_parser("clean-posted", help="free disk: delete images/audio/video of episodes already posted (dry run without --yes)")
    s.add_argument("channel", nargs="?"); s.add_argument("episode", nargs="?")
    s.add_argument("--yes", action="store_true", help="really delete (without it: only list)")
    s.add_argument("--now", action="store_true", help="with an episode: clean it even if one platform is still waiting")
    s = sub.add_parser("insta-stats", help="recent Instagram posts with views/likes/comments/saves/shares")
    s.add_argument("channel")
    s = ep_cmd("publish-insta", "publish the episode's video as an Instagram Reel (needs a public video URL)")
    s.add_argument("--video-url", required=True, help="public https URL of the mp4 (Instagram downloads it)")
    s.add_argument("--caption-file", help="text file with the caption (default: title + description from release/meta.json)")
    s = sub.add_parser("yt-check", help="check the YouTube token works for a channel")
    s.add_argument("channel")
    sub.add_parser("gpt-check", help="check the Azure OpenAI key + model (GPT_MODEL, default gpt-6.2-astra) work")
    s = sub.add_parser("series", help="Series tracker: what was in the last episode, what was promised, poll votes")
    s.add_argument("channel")
    s.add_argument("--count-votes", action="store_true", help="read comments on the last episode and count 1/2 votes")
    ep_cmd("poll-comment", "post the next-episode poll as a comment on the published video")
    s = ep_cmd("set-thumbnail", "replace the thumbnail of the already-published video")
    s.add_argument("image", nargs="?", help="image file (default release/thumbnail.jpg)")
    s = sub.add_parser("inbox", help="auto-save Gemini images/audio from Downloads into the episode folder")
    i = s.add_subparsers(dest="action", required=True)
    t = i.add_parser("start", help="new current episode of a channel: empties that channel's inbox")
    t.add_argument("channel"); t.add_argument("episode")
    t.add_argument("--since-hours", type=float, default=0, help="also take files downloaded in the last N hours")
    i.add_parser("watch", help="keep saving new downloads until you close it")
    i.add_parser("collect", help="save what is in Downloads now, once")
    i.add_parser("status", help="which images/audio arrived, which are missing")
    s = sub.add_parser("stats", help="Analytics: save views/likes/comments")
    s.add_argument("channel")
    s = sub.add_parser("review", help="Analytics agent: stats + comments -> learnings.md")
    s.add_argument("channel")
    s = sub.add_parser("keywords", help="Research: real search phrases from YouTube search suggestions")
    s.add_argument("channel"); s.add_argument("--seed", action="append", required=True); s.add_argument("--hl", default="hi")
    s = sub.add_parser("ypp", help="Analytics: distance to the YouTube Partner Program")
    s.add_argument("channel")
    s = sub.add_parser("outliers", help="Research: videos that beat their own channel's median views (lift)")
    s.add_argument("channel", help="our channel (its token is used for the API)")
    s.add_argument("--query", help="YouTube search; the channels found are checked")
    s.add_argument("--handle", action="append", default=[], help="@handle of a channel to check (repeatable)")
    fmt = s.add_mutually_exclusive_group()
    fmt.add_argument("--shorts", dest="shorts", action="store_true", default=None, help="Shorts only")
    fmt.add_argument("--long", dest="shorts", action="store_false", help="long videos only")
    s.add_argument("--per", type=int, default=20, help="recent videos per channel (max 50)")
    s.add_argument("--min-lift", type=float, default=2.0)

    a = ap.parse_args(argv)
    if a.cmd == "new-channel":
        dst = CHANNELS / a.channel
        if dst.exists():
            sys.exit(f"{dst} already exists")
        shutil.copytree(CHANNELS / "_template", dst)
        print(f"created {dst} - fill profile.yaml, style.md, voice.yaml, references.md (or ask Claude: /new-channel)")
        return
    if a.cmd == "insta-connect":
        from .instagram import connect as ig_connect
        ig_connect(a.channel)
        return
    if a.cmd == "publish-short":
        from .shorts import publish as publish_short
        publish_short(a.channel, a.episode, video=a.video, only=a.only, yes=a.yes, force=a.force)
        return
    if a.cmd == "clean-posted":
        from .cleanup import clean
        clean(a.channel, a.episode, yes=a.yes, now=a.now)
        return
    if a.cmd == "short":
        from .shorts import build as build_short
        build_short(a.channel, a.episode, redo=a.redo)
        return
    if a.cmd == "insta-stats":
        from .instagram import stats as ig_stats
        ig_stats(a.channel)
        return
    if a.cmd == "insta-check":
        from .instagram import check as ig_check
        ig_check(a.channel)
        return
    if a.cmd == "publish-insta":
        import json as _j
        from .instagram import publish_reel
        from .config import ROOT as _R
        rel = _R / "episodes" / a.channel / a.episode / "release"
        if not (rel / "APPROVED").exists():
            sys.exit("Not approved yet. A human must watch it, then run: python -m ytagents approve <channel> <episode> --by <name>")
        if a.caption_file:
            cap = open(a.caption_file, encoding="utf-8").read()
        else:
            m = _j.load(open(rel / "meta.json", encoding="utf-8"))
            cap = m.get("insta_caption") or (m["title"] + "\n\n" + m.get("description", ""))
        ans = input(f"Publish Reel to Instagram for '{a.channel}'? (y/N) ").strip().lower()
        if ans != "y":
            print("cancelled"); return
        publish_reel(a.channel, a.video_url, cap[:2200])
        return
    if a.cmd == "connect":
        from .connect import connect
        connect(a.channel, a.force, a.client_json)
        return
    if a.cmd == "import-client":
        import glob, json, os
        from .config import ROOT
        path = a.json_path or max(glob.glob(os.path.expanduser("~/Downloads/client_secret_*.json")), key=os.path.getmtime, default=None)
        if not path:
            sys.exit("No client_secret_*.json found in Downloads - pass its path.")
        j = json.load(open(path))
        c = j.get("installed") or j.get("web")
        set_env(ROOT / ".env", {"YT_CLIENT_ID": c["client_id"], "YT_CLIENT_SECRET": c["client_secret"]})
        print(f"Saved YT_CLIENT_ID and YT_CLIENT_SECRET from {os.path.basename(path)} into .env")
        return
    if a.cmd == "yt-login":
        from .youtube import login
        from .config import ROOT
        tok = login(secret("YT_CLIENT_ID"), secret("YT_CLIENT_SECRET"))
        if not tok:
            sys.exit("Google gave no refresh token. Remove the app at myaccount.google.com/permissions and run yt-login again.")
        name = profile(a.channel).get("youtube", {}).get("token_secret", "YT_REFRESH_TOKEN")
        set_env(ROOT / ".env", {name: tok})
        print(f"\nSaved {name} into .env (never paste it in chats).\n"
              f"For GitHub Actions also add it under Settings -> Secrets -> Actions with the name {name}.")
        return
    if a.cmd == "gpt-check":
        from . import gpt
        m, reply, tokens = gpt.check()
        print(f"OK: {m} at {gpt.endpoint()} replied {reply!r} ({tokens} tokens)")
        return
    if a.cmd == "yt-check":
        from .youtube import YouTube
        ch = YouTube(profile(a.channel)).me()
        print(f"OK: connected to '{ch['snippet']['title']}' ({ch['id']}), {ch['statistics'].get('subscriberCount')} subscribers")
        return
    if a.cmd == "series":
        from . import series
        if a.count_votes:
            from .youtube import YouTube
            prev = series.update_votes(a.channel, YouTube(profile(a.channel)))
            print("votes:", prev and prev["next_poll"].get("votes"))
        print(series.brief(a.channel))
        return
    if a.cmd == "inbox":
        from . import inbox
        if a.action == "start":
            inbox.start(a.channel, a.episode, a.since_hours)
        elif a.action == "watch":
            inbox.watch()
        else:
            if a.action == "collect":
                inbox.report(*inbox.collect(), set())
            inbox.status()
        return
    if a.cmd == "stats":
        P.stats(a.channel)
        return
    if a.cmd == "review":
        P.review_channel(a.channel)
        return
    if a.cmd == "keywords":
        from .growth import keywords
        keywords(a.channel, a.seed, a.hl)
        return
    if a.cmd == "ypp":
        from .growth import ypp
        ypp(a.channel)
        return
    if a.cmd == "outliers":
        from .outliers import run as outliers_run
        outliers_run(a.channel, query=a.query, handles=a.handle, shorts=a.shorts, per=a.per, min_lift=a.min_lift)
        return

    e = Episode(a.channel, a.episode)
    if a.cmd == "new-episode":
        from .inbox import start as inbox_start
        inbox_start(a.channel, a.episode)
        P.research(e, a.topic)
        P.script(e, a.minutes)
    elif a.cmd == "research":
        P.research(e, a.topic)
    elif a.cmd == "script":
        P.script(e, a.minutes)
    elif a.cmd == "images":
        P.images(e, a.only, a.redo)
    elif a.cmd == "render":
        P.render(e, a.force)
    elif a.cmd == "approve":
        P.approve(e, a.by)
    elif a.cmd == "publish":
        P.publish(e, a.privacy, a.video)
    elif a.cmd == "status":
        status(e)
    elif a.cmd == "set-thumbnail":
        import json as _j
        from pathlib import Path as _P
        from .youtube import YouTube
        info = (e.load().get("youtube") or {})
        if not info.get("video_id") and e.path("release", "published.json").exists():
            info = _j.loads(e.path("release", "published.json").read_text(encoding="utf-8"))
        if not info.get("video_id"):
            sys.exit("This episode is not published yet (no video_id).")
        img = _P(a.image) if a.image else e.path("release", "thumbnail.jpg")
        YouTube(e.profile()).set_thumbnail(info["video_id"], img)
        print(f"  thumbnail updated: {img.name} -> https://youtu.be/{info['video_id']}")
    elif a.cmd == "make":
        steps = ["images", "voice", "align", "music", "subs", "render", "thumbnail", "meta", "qa"]
        for st in steps[steps.index(a.start):]:
            print(f"== {st}")
            getattr(P, st)(e)
    else:
        getattr(P, a.cmd.replace("-", "_"))(e)


if __name__ == "__main__":
    main()
