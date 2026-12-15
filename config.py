"""Settings for the outreach agent. Edit these before running against a live inbox."""

# Gmail search used to find employer threads. Add employer domains or subject patterns.
GMAIL_QUERY = (
    "(subject:partnership OR subject:\"job fair\" OR subject:\"advisory board\" "
    "OR subject:hiring OR subject:internship) newer_than:180d"
)

# Your own address, used to tell sent messages from replies.
MY_EMAIL = "you@example.org"

# Employer domains to watch. Threads from these domains are always included.
EMPLOYER_DOMAINS = [
    "regionalenergy.example.com",
    "contractora.example.com",
    "electricalb.example.com",
]

# Display names for employer domains. Unlisted domains fall back to the domain name.
EMPLOYER_NAMES = {
    "regionalenergy.example.com": "Regional Energy Co.",
    "contractora.example.com": "General Contractor A",
    "electricalb.example.com": "Electrical Contractor B",
}

# Phrases that mark a confirmed partner when they appear in an employer reply.
CONFIRM_PHRASES = [
    "we'd be happy to partner",
    "count us in",
    "we will attend",
    "confirmed",
    "we accept",
    "signed",
]

# Days with no employer reply before a thread is flagged for follow-up.
FOLLOW_UP_DAYS = 7

# Google Sheet that holds the tracker.
SPREADSHEET_ID = "YOUR_SHEET_ID"
SHEET_RANGE = "Tracker!A:F"

# Tracker column order.
COLUMNS = ["Employer", "Contact Email", "Last Contact", "Status", "Follow-Up Flag", "Thread ID"]

# Gmail and Sheets scopes. Drafts need gmail.compose.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/spreadsheets",
]
