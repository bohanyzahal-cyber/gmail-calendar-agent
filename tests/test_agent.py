from collections import Counter

from src import rules
from src.agent import decide, run_agent
from src.calendar_client import MockCalendarClient
from src.dataset import load_dataset
from src.fusion import classify as hybrid
from src.gmail_client import MockGmailClient
from src.models import Outcome

EMAILS = {e.id: e for e in load_dataset()}
BUSY = [("2026-06-24T14:00:00+03:00", "2026-06-24T15:00:00+03:00")]


def test_decide_ignored():
    o, _ = decide(hybrid(EMAILS["e12"]), MockCalendarClient())
    assert o is Outcome.IGNORED


def test_decide_needs_info_missing_time():
    o, _ = decide(hybrid(EMAILS["e06"]), MockCalendarClient())
    assert o is Outcome.NEEDS_INFO


def test_decide_needs_info_missing_date():
    o, _ = decide(hybrid(EMAILS["e09"]), MockCalendarClient())
    assert o is Outcome.NEEDS_INFO


def test_decide_created_when_free():
    o, _ = decide(hybrid(EMAILS["e01"]), MockCalendarClient())
    assert o is Outcome.CREATED


def test_decide_declined_when_busy():
    o, _ = decide(hybrid(EMAILS["e01"]), MockCalendarClient(busy=BUSY))
    assert o is Outcome.DECLINED


def test_rules_clear_invite_is_needs_info_without_resolved_slot():
    # rules detects date/time tokens but resolves no start_iso -> cannot schedule.
    o, _ = decide(rules.classify(EMAILS["e01"]), MockCalendarClient())
    assert o is Outcome.NEEDS_INFO


def test_run_agent_distribution_and_side_effects():
    emails = load_dataset()
    gmail, cal = MockGmailClient(emails), MockCalendarClient(busy=BUSY)
    decisions = run_agent(emails, hybrid, gmail, cal, act=True)
    c = Counter(d.outcome.value for d in decisions)
    assert c["created"] == 4
    assert c["declined"] == 1
    assert c["needs_info"] == 6
    assert c["ignored"] == 7
    assert len(cal.created) == 4
    assert len(gmail.drafts) == 7


def test_run_agent_dry_run_has_no_side_effects():
    emails = load_dataset()
    gmail, cal = MockGmailClient(emails), MockCalendarClient()
    run_agent(emails, hybrid, gmail, cal, act=False)
    assert cal.created == []
    assert gmail.drafts == []
