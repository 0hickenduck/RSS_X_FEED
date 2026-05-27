import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.monitors.rss import RSSMonitor

def test_rss_fetch():
    # Test with Hacker News RSS
    url = "https://news.ycombinator.com/rss"
    monitor = RSSMonitor(source_id="hacker_news", url=url)
    
    print(f"Testing RSS fetch from: {url}")
    items = monitor.fetch()
    
    assert len(items) > 0, "Failed to fetch any items"
    
    first_item = items[0]
    print("\n✅ First Item Sample:")
    print(f"Title: {first_item['title']}")
    print(f"URL: {first_item['url']}")
    print(f"Date: {first_item['date']}")
    
    # Basic validation
    assert 'title' in first_item
    assert 'url' in first_item
    assert 'content' in first_item
    
    print("\n✅ RSS Monitor Test Passed!")

if __name__ == "__main__":
    test_rss_fetch()
