"""Auto-save: files Gemini drops in Downloads go to the right episode folder by themselves.

  inbox/<channel>/images, inbox/<channel>/audio   the CURRENT episode of that channel (emptied by the next `start`)
  episodes/<channel>/<episode>/images, audio      the permanent place every other step reads

One inbox per channel, because two channels are often made at the same time.
Files are hard-linked (no extra disk space; a plain copy if that is not possible) and Downloads is never changed.
A file belongs to an episode if its name is an image key from prompts.json / images.json / short.json / episode.json,
or starts with the episode number (ep06_..., E6_..., S002_...). Any other file: drop it in the inbox by hand.
"""
import json
import os
import re
import shutil
import time
from pathlib import Path

from .config import EPISODES, ROOT, Episode, channel_dir

INBOX = ROOT / "inbox"
DOWNLOADS = Path.home() / "Downloads"
KINDS = {".png": "images", ".jpg": "images", ".jpeg": "images", ".webp": "images",
         ".wav": "audio", ".mp3": "audio", ".m4a": "audio"}
SETTLE = 3  # seconds a file must be unchanged, so half-written files are never taken


def _state_file(channel):
    return INBOX / channel / "_episode.json"


def active():
    """{channel: {"episode": slug, "since": timestamp}} for every inbox in use."""
    return {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(INBOX.glob("*/_episode.json"))}


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):  # missing, or being written right now
        return None


def image_keys(ep_dir):
    """Image names this episode needs, in order, from whichever files it has."""
    keys = []
    for name in ("prompts.json", "images.json"):
        d = _read(ep_dir / name)
        for it in (d.get("images", []) if isinstance(d, dict) else d or []):
            keys.append(it["key"] if isinstance(it, dict) else it[0])
    d = _read(ep_dir / "short.json") or {}
    keys += [ln["img"] for ln in d.get("lines", []) if isinstance(ln, dict) and ln.get("img")]
    keys += list((_read(ep_dir / "episode.json") or {}).get("images") or {})
    return list(dict.fromkeys(keys))


def _prefix(slug):
    """ep06-x -> ep06_ / ep6_ / E6_ ; s002-x -> S002_ only (S02_ is scene 2 in the Shorts)."""
    m = re.match(r"(ep|s)(\d+)", slug, re.I)
    if not m:
        return None
    num = rf"(?:ep?)0*{int(m[2])}" if m[1].lower() == "ep" else re.escape(m[0])
    return re.compile(rf"^{num}[_\-\s]+", re.I)


def match(stem, slug, keys):
    """(score, clean name): 2 = a known image key, 1 = starts with the episode number, 0 = not this episode."""
    stem = re.sub(r"\s*\(\d+\)$", "", stem)  # "NAME (1)" = downloaded again
    by_low = {k.lower(): k for k in keys}
    if stem.lower() in by_low:
        return 2, by_low[stem.lower()]
    pre = _prefix(slug)
    if pre and pre.match(stem):
        short = pre.sub("", stem).lower()
        return (2, by_low[short]) if short in by_low else (1, stem)
    return 0, stem


def _ready(p):
    try:
        st = p.stat()
        if not st.st_size or time.time() - st.st_mtime < SETTLE:
            return False
        with open(p, "rb"):
            return True
    except OSError:
        return False


def _put(src, dst):
    """Put src at dst. False if dst is already this file, or is newer (edited by hand)."""
    if dst.exists() and (dst.samefile(src) or dst.stat().st_mtime >= src.stat().st_mtime):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    tmp.unlink(missing_ok=True)
    if src.suffix.lower() != dst.suffix.lower():  # the render needs KEY.png
        from PIL import Image
        with Image.open(src) as im:
            im.save(tmp, "PNG")
        st = src.stat()
        os.utime(tmp, ns=(st.st_atime_ns, st.st_mtime_ns))
    else:
        try:
            os.link(src, tmp)
        except OSError:
            shutil.copy2(src, tmp)
    os.replace(tmp, dst)
    return True


def _media(folder):
    if not folder.is_dir():
        return []
    files = [p for p in folder.iterdir() if p.suffix.lower() in KINDS and p.is_file()]
    return sorted(files, key=lambda p: p.stat().st_mtime)


def _set_voice(ep_dir, src):
    """Shorts have one narration file: the newest take becomes audio/voice.wav (a real copy, later steps may edit it)."""
    dst = ep_dir / "audio" / "voice.wav"
    if not (ep_dir / "short.json").exists() or src.suffix.lower() != ".wav" or src.name.lower() == "voice.wav":
        return False
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return False
    tmp = dst.with_name("voice.wav.part")
    shutil.copy2(src, tmp)
    os.replace(tmp, dst)
    return True


def _from_inbox(channel, slug, settle=True):
    """Anything in the inbox (also dropped by hand) -> the episode folder."""
    ep_dir, keys, out = EPISODES / channel / slug, image_keys(EPISODES / channel / slug), []
    for kind in ("images", "audio"):
        for p in _media(INBOX / channel / kind):
            if settle and not _ready(p):
                continue
            kind_, (score, name) = KINDS[p.suffix.lower()], match(p.stem, slug, keys)
            ext = ".png" if kind_ == "images" and score == 2 else p.suffix.lower()
            if _put(p, ep_dir / kind_ / (name + ext)):
                out.append(f"{channel}/{slug}/{kind_}/{name}{ext}")
            if kind_ == "audio" and _set_voice(ep_dir, p):
                out.append(f"{channel}/{slug}/audio/voice.wav  (= {p.name})")
    return out


def collect(downloads=None):
    """One pass over Downloads and the inboxes. Returns (saved, not_matched)."""
    act, saved, unknown = active(), [], []
    keys = {ch: image_keys(EPISODES / ch / a["episode"]) for ch, a in act.items()}
    for p in _media(Path(downloads or DOWNLOADS)) if act else []:
        mtime = p.stat().st_mtime
        if mtime < min(a["since"] for a in act.values()) or not _ready(p):
            continue
        kind, hits = KINDS[p.suffix.lower()], []
        for ch, a in act.items():
            score, name = match(p.stem, a["episode"], keys[ch])
            if score and mtime >= a["since"]:
                hits.append((score, ch, name))
        hits = [h for h in hits if h[0] == max(x[0] for x in hits)]
        if len(hits) != 1:
            unknown.append(p.name + (" (fits " + " and ".join(h[1] for h in hits) + ")" if hits else ""))
            continue
        score, ch, name = hits[0]
        ext = ".png" if kind == "images" and score == 2 else p.suffix.lower()
        _put(p, INBOX / ch / kind / (name + ext))
    for ch, a in act.items():
        saved += _from_inbox(ch, a["episode"])
    return saved, unknown


def start(channel, slug, since_hours=0.0):
    """Make `slug` the channel's current episode and empty that channel's inbox."""
    channel_dir(channel)  # stops on a wrong channel name
    if not re.fullmatch(r"[\w\-]+", slug):
        raise SystemExit(f"Bad episode name '{slug}' - use something like ep07-short-words")
    old = active().get(channel)
    since = time.time() - since_hours * 3600
    if old and old["episode"] == slug:
        since = min(since, old["since"])
        print(f"{channel}/{slug} is already the current episode - inbox kept")
    else:
        if old:  # keep everything in the old episode before emptying
            _from_inbox(channel, old["episode"], settle=False)
        n = 0
        for kind in ("images", "audio"):
            for p in _media(INBOX / channel / kind):
                p.unlink()
                n += 1
        print(f"inbox/{channel} emptied ({n} files" + (f"; they stay in episodes/{channel}/{old['episode']})" if old else ")"))
    Episode(channel, slug)  # makes the episode folders
    for kind in ("images", "audio"):
        (INBOX / channel / kind).mkdir(parents=True, exist_ok=True)
    _state_file(channel).write_text(json.dumps({"episode": slug, "since": since}), encoding="utf-8")
    print(f"current episode: {channel}/{slug}")


def status():
    act = active()
    if not act:
        print("No current episode. Run: python -m ytagents inbox start <channel> <episode>")
    for ch, a in act.items():
        d = EPISODES / ch / a["episode"]
        keys = image_keys(d)
        missing = [k for k in keys if not (d / "images" / f"{k}.png").exists()]
        print(f"{ch}/{a['episode']}: images {len(keys) - len(missing)}/{len(keys)} of the list, "
              f"{len(_media(d / 'images'))} files; audio: {', '.join(p.name for p in _media(d / 'audio')) or 'none'}")
        if missing:
            print("  missing: " + ", ".join(missing))


def report(saved, unknown, seen):
    for s in saved:
        print("  saved " + s, flush=True)
    for u in unknown:
        if u not in seen:
            seen.add(u)
            print(f"  not matched: {u} - if you need it, put it in inbox/<channel>/images or audio", flush=True)


def watch(every=5):
    print(f"Watching {DOWNLOADS} - leave this window open (Ctrl+C to stop).", flush=True)
    status()
    seen = set()
    try:
        while True:
            try:
                report(*collect(), seen)
            except OSError as e:  # a file was busy; the next pass tries again
                print(f"  will retry: {e}", flush=True)
            time.sleep(every)
    except KeyboardInterrupt:
        print("stopped")
