import pandas as pd
import argparse
import os

def sync_to_gsheet(csv_path, sheet_name):
    """
    Template for syncing the local CSV tracking file to a Google Sheet.
    Requires: pip install gspread oauth2client
    """
    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
    except ImportError:
        print("Error: gspread and oauth2client are required for Google Sheets sync.")
        print("Run: pip install gspread oauth2client")
        return

    print(f"Syncing {csv_path} to Google Sheet: {sheet_name}...")

    # Load credentials (AB needs to provide service_account.json)
    creds_path = 'service_account.json'
    if not os.path.exists(creds_path):
        print(f"Error: {creds_path} not found. Please provide a Google Service Account key file.")
        return

    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
    client = gspread.authorize(creds)

    try:
        sheet = client.open(sheet_name).get_worksheet(0)
        df = pd.read_csv(csv_path)

        # Replace NaN with empty string for GSheets
        df = df.fillna('')

        # Update sheet (Clear and write)
        sheet.clear()
        sheet.update([df.columns.values.tolist()] + df.values.tolist())
        print("Successfully synced to Google Sheets!")

    except Exception as e:
        print(f"Failed to sync: {e}")

def main():
    parser = argparse.ArgumentParser(description="Sync Asset Library Tracking to Google Sheets")
    parser.add_argument("--csv", default="../asset-library-prompts.csv", help="Path to tracking CSV")
    parser.add_argument("--sheet", required=True, help="Name of the Google Sheet")

    args = parser.parse_args()

    # Resolve relative path
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, args.csv)

    sync_to_gsheet(csv_path, args.sheet)

if __name__ == "__main__":
    main()
