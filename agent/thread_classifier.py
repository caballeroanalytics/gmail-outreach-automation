"""Assigns an outreach status to each employer thread."""

from .gmail_reader import employer_from_address

STATUSES = ["Not Contacted", "Email Sent", "In Conversation", "Partner Confirmed"]


def classify_thread(thread, my_email, confirm_phrases, employer_names=None):
    """
    Email Sent: only I have written.
    In Conversation: the employer has replied.
    Partner Confirmed: an employer reply contains a confirmation phrase.
    """
    my_email = my_email.lower()
    msgs = thread["messages"]
    employer_msgs = [m for m in msgs if m["from"] != my_email]
    my_msgs = [m for m in msgs if m["from"] == my_email]

    if employer_msgs:
        contact = employer_msgs[-1]["from"]
    elif my_msgs:
        contact = my_msgs[-1]["to"]
    else:
        contact = ""

    if not my_msgs and not employer_msgs:
        status = "Not Contacted"
    elif not employer_msgs:
        status = "Email Sent"
    else:
        text = " ".join(m["body"].lower() for m in employer_msgs)
        status = "Partner Confirmed" if any(p in text for p in confirm_phrases) else "In Conversation"

    last = msgs[-1] if msgs else None
    return {
        "employer": employer_from_address(contact, employer_names) if contact else "Unknown",
        "contact_email": contact,
        "status": status,
        "last_contact": last["date"] if last else "",
        "last_sender": last["from"] if last else "",
        "subject": msgs[0]["subject"] if msgs else "",
        "thread_id": thread["thread_id"],
    }


def rollup_by_employer(records):
    """Keep one row per employer: the most advanced status and the latest contact date."""
    best = {}
    for r in records:
        key = r["contact_email"] or r["employer"]
        current = best.get(key)
        if current is None:
            best[key] = r
            continue
        if STATUSES.index(r["status"]) > STATUSES.index(current["status"]):
            current["status"] = r["status"]
        if r["last_contact"] > current["last_contact"]:
            for field in ("last_contact", "last_sender", "subject", "thread_id"):
                current[field] = r[field]
    return list(best.values())
