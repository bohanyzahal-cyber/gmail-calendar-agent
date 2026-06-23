from src.calendar_client import MockCalendarClient
from src.gmail_client import MockGmailClient, parse_addr


def test_parse_addr():
    assert parse_addr("Alice Cohen <a@b.com>") == "a@b.com"
    assert parse_addr("plain@x.com") == "plain@x.com"


def test_calendar_free_when_empty():
    r = MockCalendarClient().check_availability(
        "2026-06-24T10:00:00+03:00", "2026-06-24T11:00:00+03:00")
    assert r["available"] is True
    assert r["conflicts"] == []


def test_calendar_detects_overlap():
    c = MockCalendarClient(busy=[("2026-06-24T10:00:00+03:00", "2026-06-24T11:00:00+03:00")])
    r = c.check_availability("2026-06-24T10:30:00+03:00", "2026-06-24T11:30:00+03:00")
    assert r["available"] is False
    assert len(r["conflicts"]) == 1


def test_calendar_adjacent_is_free():
    c = MockCalendarClient(busy=[("2026-06-24T10:00:00+03:00", "2026-06-24T11:00:00+03:00")])
    r = c.check_availability("2026-06-24T11:00:00+03:00", "2026-06-24T12:00:00+03:00")
    assert r["available"] is True


def test_create_event_then_slot_is_busy():
    c = MockCalendarClient()
    ev = c.create_event("X", "2026-06-24T10:00:00+03:00", "2026-06-24T11:00:00+03:00")
    assert ev["id"].startswith("mock-evt")
    assert ev["status"] == "confirmed"
    r = c.check_availability("2026-06-24T10:30:00+03:00", "2026-06-24T10:45:00+03:00")
    assert r["available"] is False


def test_mock_gmail_list_get_draft():
    g = MockGmailClient()
    assert len(g.list_emails(max_results=5)) == 5
    assert g.get_email("e01").id == "e01"
    d = g.create_draft("a@b.com", "Re: x", "body")
    assert d["id"].startswith("mock-draft")
    assert len(g.drafts) == 1
