# Prompt Journal

A record of how this project was built with an AI assistant (the assignment is
itself an exercise in directing an agent). Each entry is the intent behind a
step, not a transcript.

1. **Decode the brief.** "Read the assignment PDF + template and summarise the
   exact deliverables and grading levers." → produced the requirement list
   (free-text detection, ≥2 email types, ≥40% LLM, edge cases, no secrets).

2. **Choose the architecture.** "Implement as a Claude Code Skill + Google APIs;
   the LLM is the brain, Python is deterministic plumbing." → `SKILL.md` +
   `gmail_calendar_agent.py` CLI.

3. **OAuth first.** "Walk through Google Cloud Client/Token; write a smoke test."
   → `verify_google_auth.py` (fixed a real bug: Gmail rejects `To: "me"`).

4. **Practice data.** "Generate a varied corpus to inject into Gmail for testing,
   including traps (a shipping notice with a date) and edge cases (no time)."
   → `seed_test_emails.py`.

5. **Raise to reference standard.** "Add a deterministic MOCK MODE so we can test
   and measure offline; build a labeled dataset, a rules baseline, a mock LLM,
   and a hybrid; measure rules vs LLM vs hybrid." → `src/` package + `experiments/`.

6. **Measure, don't assume.** "Run experiments and emit CSV/PNG + an HTML report."
   → `experiments/run_all.py` → `output/report.html`. Result: rules 78% detection
   / 45% boundary; LLM & hybrid 100%.

7. **Make it trustworthy.** "Write tests for all backend logic." → 39 tests,
   100% coverage of `src/` (live API wrappers excluded as integration code).

8. **Decompose the skill.** "Split into scan-inbox + schedule-meeting with a
   meeting-scheduler orchestrator." → `.claude/skills/`.

9. **Document + package.** PRD / PLAN / TODO / ARCHITECTURE / setup guides, README
   with screenshots, secrets hygiene (`.gitignore`, `.env.example`).
