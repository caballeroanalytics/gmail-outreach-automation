"""Connects to Gmail and turns threads into simple records the rest of the pipeline can use."""

import base64
import json
import os
from datetime import datetime, timezone
from email.utils import parseaddr, parsedate_to_datetime

TOKEN_FILE = "auth/token.json"
CREDENTIALS_FILE = "auth/credentials.json"


def get_credentials(scopes):
    """Load saved OAuth credentials, or run the browser sign-in the first time."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, scopes)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return creds


def build_service(creds):
    from googleapiclient.discovery import build

    return build("gmail", "v1", credentials=creds)


def _header(headers, name):
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def _body_text(payload):
    """Pull plain text out of a message payload, walking multipart sections."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", "ignore")
    for part in payload.get("parts", []) or []:
        text = _body_text(part)
        if text:
            return text
    return ""


def parse_thread(thread):
    """Reduce a Gmail API thread to the fields the classifier needs."""
    messages = []
    for msg in thread.get("messages", []):
        headers = msg["payload"].get("headers", [])
        sender = parseaddr(_header(headers, "From"))[1].lower()
        to = parseaddr(_header(headers, "To"))[1].lower()
        date = parsedate_to_datetime(_header(headers, "Date")).astimezone(timezone.utc)
        messages.append(
            {
                "from": sender,
                "to": to,
                "date": date.isoformat(),
                "subject": _header(headers, "Subject"),
                "body": _body_text(msg["payload"])[:2000],
            }
        )
    messages.sort(key=lambda m: m["date"])
    return {"thread_id": thread["id"], "messages": messages}


def fetch_threads(service, query, max_threads=200):
    """Return parsed threads that match the Gmail search query."""
    threads = []
    request = service.users().threads().list(userId="me", q=query, maxResults=100)
    while request is not None and len(threads) < max_threads:
        response = request.execute()
        for item in response.get("threads", []):
            full = service.users().threads().get(userId="me", id=item["id"], format="full").execute()
            threads.append(parse_thread(full))
        request = service.users().threads().list_next(request, response)
    return threads


def load_sample_threads(path="sample_data/sample_threads.json"):
    """Offline demo: load threads already in the parsed format."""
    with open(path) as f:
        return json.load(f)


def employer_from_address(address, names=None):
    """Look up the employer's display name by domain, or fall back to the domain itself."""
    domain = address.split("@")[-1]
    if names and domain in names:
        return names[domain]
    return domain.split(".")[0].replace("-", " ").title()


def now_utc():
    return datetime.now(timezone.utc)
