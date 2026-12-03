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
    if not v and os.environ.get("ALL_SECRETS"):  # GitHub Actions: env ALL_SECRETS = ${{ toJSON(secrets) }}
        v = json.loads(os.environ["ALL_SECRETS"]).get(name)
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


def set_profile_value(channel, dotted_key, value):
    """Set e.g. youtube.channel_id in channels/<channel>/profile.yaml, keeping comments and layout."""
    import re
    path = channel_dir(channel) / "profile.yaml"
    lines = path.read_text(encoding="utf-8").splitlines()
    section, key = dotted_key.split(".") if "." in dotted_key else (None, dotted_key)
    val = json.dumps(value, ensure_ascii=False) if isinstance(value, str) else str(value)
    in_sec = section is None
    sec_end = None
    for i, line in enumerate(lines):
        if section and re.match(rf"^{section}:\s*(#.*)?$", line):
            in_sec, sec_end = True, i + 1
            continue
        if section and in_sec and line and not line.startswith((" ", "\t")):
            break
        if in_sec and section and line.strip():
            sec_end = i + 1
        indent = "  " if section else ""
        m = re.match(rf"^{indent}{key}:\s*([^#]*?)(\s*#.*)?$", line)
        if in_sec and m:
            lines[i] = f"{indent}{key}: {val}{m.group(2) or ''}"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return
    if section and sec_end is None:
        lines += [f"{section}:", f"  {key}: {val}"]
    elif section:
        lines.insert(sec_end, f"  {key}: {val}")
    else:
        lines.append(f"{key}: {val}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
