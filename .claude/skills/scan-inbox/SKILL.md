---
name: scan-inbox
description: Read recent Gmail messages and, for each, decide with judgement whether it is a genuine meeting request, then extract the meeting details (date, time, duration, location, participants).
user-invocable: true
allowed-tools:
  - execute_command
---

# Scan Inbox (detect + extract)

## Tools
- List recent mail: `uv run gmail_calendar_agent.py list-emails --query "newer_than:7d" --max 15`
- Read one email:    `uv run gmail_calendar_agent.py get-email --id <ID>`

Both print JSON.

## What to do
1. List recent emails.
2. For each, read the full body with `get-email`.
3. **Decide — is this a real request to meet the user?** Use understanding,
   not keyword rules:
   - YES: someone proposes meeting / a call / coffee / lunch / a sync with the user.
   - NO: newsletters, promotions, receipts, **shipping/delivery notices**, FYI
     replies, mass **webinars**, or questions that don't ask to meet — even if
     they contain a date or time.
4. For a real meeting request, extract: purpose/title, **date**, **time**,
   duration (default 60 min), location/link, participants. Resolve relative
   dates ("tomorrow", "next Wednesday") against today's date and build ISO-8601
   start/end with the timezone offset (e.g. `2026-07-01T14:00:00+03:00`).
5. Output, per email: `is_meeting`, and if true: `has_date`, `has_time`,
   `start`, `end`, `location`, `participants`, plus the email's `id`,
   `threadId` and `Message-ID` (needed to thread a reply).

Hand the meeting requests to the **schedule-meeting** skill.
