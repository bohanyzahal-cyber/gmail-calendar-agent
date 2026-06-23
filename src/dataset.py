"""Loader for the labeled email dataset (experiments/datasets/emails.json)."""

from __future__ import annotations

import json
from pathlib import Path

from .models import Category, Email

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "experiments" / "datasets" / "emails.json"


def load_dataset(path: Path | None = None) -> list[Email]:
    raw = json.loads(Path(path or DATASET_PATH).read_text(encoding="utf-8"))
    emails: list[Email] = []
    for r in raw:
        emails.append(
            Email(
                id=r["id"],
                sender=r["sender"],
                subject=r["subject"],
                body=r["body"],
                thread_id=r.get("thread_id", ""),
                message_id=r.get("message_id", ""),
                gold_category=Category(r["category"]) if r.get("category") else None,
                gold_is_meeting=r.get("is_meeting"),
                gold_has_date=r.get("has_date"),
                gold_has_time=r.get("has_time"),
                gold_outcome=r.get("expected_outcome"),
            )
        )
    return emails
