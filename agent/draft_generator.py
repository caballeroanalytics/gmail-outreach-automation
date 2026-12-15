"""Builds follow-up drafts for flagged employers and saves them to Gmail (never sends)."""

import base64
from email.mime.text import MIMEText

TEMPLATE = """Hi {first_line},

I wanted to follow up on my note from {days} days ago about {topic}. \
I'd still like to find a time that works for your team.

Would a 20-minute call next week work? I'm happy to send a few options.

Thank you,
{signature}"""


def build_followup(row, signature="Tina"):
    subject = row["subject"] or "Following up"
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"
    body = TEMPLATE.format(
        first_line=row["employer"] + " team",
        days=row["days_since_contact"],
        topic=row["subject"].lower() if row["subject"] else "a partnership",
        signature=signature,
    )
    return {"to": row["contact_email"], "subject": subject, "body": body, "thread_id": row["thread_id"]}


def save_draft(service, draft):
    """Create a Gmail draft in the original thread. The user reviews and sends it."""
    msg = MIMEText(draft["body"])
    msg["to"] = draft["to"]
    msg["subject"] = draft["subject"]
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return service.users().drafts().create(
        userId="me", body={"message": {"raw": raw, "threadId": draft["thread_id"]}}
    ).execute()
