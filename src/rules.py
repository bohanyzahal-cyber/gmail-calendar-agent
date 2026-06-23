"""Rules-only baseline classifier (deliberately naive).

Flags an email as a meeting request if it contains a meeting keyword OR a
time/date token. It has NO understanding of context, so it is fooled by
shipping notices, promotions and webinars that happen to carry a date/time,
and it misses free-text invitations that use no keyword. This baseline exists
to be *measured* against the LLM — not to be good.
"""

from __future__ import annotations

import re

from .models import Email, Extraction

MEETING_KEYWORDS = [
    "meet", "meeting", "sync", "call", "appointment", "schedule", "invite", "invitation",
    "פגישה", "להיפגש", "ניפגש", "נקבע", "סדנה", "שיחה",
]

TIME_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
DATE_RE = re.compile(
    r"\b\d{1,2}/\d{1,2}\b"
    r"|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b"
    r"|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b"
    r"|(?:ראשון|שני|שלישי|רביעי|חמישי|שישי|שבת)",
    re.IGNORECASE,
)


def classify(email: Email) -> Extraction:
    text = f"{email.subject}\n{email.body}"
    low = text.lower()
    has_kw = any(k in low for k in MEETING_KEYWORDS)
    has_time = bool(TIME_RE.search(email.body))
    has_date = bool(DATE_RE.search(email.body))
    is_meeting = has_kw or has_time or has_date
    return Extraction(
        is_meeting=is_meeting,
        has_date=has_date,
        has_time=has_time,
        title=email.subject if is_meeting else "",
        confidence=0.5,
        source="rules",
    )
