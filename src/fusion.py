"""Hybrid fusion: rules ⊕ LLM.

The LLM drives the decision (it understands context); the rules baseline is used
as a corroborating signal. When the two agree we are highly confident; when they
disagree we keep the LLM's call but lower the confidence so the agent can treat
it more cautiously (e.g. prefer asking over acting). This combines the rules'
cheap recall with the LLM's precision.
"""

from __future__ import annotations

from . import llm, rules
from .models import Email, Extraction


def classify(email: Email) -> Extraction:
    r = rules.classify(email)
    l = llm.classify(email)
    agree = r.is_meeting == l.is_meeting
    return Extraction(
        is_meeting=l.is_meeting,
        has_date=l.has_date,
        has_time=l.has_time,
        title=l.title,
        date_text=l.date_text,
        time_text=l.time_text,
        location=l.location,
        participants=l.participants,
        start_iso=l.start_iso,
        end_iso=l.end_iso,
        confidence=0.95 if agree else 0.7,
        source="hybrid",
    )


# Strategy registry, used by the agent and the experiments.
STRATEGIES = {
    "rules": rules.classify,
    "llm": llm.classify,
    "hybrid": classify,
}
