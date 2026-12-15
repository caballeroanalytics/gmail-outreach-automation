# Gmail Outreach Automation
**Python agent that tracks employer outreach from a Gmail inbox and flags overdue follow-ups**

---

## The Problem

I was managing outreach to 50+ employer contacts while coordinating job fairs, advisory boards, and partnerships across multiple technical programs. Follow-ups were slipping.

- No single view of who had been contacted and when
- Follow-up windows missed because threads were buried in the inbox
- Manual logging into spreadsheets took 3 to 4 hours per week
- No quick way to see which employers needed attention

The manual process wasn't scaling, so I automated it.

---

## What It Does

A Python agent that runs against a Gmail inbox and keeps the employer outreach tracker current:

| Function | What It Does |
|---|---|
| **Inbox Scan** | Reads employer-related threads using sender filters and keyword matching |
| **Status Classification** | Tags each contact: Not Contacted / Email Sent / In Conversation / Partner Confirmed |
| **Sheets Logging** | Adds or updates employer rows in Google Sheets with no manual entry |
| **Follow-Up Flagging** | Surfaces threads with no reply past a set threshold |
| **Automated Drafts** | Drafts follow-ups for flagged contacts based on the last interaction |

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.x | Core scripting and pipeline logic |
| Gmail API (Google Cloud) | Inbox access, thread reading, draft creation |
| Google Sheets API | Automated logging and status updates |
| `google-auth` / `google-api-python-client` | OAuth 2.0 authentication |
| `pandas` | Data structuring and status logic |

---

## How It Works

```
Gmail Inbox
│
▼
Keyword + Sender Filter
(employer names, domains, subject patterns)
│
▼
Thread Parser
(sender, date, subject, last reply timestamp)
│
▼
Status Classifier
Not Contacted → Email Sent → In Conversation → Partner Confirmed
│
▼
Google Sheets Logger
(adds new contacts, updates existing rows)
│
▼
Follow-Up Flagging
(threads past the reply threshold)
│
▼
Draft Generator
(follow-up drafts in Gmail for flagged contacts)
```

---

## Results

- **50+ employer contacts** tracked with no manual data entry
- **3 to 4 hours per week** recovered from manual logging and inbox review
- Flagging caught stale threads before follow-up windows closed
- Pipeline status visible at any time in the connected Google Sheets tracker

---

## Sample Tracker Output

| Employer | Last Contact | Status | Follow-Up Flag |
|---|---|---|---|
| Regional Energy Co. | 2025-04-08 | In Conversation | |
| General Contractor A | 2025-04-01 | Partner Confirmed | |
| Electrical Contractor B | 2025-03-20 | Email Sent | ⚑ Overdue |
| Renewable Energy Co. | 2025-04-05 | Email Sent | |
| Local Contractor C | 2025-03-10 | Not Contacted | ⚑ Not Started |

Employer names are placeholders. Real employer data has been removed.

---

## Why I Built This

I'm not a software engineer. I'm an operations and partnerships professional who learned enough Python to fix a process that was costing me hours every week. My approach to this was the same one I use for any workflow: find where it breaks, map how the information moves, and build something that runs without me babysitting it.

---

## Context

Built and used in a regional workforce development role managing employer partnerships across multiple technical programs in South Texas.

Currently completing an **MS in Business Analytics & AI** at UTRGV (in progress).

---

## Connect

**LinkedIn:** https://www.linkedin.com/in/tcaballero-83/
**Portfolio:** https://caballeroanalytics.github.io/
**Email:** tinacaballero83@gmail.com
