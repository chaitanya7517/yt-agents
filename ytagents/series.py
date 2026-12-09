"""Series tracker: one file per channel, channels/<channel>/series.yaml, that remembers every episode.

For each episode: number, title, one-line summary, what it promised next, the audience poll
(options + vote counts from comments) and the YouTube link. The Script agent reads this to:
  - open with a 10-15 s recap of the previous episode ("पिछले एपिसोड में हमने देखा...")
  - make the mid-video "new series, follow us" ask
  - end with a 2-option poll for the next episode ("कमेंट में 1 या 2 लिखिए")
"""
import re
from datetime import date

import yaml

from .config import Episode, channel_dir

HEADER = ("# Series tracker - updated by the agents (script / publish / poll). Safe to edit by hand.\n"
          "# next_poll = the question the LAST episode asked; its winner decides the next topic.\n")


def path(channel):
    return channel_dir(channel) / "series.yaml"


def load(channel):
    p = path(channel)
    data = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None
    return data or {"series": "", "episodes": []}


def save(channel, data):
    path(channel).write_text(HEADER + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200),
                             encoding="utf-8")


def find(data, slug):
    for ep in data["episodes"]:
        if ep["slug"] == slug:
            return ep
    return None


def upsert(channel, slug, **fields):
    data = load(channel)
    ep = find(data, slug)
    if not ep:
        ep = {"number": len(data["episodes"]) + 1, "slug": slug}
        data["episodes"].append(ep)
    ep.update({k: v for k, v in fields.items() if v is not None})
    save(channel, data)
    return ep


def last_published(data, before_slug=None):
    eps = [e for e in data["episodes"] if e.get("youtube") and e["slug"] != before_slug]
    return eps[-1] if eps else None


def winner(poll):
    if not poll or not poll.get("options"):
        return None
    votes = poll.get("votes") or {}
    best = max(range(len(poll["options"])), key=lambda i: votes.get(str(i + 1), 0))
    return poll["options"][best] if votes else None


def brief(channel, for_slug=None):
    """Text the Script agent gets: what came before and what was promised."""
    data = load(channel)
    prev = last_published(data, for_slug)
    lines = [f"SERIES: {data.get('series', '')}", f"EPISODES SO FAR: {len([e for e in data['episodes'] if e.get('youtube')])}"]
    for e in data["episodes"]:
        if e.get("youtube"):
            lines.append(f"- Ep {e['number']}: {e.get('title', '')} - {e.get('summary', '')}")
    if prev:
        poll = prev.get("next_poll") or {}
        lines += ["", f"PREVIOUS EPISODE (recap it in 10-15 seconds at the start): Ep {prev['number']} - {prev.get('title', '')}",
                  f"  summary: {prev.get('summary', '')}",
                  f"  it promised / asked: {poll.get('question', '')} options: {poll.get('options', [])}",
                  f"  audience votes: {poll.get('votes', {})}  -> winner: {winner(poll) or 'no votes yet'}"]
        if winner(poll):
            lines.append(f"  Thank viewers who voted, and say this episode is the topic they chose ({winner(poll)}).")
    else:
        lines.append("\nThis is the FIRST episode: no recap; welcome viewers to the new series.")
    return "\n".join(lines)


VOTE = re.compile(r"(?<![\d])([1-9])(?![\d])")


def count_votes(comments, n_options):
    """Each commenter's first standalone digit 1..n counts once."""
    votes, seen = {}, set()
    for c in comments:
        who = c.get("author")
        text = c.get("text", "")
        if who in seen or ("1 =" in text and "2 =" in text):  # skip our own pinned poll comment
            continue
        m = VOTE.search(text)
        if m and 1 <= int(m.group(1)) <= n_options:
            seen.add(who)
            votes[m.group(1)] = votes.get(m.group(1), 0) + 1
    return votes


def record_publish(e: Episode, info, meta):
    d = e.load()
    s = d.get("series", {})
    upsert(e.channel, e.slug, title=meta["title"], summary=s.get("summary"),
           youtube={"id": info["video_id"], "url": info["url"], "published": str(date.today())},
           next_poll=s.get("next_poll"))


def update_votes(channel, yt):
    """Count poll votes in the comments of the latest published episode and save them."""
    data = load(channel)
    prev = last_published(data)
    if not prev or not (prev.get("next_poll") or {}).get("options"):
        return None
    comments = yt.comments(prev["youtube"]["id"], 100)
    votes = count_votes(comments, len(prev["next_poll"]["options"]))
    prev["next_poll"]["votes"] = votes
    prev["next_poll"]["counted"] = str(date.today())
    save(channel, data)
    return prev


def poll_text(poll):
    opts = "\n".join(f"{i+1} = {o}" for i, o in enumerate(poll["options"]))
    return f"{poll['question']}\nकमेंट में सिर्फ़ नंबर लिखिए:\n{opts}"
