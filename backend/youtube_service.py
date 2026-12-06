from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from backend.database import ROOT_DIR

SECRETS_DIR = ROOT_DIR / "secrets"
CLIENT_FILE = SECRETS_DIR / "youtube_client_secret.json"
TOKEN_FILE = ROOT_DIR / "data" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def credentials_status() -> dict:
    client_configured = CLIENT_FILE.is_file()
    token_present = TOKEN_FILE.is_file()
    if not token_present:
        return {"client_configured": client_configured, "token_present": False,
                "connected": False, "connection_error": ""}
    try:
        _credentials()
        return {"client_configured": client_configured, "token_present": True,
                "connected": True, "connection_error": ""}
    except Exception as exc:
        return {"client_configured": client_configured, "token_present": True,
                "connected": False, "connection_error": str(exc)[:300]}


def save_client_secret(data: bytes) -> None:
    try:
        payload = json.loads(data.decode("utf-8"))
    except Exception as exc:
        raise ValueError("The OAuth client file is not valid JSON.") from exc
    installed = payload.get("installed")
    required = ("client_id", "client_secret", "auth_uri", "token_uri")
    if not isinstance(installed, dict) or any(not installed.get(key) for key in required):
        raise ValueError("Use a valid Google OAuth Client ID of type Desktop app (installed).")
    SECRETS_DIR.mkdir(parents=True, exist_ok=True)
    CLIENT_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def connect_youtube() -> dict:
    if not CLIENT_FILE.is_file():
        raise RuntimeError("Upload your Google Desktop OAuth client JSON first.")
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_FILE), SCOPES)
    credentials = flow.run_local_server(
        host="127.0.0.1",
        port=0,
        authorization_prompt_message="Authorize BlockTales Auto Studio in the browser that opens.",
        success_message="BlockTales Studio is connected. You can close this browser tab.",
        open_browser=True,
    )
    ROOT_DIR.joinpath("data").mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    return {"connected": True}


def _credentials():
    if not TOKEN_FILE.is_file():
        raise RuntimeError("Connect your YouTube channel first.")
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    credentials = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    if not credentials.valid:
        raise RuntimeError("YouTube authorization expired. Connect your channel again.")
    return credentials


def upload_video(file_path: Path, title: str, description: str, tags: list[str],
                 privacy_status: str, publish_at: datetime | None = None,
                 made_for_kids: bool = False) -> dict:
    if not file_path.is_file():
        raise RuntimeError("The selected MP4 export no longer exists.")
    credentials = _credentials()
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    status = {"privacyStatus": privacy_status, "selfDeclaredMadeForKids": bool(made_for_kids)}
    if publish_at is not None:
        if privacy_status != "private":
            raise RuntimeError("Scheduled publishing must use Private visibility until its scheduled time.")
        utc_time = publish_at.astimezone(timezone.utc).replace(microsecond=0)
        if utc_time <= datetime.now(timezone.utc):
            raise RuntimeError("Scheduled publish time must be in the future.")
        status["publishAt"] = utc_time.isoformat().replace("+00:00", "Z")
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:30],
            "categoryId": "20",
        },
        "status": status,
    }
    media = MediaFileUpload(str(file_path), mimetype="video/mp4", resumable=True, chunksize=1024 * 1024)
    response = youtube.videos().insert(part="snippet,status", body=body, media_body=media).execute()
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube did not return a video ID.")
    return {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}",
            "privacy_status": privacy_status, "scheduled": publish_at is not None}
