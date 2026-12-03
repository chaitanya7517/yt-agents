"""Connect a channel to YouTube in one command (the steps we first did by hand for मिट्टी के किस्से).

  python -m ytagents connect <channel>

1. Makes sure the Google OAuth client is in .env (imports the newest client_secret_*.json from Downloads if needed).
2. Gives the channel its own token name (YT_TOKEN_<SLUG>) in profile.yaml if it has none.
3. Opens Google sign-in -> you pick the account + channel -> refresh token saved into .env (never printed).
4. Checks the token, writes channel_id / title / handle into profile.yaml, so uploads can never go to the wrong channel.
5. If the GitHub CLI (gh) is installed and logged in, also stores the token as a GitHub Actions secret.

Already connected and working? It only re-checks (use --force to sign in again).
"""
import glob
import json
import os
import shutil
import subprocess

from .config import ROOT, load_env, profile, secret, set_profile_value


def set_env(values):
    path = ROOT / ".env"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    for k, v in values.items():
        lines = [l for l in lines if not l.startswith(k + "=")] + [f"{k}={v}"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ.update(values)


def import_client(json_path=None):
    path = json_path or max(glob.glob(os.path.expanduser("~/Downloads/client_secret_*.json")),
                            key=os.path.getmtime, default=None)
    if not path:
        raise SystemExit("No client_secret_*.json in Downloads. One-time Google Cloud setup: see docs/youtube-setup.md "
                         "(or ask Claude: /connect-youtube).")
    c = json.load(open(path, encoding="utf-8"))
    c = c.get("installed") or c.get("web")
    set_env({"YT_CLIENT_ID": c["client_id"], "YT_CLIENT_SECRET": c["client_secret"]})
    print(f"  client imported from {os.path.basename(path)}")


def token_name(channel):
    return "YT_TOKEN_" + channel.upper().replace("-", "_")


def github_secret(name, value):
    gh = shutil.which("gh")
    if not gh:
        return "gh not installed"
    ok = subprocess.run([gh, "auth", "status"], capture_output=True).returncode == 0
    if not ok:
        return "gh not logged in (run: gh auth login)"
    r = subprocess.run([gh, "secret", "set", name, "--body", "-"], input=value, text=True,
                       capture_output=True, cwd=ROOT)
    return "saved" if r.returncode == 0 else ("failed: " + r.stderr.strip()[:200])


def connect(channel, force=False, client_json=None):
    from .youtube import YouTube, login
    load_env()
    p = profile(channel)
    print(f"Connecting channel '{channel}' ({p.get('name', '')})")

    # 1. client
    if client_json or not os.environ.get("YT_CLIENT_ID") or not os.environ.get("YT_CLIENT_SECRET"):
        import_client(client_json)
    else:
        print("  client: already in .env")

    # 2. token name
    name = p.get("youtube", {}).get("token_secret")
    if not name or name in ("YT_TOKEN_CHANNEL", "YT_REFRESH_TOKEN"):
        name = token_name(channel)
        set_profile_value(channel, "youtube.token_secret", name)
        print(f"  token name: {name}")

    # 3. token (skip if a working one exists)
    have = bool(secret(name, required=False))
    if have and not force:
        try:
            ch = YouTube(profile(channel)).me()
            print(f"  already connected to '{ch['snippet']['title']}' - nothing to do (use --force to sign in again)")
            return ch
        except SystemExit as e:
            print(f"  existing token did not work ({str(e)[:120]}) - signing in again")
    print("  A browser window opens: pick the Google account, then the CHANNEL for this profile.\n"
          "  'Google hasn't verified this app' -> Advanced -> Go to yt-agents -> select all -> Continue.")
    tok = login(secret("YT_CLIENT_ID"), secret("YT_CLIENT_SECRET"))
    if not tok:
        raise SystemExit("Google returned no refresh token. Remove 'yt-agents' at myaccount.google.com/permissions and run again.")
    set_env({name: tok})
    print(f"  token saved in .env as {name}")

    # 4. check + remember the channel
    p = profile(channel)
    expected = p.get("youtube", {}).get("channel_id")
    yt = YouTube(dict(p, youtube=dict(p.get("youtube", {}), channel_id="")))
    ch = yt.me()
    if expected and ch["id"] != expected:
        raise SystemExit(f"You picked '{ch['snippet']['title']}' ({ch['id']}) but this profile is for {expected}. "
                         f"Run again with --force and choose the right channel.")
    set_profile_value(channel, "youtube.channel_id", ch["id"])
    set_profile_value(channel, "youtube.handle", ch["snippet"].get("customUrl", ""))
    print(f"  OK: connected to '{ch['snippet']['title']}' ({ch['id']}) {ch['snippet'].get('customUrl', '')}")

    # 5. GitHub Actions secret
    res = github_secret(name, tok)
    if res == "saved":
        print(f"  GitHub secret {name} saved - weekly review and Actions can use this channel")
    else:
        print(f"  GitHub secret not set ({res}). To use Actions: repo -> Settings -> Secrets -> Actions -> New secret {name} "
              f"(value = the {name} line in .env).")
    print("\nNext: commit the updated profile.yaml (git add channels && git commit -m 'connect channel' && git push)")
    return ch
