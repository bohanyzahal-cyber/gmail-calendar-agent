"""Shared Google OAuth helper for the Gmail & Calendar agent.

Loads (or creates) user credentials for the Gmail + Calendar scopes and caches
them in token.json. credentials.json (the OAuth *client*) must exist in the
project root — see README for how to obtain it.

SECURITY: credentials.json and token.json are secrets (git-ignored). Never commit.
"""

from __future__ import annotations

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# gmail.modify -> read + create drafts (NOT auto-send).  calendar -> manage events.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]

ROOT = Path(__file__).resolve().parent
CREDENTIALS_FILE = ROOT / "credentials.json"
TOKEN_FILE = ROOT / "token.json"


def get_credentials() -> Credentials:
    """Return valid user credentials, running the browser OAuth flow if needed."""
    creds: Credentials | None = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise SystemExit(
                    f"Missing {CREDENTIALS_FILE.name}. Download your *Desktop* OAuth "
                    "client JSON from Google Cloud and save it as credentials.json in "
                    "the project root (see README)."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    return creds
