# 🤖 Zuvomo Partner Bot

> **Interactive Telegram Bot Template for Partner Service Requests**

A professional Telegram bot designed for collecting structured partner service requests with admin management capabilities. Perfect template for businesses needing automated data collection via Telegram.

## ✨ Key Features

- 🔄 **Interactive Multi-Step Forms** - Guided conversation flow with validation
- 👨‍💼 **Admin Panel** - View recent submissions and export to CSV
- 🔒 **Security First** - Input sanitization, admin-only commands, secure config
- 📊 **Google Sheets Ready** - Built-in integration support
- 🚀 **Template Ready** - Easy customization for different use cases
- 📱 **User Friendly** - No commands needed, just message the bot

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/rajatthapa-user/Zuvomo_PartnerBot.git
cd Zuvomo_PartnerBot
cp .env.example .env
```

### 2. Get Bot Token
1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Use `/newbot` command
3. Follow instructions to create your bot
4. Copy the bot token

### 3. Configure Environment
Edit `.env` file with your details:
```env
BOT_TOKEN=your_bot_token_from_botfather
ADMIN_CHAT_ID=your_telegram_user_id
GOOGLE_SHEET_ID=your_google_sheet_id (optional)
GOOGLE_CREDENTIALS_FILE=path/to/credentials.json (optional)
```

**Find your Telegram User ID:**
- Message [@userinfobot](https://t.me/userinfobot) on Telegram
- It will show your numeric user ID

### 4. Install & Run
```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot
python3 main.py
```

✅ **Bot is now live!** Users can message it directly to start the form.

## 📋 Form Fields Collected

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| Name/Organization | Text | ✅ | Business or individual name |
| Service | Multiple Choice | ✅ | KOL, Marketing, AMA, OTC, etc. |
| Notable Associations | Text | ✅ | Previous partnerships/clients |
| Active Since | Text | ✅ | How long in business |
| Links | Text | ❌ | Website/social media/proposals |
| Proposal Fee | Text | ✅ | Service pricing |
| Referral Source | Text | ✅ | How they found you |
| Telegram Handle | Text | ✅ | Contact information |
| Email | Email | ✅ | Contact email (validated) |

## 🎮 User Commands

- **Any message** - Automatically starts the form
- `/cancel` - Cancel current form submission
- `/skip` - Skip optional fields (links only)

## 👨‍💼 Admin Commands

**Requires `ADMIN_CHAT_ID` configuration**

- `/responses` - View recent submissions (last 5)
- `/export` - Download CSV file of all responses

## 💾 Data Storage

- **Local JSON**: `data/responses.json` (auto-created)
- **CSV Export**: `data/export.csv` (on-demand)
- **Google Sheets**: Ready for integration (optional)

## 🏗️ Project Structure

```
Zuvomo_PartnerBot/
├── 📄 main.py              # Bot application entry point
├── ⚙️  config.py            # Settings and form configuration
├── 🎯 handlers.py          # Telegram message handlers
├── 🛠️  utils.py             # Data storage utilities
├── 🌐 google_sheets.py     # Google Sheets integration
├── 📦 requirements.txt     # Python dependencies
├── 🔧 .env.example        # Environment template
├── 🚫 .gitignore          # Security exclusions
├── 📚 README.md           # Documentation
└── 📁 data/               # Response storage (auto-created)
```

## 🔧 Customization Guide

### Modify Form Fields
Edit `config.py` → `QUESTIONS` array:
```python
{
    'key': 'field_name',
    'question': 'What is your question?',
    'required': True,
    'type': 'text'  # or 'email', 'multiple_choice'
}
```

### Change Welcome Message
Edit `config.py` → `WELCOME_MESSAGE`

### Add Service Options
Edit `config.py` → `SERVICE_OPTIONS` array

## 🚀 Deployment Options

### Local Development
```bash
python3 main.py
```

### Systemd Service (Linux)
```bash
# Create service file
sudo nano /etc/systemd/system/partnerbot.service

# Add configuration
[Unit]
Description=Partner Bot
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Zuvomo_PartnerBot
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable partnerbot
sudo systemctl start partnerbot
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python3", "main.py"]
```

## 🔒 Security Features

- ✅ **Admin-Only Commands** - Restricted by user ID
- ✅ **Input Sanitization** - All user inputs are cleaned
- ✅ **Environment Variables** - Sensitive data in `.env`
- ✅ **Gitignore Protection** - Excludes secrets from repository
- ✅ **Error Handling** - Graceful failure management
- ✅ **Logging** - Comprehensive activity tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Bot doesn't respond
- Check `BOT_TOKEN` in `.env`
- Ensure bot is running (`python3 main.py`)
- Verify internet connection

### Admin commands not working
- Confirm `ADMIN_CHAT_ID` matches your user ID
- Check [@userinfobot](https://t.me/userinfobot) for correct ID

### Permission errors
- Check file permissions on `data/` directory
- Ensure Python has write access

---

<div align="center">

**⭐ Star this repo if it helped you!**

Made with ❤️ using [Claude Code](https://claude.ai/code)

</div>