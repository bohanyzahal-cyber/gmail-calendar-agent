# Architecture

## Two layers: a brain and a pair of hands

| Layer | Where | Responsibility |
|---|---|---|
| 🧠 **Brain** (LLM) | `.claude/skills/*` | Reads mail, classifies, extracts details, decides, orchestrates. |
| ✋ **Hands** (deterministic) | `gmail_calendar_agent.py`, `src/` | Google API calls + the deterministic agent loop. No NLU in the live CLI. |

The natural-language understanding lives in the **Skill**, not in `if` statements.
A naive rules baseline classifies meeting emails correctly only ~78% of the time
here (and just 45% on the "is it actionable?" boundary), with its errors landing
on exactly the costly cases — see [the experiment report](../output/report.html).

## Two execution modes

```
AGENT_MODE = mock   (default)        AGENT_MODE = live
  └─ in-memory backends               └─ real Google Gmail + Calendar APIs
  └─ labeled dataset (18 emails)      └─ your inbox
  └─ deterministic, no network        └─ OAuth (credentials.json / token.json)
  └─ used by tests + experiments      └─ used by the Skill for real runs
```

Both backends implement the same interface, so the same agent logic runs in
either mode (`src/gmail_client.py`, `src/calendar_client.py`).

## Pipeline

```mermaid
flowchart TD
    A[list emails] --> B[get full body]
    B --> C{classify: is_meeting?}
    C -- no --> IG[IGNORED]
    C -- yes --> D[extract date/time/place/people]
    D --> E{concrete date AND time?}
    E -- no --> NI[NEEDS_INFO -> draft a question]
    E -- yes --> F[check availability]
    F -- free --> CR[CREATED -> create event]
    F -- busy --> DE[DECLINED -> draft an alternative]
```

Classification has three interchangeable strategies (`src/fusion.py::STRATEGIES`):
- **rules** (`src/rules.py`) — keyword + date/time patterns. Naive baseline.
- **llm** (`src/llm.py`) — deterministic mock of an LLM: weighs positive intent
  cues against negative override cues (shipping/promo/webinar/FYI), then extracts
  and resolves dates. A real-LLM path slots in behind the same `classify()`.
- **hybrid** (`src/fusion.py`) — LLM decides; rules corroborate (confidence).

## Module map

```
src/
  models.py          dataclasses: Email, Extraction, Decision; Category/Outcome enums
  config.py          mode toggle + deterministic REFERENCE_DATE
  dataset.py         loads experiments/datasets/emails.json
  rules.py           rules-only baseline classifier
  llm.py             deterministic mock LLM (detect + extract + resolve dates)
  fusion.py          hybrid strategy + STRATEGIES registry
  gmail_client.py    MockGmailClient + LiveGmailClient (+ parse_addr)
  calendar_client.py MockCalendarClient + LiveCalendarClient (freebusy overlap)
  agent.py           decide() + run_agent(): the four-outcome loop
  run.py             unified CLI runner (mock/live)
experiments/         labeled dataset + 3 experiments + run_all -> output/report.html
tests/               39 tests, 100% backend-logic coverage
gmail_calendar_agent.py   the live Google-API CLI used by the Skills
```
