"""
Runs the full outreach pipeline.

    python main.py --demo                 # sample data, no Google account needed
    python main.py                        # live: reads Gmail, updates the Sheet, saves drafts
    python main.py --no-drafts            # live, without creating drafts
"""

import argparse
import json
from datetime import datetime, timezone

import config
from agent import gmail_reader
from agent.draft_generator import build_followup, save_draft
from agent.followup_flagging import flag_followups, flagged
from agent.sheets_logger import upsert_rows, write_csv
from agent.thread_classifier import classify_thread, rollup_by_employer


def add_prospects(rows, prospects):
    """Employers on the prospect list with no thread yet show up as Not Contacted."""
    known = {r["contact_email"].lower() for r in rows}
    for p in prospects:
        if p["email"].lower() not in known:
            rows.append({
                "employer": p["employer"], "contact_email": p["email"], "status": "Not Contacted",
                "last_contact": "", "last_sender": "", "subject": "", "thread_id": "",
            })
    return rows


def run(demo, make_drafts, as_of):
    if demo:
        data = gmail_reader.load_sample_threads()
        threads, prospects, my_email = data["threads"], data["prospects"], data["my_email"]
        names = data["employer_names"]
        now = as_of or datetime.fromisoformat(data["as_of"])
    else:
        creds = gmail_reader.get_credentials(config.SCOPES)
        service = gmail_reader.build_service(creds)
        query = config.GMAIL_QUERY
        if config.EMPLOYER_DOMAINS:
            query = f"({query}) OR " + " OR ".join(f"from:{d} OR to:{d}" for d in config.EMPLOYER_DOMAINS)
        threads = gmail_reader.fetch_threads(service, query)
        prospects, my_email = [], config.MY_EMAIL
        names = config.EMPLOYER_NAMES
        now = as_of or gmail_reader.now_utc()

    records = [classify_thread(t, my_email, config.CONFIRM_PHRASES, names) for t in threads]
    rows = add_prospects(rollup_by_employer(records), prospects)
    rows = flag_followups(rows, my_email, config.FOLLOW_UP_DAYS, now)
    rows.sort(key=lambda r: (r["follow_up_flag"] != "Overdue", r["employer"]))

    if demo:
        write_csv("output/tracker_demo.csv", config.COLUMNS, rows)
        print("Wrote output/tracker_demo.csv")
    else:
        updated, added = upsert_rows(creds, config.SPREADSHEET_ID, config.SHEET_RANGE, config.COLUMNS, rows)
        print(f"Sheet: {updated} rows updated, {added} rows added")

    print(f"\n{'Employer':<26}{'Last Contact':<14}{'Status':<20}Flag")
    for r in rows:
        print(f"{r['employer']:<26}{r['last_contact'][:10]:<14}{r['status']:<20}{r['follow_up_flag']}")

    due = flagged(rows)
    print(f"\n{len(due)} employer(s) need a follow-up.")
    for r in due:
        draft = build_followup(r)
        if demo:
            print(f"\n--- Draft to {draft['to']} | {draft['subject']} ---\n{draft['body']}")
        elif make_drafts:
            save_draft(service, draft)
            print(f"Draft saved for {r['employer']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Employer outreach tracking agent")
    parser.add_argument("--demo", action="store_true", help="run on sample_data/sample_threads.json")
    parser.add_argument("--no-drafts", action="store_true", help="skip creating Gmail drafts")
    parser.add_argument("--as-of", help="evaluate follow-ups as of this date (YYYY-MM-DD)")
    args = parser.parse_args()
    as_of = datetime.fromisoformat(args.as_of).replace(tzinfo=timezone.utc) if args.as_of else None
    run(args.demo, not args.no_drafts, as_of)
