"""Free disk space: delete the heavy media of episodes that are already posted.

An episode counts as posted when release/published.json exists. Its media is deleted when
  - both YouTube and Instagram are in published.json (nothing left to upload), or
  - published.json is older than GRACE_DAYS (one-platform posts, e.g. Instagram-only or a long video).
Before that the files stay, because the 13:00 Instagram run still needs output/short.mp4.

Deleted: images/, audio/, build/, output/, clips/, release/*.mp4 and loose media files in the episode folder.
Never deleted: anything git tracks (scripts, json, thumbnails), text files, and brand/ or style_refs/ folders.

    python -m ytagents clean-posted            # list what would be deleted (dry run)
    python -m ytagents clean-posted --yes      # delete it
    python -m ytagents clean-posted untold-narak s027-ghar-lautti-aatma --yes --now   # this one, now
"""
import datetime as dt
import json
import shutil
import subprocess
import time
from pathlib import Path

from .config import EPISODES, ROOT

GRACE_DAYS = 2
MEDIA_DIRS = ("images", "audio", "build", "output", "clips")
MEDIA_EXT = {".mp4", ".mov", ".webm", ".mkv", ".wav", ".mp3", ".m4a", ".aac", ".flac",
             ".png", ".jpg", ".jpeg", ".webp", ".zip", ".tmp", ".part"}
KEEP_DIRS = {"brand", "style_refs"}


def _tracked(ep_dir):
    """Files git tracks in this episode (never deleted)."""
    rel = ep_dir.relative_to(ROOT).as_posix()
    out = subprocess.run(["git", "ls-files", "-z", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout
    return {(ROOT / p).resolve() for p in out.split("\0") if p}


def _size(p):
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def posted_state(ep_dir):
    """(is_posted, ready_to_clean, why)."""
    pj = ep_dir / "release" / "published.json"
    if not pj.exists():
        return False, False, "not posted"
    try:
        done = json.loads(pj.read_text(encoding="utf-8"))
    except Exception:
        return True, False, "published.json unreadable - skipped"
    if not isinstance(done, dict) or not done:
        return True, False, "published.json empty - skipped"
    if "video_id" in done:                     # long video (pipeline.publish): YouTube only
        done = {"youtube": done}
    ig = done.get("instagram")
    if isinstance(ig, dict) and ig.get("trial") == "MANUAL" and not ig.get("shared"):
        # Instagram trial reel: non-followers only. Keep the video in case it must be re-posted as a normal Reel.
        # After "Share to everyone" in the app, add "shared": true to published.json (or clean with --now).
        return True, False, "Instagram trial reel not shared to followers yet"
    if "youtube" in done and "instagram" in done:
        return True, True, "YouTube + Instagram done"
    age = (time.time() - pj.stat().st_mtime) / 86400
    if age >= GRACE_DAYS:
        return True, True, f"posted on {', '.join(done)} {age:.0f} days ago"
    return True, False, f"only {', '.join(done)} so far - waiting {GRACE_DAYS} days"


def targets(ep_dir):
    """Media paths inside an episode that may be deleted."""
    tracked = _tracked(ep_dir)
    out = []
    for name in MEDIA_DIRS:
        d = ep_dir / name
        if d.is_dir():
            if any(t.is_relative_to(d.resolve()) for t in tracked):
                out += [f for f in d.rglob("*") if f.is_file() and f.resolve() not in tracked]
            else:
                out.append(d)
    for f in ep_dir.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in MEDIA_EXT or f.resolve() in tracked:
            continue
        parts = f.relative_to(ep_dir).parts
        if parts[0] in MEDIA_DIRS or KEEP_DIRS & set(parts):
            continue
        out.append(f)
    return out


def clean(channel=None, episode=None, yes=False, now=False):
    if episode and not channel:
        raise SystemExit("Give the channel too: clean-posted <channel> <episode>")
    if episode:
        eps = [EPISODES / channel / episode]
        if not eps[0].is_dir():
            raise SystemExit(f"No such episode: {eps[0]}")
    else:
        roots = [EPISODES / channel] if channel else [d for d in EPISODES.iterdir() if d.is_dir()]
        eps = [e for r in roots for e in sorted(r.iterdir()) if e.is_dir() and not e.name.startswith((".", "_"))]
    total, count = 0, 0
    for ep in eps:
        posted, ready, why = posted_state(ep)
        if episode and now and posted:
            ready, why = True, "asked to clean now"
        if not ready:
            if episode:
                print(f"{ep.relative_to(EPISODES)}: kept ({why})")
            continue
        paths = targets(ep)
        size = sum(_size(p) for p in paths)
        if not paths:
            continue
        if size >= 2**20:
            print(f"{ep.relative_to(EPISODES)}: {size / 2**20:,.0f} MB ({why})")
        if yes:
            for p in paths:
                shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink(missing_ok=True)
        total += size
        count += size >= 2**20
    verb = "Deleted" if yes else "Would delete"
    print(f"{verb} {total / 2**30:.2f} GB from {count} posted episode(s).")
    if not yes and count:
        print("Run again with --yes to delete.")
    free = shutil.disk_usage(ROOT).free / 2**30
    print(f"Free space now: {free:.1f} GB")
    log = ROOT / "logs" / "cleanup.log"
    if yes and count:
        log.parent.mkdir(exist_ok=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M} deleted {total / 2**30:.2f} GB from {count} episode(s), free {free:.1f} GB\n")
    return total
