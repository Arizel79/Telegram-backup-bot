# Telegram Backup Bot
Simple CLI tool to send files to a Telegram chat, optionally on a schedule. Can be used for automated backups.

## Quick start
Clone repository:
```bash
git clone https://github.com/Arizel79/Telegram-backup-bot.git
cd Telegram-backup-bot
```

Install dependencies. Recommended to use [UV](https://docs.astral.sh/uv/):
```bash
uv sync
```

Or using pip:
```bash
python3 -m venv .venv
source .venv/bin/activate # or on Windows: .venv\Scripts\activate
pip install -e .
```

Create `.env` file with your bot token:
```text
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

Instead of creating `.env`, you can set the environment variable directly in your shell (this command is for Linux and macOS):
```bash
export TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

Run with UV:
```bash
uv run main.py
```

## Usage
Send files once:
```bash
python main.py --chat-id 123456789 --file db.sqlite --file file.txt
```

Send periodically (e.g., every 1 hour and 30 minutes):
```bash
python main.py --chat-id 123456789 --file db.sqlite --repeat "2h30m"
```

For all options, run:
```
python main.py --help
```
Output:
```
usage: main.py [-h] --file FILE [--repeat REPEAT] --chat-id CHAT_ID [--chat-thread-id CHAT_THREAD_ID] [--logging-level LOGGING_LEVEL]

Send files to a Telegram chat, optionally on a schedule. Set environment variable TELEGRAM_BOT_TOKEN to Telegram bot token

options:
  -h, --help            show this help message and exit
  --file FILE, -f FILE  path to a file, can be used multiple times
  --repeat REPEAT, -r REPEAT
                        repeat interval (e.g., '1h30m', '2 days', '300s'). If omitted, files are sent only once
  --chat-id CHAT_ID     Telegram chat ID
  --chat-thread-id CHAT_THREAD_ID
                        Telegram chat thread ID (for supergroups, optional)
  --logging-level LOGGING_LEVEL, -l LOGGING_LEVEL
                        logging level, available choices: TRACE, DEBUG, INFO, SUCCESS, WARNING, ERROR, CRITICAL
```

