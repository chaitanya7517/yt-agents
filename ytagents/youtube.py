"""Publisher + Analytics tools for YouTube (Data API v3).

One Google Cloud project (YT_CLIENT_ID / YT_CLIENT_SECRET) serves all channels.
Each channel has its own refresh token, stored as a secret named in its profile.yaml
(youtube.token_secret, e.g. YT_TOKEN_OLD_INDIA). Get a token with:  python -m ytagents yt-login <channel>

Quota: 10,000 units/day per project; one upload costs ~1,600, so ~6 uploads/day across ALL channels.
"""
import json
import os
import time

import requests

from .config import secret

API = "https://www.googleapis.com/youtube/v3/"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.force-ssl",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]


class YouTube:
    def __init__(self, profile):
        yt = profile.get("youtube", {})
        self.channel_id = yt.get("channel_id")
        self.refresh = secret(yt.get("token_secret", "YT_REFRESH_TOKEN"))
        self.cid, self.csecret = secret("YT_CLIENT_ID"), secret("YT_CLIENT_SECRET")
        self._tok, self._exp = None, 0

    # ---------- auth ----------
    def token(self):
        if self._tok and time.time() < self._exp - 60:
            return self._tok
        r = requests.post("https://oauth2.googleapis.com/token", data={
            "client_id": self.cid, "client_secret": self.csecret,
            "refresh_token": self.refresh, "grant_type": "refresh_token"}, timeout=60)
        if r.status_code >= 400:
            raise SystemExit(f"YouTube sign-in failed {r.status_code}: {r.text[:300]}\n"
                             "Fix: python -m ytagents connect <channel> --force  (pick the right Google account + channel)")
        j = r.json()
        self._tok, self._exp = j["access_token"], time.time() + j.get("expires_in", 3600)
        return self._tok

    def h(self, extra=None):
        return {"Authorization": "Bearer " + self.token(), **(extra or {})}

    def get(self, path, **params):
        r = requests.get(API + path, params=params, headers=self.h(), timeout=60)
        if r.status_code >= 400:
            raise SystemExit(f"YouTube API {r.status_code}: {r.text[:400]}")
        return r.json()

    # ---------- checks ----------
    def me(self):
        ch = self.get("channels", part="snippet,statistics,contentDetails", mine="true")["items"][0]
        if self.channel_id and ch["id"] != self.channel_id:
            raise SystemExit(f"This token belongs to '{ch['snippet']['title']}' ({ch['id']}), not {self.channel_id}. "
                             "Run yt-login again and pick the right channel.")
        return ch

    def uploads(self, limit=50):
        ch = self.me()
        pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        items = self.get("playlistItems", part="contentDetails,snippet", maxResults=min(limit, 50), playlistId=pl)["items"]
        return items

    # ---------- publish ----------
    def upload(self, video_path, meta, chunk=8 * 1024 * 1024):
        for it in self.uploads():
            if it["snippet"]["title"] == meta["title"]:
                vid = it["contentDetails"]["videoId"]
                print(f"  already on the channel: https://youtu.be/{vid} (not uploading again)")
                return vid
        status = {"privacyStatus": meta.get("privacy", "private"),
                  "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", False)),
                  "containsSyntheticMedia": bool(meta.get("contains_synthetic_media", False)),
                  "embeddable": True}
        if meta.get("publish_at"):  # schedule: must upload as private with publishAt (RFC3339, UTC)
            status["privacyStatus"] = "private"
            status["publishAt"] = meta["publish_at"]
        body = {"snippet": {"title": meta["title"][:100], "description": meta["description"][:5000],
                            "tags": meta.get("tags", []), "categoryId": str(meta.get("category_id", 27)),
                            "defaultLanguage": meta.get("language", "hi"),
                            "defaultAudioLanguage": meta.get("language", "hi")},
                "status": status}
        size = os.path.getsize(video_path)
        r = requests.post(UPLOAD + "videos?uploadType=resumable&part=snippet,status", json=body,
                          headers=self.h({"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}),
                          timeout=60)
        if r.status_code >= 400:
            raise SystemExit(f"Upload start failed {r.status_code}: {r.text[:400]}")
        url = r.headers["Location"]
        sent = 0
        with open(video_path, "rb") as f:
            while sent < size:
                data = f.read(chunk)
                end = sent + len(data) - 1
                for attempt in range(5):
                    try:
                        rr = requests.put(url, data=data, headers=self.h({"Content-Range": f"bytes {sent}-{end}/{size}"}),
                                          timeout=600)
                        break
                    except requests.RequestException:
                        time.sleep(5 * (attempt + 1))
                else:
                    raise SystemExit("Upload kept failing - run publish again; it resumes from scratch safely.")
                if rr.status_code in (200, 201):
                    vid = rr.json()["id"]
                    print(f"  uploaded https://youtu.be/{vid}  ({rr.json()['status']['privacyStatus']})")
                    return vid
                if rr.status_code != 308:
                    raise SystemExit(f"Upload failed {rr.status_code}: {rr.text[:400]}")
                rng = rr.headers.get("Range")
                sent = int(rng.split("-")[1]) + 1 if rng else 0
                f.seek(sent)
                print(f"  {sent*100//size}% sent", flush=True)
        raise SystemExit("Upload ended without a video id")

    def set_thumbnail(self, video_id, jpg):
        with open(jpg, "rb") as f:
            r = requests.post(UPLOAD + f"thumbnails/set?videoId={video_id}", data=f.read(),
                              headers=self.h({"Content-Type": "image/jpeg"}), timeout=120)
        if r.status_code >= 400:
            print(f"  thumbnail not set ({r.status_code}): {r.text[:300]}\n"
                  "  -> custom thumbnails need a phone-verified channel (youtube.com/verify).")
            return False
        print("  thumbnail set")
        return True

    def set_banner(self, jpg):
        """Upload a channel banner (2560x1440 jpg) and apply it; keeps the rest of brandingSettings."""
        with open(jpg, "rb") as f:
            r = requests.post(UPLOAD + "channelBanners/insert", data=f.read(),
                              headers=self.h({"Content-Type": "image/jpeg"}), timeout=120)
        if r.status_code >= 400:
            raise SystemExit(f"banner upload failed {r.status_code}: {r.text[:300]}")
        url = r.json()["url"]
        ch = self.get("channels", part="brandingSettings", mine="true")["items"][0]
        bs = ch.get("brandingSettings", {})
        bs.setdefault("image", {})["bannerExternalUrl"] = url
        r = requests.put(API + "channels?part=brandingSettings", json={"id": ch["id"], "brandingSettings": bs},
                         headers=self.h(), timeout=60)
        if r.status_code >= 400:
            raise SystemExit(f"banner apply failed {r.status_code}: {r.text[:300]}")
        print("  banner set")
        return True

    def post_comment(self, video_id, text):
        body = {"snippet": {"videoId": video_id, "topLevelComment": {"snippet": {"textOriginal": text}}}}
        r = requests.post(API + "commentThreads?part=snippet", json=body, headers=self.h(), timeout=60)
        if r.status_code >= 400:
            raise SystemExit(f"comment failed {r.status_code}: {r.text[:300]}")
        return r.json()["id"]

    def privacy(self, video_id):
        it = self.get("videos", part="status", id=video_id)["items"]
        return it[0]["status"] if it else None

    # ---------- analytics ----------
    def video_stats(self, ids):
        out = []
        for i in range(0, len(ids), 50):
            out += self.get("videos", part="statistics,snippet,contentDetails", id=",".join(ids[i:i + 50]))["items"]
        return out

    def comments(self, video_id, limit=100):
        try:
            j = self.get("commentThreads", part="snippet", videoId=video_id, maxResults=min(limit, 100),
                         order="relevance", textFormat="plainText")
        except SystemExit:
            return []
        return [{"author": c["snippet"]["topLevelComment"]["snippet"]["authorDisplayName"],
                 "text": c["snippet"]["topLevelComment"]["snippet"]["textDisplay"],
                 "likes": c["snippet"]["topLevelComment"]["snippet"]["likeCount"]} for c in j.get("items", [])]

    def retention(self, video_id, start="2020-01-01", end=None):
        """Average view duration / percentage from the YouTube Analytics API (needs yt-analytics scope)."""
        end = end or time.strftime("%Y-%m-%d")
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=self.h(), timeout=60, params={
            "ids": "channel==MINE", "startDate": start, "endDate": end, "filters": f"video=={video_id}",
            "metrics": "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained"})
        if r.status_code >= 400:
            return {}
        j = r.json()
        if not j.get("rows"):
            return {}
        return dict(zip([c["name"] for c in j["columnHeaders"]], j["rows"][0]))


def login(client_id, client_secret, port=8765):
    """One-time: open Google sign-in in the browser, pick the channel, print the refresh token."""
    import http.server
    import urllib.parse
    import webbrowser

    redirect = f"http://localhost:{port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id, "redirect_uri": redirect, "response_type": "code",
        "scope": " ".join(SCOPES), "access_type": "offline", "prompt": "consent select_account"})
    code = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code["c"] = q.get("code", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Done - you can close this tab and go back to the terminal.".encode())

        def log_message(self, *a):
            pass

    print("Opening browser. Sign in and CHOOSE THE CHANNEL this token is for.\nIf it does not open, visit:\n" + url)
    webbrowser.open(url)
    srv = http.server.HTTPServer(("localhost", port), H)
    while "c" not in code:
        srv.handle_request()
    if not code["c"]:
        raise SystemExit("No code received (sign-in cancelled?)")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "code": code["c"], "client_id": client_id, "client_secret": client_secret,
        "redirect_uri": redirect, "grant_type": "authorization_code"}, timeout=60)
    r.raise_for_status()
    return r.json().get("refresh_token")


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
