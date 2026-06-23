"""LLM detect + extract — deterministic MOCK simulation.

This module simulates what a real LLM does when reading an email: it weighs
*intent* cues (positive: someone wants to meet you) against *override* cues
(negative: shipping, promotions, webinars, "no action needed") and only then
extracts the meeting details. It is fully deterministic — no network, no key —
so experiments and tests are reproducible. A real-LLM path can be slotted in
behind the same classify() signature later (see SKILL.md, the live brain).
"""

from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta

from .config import REFERENCE_DATE, TIMEZONE_OFFSET, DEFAULT_DURATION_MIN
from .models import Email, Extraction

# Positive intent: someone proposes meeting the recipient (personal, small-scale).
POS_EN = ["meet", "meeting", "sync", "call", "catch up", "get together", "coffee",
          "lunch", "schedule a", "let's do", "hop on", "see you"]
POS_HE = ["פגיש", "להיפגש", "ניפגש", "נקבע", "סדנ", "שיחה", "קפה", "צהריים",
          "נתעדכן", "להתעדכן", "לשבת"]

# Override cues: transactional / promotional / no-action -> NOT a personal meeting.
NEG_EN = ["shipped", "your order", "track your", "package", "delivery", "arrive",
          "dashboard", "sale", "% off", "discount", "coupon", "code save", "catalog",
          "browse", "webinar", "register now", "unsubscribe", "save your seat",
          "thousands of", "received and filed", "no action needed"]
NEG_HE = ["מבצע", "הנחה", "קופון", "סניפים", "לצפייה", "משלוח", "הזמנה"]

TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2})\b")
DDMM_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})\b")
_MONTHS = ["january", "february", "march", "april", "may", "june",
           "july", "august", "september", "october", "november", "december"]
MONTH_NUM = {m: i for i, m in enumerate(_MONTHS, 1)}
MONTH_RE = re.compile(r"\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2})\b", re.IGNORECASE)
EN_WD = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
         "friday": 4, "saturday": 5, "sunday": 6}
HE_WD = {"ראשון": 6, "שני": 0, "שלישי": 1, "רביעי": 2, "חמישי": 3, "שישי": 4, "שבת": 5}
EN_WD_RE = re.compile(r"\b(" + "|".join(EN_WD) + r")\b", re.IGNORECASE)
HE_WD_RE = re.compile(r"\b(" + "|".join(HE_WD) + r")\b")  # \b avoids matching שבת inside לשבת
DUR_RE = re.compile(r"(\d+)\s*(?:minutes|mins|min|דקות)", re.IGNORECASE)


def _find_time(text: str) -> time | None:
    m = TIME_RE.search(text)
    return time(int(m.group(1)), int(m.group(2))) if m else None


def _find_date(text: str) -> date | None:
    low = text.lower()
    m = DDMM_RE.search(text)
    if m:
        return date(REFERENCE_DATE.year, int(m.group(2)), int(m.group(1)))
    m = MONTH_RE.search(text)
    if m:
        return date(REFERENCE_DATE.year, MONTH_NUM[m.group(1).lower()], int(m.group(2)))
    if "tomorrow" in low or "מחר" in text:
        return REFERENCE_DATE + timedelta(days=1)
    if "today" in low or "היום" in text:
        return REFERENCE_DATE
    wd = None
    m = EN_WD_RE.search(text)
    if m:
        wd = EN_WD[m.group(1).lower()]
    else:
        m = HE_WD_RE.search(text)
        if m:
            wd = HE_WD[m.group(0)]
    if wd is not None:
        days = (wd - REFERENCE_DATE.weekday()) % 7 or 7  # next future occurrence
        return REFERENCE_DATE + timedelta(days=days)
    return None


def _duration(text: str) -> int:
    m = DUR_RE.search(text)
    return int(m.group(1)) if m else DEFAULT_DURATION_MIN


def _location(text: str) -> str:
    for pat in [r"building\s+\w+,?\s*room\s*\d+", r"room\s+\d+", r"zoom",
                r"cafe[^.\n]*", r"חדר[^.\n,]*", r"רחוב[^.\n]*"]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return ""


def _participants(text: str) -> list[str]:
    m = re.search(r"(?:participants?|משתתפים)\s*[:\-]?\s*([^.\n]+)", text, re.IGNORECASE)
    if not m:
        return []
    parts = re.split(r",|\band\b|ו-|ו ", m.group(1))
    return [p.strip() for p in parts if p.strip()][:5]


def _iso(d: date, t: time) -> str:
    return f"{d.isoformat()}T{t.strftime('%H:%M:%S')}{TIMEZONE_OFFSET}"


def classify(email: Email) -> Extraction:
    text = f"{email.subject}\n{email.body}"
    low = text.lower()
    neg = any(n in low for n in NEG_EN) or any(n in text for n in NEG_HE)
    pos = any(p in low for p in POS_EN) or any(p in text for p in POS_HE)
    is_meeting = pos and not neg

    if not is_meeting:
        return Extraction(is_meeting=False, confidence=0.9, source="llm")

    t = _find_time(email.body)
    d = _find_date(email.body)
    has_time, has_date = t is not None, d is not None
    start_iso = end_iso = None
    if has_date and has_time:
        dur = _duration(email.body)
        end_dt = datetime.combine(d, t) + timedelta(minutes=dur)
        start_iso = _iso(d, t)
        end_iso = _iso(end_dt.date(), end_dt.time())

    return Extraction(
        is_meeting=True,
        has_date=has_date,
        has_time=has_time,
        title=email.subject,
        location=_location(text),
        participants=_participants(text),
        start_iso=start_iso,
        end_iso=end_iso,
        confidence=0.92,
        source="llm",
    )
