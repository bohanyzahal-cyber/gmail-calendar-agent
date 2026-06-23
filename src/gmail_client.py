"""Gmail backends: a deterministic mock (serves the labeled dataset) and the
live Google path. Both expose:
    list_emails(query, max_results) -> list[Email]
    get_email(email_id) -> Email
    create_draft(to, subject, body, in_reply_to, thread_id) -> {id, ...}
"""

from __future__ import annotations

import re

from .config import is_live
from .dataset import load_dataset
from .models import Email


def parse_addr(sender: str) -> str:
    """'Alice Cohen <a@b.com>' -> 'a@b.com'."""
    m = re.search(r"<([^>]+)>", sender)
    return m.group(1) if m else sender.strip()


class MockGmailClient:
    def __init__(self, emails: list[Email] | None = None):
        self.emails = emails if emails is not None else load_dataset()
        self.by_id = {e.id: e for e in self.emails}
        self.drafts: list[dict] = []

    def list_emails(self, query: str = "", max_results: int = 50) -> list[Email]:
        return self.emails[:max_results]

    def get_email(self, email_id: str) -> Email:
        return self.by_id[email_id]

    def create_draft(self, to, subject, body, in_reply_to="", thread_id="") -> dict:
        d = {"id": f"mock-draft-{len(self.drafts) + 1}", "to": to, "subject": subject, "body": body}
        self.drafts.append(d)
        return d


class LiveGmailClient:  # pragma: no cover - exercised only against the live API
    def __init__(self):
        from googleapiclient.discovery import build
        from google_auth import get_credentials
        self.svc = build("gmail", "v1", credentials=get_credentials())

    def list_emails(self, query: str = "newer_than:7d", max_results: int = 15) -> list[Email]:
        resp = self.svc.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
        out: list[Email] = []
        for m in resp.get("messages", []):
            msg = self.svc.users().messages().get(
                userId="me", id=m["id"], format="metadata",
                metadataHeaders=["From", "Subject", "Date"],
            ).execute()
            h = {x["name"].lower(): x["value"] for x in msg.get("payload", {}).get("headers", [])}
            out.append(Email(id=m["id"], sender=h.get("from", ""), subject=h.get("subject", ""),
                             body=msg.get("snippet", ""), thread_id=msg.get("threadId", "")))
        return out

    def get_email(self, email_id: str) -> Email:
        import base64
        msg = self.svc.users().messages().get(userId="me", id=email_id, format="full").execute()
        payload = msg.get("payload", {})
        headers = {x["name"].lower(): x["value"] for x in payload.get("headers", [])}

        def walk(p):
            if p.get("parts"):
                for c in p["parts"]:
                    yield from walk(c)
            else:
                data = p.get("body", {}).get("data")
                if data:
                    yield p.get("mimeType", ""), base64.urlsafe_b64decode(data).decode("utf-8", "replace")

        body = ""
        for mime, text in walk(payload):
            if mime == "text/plain":
                body = text
                break
        return Email(id=msg["id"], sender=headers.get("from", ""), subject=headers.get("subject", ""),
                     body=body or msg.get("snippet", ""), thread_id=msg.get("threadId", ""),
                     message_id=headers.get("message-id", ""))

    def create_draft(self, to, subject, body, in_reply_to="", thread_id="") -> dict:
        import base64
        from email.message import EmailMessage
        m = EmailMessage()
        m["To"] = to
        m["Subject"] = subject
        m.set_content(body)
        if in_reply_to:
            m["In-Reply-To"] = in_reply_to
            m["References"] = in_reply_to
        raw = base64.urlsafe_b64encode(m.as_bytes()).decode()
        msg_body = {"message": {"raw": raw}}
        if thread_id:
            msg_body["message"]["threadId"] = thread_id
        d = self.svc.users().drafts().create(userId="me", body=msg_body).execute()
        return {"id": d["id"], "messageId": d.get("message", {}).get("id")}


def get_gmail_client():
    return LiveGmailClient() if is_live() else MockGmailClient()
