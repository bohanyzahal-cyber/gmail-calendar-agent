# PLAN — Gmail & Calendar Scheduling Agent

Status: ✅ done · 🔧 in progress · ⬜ todo.

## M0 — Environment & OAuth  ✅
- ✅ Scaffold, `.gitignore`, `pyproject.toml`, `uv` + deps.
- ✅ Google Cloud Client/Token; `verify_google_auth.py` passes (draft + event).

## M1 — Live Google API CLI ("hands")  ✅
- ✅ `gmail_calendar_agent.py`: whoami / list-emails / get-email /
  check-availability / create-event / create-draft (JSON output, UTF-8 safe).

## M2 — Mock mode + classifiers  ✅
- ✅ `src/` package; mock + live Gmail/Calendar backends behind one interface.
- ✅ Labeled dataset (18 emails, 5 categories) + loader.
- ✅ rules baseline, deterministic mock LLM, hybrid fusion.
- ✅ Agent loop with four outcomes (created/declined/needs_info/ignored).

## M3 — Experiments & tests  ✅
- ✅ 3 experiments + `run_all` → CSV/PNG + `output/report.html` (measured results).
- ✅ 39 tests, 100% backend coverage.

## M4 — Skills & docs  ✅
- ✅ `.claude/skills/`: scan-inbox + schedule-meeting + meeting-scheduler orchestrator.
- ✅ PRD, PLAN, TODO, ARCHITECTURE, GOOGLE_SETUP, LIVE_SETUP, prompt journal.

## M5 — Delivery  🔧
- ⬜ Screenshots into `screenshots/` (see its README).
- ⬜ Push to a **public** GitHub repo (verify no secrets committed).
- ⬜ Fill `biu-IDF-ex01` template → `<code>ex01.pdf` → submit on Moodle (each member).

## M6 — Optional polish  ⬜
- ⬜ Real-LLM live path behind `llm.classify()` (Gemini/Claude) for a non-mock comparison.
- ⬜ More dataset rows / additional trap types.
