# TODO

## Setup
- [x] `uv` + dependencies (`uv sync`)
- [x] `.gitignore` protecting secrets; `.env.example`
- [x] Google Cloud project + Gmail/Calendar APIs enabled
- [x] Consent screen (External) + self as Test user + scopes
- [x] Desktop OAuth client → `credentials.json`
- [x] `uv run verify_google_auth.py` passes (draft + event, `token.json` created)

## Build
- [x] Live API CLI (`gmail_calendar_agent.py`)
- [x] `src/` package: models, config, dataset, rules, llm, fusion, clients, agent, run
- [x] Mock + live backends behind one interface
- [x] Labeled dataset (18 emails, 5 categories)
- [x] Agent loop (created / declined / needs_info / ignored)
- [x] `.claude/skills/`: scan-inbox + schedule-meeting + meeting-scheduler

## Verify
- [x] 38 tests passing, 100% backend coverage (`uv run pytest --cov=src`)
- [x] Experiments + report (`uv run python -m experiments.run_all` → `output/report.html`)
- [x] End-to-end live run created real events + drafts
- [x] Practice emails: `uv run seed_test_emails.py` (`--cleanup` to remove)

## Deliver
- [ ] Capture screenshots into `screenshots/` (01–05)
- [ ] Push to a **public** GitHub repo; confirm `credentials.json` / `token.json`
      / `.seeded_ids.json` were NOT committed
- [ ] Fill `biu-IDF-ex01` (8-char group code, members EN+HE + IDs, repo link)
- [ ] Export `<code>ex01.pdf`, submit on Moodle (each member separately)
