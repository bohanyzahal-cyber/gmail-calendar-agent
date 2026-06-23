"""The agent loop.

For each email: classify (rules / llm / hybrid), then decide one of four
outcomes and (optionally) act through the Gmail/Calendar clients:

    IGNORED     not a meeting request                      -> nothing
    NEEDS_INFO  meeting intent but missing date/time        -> draft a question
    CREATED     concrete time and the slot is free          -> create the event
    DECLINED    concrete time but the slot is busy          -> draft an alternative

This is the deterministic backbone exercised by the experiments and tests. In a
LIVE run the same outcomes are produced; the natural-language drafting is done by
the LLM via the Skill (see .claude/skills/), which is richer than the templates
below.
"""

from __future__ import annotations

from typing import Callable

from .gmail_client import parse_addr
from .models import Decision, Email, Extraction, Outcome


def _clarify_body(email: Email, missing: str) -> str:
    return (f"Hi,\n\nHappy to meet about \"{email.subject}\". I just need one detail — "
            f"could you confirm a specific {missing}? I'll put it on the calendar right away.\n\nThanks!")


def _alternative_body(email: Email) -> str:
    return (f"Hi,\n\nThanks for the note about \"{email.subject}\". That time is already taken "
            f"on my side — could we find another slot? I'm fairly flexible nearby.\n\nThanks!")


def decide(ext: Extraction, calendar) -> tuple[Outcome, str]:
    if not ext.is_meeting:
        return Outcome.IGNORED, "not a meeting request"
    # Actionable only if we resolved a concrete, bookable slot.
    if not (ext.has_date and ext.has_time and ext.start_iso and ext.end_iso):
        if not ext.has_date:
            missing = "date"
        elif not ext.has_time:
            missing = "time"
        else:
            missing = "a resolvable date/time"
        return Outcome.NEEDS_INFO, f"meeting intent but missing {missing}"
    avail = calendar.check_availability(ext.start_iso, ext.end_iso)
    if avail["available"]:
        return Outcome.CREATED, "the proposed slot is free"
    return Outcome.DECLINED, "the proposed slot is busy"


def run_agent(emails: list[Email], classify_fn: Callable[[Email], Extraction],
              gmail, calendar, act: bool = True) -> list[Decision]:
    decisions: list[Decision] = []
    for email in emails:
        ext = classify_fn(email)
        outcome, reason = decide(ext, calendar)
        action = ""
        if act:
            if outcome is Outcome.CREATED:
                ev = calendar.create_event(ext.title or email.subject, ext.start_iso, ext.end_iso,
                                           location=ext.location)
                action = f"event:{ev['id']}"
            elif outcome is Outcome.NEEDS_INFO:
                missing = "date" if not ext.has_date else "time"
                d = gmail.create_draft(parse_addr(email.sender), f"Re: {email.subject}",
                                       _clarify_body(email, missing), email.message_id, email.thread_id)
                action = f"draft:{d['id']}"
            elif outcome is Outcome.DECLINED:
                d = gmail.create_draft(parse_addr(email.sender), f"Re: {email.subject}",
                                       _alternative_body(email), email.message_id, email.thread_id)
                action = f"draft:{d['id']}"
        decisions.append(Decision(email.id, ext.is_meeting, outcome, reason, ext, action))
    return decisions
