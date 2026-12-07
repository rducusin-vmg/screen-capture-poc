from collections import Counter
from datetime import datetime, timezone
import json
import os
import gspread
from google.oauth2.service_account import Credentials


def format_file_list(raw_files: str, max_items: int = 10) -> str:
    """Return full file list for small PRs, or a folder-grouped summary for 10+ files."""
    files = [f.strip() for f in raw_files.splitlines() if f.strip()]
    if not files:
        return "None"
    if len(files) <= max_items:
        return "\n".join(files)

    # Group counts by top-level directory (up to 2 segments deep)
    folders = Counter(
        "/".join(f.split("/")[:2]) if "/" in f else "(root)"
        for f in files
    )
    summary = ", ".join(f"{folder} ({count})" for folder, count in folders.most_common(5))
    preview = "\n".join(files[:max_items])
    remaining = len(files) - max_items

    return (
        f"[{len(files)} files total — {summary}]\n"
        f"{preview}\n"
        f"... +{remaining} more (see PR URL)"
    )


def main():
    creds_dict = json.loads(os.environ["GCP_SA_KEY"])
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)

    target_env = os.environ["TARGET_ENV"]
    sheet = client.open_by_key(os.environ["GSHEET_ID"]).worksheet(target_env)

    merged_at = os.environ.get("PR_MERGED_AT") or datetime.now(timezone.utc).isoformat()
    pr_number = os.environ.get("PR_NUMBER", "")
    pr_title = os.environ.get("PR_TITLE", "")
    pr_author = os.environ.get("PR_AUTHOR", "")
    source_branch = os.environ.get("SOURCE_BRANCH", "")
    pr_url = os.environ.get("PR_URL", "")
    files_created = format_file_list(os.environ.get("FILES_CREATED", ""))
    files_updated = format_file_list(os.environ.get("FILES_UPDATED", ""))

    row = [
        merged_at,
        f"#{pr_number}",
        pr_title,
        pr_author,
        source_branch,
        files_created,
        files_updated,
        pr_url,
    ]

    sheet.append_row(row, value_input_option="USER_ENTERED")
    print(f"Logged PR #{pr_number} ({source_branch} -> {target_env}) to Google Sheets.")


if __name__ == "__main__":
    main()