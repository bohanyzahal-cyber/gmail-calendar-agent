"""Configuration and constants.

MOCK MODE is deterministic on purpose: a fixed REFERENCE_DATE means relative
dates ("tomorrow", "next Tuesday") always resolve to the same calendar day, so
experiments and tests are reproducible.
"""

from __future__ import annotations

import os
from datetime import date

# Deterministic "today" used in MOCK MODE for resolving relative dates.
REFERENCE_DATE = date(2026, 6, 23)  # Tuesday, 23 June 2026
TIMEZONE_OFFSET = "+03:00"          # Asia/Jerusalem (IDT)

DEFAULT_DURATION_MIN = 60

# A pre-existing commitment used in MOCK MODE so the agent's DECLINED branch is
# demonstrable: it overlaps one dataset meeting (e01, Wed 24/6 14:00), which the
# agent then declines and offers to reschedule. Shared by src.run and exp_03 so
# the runnable agent and the published report agree.
MOCK_BUSY_SLOTS: list[tuple[str, str]] = [
    ("2026-06-24T14:00:00+03:00", "2026-06-24T15:00:00+03:00"),
]


def get_mode() -> str:
    """Return 'mock' (default) or 'live'."""
    return os.environ.get("AGENT_MODE", "mock").strip().lower()


def is_live() -> bool:
    return get_mode() == "live"
