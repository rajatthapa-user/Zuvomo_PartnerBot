import re
import json
import os
import logging
from datetime import datetime
from typing import Dict, Any

# Configure logging
logger = logging.getLogger(__name__)

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def save_response(user_id: int, username: str, data: Dict[str, Any]) -> None:
    """Save response to both JSON file and Google Sheets with proper error handling."""
    if not isinstance(user_id, int) or not data:
        raise ValueError("Invalid user_id or empty data")
    
    # Sanitize data to prevent injection
    safe_data = {k: str(v)[:1000] if v else '' for k, v in data.items()}
    
    # Save to JSON file (backup)
    response = {
        'user_id': user_id,
        'username': username or 'Unknown',
        'timestamp': datetime.now().isoformat(),
        'data': safe_data
    }
    
    responses_file = 'data/responses.json'
    
    try:
        # Ensure data directory exists
        os.makedirs('data', exist_ok=True)
        
        if os.path.exists(responses_file):
            with open(responses_file, 'r', encoding='utf-8') as f:
                responses = json.load(f)
        else:
            responses = []
        
        responses.append(response)
        
        with open(responses_file, 'w', encoding='utf-8') as f:
            json.dump(responses, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Response saved to JSON backup for user {user_id}")
        
    except Exception as e:
        logger.error(f"Failed to save JSON backup for user {user_id}: {e}")
        raise
    
    # Save to Google Sheets
    try:
        from google_sheets import save_to_sheets
        sheets_success = save_to_sheets(user_id, username, safe_data)
        if sheets_success:
            logger.info(f"Response saved to Google Sheets for user {user_id}")
        else:
            logger.warning(f"Failed to save to Google Sheets for user {user_id}, but JSON backup saved")
    except Exception as e:
        logger.error(f"Error saving to Google Sheets for user {user_id}: {e}, but JSON backup saved")

def get_all_responses() -> list:
    """Get all responses with proper error handling."""
    responses_file = 'data/responses.json'
    
    try:
        if os.path.exists(responses_file):
            with open(responses_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        return []
    except (json.JSONDecodeError, PermissionError) as e:
        logger.error(f"Error reading responses file: {e}")
        return []

def format_response_summary(data: Dict[str, Any]) -> str:
    summary = "📋 **Form Submission Summary:**\n\n"
    
    field_labels = {
        'name': '👤 Name/Organization',
        'service': '🛠 Service',
        'associations': '🤝 Notable associations',
        'active_since': '📅 Active since',
        'links': '🔗 Links',
        'fee': '💰 Proposal Fee',
        'hear_about': '📢 Heard about us',
        'telegram': '📱 Telegram',
        'email': '📧 Email'
    }
    
    for key, value in data.items():
        if value:
            label = field_labels.get(key, key.title())
            if key == 'service' and isinstance(value, list):
                value = ', '.join(value)
            summary += f"{label}: {value}\n"
    
    return summary