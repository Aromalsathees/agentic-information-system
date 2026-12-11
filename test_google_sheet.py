
import os
import gspread
from dotenv import load_dotenv

load_dotenv()

gc = gspread.service_account(
    filename="credentials.json"
)

spreadsheet = gc.open_by_key(
    os.getenv("GOOGLE_SHEET_ID")
)

print("Google Sheet connected!")
print("Spreadsheet:", spreadsheet.title)

print("\nAvailable worksheet names:")

for ws in spreadsheet.worksheets():
    print("-", repr(ws.title))
