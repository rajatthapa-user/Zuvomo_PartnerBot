import gspread
from google.auth import default
from google.oauth2.service_account import Credentials
from datetime import datetime
import os
from typing import Dict, Any, List

class GoogleSheetsHandler:
    def __init__(self, credentials_file: str, sheet_id: str):
        self.credentials_file = credentials_file
        self.sheet_id = sheet_id
        self.client = None
        self.sheet = None
        
    def connect(self):
        try:
            # Define the scope - only spreadsheets to avoid drive quota issues
            scope = ['https://www.googleapis.com/auth/spreadsheets']
            
            # Authenticate using service account
            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=scope
            )
            
            # Authorize the client
            self.client = gspread.authorize(creds)
            
            # Open the sheet by ID
            self.sheet = self.client.open_by_key(self.sheet_id).sheet1
            
            # Initialize headers if sheet is empty
            self._initialize_headers()
            
            print("Successfully connected to Google Sheets")
            return True
            
        except Exception as e:
            import traceback
            print(f"Error connecting to Google Sheets: {e}")
            print(f"Full error trace: {traceback.format_exc()}")
            return False
    
    def _initialize_headers(self):
        try:
            # Check if headers exist
            values = self.sheet.row_values(1)
            if not values:
                # Add headers
                headers = [
                    'Timestamp',
                    'User ID',
                    'Username',
                    'Name/Organization',
                    'Service',
                    'Notable Associations',
                    'Active Since',
                    'Links',
                    'Proposal Fee',
                    'Where Heard About Us',
                    'Telegram Handle',
                    'Email'
                ]
                self.sheet.append_row(headers)
                print("Headers initialized in Google Sheet")
        except Exception as e:
            print(f"Error initializing headers: {e}")
    
    def append_response(self, user_id: int, username: str, data: Dict[str, Any]) -> bool:
        try:
            # Prepare the row data
            row = [
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                str(user_id),
                username or 'N/A',
                data.get('name', ''),
                ', '.join(data.get('service', [])) if isinstance(data.get('service'), list) else data.get('service', ''),
                data.get('associations', ''),
                data.get('active_since', ''),
                data.get('links', ''),
                data.get('fee', ''),
                data.get('hear_about', ''),
                data.get('telegram', ''),
                data.get('email', '')
            ]
            
            # Append the row to the sheet
            self.sheet.append_row(row)
            print(f"Successfully added response to Google Sheet for user {username}")
            return True
            
        except Exception as e:
            print(f"Error appending to Google Sheets: {e}")
            return False
    
    def get_total_responses(self) -> int:
        try:
            # Get all values to count rows (excluding header)
            values = self.sheet.get_all_values()
            return len(values) - 1 if values else 0
        except Exception as e:
            print(f"Error getting total responses: {e}")
            return 0

# Singleton instance
_sheets_handler = None

def get_sheets_handler():
    global _sheets_handler
    if _sheets_handler is None:
        from config import GOOGLE_CREDENTIALS_FILE, GOOGLE_SHEET_ID
        if GOOGLE_CREDENTIALS_FILE and GOOGLE_SHEET_ID:
            _sheets_handler = GoogleSheetsHandler(GOOGLE_CREDENTIALS_FILE, GOOGLE_SHEET_ID)
            _sheets_handler.connect()
    return _sheets_handler

def save_to_sheets(user_id: int, username: str, data: Dict[str, Any]) -> bool:
    handler = get_sheets_handler()
    if handler and handler.sheet:
        return handler.append_response(user_id, username, data)
    return False