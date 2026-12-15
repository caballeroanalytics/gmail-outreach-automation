"""Writes tracker rows to Google Sheets, updating employers that already have a row."""

import csv
import os


def to_row(r):
    return [
        r["employer"],
        r["contact_email"],
        r["last_contact"][:10],
        r["status"],
        r["follow_up_flag"],
        r["thread_id"],
    ]


def upsert_rows(creds, spreadsheet_id, sheet_range, columns, rows):
    """Update rows matched by contact email; append the rest."""
    from googleapiclient.discovery import build

    sheets = build("sheets", "v4", credentials=creds).spreadsheets()
    existing = sheets.values().get(spreadsheetId=spreadsheet_id, range=sheet_range).execute().get("values", [])
    tab = sheet_range.split("!")[0]

    if not existing:
        sheets.values().update(
            spreadsheetId=spreadsheet_id, range=f"{tab}!A1",
            valueInputOption="RAW", body={"values": [columns]},
        ).execute()
        existing = [columns]

    email_col = columns.index("Contact Email")
    row_index = {row[email_col].lower(): i + 1 for i, row in enumerate(existing[1:], start=1) if len(row) > email_col}

    updates, appends = [], []
    for r in rows:
        values = to_row(r)
        idx = row_index.get(r["contact_email"].lower())
        if idx:
            updates.append({"range": f"{tab}!A{idx}", "values": [values]})
        else:
            appends.append(values)

    if updates:
        sheets.values().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body={"valueInputOption": "RAW", "data": updates},
        ).execute()
    if appends:
        sheets.values().append(
            spreadsheetId=spreadsheet_id, range=sheet_range,
            valueInputOption="RAW", insertDataOption="INSERT_ROWS", body={"values": appends},
        ).execute()
    return len(updates), len(appends)


def write_csv(path, columns, rows):
    """Offline demo output with the same columns as the Sheet."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for r in rows:
            writer.writerow(to_row(r))
