"""
Google Sheets Tool – lets the agent read, add, and delete rows in a spreadsheet.
Requires 'credentials.json' and a valid Sheet URL.
"""

import gspread
from google.oauth2.service_account import Credentials
import os

# Define the scope
SCOPE = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

# Default configuration (can be overridden by environment variables)
CREDENTIALS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials.json')
# Use the URL from the previous project as a default
DEFAULT_SHEET_URL = "https://docs.google.com/spreadsheets/d/1qKJ8URimPA9o-3IcWnqjAyXsNhNOeWiqZsi7L3mnhZY/edit?usp=sharing"

TOOL_DEF = {
    "name": "google_sheets",
    "description": (
        "Read, add, or delete data in a Google Spreadsheet. "
        "Useful for managing users, logs, or any tabular data. "
        "Operations: 'read' (get all data), 'add' (append a row), 'delete' (remove by username)."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "operation": {
                "type": "string",
                "enum": ["read", "add", "delete"],
                "description": "The operation to perform"
            },
            "sheet_url": {
                "type": "string",
                "description": "Optional: The full URL of the Google Sheet. Uses a default if not provided."
            },
            "data": {
                "type": "object",
                "description": "Required for 'add' (expects {'username': '...', 'password': '...'}) or 'delete' (expects {'username': '...'})"
            }
        },
        "required": ["operation"],
    },
}

def get_sheets_client():
    """Authenticates and returns a gspread client."""
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(f"Missing '{CREDENTIALS_FILE}'. Please ensure the service account key is present.")
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPE)
    client = gspread.authorize(creds)
    return client

def execute(operation: str, data: dict = None, sheet_url: str = None) -> str:
    """Execute the requested Google Sheets operation."""
    url = sheet_url or DEFAULT_SHEET_URL
    try:
        client = get_sheets_client()
        sh = client.open_by_url(url)
        sheet = sh.get_worksheet(0)

        if operation == "read":
            records = sheet.get_all_records()
            if not records:
                return "The sheet is currently empty."
            return f"Found {len(records)} records:\n" + str(records)

        elif operation == "add":
            if not data or "username" not in data or "password" not in data:
                return "Error: 'add' operation requires 'data' with 'username' and 'password'."
            row = [data["username"], data["password"]]
            sheet.append_row(row)
            return f"Successfully added user '{data['username']}' to the sheet."

        elif operation == "delete":
            if not data or "username" not in data:
                return "Error: 'delete' operation requires 'data' with 'username'."
            username = data["username"]
            all_records = sheet.get_all_records()
            
            for i, record in enumerate(all_records):
                if record.get("username") == username:
                    sheet.delete_rows(i + 2) # +2 for header and 1-indexing
                    return f"Successfully deleted user '{username}' from the sheet."
            
            return f"User '{username}' not found in the sheet."

        else:
            return f"Error: Unsupported operation '{operation}'"

    except Exception as exc:
        return f"Google Sheets error: {exc}"
