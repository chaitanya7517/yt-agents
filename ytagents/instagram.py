"""Instagram (Reels) for a channel - "Instagram API with Instagram Login" (no Facebook Page needed).

  python -m ytagents insta-connect <channel>            # paste the access token once (hidden input) -> .env
  python -m ytagents insta-check <channel>              # who am I? (username, followers)
  python -m ytagents publish-insta <channel> <episode> --video-url https://...mp4 [--caption-file f]

One-time Meta setup (owner, in the browser - Claude can guide/drive it):
  1. Instagram account = Professional (Creator or Business).
  2. developers.facebook.com -> My apps -> Create app -> use case "Manage messaging & content on Instagram".
  3. App -> Instagram -> "API setup with Instagram login" -> Add account (log in as the IG account)
     -> "Generate token" -> copy it -> run insta-connect and paste it (it is never printed or committed).
Tokens last ~60 days; insta-connect refreshes them (run it again, or insta-refresh).

Reels upload with Instagram Login needs the video at a public https URL (Instagram downloads it).
"""
import getpass
import json
import time
import urllib.parse
import urllib.request

from .config import load_env, profile, secret, set_profile_value

API_IG = "https://graph.instagram.com/v23.0"     # tokens from "Instagram Login" (start with IG...)
API_FB = "https://graph.facebook.com/v23.0"      # tokens from "Facebook Login" (start with EAA...)
API = API_IG


def _api(tok):
    return API_FB if tok.startswith("EAA") else API_IG


def _me(tok):
    """Instagram account behind the token: {'user_id','username',...} for both token kinds."""
    q = urllib.parse.quote(tok)
    if not tok.startswith("EAA"):
        return _req("GET", f"{API_IG}/me?fields=user_id,username,account_type,followers_count,media_count&access_token={q}")
    pages = _req("GET", f"{API_FB}/me/accounts?fields=name,instagram_business_account{{id,username,followers_count,media_count}}&access_token={q}")
    for pg in pages.get("data", []):
        ig = pg.get("instagram_business_account")
        if ig:
            return {"user_id": ig["id"], "username": ig.get("username"), "account_type": f"linked to Page '{pg.get('name')}'",
                    "followers_count": ig.get("followers_count"), "media_count": ig.get("media_count")}
    raise SystemExit("This Facebook token has no Page with a linked Instagram professional account.")


def _req(method, url, params=None):
    data = None
    if params is not None:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:400]
        raise SystemExit(f"Instagram API error {e.code}: {body}")


def _token(channel):
    load_env()
    name = profile(channel).get("instagram", {}).get("token_secret")
    tok = secret(name) if name else None
    if not tok:
        raise SystemExit(f"No Instagram token for {channel}. Run: python -m ytagents insta-connect {channel}")
    return tok


def _clipboard():
    import subprocess
    import sys
    try:
        if sys.platform.startswith("win"):
            out = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard"], capture_output=True, text=True).stdout
        else:
            out = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout
    except Exception:
        return ""
    return "".join(ch for ch in out.strip() if ch.isalnum() or ch in "-_.")


def connect(channel):
    from .connect import set_env
    p = profile(channel)
    name = p.get("instagram", {}).get("token_secret") or "IG_TOKEN_" + channel.upper().replace("-", "_")
    print("Copy the token first (Ctrl+C). Then just press Enter here - it is read from the clipboard.")
    tok = getpass.getpass("(or paste it with right-click, then Enter): ").strip()
    tok = "".join(ch for ch in tok if ch.isalnum() or ch in "-_.")   # drop ^V and other invisible chars
    if len(tok) < 40:
        tok = _clipboard()
    if len(tok) < 40:
        raise SystemExit("No token found. Copy the token (Ctrl+C), run this again and just press Enter.")
    me = _me(tok)
    if not tok.startswith("EAA"):   # refresh = longer life for Instagram-Login tokens (ignore if not allowed)
        try:
            ll = _req("GET", f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={urllib.parse.quote(tok)}")
            tok = ll.get("access_token", tok)
        except SystemExit:
            pass
    set_env({name: tok})
    set_profile_value(channel, "instagram.token_secret", name)
    set_profile_value(channel, "instagram.user_id", str(me.get("user_id") or me.get("id")))
    set_profile_value(channel, "instagram.username", me.get("username", ""))
    print(f"OK: Instagram connected as @{me.get('username')} ({me.get('account_type')}), "
          f"{me.get('followers_count')} followers. Token saved in .env as {name} (not printed).")


def check(channel):
    tok = _token(channel)
    me = _me(tok)
    want = profile(channel).get("instagram", {}).get("username")
    print(f"OK: @{me.get('username')} ({me.get('account_type')}), {me.get('followers_count')} followers, "
          f"{me.get('media_count')} posts" + ("" if not want or want == me.get("username") else f"  !! expected @{want}"))
    return me


def publish_reel(channel, video_url, caption, share_to_feed=True, cover_url=None):
    tok = _token(channel)
    API = _api(tok)
    p = profile(channel).get("instagram", {})
    uid = p.get("user_id") or check(channel).get("user_id")
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption,
              "share_to_feed": "true" if share_to_feed else "false", "access_token": tok}
    if cover_url:
        params["cover_url"] = cover_url
    c = _req("POST", f"{API}/{uid}/media", params)
    cid = c["id"]
    print(f"  container {cid} created, Instagram is processing the video...")
    for _ in range(90):                      # up to ~15 min
        time.sleep(10)
        st = _req("GET", f"{API}/{cid}?fields=status_code,status&access_token={urllib.parse.quote(tok)}")
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram could not process the video: {st}")
    else:
        raise SystemExit("Instagram processing took too long - try publish-insta again later.")
    r = _req("POST", f"{API}/{uid}/media_publish", {"creation_id": cid, "access_token": tok})
    mid = r["id"]
    link = _req("GET", f"{API}/{mid}?fields=permalink&access_token={urllib.parse.quote(tok)}").get("permalink")
    print(f"OK: Reel published: {link}")
    return mid, link
