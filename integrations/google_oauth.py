import os
import pickle
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from backend.config import get_settings

settings = get_settings()
TOKEN_DIR = os.path.join(settings.chroma_persist_dir, "tokens")

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
]
CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar"]
DRIVE_SCOPES = ["https://www.googleapis.com/auth/drive.file"]

SERVICE_SCOPES = {
    "gmail": GMAIL_SCOPES,
    "calendar": CALENDAR_SCOPES,
    "drive": DRIVE_SCOPES,
}


def exchange_code_for_token(code: str, service: str = "gmail"):
    scopes = SERVICE_SCOPES.get(service, GMAIL_SCOPES)
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.google_redirect_uri],
            }
        },
        scopes=scopes,
    )
    flow.redirect_uri = settings.google_redirect_uri
    flow.fetch_token(code=code)
    return flow.credentials


def get_google_service(service_name: str, user_id: str, api_name: str, api_version: str):
    creds = _load_credentials(user_id, service_name)
    return build(api_name, api_version, credentials=creds)


def _load_credentials(user_id: str, service_name: str) -> Credentials:
    os.makedirs(TOKEN_DIR, exist_ok=True)
    token_path = os.path.join(TOKEN_DIR, f"{service_name}_{user_id}.pickle")
    creds = None
    if os.path.exists(token_path):
        with open(token_path, "rb") as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(token_path, "wb") as f:
                pickle.dump(creds, f)
        else:
            raise PermissionError(f"{service_name} not authenticated. Authenticate first.")
    return creds


def save_token(user_id: str, service_name: str, creds: Credentials):
    os.makedirs(TOKEN_DIR, exist_ok=True)
    token_path = os.path.join(TOKEN_DIR, f"{service_name}_{user_id}.pickle")
    with open(token_path, "wb") as f:
        pickle.dump(creds, f)


def is_authenticated(user_id: str, service_name: str) -> bool:
    token_path = os.path.join(TOKEN_DIR, f"{service_name}_{user_id}.pickle")
    return os.path.exists(token_path)
