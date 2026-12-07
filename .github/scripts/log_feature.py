import json
import os
from datetime import datetime, timezone
import gspread
from google.oauth2.service_account import Credentials

def main():
    creds_dict = json.loads(os.environ["GCP_SA_KEY"])
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)

    sheet = client.open_by_key(os.environ["GSHEET_ID"]).worksheet("Feature Tracker")

    merged_at = os.environ.get("PR_MERGED_AT") or datetime.now(timezone.utc).isoformat()
    pr_number = os.environ.get("PR_NUMBER", "")
    pr_title = os.environ.get("PR_TITLE", "")
    pr_author = os.environ.get("PR_AUTHOR", "")
    pr_branch = os.environ.get("PR_BRANCH", "")
    pr_url = os.environ.get("PR_URL", "")
    files_created = os.environ.get("FILES_CREATED", "").strip() or "None"
    files_updated = os.environ.get("FILES_UPDATED", "").strip() or "None"

    row = [
        merged_at,
        f"#{pr_number}",
        pr_title,
        pr_author,
        pr_branch,
        files_created,
        files_updated,
        pr_url,
    ]

    sheet.append_row(row, value_input_option="USER_ENTERED")
    print(f"Logged PR #{pr_number} to Google Sheets.")

if __name__ == "__main__":
    main()