"""
verify_google_auth.py
----------------------
Smoke test for the Gmail + Google Calendar OAuth setup ("Token-Based OAuth").

Run this ONCE after placing credentials.json in this folder:
    uv run verify_google_auth.py

What it does:
  1. Opens a browser for Google sign-in (first run only) and saves token.json.
  2. Creates a test DRAFT in your Gmail (it does NOT send anything).
  3. Creates a test event in your primary Google Calendar (4 hours from now).

If you see "Draft created" and "Calendar event created" with a link,
your Client + Token are working and you can start building the agent.

SECURITY: credentials.json and token.json must NEVER be committed to GitHub.
They are already listed in .gitignore.
"""

from __future__ import annotations

import base64
from datetime import datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# gmail.modify -> read + create drafts (NOT auto-send).  calendar -> manage events.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def get_credentials() -> Credentials:
    creds: Credentials | None = None
    if Path(TOKEN_FILE).exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        Path(TOKEN_FILE).write_text(creds.to_json(), encoding="utf-8")

    return creds


def create_gmail_draft(gmail_service) -> str:
    me = gmail_service.users().getProfile(userId="me").execute()["emailAddress"]
    msg = EmailMessage()
    msg["To"] = me
    msg["Subject"] = "Test draft from Python"
    msg.set_content("This is a minimal test draft created by the OAuth smoke test.")
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = (
        gmail_service.users()
        .drafts()
        .create(userId="me", body={"message": {"raw": raw}})
        .execute()
    )
    return draft["id"]


def create_calendar_event(calendar_service) -> tuple[str, str]:
    start = datetime.now().astimezone() + timedelta(hours=4)
    end = start + timedelta(hours=1)
    event = {
        "summary": "Python API test event",
        "description": "Minimal test event created by the OAuth smoke test.",
        "start": {"dateTime": start.isoformat()},
        "end": {"dateTime": end.isoformat()},
    }
    created = (
        calendar_service.events()
        .insert(calendarId="primary", body=event)
        .execute()
    )
    return created["id"], created.get("htmlLink", "")


def main() -> None:
    creds = get_credentials()
    gmail_service = build("gmail", "v1", credentials=creds)
    calendar_service = build("calendar", "v3", credentials=creds)

    draft_id = create_gmail_draft(gmail_service)
    event_id, event_link = create_calendar_event(calendar_service)

    print("\n=== OAuth smoke test passed ===")
    print(f"Draft created:          {draft_id}")
    print(f"Calendar event created: {event_id}")
    print(f"Event link:             {event_link}")
    print("\nCheck your Gmail 'Drafts' and your Google Calendar to confirm.")


if __name__ == "__main__":
    main()
