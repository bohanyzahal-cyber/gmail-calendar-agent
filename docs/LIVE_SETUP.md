# Running the agent

## Mock mode (default — no setup, deterministic)
Everything runs offline against the labeled dataset.
```bash
uv sync
uv run python -m src.run            # print the agent's decisions over the dataset
uv run python -m experiments.run_all  # run experiments -> output/report.html
uv run pytest                       # 39 tests
```

## Live mode (real Gmail + Calendar)
1. Complete [GOOGLE_SETUP.md](GOOGLE_SETUP.md) so `credentials.json` exists and
   `uv run verify_google_auth.py` passes (creates `token.json`).
2. (Optional) Seed practice emails into your inbox:
   ```bash
   uv run seed_test_emails.py            # insert 10 practice emails
   uv run seed_test_emails.py --cleanup  # remove them afterwards
   ```
3. Run the agent. Two ways:

   **A. Via the Skill (recommended — the LLM is the brain).** In Claude Code,
   invoke the `meeting-scheduler` skill. It scans the inbox, understands each
   email, and creates events / drafts via the CLI.

   **B. Deterministic runner:**
   ```bash
   AGENT_MODE=live uv run python -m src.run --query "newer_than:3d" --act
   ```
   (On Windows PowerShell: `$env:AGENT_MODE="live"; uv run python -m src.run --act`.)

   Or drive the CLI directly:
   ```bash
   uv run gmail_calendar_agent.py list-emails --query "newer_than:7d" --max 15
   uv run gmail_calendar_agent.py get-email --id <ID>
   uv run gmail_calendar_agent.py check-availability --start <ISO> --end <ISO>
   uv run gmail_calendar_agent.py create-event --summary "..." --start <ISO> --end <ISO>
   uv run gmail_calendar_agent.py create-draft --to <addr> --subject "..." --body "..."
   ```

> The agent only ever **drafts** replies (never sends) and never deletes data.
