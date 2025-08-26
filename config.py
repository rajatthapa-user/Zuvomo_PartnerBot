import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID')
GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE')

SERVICE_OPTIONS = [
    'KOL',
    'Marketing',
    'Marketing Making',
    'AMA',
    'OTC',
    'Exchange Listing',
    'Other'
]

QUESTIONS = [
    {
        'key': 'name',
        'question': 'Name/Organization *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'service',
        'question': 'Service *',
        'required': True,
        'type': 'multiple_choice',
        'options': SERVICE_OPTIONS
    },
    {
        'key': 'associations',
        'question': 'Notable associations *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'active_since',
        'question': 'Active since *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'links',
        'question': 'Link to your website/social media/deck/proposal',
        'required': False,
        'type': 'text'
    },
    {
        'key': 'fee',
        'question': 'Proposal - Fee *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'hear_about',
        'question': 'Where did you hear about us? *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'telegram',
        'question': 'Telegram *',
        'required': True,
        'type': 'text'
    },
    {
        'key': 'email',
        'question': 'Email *',
        'required': True,
        'type': 'email'
    }
]

WELCOME_MESSAGE = """
🚀 **Welcome to Zuvomo!**

Zuvomo supports handpicked Web3 startups through token sales, liquidity, and capital.

I'll help you submit a service request by asking you a few questions. Let's get started!

"""