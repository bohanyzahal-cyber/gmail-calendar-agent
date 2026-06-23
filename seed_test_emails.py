"""
seed_test_emails.py — inject practice emails into your Gmail inbox for testing.

Run AFTER OAuth works (token.json exists):
    uv run seed_test_emails.py            # insert all practice emails (default)
    uv run seed_test_emails.py --list     # only print them, do not insert
    uv run seed_test_emails.py --cleanup  # move previously-seeded emails to Trash

It uses gmail.users().messages().insert() to place messages directly in the
INBOX — it does NOT send real email and never contacts the fake senders. Each
seeded message carries a hidden marker header (X-Practice-Seed) and its id is
recorded in .seeded_ids.json so --cleanup can remove exactly what was added.

The corpus is intentionally varied to exercise every grading lever:
  * clear meeting invitations (Hebrew + English, several date formats)
  * NON-invitations (newsletter, FYI reply, a shipping notice WITH a date -> trap)
  * edge cases (no concrete time / several proposed times) -> the bonus path
The 'category' is for YOUR reference only and is never shown to the agent.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import format_datetime, formataddr
from pathlib import Path

from googleapiclient.discovery import build

from google_auth import get_credentials

SEED_MARKER = "biu-l08-practice"
SEEDED_IDS_FILE = Path(__file__).resolve().parent / ".seeded_ids.json"

HEB_DAYS = {0: "שני", 1: "שלישי", 2: "רביעי", 3: "חמישי", 4: "שישי", 5: "שבת", 6: "ראשון"}


def _at(base: datetime, days: int, hour: int, minute: int = 0) -> datetime:
    return (base + timedelta(days=days)).replace(hour=hour, minute=minute, second=0, microsecond=0)


def _en(dt: datetime) -> str:
    # cross-platform (avoid %-d / %#d): "Tuesday, July 1 at 14:00"
    return f"{dt:%A}, {dt:%B} {dt.day} at {dt:%H:%M}"


def _he(dt: datetime) -> str:
    # "יום שלישי, 1/7 בשעה 14:00"
    return f"יום {HEB_DAYS[dt.weekday()]}, {dt.day}/{dt.month} בשעה {dt:%H:%M}"


def build_corpus() -> list[dict]:
    now = datetime.now().astimezone()
    d1 = _at(now, 1, 14, 0)    # tomorrow 14:00
    d2 = _at(now, 2, 10, 0)    # +2d 10:00
    d3 = _at(now, 3, 16, 30)   # +3d 16:30
    d4 = _at(now, 5, 9, 0)     # +5d 09:00
    d5 = _at(now, 6, 10, 0)    # +6d 10:00
    d6 = _at(now, 7, 14, 0)    # +7d 14:00

    return [
        {
            "category": "invite (EN, explicit time + place)",
            "from_name": "Alice Cohen", "from_email": "alice.cohen@northstar-tech.com",
            "subject": "Quick sync on the Q3 roadmap",
            "body": f"Hi,\n\nCould we meet on {_en(d1)} to go over the Q3 roadmap? "
                    f"I was thinking about 45 minutes in my office (Building B, room 412).\n\n"
                    f"Let me know if that works for you.\n\nBest,\nAlice",
        },
        {
            "category": "invite (HE, explicit time + place)",
            "from_name": "דנה לוי", "from_email": "dana.levi@example.co.il",
            "subject": "פגישת תיאום פרויקט",
            "body": f"היי,\n\nרציתי לקבוע איתך פגישה ב{_he(d2)} כדי לעבור על לוחות הזמנים של "
                    f"הפרויקט. נוכל להיפגש בחדר הישיבות בקומה 3.\n\nתודה,\nדנה",
        },
        {
            "category": "invite (EN, relative + video call)",
            "from_name": "Mark Stevens", "from_email": "mark@brightwave.io",
            "subject": "30 minutes later this week?",
            "body": f"Hey,\n\nAny chance we can hop on a quick call on {_en(d3)}? Should take no "
                    f"more than half an hour — I want to align on the API integration. "
                    f"I'll send a Zoom link once we pick a time.\n\nThanks,\nMark",
        },
        {
            "category": "invite (HE, with participants)",
            "from_name": "יוסי ברק", "from_email": "yossi.barak@example.co.il",
            "subject": "סדנת צוות",
            "body": f"שלום,\n\nאנחנו מארגנים סדנת צוות ב{_he(d4)} במשרדי החברה "
                    f"(רחוב הברזל 12, תל אביב). משתתפים: דנה, מארק ואתה. הסדנה תימשך כשעה וחצי.\n\n"
                    f"נשמח לראותך,\nיוסי",
        },
        {
            "category": "NOT an invite (newsletter / promo)",
            "from_name": "BrightWave Academy", "from_email": "news@brightwave-academy.com",
            "subject": "🔥 This weekend only: 50% off all courses",
            "body": "Don't miss our biggest sale of the year! Use code SAVE50 at checkout. "
                    "Offer ends Sunday at midnight. Browse the full catalog now.",
        },
        {
            "category": "NOT an invite (FYI reply, no meeting)",
            "from_name": "Rachel Green", "from_email": "rachel@northstar-tech.com",
            "subject": "Re: Contract documents",
            "body": "Thanks for sending these over — received and filed. No action needed on "
                    "your end. Have a great week!",
        },
        {
            "category": "NOT an invite (date present, but NOT a meeting -> trap)",
            "from_name": "ShopFast", "from_email": "orders@shopfast.example",
            "subject": "Your order #58213 has shipped",
            "body": f"Good news! Your order has shipped and is expected to arrive on {_en(d3)}. "
                    f"You can track your package any time from your account dashboard.",
        },
        {
            "category": "NOT an invite (a question, no meeting requested)",
            "from_name": "Tom Becker", "from_email": "tom.becker@brightwave.io",
            "subject": "Thoughts on the draft?",
            "body": "Hey, when you get a minute, could you look over the draft proposal I shared "
                    "and send me your comments by email? No rush. Thanks!",
        },
        {
            "category": "EDGE: several proposed times (agent should pick a free one / confirm)",
            "from_name": "Laura Kim", "from_email": "laura.kim@northstar-tech.com",
            "subject": "Finding time to meet",
            "body": f"Hi,\n\nI'd love to find 30 minutes to discuss the partnership. I'm fairly "
                    f"open: {_en(d5)}, or {_en(d6)}, or {_en(d3)} would all work for me. "
                    f"Which is best?\n\nThanks,\nLaura",
        },
        {
            "category": "EDGE: meeting intent but NO concrete time (the bonus case)",
            "from_name": "מיכל אבני", "from_email": "michal@example.co.il",
            "subject": "קפה?",
            "body": "היי! מלא זמן שלא דיברנו. בא לי שנקבע לשבת על קפה מתישהו בשבוע הבא ונתעדכן. "
                    "מתי בא לך?\n\nמיכל",
        },
    ]


def _raw(from_name, from_email, to_addr, subject, body) -> str:
    msg = EmailMessage()
    msg["From"] = formataddr((from_name, from_email))
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg["Date"] = format_datetime(datetime.now().astimezone())
    msg["X-Practice-Seed"] = SEED_MARKER
    msg.set_content(body)
    return base64.urlsafe_b64encode(msg.as_bytes()).decode()


def do_list(corpus) -> None:
    print(f"{len(corpus)} practice emails:\n")
    for i, e in enumerate(corpus, 1):
        print(f"{i:>2}. [{e['category']}]")
        print(f"    From:    {e['from_name']} <{e['from_email']}>")
        print(f"    Subject: {e['subject']}")
        first_line = e["body"].splitlines()[0]
        print(f"    Preview: {first_line[:80]}\n")


def do_insert(corpus) -> None:
    gmail = build("gmail", "v1", credentials=get_credentials())
    to_addr = gmail.users().getProfile(userId="me").execute()["emailAddress"]
    ids = []
    for e in corpus:
        raw = _raw(e["from_name"], e["from_email"], to_addr, e["subject"], e["body"])
        res = (
            gmail.users()
            .messages()
            .insert(userId="me", internalDateSource="dateHeader",
                    body={"raw": raw, "labelIds": ["INBOX", "UNREAD"]})
            .execute()
        )
        ids.append(res["id"])
        print(f"  inserted: {e['subject']}")
    SEEDED_IDS_FILE.write_text(json.dumps(ids), encoding="utf-8")
    print(f"\nDone. {len(ids)} emails added to the inbox of {to_addr}.")
    print(f"(ids saved to {SEEDED_IDS_FILE.name} — run with --cleanup to remove them)")


def do_cleanup() -> None:
    if not SEEDED_IDS_FILE.exists():
        print("Nothing to clean up (.seeded_ids.json not found).")
        return
    gmail = build("gmail", "v1", credentials=get_credentials())
    ids = json.loads(SEEDED_IDS_FILE.read_text(encoding="utf-8"))
    removed = 0
    for mid in ids:
        try:
            gmail.users().messages().trash(userId="me", id=mid).execute()
            removed += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  could not trash {mid}: {exc}")
    SEEDED_IDS_FILE.unlink(missing_ok=True)
    print(f"Moved {removed} practice emails to Trash.")


def main() -> None:
    # Windows consoles default to cp1252; force UTF-8 so Hebrew prints cleanly.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Seed practice emails into Gmail.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--list", action="store_true", help="Print the corpus without inserting.")
    g.add_argument("--cleanup", action="store_true", help="Move previously-seeded emails to Trash.")
    args = ap.parse_args()

    if args.cleanup:
        do_cleanup()
    elif args.list:
        do_list(build_corpus())
    else:
        do_insert(build_corpus())


if __name__ == "__main__":
    main()
