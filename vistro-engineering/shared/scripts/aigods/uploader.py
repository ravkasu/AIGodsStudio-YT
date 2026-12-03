"""YouTube Data API v3 upload of APPROVED items only. Private + publishAt. One OAuth token per channel."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from . import config, queue

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def youtube_client(channel_id: str):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as e:
        raise SystemExit(f"Missing Google libraries ({e}). Run: /usr/local/bin/python3 -m pip install "
                         "google-api-python-client google-auth-oauthlib google-auth-httplib2")
    p = config.oauth_paths(channel_id)
    p["dir"].mkdir(parents=True, exist_ok=True)
    creds = None
    if p["token"].exists():
        creds = Credentials.from_authorized_user_file(str(p["token"]), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not p["client_secret"].exists():
                raise SystemExit(
                    f"No OAuth client for {channel_id}. Put a Google Cloud 'Desktop app' OAuth client JSON at\n"
                    f"  {config.OAUTH_DIR / channel_id / 'client_secret.json'}  (or shared: {config.OAUTH_DIR / 'client_secret.json'})")
            print(f"  Browser sign-in for {channel_id}: pick the Google account/brand channel for THIS channel.")
            flow = InstalledAppFlow.from_client_secrets_file(str(p["client_secret"]), SCOPES)
            creds = flow.run_local_server(port=0, prompt="consent")
        p["token"].write_text(creds.to_json(), encoding="utf-8")
        try:
            p["token"].chmod(0o600)
        except OSError:
            pass
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def check_channel(yt, ch: dict) -> str:
    resp = yt.channels().list(part="snippet", mine=True).execute()
    got = [(i["id"], i["snippet"]["title"]) for i in resp.get("items", [])]
    if not got:
        raise SystemExit("OAuth token has no YouTube channel.")
    expected = ch.get("expected_youtube_channel_id")
    if expected and expected not in [g[0] for g in got]:
        raise SystemExit(f"Token for {ch['id']} belongs to {got}, expected {expected}. "
                         f"Delete {config.oauth_paths(ch['id'])['token']} and sign in with the right channel.")
    return f"{got[0][1]} ({got[0][0]})"


def plan(item_dir: Path) -> dict:
    m = queue.read_manifest(item_dir)
    publish_utc = datetime.fromisoformat(m["scheduled_publish_ist"]).astimezone(timezone.utc)
    return {"manifest": m, "publish_at": publish_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "in_past": publish_utc <= datetime.now(timezone.utc)}


def upload_item(yt, item_dir: Path, ch: dict) -> str:
    from googleapiclient.http import MediaFileUpload
    pl = plan(item_dir)
    m = pl["manifest"]
    body = {
        "snippet": {"title": m["title"], "description": m["description"], "tags": m.get("tags", [])[:30],
                    "categoryId": str(ch.get("youtube_category_id", "22")),
                    "defaultLanguage": m.get("language", "en"), "defaultAudioLanguage": m.get("language", "en")},
        "status": {"privacyStatus": "private", "publishAt": pl["publish_at"], "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": m.get("tts_source", "") not in ("none (instrumental)",)},
    }
    media = MediaFileUpload(str(item_dir / m["video"]), mimetype="video/mp4", chunksize=16 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"    {int(status.progress() * 100)}%")
    vid = resp["id"]
    thumb = item_dir / "thumbnail.jpg"
    if thumb.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
        except Exception as e:  # noqa: BLE001  (needs a verified channel)
            print(f"    thumbnail not set: {e}")
    return vid
