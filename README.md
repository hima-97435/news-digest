# 📰 Daily News Digest Agent

A fully local, free personal news digest agent for macOS. Collects news from RSS feeds, ranks by importance, generates summaries, and delivers a categorized digest via Telegram at 7:30 PM IST daily.

## ✨ Features

- **100% Free**: Uses only RSS feeds, no paid APIs
- **Runs Locally**: All processing on your M2 Mac
- **Automated**: Daily digest at 7:30 PM IST via macOS LaunchAgent
- **Smart Ranking**: Keyword scoring + recency for importance
- **Deduplication**: Link hashing + title similarity detection
- **Summarization**: TextRank extractive summarization (optional HuggingFace)
- **Multi-Source**: Google News, Hacker News, BBC, The Hindu, MIT Tech Review, etc.

## 📁 Project Structure

```
news_agent/
├── main.py              # Main orchestration script
├── rss_sources.py       # RSS feed configuration
├── summarizer.py        # Text summarization (TextRank/HuggingFace)
├── ranker.py            # Article importance ranking
├── telegram_sender.py   # Telegram bot integration
├── digest_writer.py     # Markdown digest generation
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── .env                 # Your credentials (create this)
├── digests/             # Saved daily digests
├── logs/                # Application logs
└── launchd/
    └── com.user.newsagent.plist  # macOS automation
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd /Users/himanshu/Desktop/coding/stat/demo-/news_agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download NLTK data (required for TextRank)
python3 -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

### 2. Configure Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` and follow prompts to create a bot
3. Copy the bot token

4. Get your Chat ID:
   - Send any message to your new bot
   - Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   - Find `"chat":{"id": YOUR_CHAT_ID}`

5. Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your values
```

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 3. Test Run

```bash
# Activate venv if not active
source venv/bin/activate

# Run the agent
python3 main.py
```

### 4. Setup Daily Automation

```bash
# Update Python path in the plist (find your Python):
which python3
# or for venv:
# /Users/himanshu/Desktop/coding/stat/demo-/news_agent/venv/bin/python3

# Copy plist to LaunchAgents
cp launchd/com.user.newsagent.plist ~/Library/LaunchAgents/

# Load the agent
launchctl load ~/Library/LaunchAgents/com.user.newsagent.plist

# Verify
launchctl list | grep newsagent
```

## 📋 News Categories

| Category | Sources |
|----------|---------|
| 🤖 AI / Machine Learning | Google News AI, MIT Tech Review, Hacker News |
| 💻 Tech / Cybersecurity | Google News, Hacker News, Ars Technica |
| 🇮🇳 India National News | The Hindu, Indian Express, TOI, NDTV |
| 🌍 Geopolitics | BBC World, Al Jazeera, Reuters, The Hindu |

## 📤 Output Format

### Telegram Message
```
📰 Daily Digest — 2026-02-14
━━━━━━━━━━━━━━━━━━━━━━━━━

🤖 AI / Machine Learning
• *OpenAI Releases GPT-5* (MIT Tech Review)
  _OpenAI announced the release of GPT-5..._

💻 Tech / Cybersecurity
• *Major Data Breach at Tech Giant* (BBC)
  _A significant security incident..._

⭐ Top Story
*Breaking: Major AI Breakthrough*
_Researchers have achieved a significant..._

━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 News Digest Agent
```

### Saved Markdown
Digests are saved to `digests/YYYY-MM-DD.md`

## ⚙️ Configuration

### RSS Sources
Edit `rss_sources.py` to add/remove feeds:

```python
RSS_FEEDS = {
    "AI / Machine Learning": [
        {"name": "Source Name", "url": "https://feed.url/rss"},
    ],
}
```

### Importance Keywords
Customize ranking in `rss_sources.py`:

```python
IMPORTANCE_KEYWORDS = {
    "AI / Machine Learning": ["breakthrough", "openai", "gpt-5", ...],
}
```

### Enable Transformer Summarization
For better summaries (requires more RAM):

1. Uncomment in `requirements.txt`:
```
transformers>=4.35.0
torch>=2.1.0
```

2. Install: `pip install transformers torch`

3. In `main.py`, change:
```python
run_news_pipeline(use_transformer=True)
```

## 🔧 Troubleshooting

### LaunchAgent Not Running
```bash
# Check status
launchctl list | grep newsagent

# View logs
tail -f logs/launchd_stderr.log
tail -f logs/newsagent.log

# Manual test
launchctl start com.user.newsagent
```

### Telegram Not Sending
1. Verify `.env` credentials
2. Test bot: send message to your bot, check updates API
3. Check logs for error messages

### RSS Feed Errors
- Feeds may temporarily fail; retry logic handles this
- Check `logs/newsagent.log` for specific feed errors
- Some feeds may block automated requests

### NLTK Data Missing
```bash
python3 -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

## 📊 Resource Usage

- **RAM**: ~200-500 MB (TextRank), ~2-4 GB (Transformer)
- **CPU**: Light usage, ~1-2 minutes runtime
- **Storage**: ~1-2 MB per digest
- **Network**: Minimal, RSS feeds only

## 🛠️ Development

```bash
# Run tests (if added)
pytest

# Format code
black *.py

# Lint
flake8 *.py
```

## 📄 License

MIT License - Free for personal use.

## 🙏 Credits

- RSS feeds from various news sources
- [feedparser](https://feedparser.readthedocs.io/) for RSS parsing
- [newspaper3k](https://newspaper.readthedocs.io/) for article extraction
- [sumy](https://github.com/miso-belica/sumy) for TextRank summarization
- [python-telegram-bot](https://python-telegram-bot.org/) for Telegram integration
