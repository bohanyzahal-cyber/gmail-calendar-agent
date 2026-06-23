# 📧🗓️ Gmail & Calendar Scheduling Agent

> BIU — *יישומי בינה מלאכותית* · L08 Bonus Assignment
> `mock + live` · `39 tests, 100% backend coverage` · `Skill + Google APIs`

An AI agent that reads your recent Gmail, **understands free-text meeting
requests** (Hebrew & English), checks your Google Calendar, and then **books the
meeting** or **drafts a reply** — proposing another time when you're busy, or
asking for details when the request is vague. A human reviews every draft before
anything is sent.

All natural-language understanding is done by an **LLM via an Agent Skill**; the
Python layer is deterministic plumbing. This is deliberate: a naive rules
baseline is fooled by promotions, shipping notices and webinars that carry a
date/time, and misses keyword-free invitations — so the intelligence lives in the
Skill, not in `if` statements. **And we measured it** (see below).

---

## 🏗️ Architecture — a brain and a pair of hands

```mermaid
flowchart TD
    A[list emails] --> B[get full body]
    B --> C{classify: is this a meeting request?}
    C -- no --> IG[IGNORED]
    C -- yes --> D[extract date / time / place / people]
    D --> E{concrete date AND time?}
    E -- no / multiple --> NI[NEEDS_INFO — draft a question]
    E -- yes --> F[check availability]
    F -- free --> CR[CREATED — create event]
    F -- busy --> DE[DECLINED — draft an alternative]
```

| Layer | Where | Role |
|---|---|---|
| 🧠 Brain (LLM) | `.claude/skills/` | Understands, decides, orchestrates |
| ✋ Hands | `gmail_calendar_agent.py`, `src/` | Google API calls + deterministic loop |

**Two modes, one interface:** `mock` (offline, deterministic — used by tests &
experiments) and `live` (real Gmail/Calendar via OAuth). See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 📊 Does the LLM actually beat rules? (measured)

Over an 18-email labeled dataset (5 behaviour categories, Hebrew + English) —
full report at `output/report.html`:

| Strategy | Detection acc. | Precision | Boundary acc. |
|---|---|---|---|
| rules (baseline) | 78% | 0.77 | 45% |
| **LLM (mock)** | **100%** | **1.00** | **100%** |
| **hybrid** | **100%** | **1.00** | **100%** |

The rules baseline's errors land on exactly the costly cases: it flags a
shipping notice / promo / webinar as meetings, and misses "let's grab coffee
sometime". Reproduce with `uv run python -m experiments.run_all`.

## 📂 Repository layout

```
gmail_calendar_agent.py    live Google-API CLI (the Skill's hands)
verify_google_auth.py      one-time OAuth smoke test
seed_test_emails.py        inject practice emails into a real inbox
src/                       models · config · dataset · rules · llm · fusion ·
                           gmail_client · calendar_client · agent · run
experiments/               labeled dataset + 3 experiments + run_all
tests/                     39 tests (100% backend coverage)
.claude/skills/            scan-inbox · schedule-meeting · meeting-scheduler
docs/                      PRD · PLAN · TODO · ARCHITECTURE · GOOGLE_SETUP · LIVE_SETUP
output/                    generated: report.html + CSV/PNG
screenshots/               documenting screenshots (see screenshots/README.md)
```

## 🚀 Quickstart (mock — no setup)

```bash
uv sync
uv run python -m src.run               # agent decisions over the dataset
uv run python -m experiments.run_all   # experiments -> output/report.html
uv run pytest                          # 39 tests
```

## 🔐 Live mode (real Gmail + Calendar)
Follow [docs/GOOGLE_SETUP.md](docs/GOOGLE_SETUP.md) (OAuth Client + Token), then
[docs/LIVE_SETUP.md](docs/LIVE_SETUP.md). In short:
```bash
uv run verify_google_auth.py           # one-time consent -> token.json
uv run seed_test_emails.py             # optional: practice emails
# then invoke the `meeting-scheduler` Skill, or:
AGENT_MODE=live uv run python -m src.run --query "newer_than:3d" --act
```

## 📸 Screenshots

| | |
|---|---|
| ![OAuth verify](screenshots/01-oauth-verify.png) | ![Agent run](screenshots/02-agent-run.png) |
| **OAuth verified** — draft + event created | **Agent triaging the inbox** — created 4 / declined 1 / needs_info 6 / ignored 7 |
| ![Calendar event](screenshots/03-calendar-event.png) | ![Draft reply](screenshots/04-draft-reply.png) |
| **Events created on the calendar** | **Drafts the agent wrote** (e.g. "needs info", alternative time) |

### Experiment report (`output/report.html`)

![Experiment report](screenshots/05-report.png)

| | | |
|---|---|---|
| ![Detection](screenshots/06-exp1-detection.png) | ![Boundary](screenshots/07-exp2-boundary.png) | ![Actions](screenshots/08-exp3-actions.png) |
| Detection: rules 78% → LLM/hybrid 100% | Boundary: rules 45% → 100% | Action distribution |

## 🛡️ Security
`credentials.json` and `token.json` are **secrets** and are git-ignored — **never
commit them** (an explicit assignment rule). The agent uses `gmail.modify` (it can
draft but **cannot send**) and only ever creates drafts.

## 📑 Docs
[PRD](docs/PRD.md) · [PLAN](docs/PLAN.md) · [TODO](docs/TODO.md) ·
[Architecture](docs/ARCHITECTURE.md) · [Google setup](docs/GOOGLE_SETUP.md) ·
[Running](docs/LIVE_SETUP.md) · [Prompt journal](prompts/journal.md)
