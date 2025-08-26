# Zuvomo Telegram Bot

A Telegram bot for collecting Web3 service requests for Zuvomo.

## Setup Instructions

### 1. Get Bot Token
1. Message @BotFather on Telegram
2. Use `/newbot` command
3. Follow instructions to create your bot
4. Save the bot token

### 2. Environment Setup
1. Copy `.env.example` to `.env`
2. Add your bot token: `BOT_TOKEN=your_actual_token_here`
3. Add your admin chat ID: `ADMIN_CHAT_ID=your_telegram_user_id`

To find your admin chat ID:
- Start a chat with @userinfobot on Telegram
- It will show your user ID

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Bot
```bash
python main.py
```

## Features

### User Features
- `/start` - Begin form submission
- `/cancel` - Cancel current form
- `/skip` - Skip optional fields (links only)

### Admin Features (requires ADMIN_CHAT_ID)
- `/responses` - View recent submissions
- `/export` - Download CSV of all responses

## Form Fields
1. Name/Organization (required)
2. Service selection (required, multiple choice)
3. Notable associations (required)
4. Active since (required)
5. Links (optional)
6. Proposal fee (required)
7. How they heard about Zuvomo (required)
8. Telegram handle (required)
9. Email (required, validated)

## Data Storage
- Responses saved to `data/responses.json`
- CSV exports saved to `data/export.csv`

## File Structure
```
tg_bot/
├── main.py              # Main bot logic
├── config.py            # Configuration and constants
├── handlers.py          # Message handlers
├── utils.py             # Utility functions
├── data/               # Data storage directory
├── requirements.txt    # Python dependencies
├── .env.example       # Environment template
└── README.md          # This file
```