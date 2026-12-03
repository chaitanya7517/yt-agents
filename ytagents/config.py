"""Paths, channel profiles and episode files.

Every channel lives in channels/<slug>/ and every episode in episodes/<channel>/<episode>/.
Secrets never live in the repo: they come from environment variables or a local .env file.
"""
import json
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CHANNELS = ROOT / "channels"
EPISODES = ROOT / "episodes"
FONTS = ROOT / "assets" / "fonts"


def load_env(path=ROOT / ".env"):
    """Read KEY=VALUE lines from .env into os.environ (existing values win)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def secret(name, required=True):
    load_env()
    v = os.environ.get(name)
    if required and not v:
        raise SystemExit(f"Missing secret {name}. Put it in .env (local) or GitHub Secrets (Actions). Never commit it.")
    return v


def channel_dir(channel):
    d = CHANNELS / channel
    if not (d / "profile.yaml").exists():
        raise SystemExit(f"No channel '{channel}'. Create it with: python -m ytagents new-channel {channel}")
    return d


def profile(channel):
    """Merged channel settings: profile.yaml + voice.yaml (+ style.md text)."""
    d = channel_dir(channel)
    p = yaml.safe_load((d / "profile.yaml").read_text(encoding="utf-8")) or {}
    v = d / "voice.yaml"
    if v.exists():
        p["voice"] = yaml.safe_load(v.read_text(encoding="utf-8")) or {}
    s = d / "style.md"
    p["style_text"] = s.read_text(encoding="utf-8") if s.exists() else ""
    p["slug"] = channel
    return p


class Episode:
    """One video. All its files sit in one folder; episode.json is the single source of truth."""

    def __init__(self, channel, slug):
        self.channel, self.slug = channel, slug
        self.dir = EPISODES / channel / slug
        self.dir.mkdir(parents=True, exist_ok=True)
        for sub in ("images", "audio", "build", "output", "release"):
            (self.dir / sub).mkdir(exist_ok=True)

    def path(self, *parts):
        return self.dir.joinpath(*parts)

    @property
    def json_path(self):
        return self.path("episode.json")

    def load(self):
        if self.json_path.exists():
            return json.loads(self.json_path.read_text(encoding="utf-8"))
        return {"channel": self.channel, "slug": self.slug}

    def save(self, data):
        self.json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def profile(self):
        return profile(self.channel)
