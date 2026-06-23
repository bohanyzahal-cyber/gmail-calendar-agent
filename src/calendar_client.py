"""Calendar backends: a deterministic in-memory mock and the live Google path.

Both expose the same interface:
    check_availability(start_iso, end_iso) -> {available, conflicts, ...}
    create_event(summary, start_iso, end_iso, ...) -> {id, htmlLink, status}
"""

from __future__ import annotations

from datetime import datetime

from .config import is_live


def _parse(iso: str) -> datetime:
    return datetime.fromisoformat(iso)


class MockCalendarClient:
    """In-memory calendar. `busy` is a list of (start_iso, end_iso) tuples."""

    def __init__(self, busy: list[tuple[str, str]] | None = None):
        self.busy = [(_parse(s), _parse(e)) for s, e in (busy or [])]
        self.created: list[dict] = []

    def check_availability(self, start_iso: str, end_iso: str) -> dict:
        s, e = _parse(start_iso), _parse(end_iso)
        conflicts = [
            {"start": bs.isoformat(), "end": be.isoformat()}
            for bs, be in self.busy
            if bs < e and s < be  # interval overlap
        ]
        return {"start": start_iso, "end": end_iso,
                "available": not conflicts, "conflicts": conflicts}

    def create_event(self, summary, start_iso, end_iso, description="", location="", attendees=None) -> dict:
        eid = f"mock-evt-{len(self.created) + 1}"
        self.created.append({"id": eid, "summary": summary, "start": start_iso, "end": end_iso})
        self.busy.append((_parse(start_iso), _parse(end_iso)))  # now it's taken
        return {"id": eid, "htmlLink": f"https://calendar.example/{eid}", "status": "confirmed"}


class LiveCalendarClient:  # pragma: no cover - exercised only against the live API
    """Thin wrapper over the real Google Calendar API."""

    def __init__(self):
        from googleapiclient.discovery import build
        from google_auth import get_credentials
        self.svc = build("calendar", "v3", credentials=get_credentials())

    def check_availability(self, start_iso: str, end_iso: str) -> dict:
        body = {"timeMin": start_iso, "timeMax": end_iso, "items": [{"id": "primary"}]}
        resp = self.svc.freebusy().query(body=body).execute()
        busy = resp["calendars"]["primary"].get("busy", [])
        return {"start": start_iso, "end": end_iso, "available": not busy, "conflicts": busy}

    def create_event(self, summary, start_iso, end_iso, description="", location="", attendees=None) -> dict:
        event = {"summary": summary, "start": {"dateTime": start_iso}, "end": {"dateTime": end_iso}}
        if description:
            event["description"] = description
        if location:
            event["location"] = location
        if attendees:
            event["attendees"] = [{"email": a} for a in attendees]
        ev = self.svc.events().insert(calendarId="primary", body=event).execute()
        return {"id": ev["id"], "htmlLink": ev.get("htmlLink"), "status": ev.get("status")}


def get_calendar_client(busy: list[tuple[str, str]] | None = None):
    return LiveCalendarClient() if is_live() else MockCalendarClient(busy=busy)
