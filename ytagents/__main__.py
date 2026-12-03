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
    ep_cmd("status", "show which steps are done")
    s = sub.add_parser("yt-login", help="one-time: get a YouTube refresh token for a channel")
    s.add_argument("channel")
    s = sub.add_parser("yt-check", help="check the YouTube token works for a channel")
    s.add_argument("channel")
    s = sub.add_parser("stats", help="Analytics: save views/likes/comments")
    s.add_argument("channel")
    s = sub.add_parser("review", help="Analytics agent: stats + comments -> learnings.md")
    s.add_argument("channel")

    a = ap.parse_args(argv)
    if a.cmd == "new-channel":
        dst = CHANNELS / a.channel
        if dst.exists():
            sys.exit(f"{dst} already exists")
        shutil.copytree(CHANNELS / "_template", dst)
        print(f"created {dst} - fill profile.yaml, style.md, voice.yaml, references.md (or ask Claude: /new-channel)")
        return
    if a.cmd == "yt-login":
        from .youtube import login
        tok = login(secret("YT_CLIENT_ID"), secret("YT_CLIENT_SECRET"))
        name = profile(a.channel).get("youtube", {}).get("token_secret", "YT_REFRESH_TOKEN")
        print(f"\nRefresh token for {a.channel} (keep it secret - do NOT paste it in chats):\n\n{name}={tok}\n\n"
              f"Add that line to .env, and add it in GitHub -> Settings -> Secrets -> Actions as {name}.")
        return
    if a.cmd == "yt-check":
        from .youtube import YouTube
        ch = YouTube(profile(a.channel)).me()
        print(f"OK: connected to '{ch['snippet']['title']}' ({ch['id']}), {ch['statistics'].get('subscriberCount')} subscribers")
        return
    if a.cmd == "stats":
        P.stats(a.channel)
        return
    if a.cmd == "review":
        P.review_channel(a.channel)
        return

    e = Episode(a.channel, a.episode)
    if a.cmd == "new-episode":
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
        P.publish(e, a.privacy)
    elif a.cmd == "status":
        status(e)
    elif a.cmd == "make":
        steps = ["images", "voice", "align", "music", "subs", "render", "thumbnail", "meta", "qa"]
        for st in steps[steps.index(a.start):]:
            print(f"== {st}")
            getattr(P, st)(e)
    else:
        getattr(P, a.cmd)(e)


if __name__ == "__main__":
    main()
