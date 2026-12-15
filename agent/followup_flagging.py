"""Flags employers whose threads are waiting on a reply past the threshold."""

from datetime import datetime


def flag_followups(rows, my_email, threshold_days, now):
    """
    Overdue: my message was the last one and it's older than the threshold.
    Not Started: no outreach yet.
    Confirmed partners and threads where the employer wrote last are not flagged.
    """
    my_email = my_email.lower()
    for r in rows:
        r["follow_up_flag"] = ""
        r["days_since_contact"] = None
        if r["status"] == "Not Contacted":
            r["follow_up_flag"] = "Not Started"
            continue
        last = datetime.fromisoformat(r["last_contact"])
        r["days_since_contact"] = (now - last).days
        if r["status"] == "Partner Confirmed":
            continue
        if r["last_sender"] == my_email and r["days_since_contact"] >= threshold_days:
            r["follow_up_flag"] = "Overdue"
    return rows


def flagged(rows):
    return [r for r in rows if r["follow_up_flag"] == "Overdue"]
