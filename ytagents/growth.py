"""Growth helpers (idea from a public "faceless channel" prompt list, rebuilt for our pipeline):

    python -m ytagents keywords <channel> --seed "गरुड़ पुराण" --seed "मरने के बाद"
        Real search phrases from YouTube's own search suggestions (no login, no quota).
        Writes channels/<ch>/analytics/keywords.md (+ .json). Titles and captions should use these words.

    python -m ytagents ypp <channel>
        How far the channel is from the YouTube Partner Program:
        1,000 subscribers + (10M Shorts views in 90 days OR 4,000 public watch hours in 365 days).
        Writes channels/<ch>/analytics/ypp.md. Part of the weekly review.
"""
import collections
import datetime as dt
import json
import time
import urllib.parse

import requests

from .config import CHANNELS, profile

SUGGEST = "https://suggestqueries.google.com/complete/search"
# words people put after / before a topic when they search in Hindi
AFTER = ["", "क्या", "क्यों", "कैसे", "कब", "के बाद", "में", "का", "की", "के", "कितने दिन", "सच", "रहस्य"]
BEFORE = ["क्या", "क्यों", "मरने के बाद"]


def _suggest(q, hl="hi"):
    r = requests.get(SUGGEST, params={"client": "firefox", "ds": "yt", "hl": hl, "q": q}, timeout=20,
                     headers={"User-Agent": "Mozilla/5.0"})
    try:
        return r.json()[1]
    except Exception:
        return []


def keywords(channel, seeds, hl="hi"):
    """Expand each seed with question words; a phrase that comes back for many queries / near the top is stronger."""
    score, seen_for = collections.Counter(), collections.defaultdict(set)
    queries = []
    for s in seeds:
        queries += [f"{s} {a}".strip() for a in AFTER] + [f"{b} {s}" for b in BEFORE]
    for q in queries:
        for rank, phrase in enumerate(_suggest(q, hl)):
            score[phrase] += 10 - rank
            seen_for[phrase].add(q)
        time.sleep(.25)
    rows = [{"phrase": p, "score": sc, "queries": len(seen_for[p])} for p, sc in score.most_common(120)]
    out = CHANNELS / channel / "analytics"
    out.mkdir(parents=True, exist_ok=True)
    (out / "keywords.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Search keywords - {channel} ({dt.date.today()})", "",
             "From YouTube's search suggestions (what people really type). Higher score = suggested more often",
             "and nearer the top. Use the exact words in titles, the first caption line and the description.",
             f"Seeds: {', '.join(seeds)}", "", "| # | phrase | score | seen in |", "|---|---|---|---|"]
    lines += [f"| {i} | {r['phrase']} | {r['score']} | {r['queries']} |" for i, r in enumerate(rows[:80], 1)]
    (out / "keywords.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:40]))
    print(f"... written to {out / 'keywords.md'}")


def _report(yt, start, end, metrics, dims=None):
    p = {"ids": "channel==MINE", "startDate": start, "endDate": end, "metrics": metrics}
    if dims:
        p["dimensions"] = dims
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=yt.h(), params=p, timeout=60)
    if r.status_code >= 400:
        raise SystemExit(f"Analytics API error {r.status_code}: {r.text[:300]}")
    j = r.json()
    return [dict(zip([c["name"] for c in j["columnHeaders"]], row)) for row in j.get("rows", [])]


def ypp(channel):
    from .youtube import YouTube
    yt = YouTube(profile(channel))
    subs = int(yt.me()["statistics"].get("subscriberCount", 0))
    today = dt.date.today()
    d90, d365 = (today - dt.timedelta(days=90)).isoformat(), (today - dt.timedelta(days=365)).isoformat()
    by90 = {r["creatorContentType"].lower(): r for r in _report(yt, d90, today.isoformat(), "views", "creatorContentType")}
    by365 = {r["creatorContentType"].lower(): r for r in _report(yt, d365, today.isoformat(), "estimatedMinutesWatched", "creatorContentType")}
    shorts90 = int(by90.get("shorts", {}).get("views", 0))
    long_hours = sum(r["estimatedMinutesWatched"] for k, r in by365.items() if k != "shorts") / 60
    # pace: Shorts views of the last 7 days
    by7 = {r["creatorContentType"].lower(): r for r in _report(yt, (today - dt.timedelta(days=7)).isoformat(), today.isoformat(), "views", "creatorContentType")}
    week = int(by7.get("shorts", {}).get("views", 0))
    pct = lambda a, b: f"{100 * a / b:.1f}%"
    lines = [f"# YouTube Partner Program - {channel} ({today})", "",
             "| goal | now | target | done |", "|---|---|---|---|",
             f"| subscribers | {subs:,} | 1,000 | {pct(subs, 1000)} |",
             f"| Shorts views, last 90 days | {shorts90:,} | 10,000,000 | {pct(shorts90, 10_000_000)} |",
             f"| public watch hours (long videos), last 365 days | {long_hours:,.0f} | 4,000 | {pct(long_hours, 4000)} |",
             "YouTube Analytics lags about 2 days, so the newest uploads are not counted yet.", f"Shorts views in the last 7 days: {week:,} (about {week * 13:,} per 90 days at this pace).",
             "Early-access tier (fan funding only): 500 subs + 3 public uploads in 90 days + 3M Shorts views or 3,000 hours.",
             "Rule of thumb: for a Hindi channel the long-video route (4,000 hours) is usually nearer than 10M Shorts views;",
             "every long video that keeps people 5+ minutes moves it most."]
    out = CHANNELS / channel / "analytics"
    out.mkdir(parents=True, exist_ok=True)
    (out / "ypp.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
