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


def get_mode() -> str:
    """Return 'mock' (default) or 'live'."""
    return os.environ.get("AGENT_MODE", "mock").strip().lower()


def is_live() -> bool:
    return get_mode() == "live"
