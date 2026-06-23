"""
gmail_calendar_agent.py — Google API command-line tool (the agent's "hands").

This module is deterministic plumbing only. It contains NO natural-language
understanding: deciding whether an email is a meeting request and extracting the
date/time/place/participants is done by the LLM in the Skill layer
(.vibe/skills/gmail-calendar-agent/SKILL.md), which calls these commands.

Every command prints JSON to stdout so the Skill can parse the result.

Commands
--------
  whoami
  list-emails        [--query Q] [--max N] [--unread-only]
  get-email          --id ID
  check-availability --start ISO --end ISO
  create-event       --summary S --start ISO --end ISO [--description D]
                     [--location L] [--attendees a@b,c@d] [--timezone TZ]
  create-draft       --to ADDR --subject S --body B [--in-reply-to MSGID]
                     [--thread-id TID]

Examples
--------
  uv run gmail_calendar_agent.py list-emails --query "newer_than:7d" --max 10
  uv run gmail_calendar_agent.py get-email --id 1903abc
  uv run gmail_calendar_agent.py check-availability \
      --start 2026-07-01T14:00:00+03:00 --end 2026-07-01T15:00:00+03:00
"""

from __future__ import annotations

import argparse
import base64
import html as html_mod
import json
import re
import sys
from email.message import EmailMessage

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from google_auth import get_credentials


# --------------------------------------------------------------------------- #
# Service helpers
# --------------------------------------------------------------------------- #
def _services():
    creds = get_credentials()
    gmail = build("gmail", "v1", credentials=creds)
    calendar = build("calendar", "v3", credentials=creds)
    return gmail, calendar


def _emit(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------- #
# Gmail body parsing
# --------------------------------------------------------------------------- #
def _header(headers, name, default=""):
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", default)
    return default


def _decode(data: str) -> str:
    return base64.urlsafe_b64decode(data.encode("utf-8")).decode("utf-8", errors="replace")


def _strip_html(html: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html_mod.unescape(text)
    return re.sub(r"[ \t]+", " ", text)


def _walk_parts(payload):
    """Yield (mimeType, decoded_text) for every leaf MIME part."""
    if payload.get("parts"):
        for part in payload["parts"]:
            yield from _walk_parts(part)
    else:
        data = payload.get("body", {}).get("data")
        if data:
            yield payload.get("mimeType", ""), _decode(data)


def _extract_body(payload) -> str:
    plain = html = None
    for mime, text in _walk_parts(payload):
        if mime == "text/plain" and plain is None:
            plain = text
        elif mime == "text/html" and html is None:
            html = text
    if plain is not None:
        return plain.strip()
    if html is not None:
        return _strip_html(html).strip()
    return ""


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def cmd_whoami(args):
    gmail, _ = _services()
    p = gmail.users().getProfile(userId="me").execute()
    _emit({"emailAddress": p.get("emailAddress"), "messagesTotal": p.get("messagesTotal")})


def cmd_list_emails(args):
    gmail, _ = _services()
    query = args.query or "newer_than:7d"
    if args.unread_only:
        query = f"({query}) is:unread"
    resp = gmail.users().messages().list(userId="me", q=query, maxResults=args.max).execute()
    emails = []
    for m in resp.get("messages", []):
        msg = (
            gmail.users()
            .messages()
            .get(
                userId="me",
                id=m["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"],
            )
            .execute()
        )
        headers = msg.get("payload", {}).get("headers", [])
        emails.append(
            {
                "id": m["id"],
                "threadId": msg.get("threadId"),
                "from": _header(headers, "From"),
                "subject": _header(headers, "Subject"),
                "date": _header(headers, "Date"),
                "snippet": msg.get("snippet", ""),
                "unread": "UNREAD" in msg.get("labelIds", []),
            }
        )
    _emit({"query": query, "count": len(emails), "emails": emails})


def cmd_get_email(args):
    gmail, _ = _services()
    msg = gmail.users().messages().get(userId="me", id=args.id, format="full").execute()
    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    _emit(
        {
            "id": msg.get("id"),
            "threadId": msg.get("threadId"),
            "from": _header(headers, "From"),
            "to": _header(headers, "To"),
            "subject": _header(headers, "Subject"),
            "date": _header(headers, "Date"),
            "messageId": _header(headers, "Message-ID"),
            "snippet": msg.get("snippet", ""),
            "body": _extract_body(payload),
        }
    )


def cmd_check_availability(args):
    _, calendar = _services()
    body = {"timeMin": args.start, "timeMax": args.end, "items": [{"id": "primary"}]}
    resp = calendar.freebusy().query(body=body).execute()
    busy = resp["calendars"]["primary"].get("busy", [])
    _emit({"start": args.start, "end": args.end, "available": len(busy) == 0, "conflicts": busy})


def cmd_create_event(args):
    _, calendar = _services()
    event = {
        "summary": args.summary,
        "start": {"dateTime": args.start},
        "end": {"dateTime": args.end},
    }
    if args.timezone:
        event["start"]["timeZone"] = args.timezone
        event["end"]["timeZone"] = args.timezone
    if args.description:
        event["description"] = args.description
    if args.location:
        event["location"] = args.location
    if args.attendees:
        event["attendees"] = [{"email": e.strip()} for e in args.attendees.split(",") if e.strip()]
    created = calendar.events().insert(calendarId="primary", body=event).execute()
    _emit({"id": created["id"], "htmlLink": created.get("htmlLink"), "status": created.get("status")})


def cmd_create_draft(args):
    gmail, _ = _services()
    msg = EmailMessage()
    msg["To"] = args.to
    msg["Subject"] = args.subject
    msg.set_content(args.body)
    if args.in_reply_to:
        msg["In-Reply-To"] = args.in_reply_to
        msg["References"] = args.in_reply_to
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    body = {"message": {"raw": raw}}
    if args.thread_id:
        body["message"]["threadId"] = args.thread_id
    draft = gmail.users().drafts().create(userId="me", body=body).execute()
    _emit({"id": draft["id"], "messageId": draft.get("message", {}).get("id")})


# --------------------------------------------------------------------------- #
# Argument parsing
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Gmail & Calendar agent CLI (Google API wrappers).")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("whoami", help="Print the authorised account.").set_defaults(func=cmd_whoami)

    le = sub.add_parser("list-emails", help="List recent emails (metadata only).")
    le.add_argument("--query", default="newer_than:7d", help='Gmail search query (default "newer_than:7d").')
    le.add_argument("--max", type=int, default=10, help="Max emails to return.")
    le.add_argument("--unread-only", action="store_true", help="Only unread messages.")
    le.set_defaults(func=cmd_list_emails)

    ge = sub.add_parser("get-email", help="Fetch one email with full body.")
    ge.add_argument("--id", required=True)
    ge.set_defaults(func=cmd_get_email)

    ca = sub.add_parser("check-availability", help="Check the primary calendar for a time range.")
    ca.add_argument("--start", required=True, help="ISO-8601 start, e.g. 2026-07-01T14:00:00+03:00")
    ca.add_argument("--end", required=True, help="ISO-8601 end.")
    ca.set_defaults(func=cmd_check_availability)

    ce = sub.add_parser("create-event", help="Create a calendar event on the primary calendar.")
    ce.add_argument("--summary", required=True)
    ce.add_argument("--start", required=True, help="ISO-8601 start.")
    ce.add_argument("--end", required=True, help="ISO-8601 end.")
    ce.add_argument("--description")
    ce.add_argument("--location")
    ce.add_argument("--attendees", help="Comma-separated emails (no invites are sent).")
    ce.add_argument("--timezone", help="IANA tz, e.g. Asia/Jerusalem (optional if offset in start/end).")
    ce.set_defaults(func=cmd_create_event)

    cd = sub.add_parser("create-draft", help="Create a Gmail draft (never sends).")
    cd.add_argument("--to", required=True)
    cd.add_argument("--subject", required=True)
    cd.add_argument("--body", required=True)
    cd.add_argument("--in-reply-to", help="Original Message-ID header, to thread the reply.")
    cd.add_argument("--thread-id", help="Gmail threadId, to keep the draft in the same thread.")
    cd.set_defaults(func=cmd_create_draft)

    return p


def main() -> None:
    # Windows consoles default to cp1252; force UTF-8 so Hebrew JSON prints cleanly.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    args = build_parser().parse_args()
    try:
        args.func(args)
    except HttpError as e:
        _emit({"error": "google_api_error", "detail": str(e)})
        sys.exit(1)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - surface any failure as JSON for the Skill
        _emit({"error": type(e).__name__, "detail": str(e)})
        sys.exit(1)


if __name__ == "__main__":
    main()
