import feedparser
from typing import List, Dict, Any
from .base import Monitor
from datetime import datetime
import time

class RSSMonitor(Monitor):
    def _fetch(self) -> List[Dict[str, Any]]:
        print(f"[*] Fetching RSS feed: {self.url}")
        feed = feedparser.parse(self.url)
        
        if feed.bozo:
            print(f"[!] Warning: Feed might be malformed: {feed.bozo_exception}")

        items = []
        for entry in feed.entries:
            # Extract content (prefer summary or content)
            content = ""
            if 'summary' in entry:
                content = entry.summary
            elif 'content' in entry:
                content = entry.content[0].value
            
            # Handle date
            published = "Unknown"
            if 'published_parsed' in entry:
                published = time.strftime('%Y-%m-%d %H:%M:%S', entry.published_parsed)
            
            item = {
                "source_id": self.source_id,
                "title": entry.get('title', 'No Title'),
                "url": entry.get('link', ''),
                "content": content,
                "date": published,
                "id": self._generate_id(entry.get('link', '') + entry.get('title', ''))
            }
            items.append(item)
        
        print(f"[*] Found {len(items)} items.")
        return items
