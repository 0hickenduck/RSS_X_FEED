import sys
import os
from typing import List, Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.monitors.rss import RSSMonitor
from src.monitors.scraper import StaticSiteMonitor
from src.monitors.crawler import SmartCrawler
from src.processors.filter import FilterProcessor
from src.processors.ai import AISummarizer
from src import config

def process_cycle() -> str | None:
    """
    Runs the full fetch -> filter -> summarize cycle.
    Returns the summary text if updates were found, else None.
    """
    print("=== 🌊 VibeFeed Cycle Started 🌊 ===")
    
    all_items = []

    # 1. Fetch from RSS
    for feed in config.RSS_FEEDS:
        monitor = RSSMonitor(feed['id'], feed['url'])
        items = monitor.fetch()
        all_items.extend(items)

    # 2. Fetch from Static Sites
    for site in config.STATIC_SITES:
        if site.get('type') == 'smart':
            monitor = SmartCrawler(site['id'], site['url'])
        else:
            monitor = StaticSiteMonitor(site['id'], site['url'])
            
        items = monitor.fetch()
        all_items.extend(items)

    print(f"\n[*] Total items fetched: {len(all_items)}")

    # 3. Filter
    processor = FilterProcessor(config.KEYWORDS)
    filtered_items = processor.filter(all_items)
    
    if not filtered_items:
        print("[-] No relevant items found matching keywords.")
        return None

    # Save filtered items for debugging
    import json
    debug_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_filtered.json")
    with open(debug_path, "w", encoding="utf-8") as f:
        json.dump(filtered_items, f, indent=2, ensure_ascii=False)
    print(f"[*] Debug: Saved {len(filtered_items)} filtered items to {debug_path}")

    # 4. Summarize
    summarizer = AISummarizer()
    summary = summarizer.summarize(filtered_items)
    return summary

def main():
    summary = process_cycle()
    if summary:
        print("\n" + "="*40)
        print(" 📰 VibeFeed Weekly Digest")
        print("="*40)
        print(summary)
        print("="*40)

if __name__ == "__main__":
    main()
