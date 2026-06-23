"""Experiment 2 — boundary handling.

Over the meeting emails only, does each strategy correctly decide between
"actionable" (concrete date AND time -> schedule) and "needs_info" (missing
date/time -> ask)? This is the policy that turns a vague request into a polite
clarification instead of a wrong calendar event.
"""

from __future__ import annotations

from experiments._common import OUTPUT, ensure_output, save_csv, simple_bar
from src.agent import decide
from src.calendar_client import MockCalendarClient
from src.dataset import load_dataset
from src.fusion import STRATEGIES
from src.models import Outcome


def run() -> list[dict]:
    ensure_output()
    emails = [e for e in load_dataset() if e.gold_is_meeting]
    calendar = MockCalendarClient()  # empty -> a complete request is "actionable"
    rows: list[dict] = []
    chart: dict[str, float] = {}
    for name, fn in STRATEGIES.items():
        correct = 0
        for e in emails:
            outcome, _ = decide(fn(e), calendar)
            gold_needs_info = e.gold_category.value in ("missing_time", "missing_date")
            got_needs_info = outcome is Outcome.NEEDS_INFO
            correct += int(gold_needs_info == got_needs_info)
        acc = correct / len(emails)
        rows.append({"strategy": name, "boundary_accuracy": round(acc, 3),
                     "correct": correct, "total": len(emails)})
        chart[name] = round(acc, 3)
    save_csv(OUTPUT / "boundary_cases.csv", rows,
             ["strategy", "boundary_accuracy", "correct", "total"])
    simple_bar(OUTPUT / "boundary_cases.png",
               "Boundary handling: needs_info vs actionable",
               list(chart.keys()), list(chart.values()), ylabel="accuracy")
    return rows


if __name__ == "__main__":
    for r in run():
        print(r)
