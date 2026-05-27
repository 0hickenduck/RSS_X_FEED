# Configuration for VibeFeed

# AI Configuration
AI_PROMPT = """
You are a helpful assistant for an international student at the University of Tokyo.
Please summarize the following updates into a concise weekly digest.

CRITICAL INSTRUCTION:
1. For each update, you MUST include the original 'Source URL' and 'Title'.
2. Highlight key information relevant to international students:
    - **Eligibility**: (e.g., "International Students only", "PhD students")
    - **Deadline**: (e.g., "2025-01-15")
    - **Location/Action**: (e.g., "Apply via OSTA", "Mejirodai Village")
3. If an update is irrelevant (e.g., "Server Maintenance"), summarize it in one line or skip it.

Format:
- **[Title](Source URL)**
  - **Summary**: ...
  - **Key Info**: 📅 Deadline: ... | 👤 Eligibility: ...
"""

# RSS Feeds to monitor
RSS_FEEDS = [
    {
        "id": "flip_radio",
        "url": "https://anchor.fm/s/141e652c/podcast/rss"
    },
    {
        "id": "gcores",
        "url": "https://www.gcores.com/rss"
    }
]

# Twitter Configuration (Requires Local RSSHub)
LOCAL_RSSHUB_BASE = "http://localhost:12000"
TWITTER_USERS = [
    "siromitu_hi",
    "___o0oq"
]

# Auto-generate Twitter RSS feeds
for user in TWITTER_USERS:
    RSS_FEEDS.append({
        "id": f"twitter_{user}",
        "url": f"{LOCAL_RSSHUB_BASE}/twitter/media/{user}"
    })

# Static Sites to monitor
STATIC_SITES = [
    {
        "id": "utokyo_housing",
        "url": "https://www.u-tokyo.ac.jp/adm/housing-office/en/housing/shukusha/index.html",
        "type": "smart"
    },
    {
        "id": "utokyo_scholarships",
        "url": "https://www.u-tokyo.ac.jp/adm/inbound/en/life-scholarship-m.html",
        "type": "smart"
    },
    {
        "id": "utokyo_global_news",
        "url": "https://www.u-tokyo.ac.jp/adm/inbound/en/index.html",
        "type": "smart"
    }
]

# Keywords to filter for
KEYWORDS = [
    # General
    "application", "deadline", "notice", "announcement",
    # Housing
    "housing", "dormitory", "residence", "mejirodai", "komaba", "kashiwa", "oiwake",
    # Scholarship / Money
    "scholarship", "financial aid", "tuition", "exemption", "stipend",
    # Career / Visa
    "internship", "career", "job", "visa", "immigration", "residence card",
    # Academic
    "registration", "course", "semester", "orientation"
]
