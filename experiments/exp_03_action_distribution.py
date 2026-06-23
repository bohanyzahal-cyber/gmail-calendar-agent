"""Experiment 3 — action distribution.

Runs the full agent (hybrid strategy) over the whole dataset against a mock
calendar pre-seeded with one busy block, and tallies the four outcomes. Shows
the agent does the right *kind* of thing across a realistic, noisy inbox.
"""

from __future__ import annotations

from collections import Counter

from experiments._common import OUTPUT, ensure_output, save_csv, simple_bar
from src.agent import run_agent
from src.calendar_client import MockCalendarClient
from src.config import MOCK_BUSY_SLOTS
from src.dataset import load_dataset
from src.fusion import classify as hybrid
from src.gmail_client import MockGmailClient
from src.models import Outcome


def run() -> list[dict]:
    ensure_output()
    emails = load_dataset()
    gmail = MockGmailClient(emails)
    # Pre-existing commitment overlaps e01 (Wed 24/6 14:00) -> forces one DECLINED.
    calendar = MockCalendarClient(busy=MOCK_BUSY_SLOTS)
    decisions = run_agent(emails, hybrid, gmail, calendar, act=True)
    counts = Counter(d.outcome.value for d in decisions)
    order = [Outcome.CREATED.value, Outcome.DECLINED.value,
             Outcome.NEEDS_INFO.value, Outcome.IGNORED.value]
    rows = [{"outcome": o, "count": counts.get(o, 0)} for o in order]
    save_csv(OUTPUT / "action_distribution.csv", rows, ["outcome", "count"])
    simple_bar(OUTPUT / "action_distribution.png",
               "Agent action distribution (hybrid, mock calendar)",
               order, [counts.get(o, 0) for o in order])
    return rows


if __name__ == "__main__":
    for r in run():
        print(r)
