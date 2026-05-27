# 🌊 VibeFeed

VibeFeed is an intelligent, automated information aggregator designed to streamline your content consumption. It monitors RSS feeds, static websites, and Twitter accounts (via local RSSHub), filters updates based on customizable keywords, and uses AI (Gemini/OpenAI) to generate concise, relevant weekly digests.

## ✨ Features

- **Multi-Source Monitoring**: Supports standard RSS feeds, static HTML sites, and Twitter accounts.
- **Smart Crawling**: Uses AI to automatically identify CSS selectors for lists/news on static websites.
- **Intelligent Filtering**: Filters incoming content against user-defined keywords (e.g., "scholarship", "deadline").
- **AI Summarization**: Leverages LLMs (Google Gemini, OpenAI) to generate human-readable summaries and extract key actionable info (eligibility, deadlines).
- **Flexible Notifications**: Built-in support for console output, with extensibility for Email and Telegram notifications.

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- A Google Gemini API Key (or OpenAI API Key)

### 2. Installation
Clone the repository and install the required dependencies:
```bash
git clone https://github.com/yourusername/RSS_X_FEED.git
cd RSS_X_FEED
pip install -r requirements.txt
```

### 3. Configuration
Copy the provided `.env.example` to `.env` and fill in your API keys:
```bash
cp .env.example .env
```

Edit `src/config.py` to customize your target RSS feeds, static sites, and keywords.

### 4. Usage

To run a single fetch-filter-summarize cycle manually:
```bash
python main.py
```

To run the automated scheduler:
```bash
python src/scheduler.py
```

## 📂 Project Structure

- `src/config.py`: Core configuration for feeds, sites, and keywords.
- `src/monitors/`: Modules responsible for fetching data (RSS, Web Scraper, Smart Crawler).
- `src/processors/`: Modules handling data processing (Keyword Filter, AI Summarizer).
- `src/tools/archive/`: Utilities for resolving Twitter usernames and managing archives.
- `legacy_v1/`: Previous iteration of the codebase (retained for reference).

## 🛠️ Advanced Features

### Twitter Integration
VibeFeed can monitor Twitter accounts by utilizing a local RSSHub instance. See `TWITTER_SETUP.md` and `DOCKER_INSTALL.md` for instructions on setting up a local RSSHub and Nitter instance.

### Smart Selector Finder
For static sites without RSS, VibeFeed can automatically detect the right CSS selectors for news links using AI.

## 📄 License
MIT License
