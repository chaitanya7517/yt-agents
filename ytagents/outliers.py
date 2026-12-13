"""Outlier finder: which videos beat their OWN channel's normal views.

Raw views only rank channel size. A video with 80K views on a channel whose videos usually get 5K
(16x) tells us more about the idea than 2M views on a channel that always gets 2M.

    python -m ytagents outliers <our-channel> --query "रहस्य कहानी"          # search, then check those channels
    python -m ytagents outliers <our-channel> --handle @somechannel --handle @other
    python -m ytagents outliers <our-channel> --query "..." --shorts          # Shorts only

Public data only (YouTube Data API with our channel's token). Quota: a search costs 100 units,
each channel ~3 units. Writes channels/<ch>/analytics/outliers.md (+ .json).
"""
import datetime as dt
import json
import re
import statistics

from .config import CHANNELS, profile

SHORT_MAX = 180          # seconds; YouTube Shorts can be up to 3 minutes
MIN_AGE_DAYS = 3         # younger videos have not had time to collect views: not in the baseline
MIN_VIDEOS = 4           # fewer than this and a median means nothing


def iso_seconds(d):
    """'PT1M5S' -> 65"""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def label(lift):
    if lift >= 5:
        return "huge"
    if lift >= 2:
        return "strong"
    if lift >= 1.5:
        return "mild"
    return ""


def score(videos, now=None):
    """videos: [{id,title,channel,views,seconds,published}] of ONE channel.
    Baseline = median views per format (Shorts vs long), only videos at least MIN_AGE_DAYS old.
    Returns the videos with 'lift', 'label', 'baseline', 'format'; [] if too few videos."""
    now = now or dt.datetime.now(dt.timezone.utc)
    out = []
    for fmt in ("short", "long"):
        vs = [v for v in videos if (v["seconds"] <= SHORT_MAX) == (fmt == "short")]
        old = [v for v in vs if (now - v["published"]).days >= MIN_AGE_DAYS]
        if len(old) < MIN_VIDEOS:
            continue
        base = statistics.median(v["views"] for v in old) or 1
        for v in old:
            lift = v["views"] / base
            out.append({**v, "format": fmt, "baseline": int(base), "lift": round(lift, 1), "label": label(lift)})
    return out


def _channel_videos(yt, cid, per):
    ch = yt.get("channels", part="contentDetails,snippet,statistics", id=cid)["items"]
    if not ch:
        return None, []
    ch = ch[0]
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt.get("playlistItems", part="contentDetails", maxResults=min(per, 50), playlistId=pl).get("items", [])
    ids = [i["contentDetails"]["videoId"] for i in items]
    vids = []
    for v in yt.video_stats(ids) if ids else []:
        vids.append({"id": v["id"], "title": v["snippet"]["title"], "channel": ch["snippet"]["title"],
                     "views": int(v.get("statistics", {}).get("viewCount", 0)),
                     "seconds": iso_seconds(v["contentDetails"].get("duration")),
                     "published": dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))})
    return ch, vids


def run(channel, query=None, handles=(), shorts=None, per=20, min_lift=2.0, max_channels=10, region="IN", lang="hi"):
    from .youtube import YouTube
    yt = YouTube(profile(channel))
    cids = []
    for h in handles:
        h = h if h.startswith("@") else "@" + h
        it = yt.get("channels", part="id", forHandle=h).get("items", [])
        if it:
            cids.append(it[0]["id"])
        else:
            print(f"  no channel for {h}")
    if query:
        params = dict(part="snippet", q=query, type="video", order="viewCount", maxResults=25,
                      regionCode=region, relevanceLanguage=lang)
        if shorts:
            params["videoDuration"] = "short"
        for it in yt.get("search", **params).get("items", []):
            c = it["snippet"]["channelId"]
            if c not in cids and c != yt.channel_id:
                cids.append(c)
    cids = cids[:max_channels]
    if not cids:
        raise SystemExit("Give --query or --handle.")

    rows, skipped = [], []
    for cid in cids:
        ch, vids = _channel_videos(yt, cid, per)
        sc = score(vids)
        if not sc:
            skipped.append((ch["snippet"]["title"] if ch else cid))
            continue
        rows += sc
    if shorts is not None:
        rows = [r for r in rows if (r["format"] == "short") == bool(shorts)]
    top = sorted((r for r in rows if r["lift"] >= min_lift), key=lambda r: -r["lift"])

    today = dt.date.today().isoformat()
    md = [f"# Outliers - {today}", "",
          f"Search: {query or '-'} | handles: {', '.join(handles) or '-'} | channels checked: {len(cids)}"
          f" | min lift {min_lift}x | baseline = each channel's median views per format (Shorts / long), "
          f"videos under {MIN_AGE_DAYS} days left out", ""]
    if skipped:
        md += [f"Skipped (fewer than {MIN_VIDEOS} old videos of a format): {', '.join(skipped)}", ""]
    md += ["| lift | label | views | baseline | fmt | channel | title |", "|---:|---|---:|---:|---|---|---|"]
    for r in top[:40]:
        t = r["title"].replace("|", "/")
        md.append(f"| {r['lift']}x | {r['label']} | {r['views']:,} | {r['baseline']:,} | {r['format']} | {r['channel']} | "
                  f"[{t}](https://youtu.be/{r['id']}) |")
    md += ["", "## Read me",
           "- The lift is the signal; the reason is a guess. Name the hook formula (prompts/hooks.md) of the top 5 and the",
           "  ONE thing they share, then which of them WE could make this week in our own style.",
           "- Study only: never copy their story, lines, characters or pictures."]
    out = CHANNELS / channel / "analytics"
    out.mkdir(parents=True, exist_ok=True)
    (out / "outliers.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "outliers.json").write_text(json.dumps(
        [{**r, "published": r["published"].date().isoformat()} for r in top], ensure_ascii=False, indent=1),
        encoding="utf-8")
    import sys
    text = "\n".join(md[:8 + min(len(top), 15)])
    print(text.encode(sys.stdout.encoding or "utf-8", "replace").decode(sys.stdout.encoding or "utf-8"))
    print(f"\n  saved {out / 'outliers.md'}")
    return top
