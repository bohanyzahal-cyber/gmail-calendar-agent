---
name: schedule-meeting
description: Given an extracted meeting request, check Google Calendar availability and either create the event (slot free), draft an alternative (slot busy), or draft a clarification (no concrete date/time).
user-invocable: true
allowed-tools:
  - execute_command
---

# Schedule Meeting (act)

## Tools
- Check a slot:  `uv run gmail_calendar_agent.py check-availability --start <ISO> --end <ISO>`
- Create event:  `uv run gmail_calendar_agent.py create-event --summary "..." --start <ISO> --end <ISO> [--location "..."] [--description "..."] [--attendees "a@b,c@d"]`
- Draft a reply: `uv run gmail_calendar_agent.py create-draft --to "<addr>" --subject "Re: ..." --body "..." [--in-reply-to "<Message-ID>"] [--thread-id "<threadId>"]`

## Decision policy (four outcomes)
- **NEEDS_INFO** — no concrete date OR no concrete time (or several options):
  do **not** guess. `create-draft` a friendly reply asking to confirm a specific
  time. If several options were offered, check each and recommend the free ones.
- **CREATED** — concrete time and `check-availability` says free:
  `create-event` with the extracted details. Report the event link.
- **DECLINED** — concrete time but `check-availability` says busy:
  `create-draft` saying the slot is taken and proposing 1–2 nearby free
  alternatives (verify them with `check-availability` first).

## Rules
- Thread replies with `--in-reply-to <Message-ID>` and `--thread-id <threadId>`.
- Match the email's language (reply in Hebrew to a Hebrew email).
- Only **draft** — never send. Report the JSON `error` field verbatim on failure.
