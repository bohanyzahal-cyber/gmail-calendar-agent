"""Shared data model for the agent pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Category(str, Enum):
    """The 5 behaviour categories in the labeled dataset."""

    CLEAR_INVITE = "clear_invite"   # meeting request with a concrete date AND time
    MISSING_TIME = "missing_time"   # meeting request with a date but no time
    MISSING_DATE = "missing_date"   # meeting request with no concrete date
    NOT_MEETING = "not_meeting"     # informational / FYI / question (no meeting)
    PROMO = "promo"                 # newsletter / promotion / mass webinar


class Outcome(str, Enum):
    """What the agent decided to do with an email."""

    CREATED = "created"        # event created on the calendar
    DECLINED = "declined"      # slot busy -> drafted an alternative
    NEEDS_INFO = "needs_info"  # meeting intent but missing date/time -> drafted a question
    IGNORED = "ignored"        # not a meeting request -> no action


@dataclass
class Email:
    id: str
    sender: str
    subject: str
    body: str
    thread_id: str = ""
    message_id: str = ""
    # Gold labels — present only in the labeled dataset (None for live mail).
    gold_category: Optional[Category] = None
    gold_is_meeting: Optional[bool] = None
    gold_has_date: Optional[bool] = None
    gold_has_time: Optional[bool] = None
    gold_outcome: Optional[str] = None


@dataclass
class Extraction:
    """Result of classifying + extracting from one email."""

    is_meeting: bool
    has_date: bool = False
    has_time: bool = False
    title: str = ""
    date_text: str = ""
    time_text: str = ""
    location: str = ""
    participants: list[str] = field(default_factory=list)
    start_iso: Optional[str] = None
    end_iso: Optional[str] = None
    confidence: float = 0.0
    source: str = ""  # "rules" | "llm" | "hybrid"


@dataclass
class Decision:
    """The agent's final decision for one email."""

    email_id: str
    is_meeting: bool
    outcome: Outcome
    reason: str
    extraction: Optional[Extraction] = None
    action: str = ""
