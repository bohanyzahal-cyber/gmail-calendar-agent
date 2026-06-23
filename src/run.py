"""Unified agent runner (deterministic backbone, both modes).

  uv run python -m src.run                       # mock mode: decisions over the dataset
  AGENT_MODE=live uv run python -m src.run --act # live mode: act on real Gmail/Calendar

In mock mode it uses the labeled dataset + in-memory backends (no side effects
unless --act). In live mode it reads real Gmail and (with --act) creates events
and drafts. The rich natural-language drafting is done by the LLM via the Skill;
this runner is the deterministic loop used for demos, experiments and tests.
"""

from __future__ import annotations

import argparse
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:  # noqa: BLE001
    pass

from .agent import run_agent
from .calendar_client import get_calendar_client
from .config import MOCK_BUSY_SLOTS, get_mode, is_live
from .fusion import classify as hybrid
from .gmail_client import get_gmail_client


def main() -> None:
    ap = argparse.ArgumentParser(description="Run the meeting-scheduler agent.")
    ap.add_argument("--query", default="newer_than:7d", help="Gmail query (live mode).")
    ap.add_argument("--max", type=int, default=50, help="Max emails to scan.")
    ap.add_argument("--act", action="store_true", help="Actually create events/drafts.")
    args = ap.parse_args()

    mode = get_mode()
    gmail = get_gmail_client()
    # In mock mode, seed a pre-existing commitment so the DECLINED branch is shown
    # (and the run matches the published report). Live mode uses the real calendar.
    calendar = get_calendar_client(busy=None if is_live() else MOCK_BUSY_SLOTS)
    emails = gmail.list_emails(args.query, args.max)

    decisions = run_agent(emails, hybrid, gmail, calendar, act=args.act)
    print(f"mode={mode}  emails={len(emails)}  act={args.act}")
    for d in decisions:
        print(f"  {d.email_id:6} {d.outcome.value:11} {d.reason}  {d.action}")


if __name__ == "__main__":
    main()
