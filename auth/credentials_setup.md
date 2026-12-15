# Google Cloud setup

1. In Google Cloud Console, create a project and enable the **Gmail API** and **Google Sheets API**.
2. Under **APIs & Services > OAuth consent screen**, set the app to External, testing mode, and add your own Google account as a test user.
3. Under **Credentials**, create an **OAuth client ID** of type **Desktop app**. Download the JSON.
4. Save it as `auth/credentials.json`. It is listed in `.gitignore` and must never be committed.
5. Run `python main.py`. A browser window opens for sign-in the first time. The token is saved to `auth/token.json` (also ignored).

Scopes used: `gmail.readonly` to read threads, `gmail.compose` to create drafts, and `spreadsheets` to update the tracker. The agent creates drafts only. It never sends email.
